"""Witcircle v6, the held NEET cards repaired (owner, 11 Dec 2026: "396 card jo hold karke rakhe ho, bhai, tumne hi banaya
hai. Galat hai to sahi kar do"). One time, in development; never run per student.

    cd /app/backend && python3 tools/wc_card_fix.py --try 5     (a first look: 5 held cards, printed)
    cd /app/backend && python3 tools/wc_card_fix.py             (every held card not finished yet; resumes where it stopped)
    cd /app/backend && python3 tools/wc_card_fix.py --shard 0/4 (one of four running at once; each card in one shard)
    cd /app/backend && python3 tools/wc_card_fix.py --status
    cd /app/backend && python3 tools/wc_card_fix.py --export    (writes wc_card_fixes.json, which every server applies)

- A duplicate or near-duplicate of another card is retired (kept in the database, out of every deck); the other stays.
- Every other held card goes to the editor (Claude) with every reason it was held. The editor keeps it (the reason was
  mistaken), corrects it as little as it can (one option right by NCERT, the key on it, an explanation that agrees) or
  retires it (it needs data that is not there).
- A kept or corrected card is released only when two other models (GPT and Gemini), each solving it without the key or
  the explanation, pick the key, find exactly one correct option and a clear question, and then accept the explanation.
  A card drawn with a figure is shown to every model as the app draws it. A card they doubt goes back to the editor once
  with their words; if they still doubt it, it stays held.
Every answer is kept in wc_card_fix (one record per card, with every round). Nothing is deleted and no expiry is added."""
import asyncio
import base64
import hashlib
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

ROOT = Path(os.environ.get("WC_BACKEND") or Path(__file__).resolve().parent.parent)
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")
import cairosvg  # noqa: E402
import wc_neet  # noqa: E402
from emergentintegrations.llm.chat import ImageContent, LlmChat, StreamDone, TextDelta, UserMessage  # noqa: E402

EDITOR = ("anthropic", "claude-sonnet-5-5")
CHECKERS = (("openai", "gpt-5.4"), ("gemini", "gemini-3.1-pro-preview"))
LETTERS = "ABCD"
REF = "fix-2026-12-11"
EDIT_SYSTEM = (
    "You are a senior NEET-UG examiner and question editor in India. You repair multiple-choice practice cards so that they "
    "are exactly right by the current NCERT Class 11 and 12 textbooks and the NEET-UG syllabus. You never rely on facts "
    "outside NCERT when NCERT states the point, and you change as little as possible."
)
EDIT_ASK = (
    "These {n} practice cards were held out of the app because a checker raised the problems under 'held_because'. "
    "Options are A to D; 'key' is the marked answer.{figures}\n\n{cards}\n\n"
    "For each card choose one action:\n"
    "- keep: the card is already correct and clear, exactly one option is correct and the explanation agrees; the concern "
    "is mistaken. Return the card unchanged.\n"
    "- fix: repair it with the smallest change that makes it right: answerable as written (a card with a figure may refer "
    "to its figure), exactly one option correct by NCERT, the key on that option, and an explanation of one to three "
    "sentences (at most 350 characters) that agrees with the key and says why. Keep the chapter, the concept and the "
    "difficulty, four short parallel options, no 'all of the above' or 'none of the above', plain English like the card. "
    "Keep 'formula' as it is unless it is wrong ('' if the card has none).\n"
    "- retire: the card cannot be made sound without data or a figure that is not here, or it is outside NEET-UG.\n\n"
    "Reply with only a JSON array, one object per card in the same order, nothing else:\n"
    '[{{"id": "<card id>", "action": "keep" | "fix" | "retire", "question": "...", "options": ["...", "...", "...", "..."], '
    '"key": "A" | "B" | "C" | "D", "explanation": "...", "formula": "...", "note": "<one short sentence: what was wrong and what changed>"}}]'
)
CHECK_SYSTEM = "You are an independent NEET-UG subject expert checking multiple-choice practice cards against the NCERT Class 11 and 12 textbooks."
SOLVE_ASK = (
    "Solve these {n} cards yourself, as a careful student would, then judge each one. Options are A to D.{figures}\n\n{cards}\n\n"
    "Reply with only a JSON array, one object per card in the same order, nothing else:\n"
    '[{{"id": "<card id>", "answer": "A" | "B" | "C" | "D", "exactly_one": true | false, "clear": true | false, "why": "<short; empty if fine>"}}]\n'
    "answer: the option you find correct. exactly_one: exactly one option is correct by NCERT. clear: the question can be "
    "answered as written (using its figure, if it has one)."
)
EXPLAIN_ASK = (
    "Each of these {n} cards shows its answer key and explanation. Judge each against NCERT.{figures}\n\n{cards}\n\n"
    "Reply with only a JSON array, one object per card in the same order, nothing else:\n"
    '[{{"id": "<card id>", "key_ok": true | false, "explanation_ok": true | false, "why": "<short; empty if fine>"}}]\n'
    "key_ok: the key is the correct option. explanation_ok: the explanation is scientifically right and agrees with the key."
)
# The app's light colours (frontend src/theme.ts) for drawing a figure the way the card shows it.
INK = {"surface": "#FFFFFF", "onSurface": "#0F0F12", "surfaceSecondary": "#FFFFFF", "surfaceTertiary": "#FFF1F2", "brandText": "#C1121F",
       "success": "#15803D", "custom_successSoft": "#EAF7EE", "custom_neonAmber": "#B45309", "custom_rarityRare": "#6B7280",
       "muted": "#6B7280", "custom_gameBg": "#FFFFFF"}


