"""Witcircle v6 part 3: the NEET figure cards checked on their new professional pictures (tools/bio_figure.py; owner,
12 Dec 2026). One time, in development; never run per student.

    cd /app/backend && python3 tools/wc_bio_check.py           (every figure card with a picture)
    cd /app/backend && python3 tools/wc_bio_check.py --export  (wc_card_fixes_art.json: held figure cards that passed)

Each of three models (Claude, GPT and Gemini) is shown the picture exactly as students see it and asked, on its own and
without the options, what the highlighted letter points to; then to pick the option. A card passes only if all three
name the keyed part and pick the key. A held figure card that passes is released (applied at every server start, like
the repair); a live one that fails is reported here so its letter can be moved before anything ships. Every answer is
kept in wc_bio_check. Nothing is deleted and no expiry is added."""
import asyncio
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bio_figure  # noqa: E402
import wc_card_fix as F  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

REF = "art-2026-12-12"
MODELS = (F.EDITOR, *F.CHECKERS)
SYSTEM = "You are a NEET-UG biology examiner checking labelled textbook figures."
NAME_ASK = ("This is a labelled biology figure: {title}. Each letter in a circle has a line ending in a dot on one structure. "
            "The letter {target} is highlighted in amber. Name the structure that the line from {target} points to, as NCERT names it. "
            'Reply with only JSON: {{"name": "...", "sure": true | false}}')
PICK_ASK = ("Same figure. Question: {question} Options: {options}. Reply with only JSON: "
            '{{"answer": "A" | "B" | "C" | "D", "clear": true | false, "why": "<short; empty if fine>"}}')


def norm(s: str) -> str:
    s = re.sub(r"[^a-z ]", " ", (s or "").lower().replace("’", "'").replace("'s", "s"))
    return " ".join(w for w in s.split() if w not in ("the", "of", "a"))


def same(name: str, part: str) -> bool:
    n, p = norm(name), norm(part)
    syn = {"pct": "proximal convoluted tubule", "dct": "distal convoluted tubule", "proximal tubule": "proximal convoluted tubule",
           "distal tubule": "distal convoluted tubule", "bowmans capsule": "bowmans capsule", "glomerular capsule": "bowmans capsule",
           "henle loop": "loop henle", "loop henle": "loop henle", "pulmonary trunk": "pulmonary artery"}
    n, p = syn.get(n, n), syn.get(p, p)
    return n == p or (len(p) > 4 and p in n) or (len(n) > 4 and n in p)


async def ask(model, text: str, image: str) -> dict:
    for attempt in range(4):
        try:
            out = await F.call(model, SYSTEM, text, [image])
            m = re.search(r"\{.*\}", out, re.S)
            return json.loads(m.group(0)) if m else {}
        except Exception as e:  # noqa: BLE001
            print(f"    {model[1]}: {type(e).__name__}: {str(e)[:120]}", flush=True)
            await asyncio.sleep(10 * (attempt + 1))
    return {}


async def check_card(c: dict, spec: dict) -> dict:
    d = c["diagram"]
    image = bio_figure.figure_png(d["kind"], d["target"])
    part = spec["parts"][d["target"]]
    key = F.LETTERS[int(c["answer"])]
    opts = "; ".join(f"{F.LETTERS[i]}. {o}" for i, o in enumerate(c["options"]))
    said = []
    for model in MODELS:
        named = await ask(model, NAME_ASK.format(title=spec["title"], target=d["target"]), image)
        picked = await ask(model, PICK_ASK.format(question=c["prompt"], options=opts), image)
        said.append({"model": "/".join(model), "named": named.get("name"), "sure": named.get("sure"), "answer": picked.get("answer"),
                     "clear": picked.get("clear"), "why": picked.get("why"), "name_ok": same(str(named.get("name") or ""), part),
                     "answer_ok": picked.get("answer") == key})
    ok = c["options"][int(c["answer"])].lower() == part.lower() and all(s["name_ok"] and s["answer_ok"] and s["clear"] is True for s in said)
    return {"passed": ok, "part": part, "key": key, "said": said}


async def run(db):
    spec = bio_figure.spec()
    cards = await db.rf_cards.find({"exam": "NEET", "retired": {"$ne": True}, "diagram.kind": {"$in": list(spec)}}, {"_id": 0}).sort("id", 1).to_list(None)
    import wc_neet
    held = await wc_neet.held(db, fresh=True)
    results = await asyncio.gather(*[check_card(c, spec[c["diagram"]["kind"]]) for c in cards])
    for c, r in zip(cards, results):
        await db.wc_bio_check.update_one({"_id": c["id"]}, {"$set": {"fp": F.fingerprint(c), "kind": c["diagram"]["kind"], "target": c["diagram"]["target"],
                                                                     "held": c["id"] in held, "at": datetime.now(timezone.utc).isoformat(), **r}}, upsert=True)
        print(c["id"], "held" if c["id"] in held else "live", "PASS" if r["passed"] else "FAIL",
              [(s["model"].split("/")[1], s["named"], s["answer"]) for s in r["said"]], flush=True)


async def export(db):
    out = []
    async for d in db.wc_bio_check.find({"passed": True, "held": True}).sort("_id", 1):
        c = await db.rf_cards.find_one({"id": d["_id"]}, {"_id": 0})
        if c and F.fingerprint(c) == d["fp"]:
            out.append({"id": d["_id"], "was": d["fp"], "action": "kept", "set": {},
                        "why": f"held while its figure was a rough drawing; on the new textbook picture all three models name {d['part']} at {d['target']}",
                        "checked_by": [s["model"] for s in d["said"]]})
    data = {"ref": REF, "made": str(datetime.now(timezone.utc).date()), "editor": "figure check on the new pictures",
            "checkers": ["/".join(m) for m in MODELS], "counts": {"kept": len(out)}, "cards": out}
    (F.ROOT / "wc_card_fixes_art.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("exported", len(out), "| live cards failing:", await db.wc_bio_check.count_documents({"passed": False, "held": False}))


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    await (export(db) if "--export" in sys.argv else run(db))


if __name__ == "__main__":
    asyncio.run(main())
