"""Phase 48 (CTO decision, the ONE allowed AI use): a yes/no VISION CHECK on a photo before it goes live.

- Model: the cheapest vision-capable model on the Emergent Universal Key (Gemini Flash class), one small image
  (the Commons thumb / our 720 px "mid" variant), JSON-only answer, parsed strictly.
- Only an enum label and two booleans come back; NO AI text ever enters college data (the label is used to decide,
  and lives only in this cache + the proof files).
- Every call is logged in drafts/cost_ledger.jsonl (kind "vision": calls, tokens, $). Hard cap $0.05 per college per
  run (target <= $0.02). Outage-safe: a failure, a bad answer or the cap -> None ("unchecked"); the caller then adds no
  new photo and withdraws no live photo.
- Answers are cached by file title (data/colleges/vision_cache.json): a photo is paid for once.
"""
import asyncio
import base64
import concurrent.futures
import io
import json
import os
import re
import threading
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "data" / "colleges"
CACHE = DATA / "vision_cache.json"
LEDGER = DATA / "drafts" / "cost_ledger.jsonl"
MODEL = ("gemini", "gemini-2.5-flash")  # the cheapest vision-capable Flash-class model on the key
PRICE = {"in": 0.30 / 1e6, "out": 2.50 / 1e6}  # $ per token (Gemini 2.5 Flash list price)
CAP_USD = 0.05
LABELS = {"building", "campus area", "interior", "people", "nature", "event", "sign", "other"}
PROMPT = ("You check one photo for a college guide. Answer with JSON only, no other text, exactly these keys: "
          '{"label": one of "building", "campus area", "interior", "people", "nature", "event", "sign", "other"; '
          '"campus": true if the photo shows a college campus (its buildings, grounds or rooms), else false; '
          '"bright": true if the photo is well lit and clearly visible, else false; '
          '"room": "library", "lecture hall" or "none" (what an interior shows)}. '
          'Use "nature" for trees, forests, paths, gardens, water or animals as the main subject; "people" when people '
          'are the main subject; "sign" for boards, notices or signs.')

_lock = threading.Lock()
_spent: dict = {}  # college id -> $ this run
_calls: dict = {}


def _cache() -> dict:
    return json.loads(CACHE.read_text()) if CACHE.exists() else {}


def spent(cid: str) -> dict:
    return {"calls": _calls.get(cid, 0), "usd": round(_spent.get(cid, 0.0), 5)}


def parse(text: str) -> dict | None:
    """Strict: one JSON object (a ```json fence allowed), exactly the four keys, values from the allowed sets."""
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", (text or "").strip())
    try:
        d = json.loads(t)
    except ValueError:
        return None
    if not isinstance(d, dict) or set(d) != {"label", "campus", "bright", "room"}:
        return None
    if d["label"] not in LABELS or not isinstance(d["campus"], bool) or not isinstance(d["bright"], bool) or d["room"] not in ("library", "lecture hall", "none"):
        return None
    return d


def keep(v: dict) -> bool:
    """Keep only a building or a campus area (that shows a campus); an interior only when bright AND a library / lecture hall."""
    if not v["campus"]:
        return False
    if v["label"] in ("building", "campus area"):
        return True
    return v["label"] == "interior" and v["bright"] and v["room"] in ("library", "lecture hall")


def _small(raw: bytes) -> str:
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.thumbnail((384, 384))  # low detail: one Gemini image tile (258 tokens)
    out = io.BytesIO()
    im.save(out, "JPEG", quality=80)
    return base64.b64encode(out.getvalue()).decode()


async def _ask(b64: str):
    from features.llm import provider as llm

    async def emergent():  # the exact Emergent LlmChat call (owner task: the automatic fallback)
        from emergentintegrations.llm.chat import ImageContent, LlmChat, UserMessage
        chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id="vision-check",
                       system_message="You label photos. Reply with JSON only.").with_model(*MODEL)
        r = await chat.send_message_with_tools(UserMessage(text=PROMPT, file_contents=[ImageContent(image_base64=b64)]))
        return r.content or "", r.usage
    text, usage = await llm.complete(MODEL[1], "You label photos. Reply with JSON only.", [llm.user_message(PROMPT, [b64])], fallback=emergent, with_usage=True)
    return text or "", usage


def _run(coro):
    with concurrent.futures.ThreadPoolExecutor(1) as ex:  # works inside or outside a running event loop
        return ex.submit(asyncio.run, coro).result(timeout=90)


def check(key: str, raw: bytes | None, cid: str, fetch=None) -> dict | None:
    """The vision verdict for one photo {label, campus, bright, room, keep}, or None when unchecked (outage / cap /
    bad answer). `key` = the Commons file title; `raw` = image bytes (or `fetch()` returns them)."""
    with _lock:
        hit = _cache().get(key)
    if hit:
        return hit
    if _spent.get(cid, 0.0) >= CAP_USD or not os.environ.get("EMERGENT_LLM_KEY"):
        return None
    try:
        b64 = _small(raw if raw is not None else fetch())
        text, usage = _run(_ask(b64))
    except Exception as x:  # outage: unchecked
        _log(cid, key, 0, 0, 0.0, f"error: {type(x).__name__}")
        return None
    tin, tout = getattr(usage, "input_tokens", 0) or 0, getattr(usage, "output_tokens", 0) or 0
    usd = tin * PRICE["in"] + tout * PRICE["out"]
    if not (tin or tout):
        usd = 0.001  # no usage reported: book a safe upper estimate
    _spent[cid] = _spent.get(cid, 0.0) + usd
    _calls[cid] = _calls.get(cid, 0) + 1
    v = parse(text)
    _log(cid, key, tin, tout, usd, "ok" if v else "unparsed")
    if not v:
        return None
    v = {**v, "keep": keep(v), "model": MODEL[1]}
    with _lock:
        c = _cache()
        c[key] = v
        CACHE.write_text(json.dumps(c, indent=0, ensure_ascii=False))
    return v


def _log(cid, key, tin, tout, usd, status):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps({"kind": "vision", "college": cid, "file": key[:120], "model": MODEL[1], "ai_calls": 0 if status.startswith("error") else 1,
                            "tokens_in": tin, "tokens_out": tout, "usd": round(usd, 6), "status": status,
                            "cap_usd": CAP_USD}) + "\n")