def fingerprint(c: dict) -> str:  # the same as tools/wc_card_ai_check.py and wc_cards.apply_fixes
    return hashlib.sha256(json.dumps([c.get("prompt"), c.get("options"), c.get("answer"), c.get("explain")], ensure_ascii=False).encode()).hexdigest()[:20]


def ink(token):
    return INK.get(token, INK["onSurface"]) if token else "none"


def figure_png(d: dict) -> str:
    """The card's figure as the app draws it (frontend src/components/BiologyDiagram.tsx), as base64 PNG: its
    professional picture with the letters (tools/bio_figure.py), or else the card's own vector drawing."""
    import bio_figure  # tools/bio_figure.py
    art = bio_figure.figure_png(d.get("kind", ""), d.get("target"))
    if art:
        return art
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="660" viewBox="0 -18 320 220">',
           '<rect x="0" y="-18" width="320" height="220" fill="#FFFFFF"/>',
           f'<text x="4" y="-5" font-size="9" font-family="sans-serif" fill="#0F0F12">{d.get("title", "")}  ·  LABEL {d.get("target", "")}</text>']
    for s in d.get("shapes") or []:
        a = f'fill="{ink(s.get("fill"))}" stroke="{ink(s.get("stroke"))}" stroke-width="{s.get("strokeWidth") or 0}" stroke-linecap="round" stroke-linejoin="round"'
        out.append(f'<ellipse cx="{s["cx"]}" cy="{s["cy"]}" rx="{s["rx"]}" ry="{s["ry"]}" {a}/>' if s["type"] == "ellipse" else f'<path d="{s["d"]}" {a}/>')
    for lb in d.get("labels") or []:
        on = lb["letter"] == d.get("target")
        col = INK["custom_neonAmber"] if on else INK["muted"]
        out += [f'<line x1="{lb["x"]}" y1="{lb["y"]}" x2="{lb["toX"]}" y2="{lb["toY"]}" stroke="{col}" stroke-width="{2 if on else 1}"/>',
                f'<circle cx="{lb["toX"]}" cy="{lb["toY"]}" r="{3 if on else 2}" fill="{col}"/>',
                f'<circle cx="{lb["x"]}" cy="{lb["y"]}" r="10" fill="{col if on else INK["surfaceSecondary"]}" stroke="{col}"/>',
                f'<text x="{lb["x"]}" y="{lb["y"] + 4}" text-anchor="middle" font-size="12" font-weight="bold" font-family="sans-serif" fill="{INK["custom_gameBg"] if on else INK["onSurface"]}">{lb["letter"]}</text>']
    out.append(f'<text x="4" y="199" font-size="8" font-family="sans-serif" fill="#6B7280">{d.get("note", "")}</text></svg>')
    return base64.b64encode(cairosvg.svg2png(bytestring="".join(out).encode())).decode()


