"""Witcircle v6 Part 2 (pocket 6): the one-time AI check of every live NEET card. Development only; never run per student.

    cd /app/backend && python3 tools/wc_card_ai_check.py --try 20      (a first look: 20 cards, printed)
    cd /app/backend && python3 tools/wc_card_ai_check.py               (every live card not yet checked)
    cd /app/backend && python3 tools/wc_card_ai_check.py --export      (writes the AI's holds into wc_card_findings.json)

Each card's verdict is kept once in wc_card_ai (with the card's fingerprint): a run that stops goes on where it stopped,
and a card is asked about again only if its text changes. Ten cards per call, one call at a time (the managed key allows
one call in flight). A card the AI calls wrong is held until the owner checks it in the control room; the AI never changes
a card. Nothing is deleted and no expiry is added."""
import asyncio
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

ROOT = Path(os.environ.get("WC_BACKEND") or Path(__file__).resolve().parent.parent)  # the backend folder
load_dotenv(ROOT / ".env")
from emergentintegrations.llm.chat import LlmChat, StreamDone, TextDelta, UserMessage  # noqa: E402

MODEL = ("anthropic", "claude-sonnet-5-5")
BATCH = 10
VERDICTS = {"ok", "wrong_answer", "wrong_explanation", "two_answers", "unclear"}
HOLD = {"wrong_answer", "wrong_explanation", "two_answers", "unclear"}
SYSTEM = (
    "You are a senior NEET-UG examiner in India checking multiple-choice practice cards against the NCERT Class 11 and 12 "
    "textbooks and the NEET-UG syllabus. For every card decide: is the marked answer correct; does the explanation agree with "
    "the marked answer and is it scientifically right; is exactly one option correct; is the question clear enough to answer. "
    "Flag only real errors a careful teacher would correct, never style, wording or difficulty. If a card is right, say ok."
)
ASK = (
    "Check these {n} cards. Options are A to D; 'marked' is the answer key.\n\n{cards}\n\n"
    "Reply with only a JSON array, one object per card in the same order, nothing else:\n"
    '[{{"id": "<card id>", "verdict": "ok" | "wrong_answer" | "wrong_explanation" | "two_answers" | "unclear", '
    '"correct": "A" | "B" | "C" | "D" | null, "why": "<one short sentence, empty if ok>"}}]\n'
    "verdict: wrong_answer = the marked option is not the correct one (give the correct letter); wrong_explanation = the key "
    "is right but the explanation is wrong or argues for another option; two_answers = more than one option is correct; "
    "unclear = the question cannot be answered as written (for example it needs a missing figure or data)."
)


def fingerprint(c: dict) -> str:
    return hashlib.sha256(json.dumps([c.get("prompt"), c.get("options"), c.get("answer"), c.get("explain")], ensure_ascii=False).encode()).hexdigest()[:20]


def shown(c: dict) -> dict:
    opts = c.get("options") or []
    try:
        marked = "ABCD"[int(c.get("answer"))]
    except (TypeError, ValueError, IndexError):
        marked = str(c.get("answer"))
    return {"id": c["id"], "subject": c.get("subject"), "chapter": c.get("chapter"), "question": c.get("prompt"),
            "options": {"ABCD"[i]: o for i, o in enumerate(opts[:4])}, "marked": marked, "explanation": c.get("explain") or ""}


def parse(text: str, ids: list[str]) -> dict:
    m = re.search(r"\[.*\]", text, re.S)
    rows = json.loads(m.group(0)) if m else []
    out = {}
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict) and r.get("id") in ids and r.get("verdict") in VERDICTS:
            out[r["id"]] = {"verdict": r["verdict"], "correct": r.get("correct") if r.get("correct") in ("A", "B", "C", "D") else None,
                            "why": str(r.get("why") or "")[:300]}
    return out


