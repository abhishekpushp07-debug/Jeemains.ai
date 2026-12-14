"""Claude Sonnet 5.5 (Emergent Universal Key) for the college data: find counselling files on the web, and read the
pages the code readers fail on or disagree about.

Owner's rules (14 Dec 2026): Claude reads only pages where the free (code) readers fail or disagree; official files
first, coaching / aggregator copies allowed when official ones are missing (stored with source "unofficial").
Calls run one at a time (one request in flight on the key). Every call is logged to data/ai_calls.jsonl (no keys,
no images).

    find(prompt)                    -> list of {"title", "url", "year", "round", "source", "note"} found by web search
    read_page(pdf_bytes, pno, ask)  -> list of row dicts read from the page picture (pno counts from 1)
"""
import asyncio
import base64
import datetime as dt
import io
import json
import os
import re
import uuid
from pathlib import Path

import pymupdf
from emergentintegrations.llm.chat import LlmChat, StreamDone, TextDelta, UserMessage, ImageContent

MODEL = ("anthropic", "claude-sonnet-5-5")
LOG = Path(__file__).parent / "data" / "ai_calls.jsonl"
SYSTEM = ("You help build an Indian NEET UG (MBBS/BDS) counselling database. Be exact: copy numbers and codes as printed, "
          "never guess, never invent a row or a link. Answer with JSON only, no prose, no markdown fences.")


def _log(kind, what, out_len, secs, err=None):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(json.dumps({"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "model": MODEL[1],
                            "kind": kind, "what": what[:200], "out_chars": out_len, "secs": round(secs, 1),
                            "error": err}) + "\n")


async def _ask(text, images=(), web=False, max_tokens=16000):
    chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=str(uuid.uuid4()),
                   system_message=SYSTEM).with_model(*MODEL).with_params(max_tokens=max_tokens)  # this model takes only temperature 1
    if web:
        chat = chat.with_tools([{"type": "web_search_20250305", "name": "web_search", "max_uses": 8},
                                {"type": "web_fetch_20250910", "name": "web_fetch"}])
    msg = UserMessage(text=text, file_contents=[ImageContent(image_base64=b) for b in images] or None)
    out = []
    async for ev in chat.stream_message(msg):
        if isinstance(ev, TextDelta):
            out.append(ev.content)
        elif isinstance(ev, StreamDone):
            if not out and getattr(ev, "content", None):
                out.append(ev.content)
            break
    return "".join(out)


def ask(text, images=(), web=False, kind="ask", max_tokens=16000):
    t = dt.datetime.now()
    try:
        out = asyncio.run(_ask(text, images, web, max_tokens))
    except Exception as e:  # logged, then raised: a failed call is never taken as "nothing found"
        _log(kind, text, 0, (dt.datetime.now() - t).total_seconds(), repr(e)[:300])
        raise
    _log(kind, text, len(out), (dt.datetime.now() - t).total_seconds())
    return out


def as_json(s):
    """The JSON value in a reply (web-search replies may carry text before it)."""
    s = s.strip()
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
    for opener, closer in (("[", "]"), ("{", "}")):
        i, j = s.find(opener), s.rfind(closer)
        if i != -1 and j > i:
            try:
                return json.loads(s[i:j + 1])
            except json.JSONDecodeError:
                continue
    raise ValueError(f"no JSON in reply: {s[:300]!r}")


def page_image(pdf_bytes, pno, longest=2000, turn=0):
    """Page pno (from 1) as base64 JPEG, longest side <= `longest` px (Claude takes up to ~2048); `turn` degrees for a
    table scanned on its side."""
    from PIL import Image
    doc = pymupdf.open(stream=pdf_bytes)
    page = doc[pno - 1]
    zoom = longest / max(page.rect.width, page.rect.height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom).prerotate(turn))
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)
    return base64.b64encode(buf.getvalue()).decode()


def read_page(pdf_bytes, pno, columns, hint="", turn=0):
    """Rows on one page, read from its picture. columns: {"field": "what the printed column means"}."""
    cols = "\n".join(f'- "{k}": {v}' for k, v in columns.items())
    text = (f"This is page {pno} of an official counselling allotment list. {hint}\n"
            f"Return a JSON array with one object per candidate / data row printed on this page, top to bottom, "
            f"with exactly these keys:\n{cols}\n"
            "Copy every value exactly as printed (keep codes, slashes and hyphens). Use null for an empty cell. "
            "Skip headings, titles, footers and notes. Return [] if the page holds no data rows.")
    return as_json(ask(text, [page_image(pdf_bytes, pno, turn=turn)], kind="read_page"))


FIND = ("Use web search (and fetch pages) to find {what}.\n"
        "Prefer the official counselling authority's own site (or Internet Archive copies of its addresses). "
        "Where an official file cannot be found, coaching or aggregator copies of the same list are acceptable: mark them. "
        "Only list direct file links (usually PDF) that you actually saw on a page. "
        'Return a JSON array of objects: {{"title": str, "url": str, "page": str (the page that links it), '
        '"year": int, "round": str, "source": "official" | "archive-of-official" | "unofficial", "note": str}}. '
        "Return [] if nothing is found.")


def find(what):
    for _ in range(2):  # a search reply now and then comes back empty: asked once more
        r = ask(FIND.format(what=what), web=True, kind="find")
        if r.strip():
            return as_json(r)
    raise ValueError("empty reply twice")


if __name__ == "__main__":
    import sys
    print(ask(" ".join(sys.argv[1:]) or 'Reply with {"ok": true}'))