def card_text(c: dict, key=False, reasons=None) -> dict:
    out = {"id": c["id"], "subject": wc_neet.part_of(c.get("subject"), c.get("chapter")) or c.get("subject"), "chapter": c.get("chapter"),
           "question": c.get("prompt"), "options": {LETTERS[i]: o for i, o in enumerate((c.get("options") or [])[:4])}}
    if c.get("formula"):
        out["formula"] = c["formula"]
    if c.get("diagram"):
        out["figure"] = f"attached: {c['diagram'].get('title')}; the label asked about is {c['diagram'].get('target')}"
    if key:
        out["key"] = LETTERS[int(c["answer"])]
        out["explanation"] = c.get("explain") or ""
    if reasons is not None:
        out["held_because"] = reasons
    return out


def parse(text: str, ids: list) -> dict:
    m = re.search(r"\[.*\]", text, re.S)
    try:
        rows = json.loads(m.group(0)) if m else []
    except json.JSONDecodeError:
        return {}
    return {r["id"]: r for r in rows if isinstance(r, dict) and r.get("id") in ids} if isinstance(rows, list) else {}


async def call(model, system: str, text: str, images=()) -> str:
    chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"wc-card-fix-{uuid.uuid4()}", system_message=system).with_model(*model)
    msg = UserMessage(text=text, file_contents=[ImageContent(image_base64=b) for b in images]) if images else UserMessage(text=text)
    parts = []
    async for ev in chat.stream_message(msg):
        if isinstance(ev, TextDelta):
            parts.append(ev.content)
        elif isinstance(ev, StreamDone):
            break
    return "".join(parts)


async def ask(model, system, template, cards, view) -> dict:
    """One question about a few cards, asked again (up to 4 times) for any card the reply missed."""
    got, left = {}, list(cards)
    for attempt in range(4):
        if not left:
            break
        figs = [c for c in left if c.get("diagram")]
        note = "" if not figs else " Figures are attached in this order: " + ", ".join(f"figure {i + 1} for card {c['id']}" for i, c in enumerate(figs)) + "."
        try:
            text = await call(model, system, template.format(n=len(left), figures=note, cards=json.dumps([view(c) for c in left], ensure_ascii=False, indent=1)),
                              [figure_png(c["diagram"]) for c in figs])
            got.update(parse(text, [c["id"] for c in left]))
        except Exception as e:  # noqa: BLE001  (a network or proxy error: wait and ask again)
            print(f"    {model[1]}: {type(e).__name__}: {str(e)[:160]}", flush=True)
            await asyncio.sleep(15 * (attempt + 1))
        left = [c for c in left if c["id"] not in got]
    return got


def proposed(c: dict, p: dict) -> dict | None:
    """The card as the editor left it, or None if the editor's answer is not a sound card."""
    opts = p.get("options")
    if p.get("action") not in ("keep", "fix") or not isinstance(opts, list) or len(opts) != 4 or p.get("key") not in LETTERS:
        return None
    if not all(isinstance(o, str) and o.strip() for o in opts) or len({o.strip().lower() for o in opts}) != 4:
        return None
    q, why = str(p.get("question") or "").strip(), str(p.get("explanation") or "").strip()
    if len(q) < 8 or len(why) < 8 or len(why) > 600:
        return None
    if p["action"] == "keep":
        return dict(c)
    return {**c, "prompt": q, "options": [o.strip() for o in opts], "answer": LETTERS.index(p["key"]), "explain": why,
            "formula": str(p.get("formula") or "").strip() if c.get("formula") or p.get("formula") else c.get("formula", "")}


async def check(cards: list) -> dict:
    """Both checkers on the given cards (at the same time): {card id: (passed, words)}."""
    out = {c["id"]: [True, []] for c in cards}

    async def one(model):
        solved, judged = {}, {}
        for i in range(0, len(cards), 6):
            solved.update(await ask(model, CHECK_SYSTEM, SOLVE_ASK, cards[i:i + 6], lambda c: card_text(c)))
        for i in range(0, len(cards), 6):
            judged.update(await ask(model, CHECK_SYSTEM, EXPLAIN_ASK, cards[i:i + 6], lambda c: card_text(c, key=True)))
        return model, solved, judged
    for model, solved, judged in await asyncio.gather(*[one(m) for m in CHECKERS]):
        for c in cards:
            s, j, key = solved.get(c["id"]) or {}, judged.get(c["id"]) or {}, LETTERS[int(c["answer"])]
            ok = s.get("answer") == key and s.get("exactly_one") is True and s.get("clear") is True and j.get("key_ok") is True and j.get("explanation_ok") is True
            out[c["id"]][0] &= ok
            out[c["id"]][1].append({"model": "/".join(model), "answer": s.get("answer"), "exactly_one": s.get("exactly_one"), "clear": s.get("clear"),
                                    "key_ok": j.get("key_ok"), "explanation_ok": j.get("explanation_ok"), "why": " ".join(filter(None, [s.get("why"), j.get("why")]))[:400]})
    return {k: tuple(v) for k, v in out.items()}