async def ask(cards: list[dict]) -> dict:
    chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"wc-card-check-{uuid.uuid4()}", system_message=SYSTEM).with_model(*MODEL)
    text = []
    async for ev in chat.stream_message(UserMessage(text=ASK.format(n=len(cards), cards=json.dumps([shown(c) for c in cards], ensure_ascii=False, indent=1)))):
        if isinstance(ev, TextDelta):
            text.append(ev.content)
        elif isinstance(ev, StreamDone):
            break
    return parse("".join(text), [c["id"] for c in cards])


async def run(db, limit: int | None, show: bool):
    done = {d["_id"]: d.get("fp") async for d in db.wc_card_ai.find({}, {"fp": 1})}
    todo = []
    async for c in db.rf_cards.find({"exam": "NEET", "retired": {"$ne": True}}, {"_id": 0, "id": 1, "subject": 1, "chapter": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1}).sort("id", 1):
        if done.get(c["id"]) != fingerprint(c):
            todo.append(c)
    if "--held" in sys.argv:  # a calibration: the cards a person already found wrong (wc_neet_held.json)
        known = {c["id"] for c in json.loads((ROOT / "wc_neet_held.json").read_text())["cards"]}
        todo = [c for c in todo if c["id"] in known]
    todo = todo[:limit] if limit else todo
    print(f"{len(todo)} cards to check ({len(done)} checked before)", flush=True)
    for i in range(0, len(todo), BATCH):
        part = todo[i:i + BATCH]
        got = {}
        for attempt in range(3):
            try:
                got = await ask(part)
                if len(got) == len(part):
                    break
                got = {**got, **await ask([c for c in part if c["id"] not in got])} if got else got
                if len(got) == len(part):
                    break
            except Exception as e:  # noqa: BLE001  (a network or proxy error: wait and ask again)
                print(f"  batch {i // BATCH}: {type(e).__name__}: {str(e)[:160]}", flush=True)
                await asyncio.sleep(20 * (attempt + 1))
        now = datetime.now(timezone.utc)
        for c in part:
            if c["id"] in got:
                await db.wc_card_ai.update_one({"_id": c["id"]}, {"$set": {**got[c["id"]], "fp": fingerprint(c), "model": "/".join(MODEL), "subject": c.get("subject"), "chapter": c.get("chapter"), "at": now}}, upsert=True)
                if show:
                    print(c["id"], got[c["id"]], "|", c["prompt"][:90], flush=True)
        bad = sum(1 for v in got.values() if v["verdict"] != "ok")
        print(f"{min(i + BATCH, len(todo))}/{len(todo)} checked, {len(got)}/{len(part)} answered, {bad} flagged", flush=True)


async def export(db):
    path = ROOT / "wc_card_findings.json"
    data = json.loads(path.read_text())
    cards = data["cards"]
    for cid in list(cards):
        cards[cid] = [f for f in cards[cid] if f["check"] != "ai"]
        if not cards[cid]:
            del cards[cid]
    n = 0
    async for d in db.wc_card_ai.find({"verdict": {"$in": sorted(HOLD)}}):
        why = {"wrong_answer": "AI check: the marked answer looks wrong" + (f" (it says {d['correct']})" if d.get("correct") else ""),
               "wrong_explanation": "AI check: the explanation looks wrong", "two_answers": "AI check: more than one option looks correct",
               "unclear": "AI check: the question looks unanswerable as written"}[d["verdict"]]
        cards.setdefault(d["_id"], []).append({"check": "ai", "why": f"{why}. {d.get('why', '')}".strip(), "model": d.get("model")})
        n += 1
    data["ai"] = {"model": "/".join(MODEL), "checked": await db.wc_card_ai.count_documents({}), "held": n, "made": str(datetime.now(timezone.utc).date())}
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print(f"exported {n} AI holds; {len(cards)} cards in findings")


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    await db.wc_card_ai.create_index("verdict")
    if "--export" in sys.argv:
        await export(db)
        return
    limit = int(sys.argv[sys.argv.index("--try") + 1]) if "--try" in sys.argv else None
    await run(db, limit, show=limit is not None)


if __name__ == "__main__":
    asyncio.run(main())