async def reasons_of(db, cid: str) -> list:
    out = list(wc_neet.FILE_REASONS.get(cid, []))
    out += [f["why"] for f in wc_neet.FINDINGS.get(cid, []) if f["check"] not in wc_neet.REVIEW_ONLY]
    ai = await db.wc_card_ai.find_one({"_id": cid}, {"verdict": 1, "why": 1, "correct": 1})
    if ai and ai.get("verdict") != "ok" and not any("AI check" in r for r in out):
        out.append(f"AI check ({ai['verdict']}): {ai.get('why', '')}")
    return [r for r in out if r]


def partner(cid: str):
    for f in wc_neet.FINDINGS.get(cid, []):
        if f["check"] in ("duplicate", "near"):
            return f["check"], f["why"].split()[-1]
    return None


async def held_cards(db) -> list:
    ids = sorted(await wc_neet.held(db, fresh=True))
    return await db.rf_cards.find({"id": {"$in": ids}, "exam": "NEET", "retired": {"$ne": True}}, {"_id": 0}).sort("id", 1).to_list(None)


async def save(db, c: dict, **fields):
    await db.wc_card_fix.update_one({"_id": c["id"]}, {"$set": {"fp": fingerprint(c), "subject": c.get("subject"), "chapter": c.get("chapter"),
                                                                "at": datetime.now(timezone.utc), **fields}}, upsert=True)


async def run(db, limit: int | None, show: bool):
    cards = await held_cards(db)
    done = {d["_id"]: d.get("fp") async for d in db.wc_card_fix.find({"status": {"$in": ["passed", "retire", "failed"]}}, {"fp": 1})}
    todo = [c for c in cards if done.get(c["id"]) != fingerprint(c)]
    # Duplicates first: retire the copy, keep the other (of a pair that names each other, the later id goes).
    held_ids = {c["id"] for c in cards}
    rest = []
    for c in todo:
        dup = partner(c["id"])
        if dup:
            other = await db.rf_cards.find_one({"id": dup[1], "retired": {"$ne": True}}, {"_id": 0, "id": 1})
            mutual = other and partner(other["id"]) and partner(other["id"])[1] == c["id"]
            if other and (not mutual or c["id"] > other["id"]):
                await save(db, c, status="retire", action="retire", note=f"{'the same question as' if dup[0] == 'duplicate' else 'nearly the same question and answer as'} {dup[1]}, which stays",
                           reasons=await reasons_of(db, c["id"]))
                continue
        rest.append(c)
    print(f"{len(cards)} held, {len(todo) - len(rest)} duplicates retired, {len(rest)} to repair (held ids {len(held_ids)})", flush=True)
    rest = rest[:limit] if limit else rest
    if "--shard" in sys.argv:  # "--shard 2/4": this process takes every fourth card (several run at once)
        k, n = (int(x) for x in sys.argv[sys.argv.index("--shard") + 1].split("/"))
        rest = [c for c in rest if int(hashlib.sha1(c["id"].encode()).hexdigest(), 16) % n == k]
        print(f"shard {k}/{n}: {len(rest)} cards", flush=True)
    for i in range(0, len(rest), 5):
        part = rest[i:i + 5]
        reasons = {c["id"]: await reasons_of(db, c["id"]) for c in part}
        history = {c["id"]: [] for c in part}
        open_ = list(part)
        for rnd in (1, 2):
            if not open_:
                break
            edits = await ask(EDITOR, EDIT_SYSTEM, EDIT_ASK, open_, lambda c: card_text(c, key=True, reasons=reasons[c["id"]] + [
                f"Second opinion on your last version: {h['words']}" for h in history[c["id"]] if h.get("words")]))
            to_check, after = [], {}
            for c in open_:
                p = edits.get(c["id"]) or {}
                if p.get("action") == "retire":
                    await save(db, c, status="retire", action="retire", note=str(p.get("note") or "")[:300], reasons=reasons[c["id"]], rounds=history[c["id"]] + [{"edit": p}])
                    continue
                new = proposed(c, p)
                if new is None:
                    history[c["id"]].append({"edit": p, "words": "the editor's answer was not a complete card"})
                    continue
                after[c["id"]] = (new, p)
                to_check.append(new)
            verdicts = await check(to_check) if to_check else {}
            still = []
            for c in open_:
                if c["id"] not in after:
                    if not await db.wc_card_fix.find_one({"_id": c["id"], "status": "retire", "fp": fingerprint(c)}):
                        still.append(c)
                    continue
                new, p = after[c["id"]]
                passed, words = verdicts[new["id"]]
                history[c["id"]].append({"edit": p, "checks": words, "words": "; ".join(w["why"] for w in words if w["why"])})
                if passed:
                    change = {k: new[k] for k in ("prompt", "options", "answer", "explain", "formula") if new.get(k) != c.get(k)}
                    await save(db, c, status="passed", action="kept" if not change else "fixed", set=change, note=str(p.get("note") or "")[:300],
                               reasons=reasons[c["id"]], rounds=history[c["id"]])
                else:
                    still.append(c)
            open_ = still
        for c in open_:
            await save(db, c, status="failed", reasons=reasons[c["id"]], rounds=history[c["id"]])
        if show:
            for c in part:
                d = await db.wc_card_fix.find_one({"_id": c["id"]})
                print(json.dumps({"id": c["id"], "was": card_text(c, key=True), "status": d.get("status"), "action": d.get("action"), "set": d.get("set"),
                                  "note": d.get("note"), "checks": (d.get("rounds") or [{}])[-1].get("checks")}, ensure_ascii=False, indent=1)[:2500], flush=True)
        n = await db.wc_card_fix.count_documents({})
        print(f"{min(i + 5, len(rest))}/{len(rest)} repaired this run ({n} records)", flush=True)


async def status(db):
    rows = [d async for d in db.wc_card_fix.aggregate([{"$group": {"_id": {"s": "$status", "a": "$action"}, "n": {"$sum": 1}}}])]
    print(sorted(((r["_id"].get("s"), r["_id"].get("a")), r["n"]) for r in rows))


async def export(db):
    cards = await db.rf_cards.find({"id": {"$in": [d["_id"] async for d in db.wc_card_fix.find({}, {"_id": 1})]}}, {"_id": 0}).to_list(None)
    now = {c["id"]: c for c in cards}
    out = []
    async for d in db.wc_card_fix.find({"status": {"$in": ["passed", "retire"]}}).sort("_id", 1):
        c = now.get(d["_id"])
        if not c or fingerprint(c) != d["fp"]:
            continue  # the card changed since it was repaired: left as it is
        checks = (d.get("rounds") or [{}])[-1].get("checks") or []
        out.append({"id": d["_id"], "was": d["fp"], "action": "retired" if d["status"] == "retire" else d["action"], "set": d.get("set") or {},
                    "why": d.get("note") or "", "checked_by": [w["model"] for w in checks]})
    data = {"ref": REF, "made": str(datetime.now(timezone.utc).date()), "editor": "/".join(EDITOR), "checkers": ["/".join(m) for m in CHECKERS],
            "counts": {a: sum(1 for x in out if x["action"] == a) for a in ("fixed", "kept", "retired")},
            "still_held": await db.wc_card_fix.count_documents({"status": "failed"}), "cards": out}
    (ROOT / "wc_card_fixes.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("exported", data["counts"], "still held", data["still_held"])


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    await db.wc_card_fix.create_index("status")
    if "--status" in sys.argv:
        return await status(db)
    if "--export" in sys.argv:
        return await export(db)
    limit = int(sys.argv[sys.argv.index("--try") + 1]) if "--try" in sys.argv else None
    await run(db, limit, show=limit is not None)


if __name__ == "__main__":
    asyncio.run(main())
