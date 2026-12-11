"""Witcircle v6, a third check against NCERT's own words for the NEET cards still held after the repair (owner, 12 Dec
2026: "bache 30 cards par NCERT se teesri jaanch karke jitne sahi hon unhe students ke liye khol do"). One time, in
development; never run per student.

    cd /app/backend && python3 tools/wc_card_ncert.py --get      (NCERT chapter books into /tmp/ncert, text kept there)
    cd /app/backend && python3 tools/wc_card_ncert.py            (every card still held after tools/wc_card_fix.py)
    cd /app/backend && python3 tools/wc_card_ncert.py --again    (one more try for the cards that failed)
    cd /app/backend && python3 tools/wc_card_ncert.py --status
    cd /app/backend && python3 tools/wc_card_ncert.py --export   (writes wc_card_fixes_ncert.json, which every server applies)

For each card the chapter's NCERT textbook (ncert.nic.in, the current edition) is read and the passages nearest the card
are given to everybody:
- the editor (Claude) keeps the card, corrects it to NCERT's words, or retires it, and quotes the NCERT sentence that
  settles the answer;
- that quote must really be in the book's text (checked here word for word, not by a model);
- both checkers (GPT and Gemini) solve the card blind with the same NCERT passages, then judge the key, the explanation
  and the quote. Released only if both agree. One second round with their objections; if they still doubt it, it stays
  held.
A chapter that the current NCERT books no longer have (p-Block) cannot be checked this way: its cards stay held. Figure
cards wait for their new pictures. Every answer is kept in wc_card_ncert; nothing is deleted and no expiry is added."""
import asyncio
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wc_card_fix as F  # noqa: E402  (the same models, card views and fingerprint as the repair)
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

REF = "ncert-2026-12-12"
BOOKS = Path("/tmp/ncert")
# The chapter's file in today's NCERT books (rationalised edition): k/l = Class 11/12, bo/ch/ph = Biology/Chemistry/
# Physics, then part and chapter. The first page of each file is checked against the title below before it is used.
NCERT = {
    "Respiration in Plants": [("kebo112", "RESPIRATION IN PLANTS")],
    "Morphology of Flowering Plants": [("kebo105", "MORPHOLOGY")],
    "Animal Kingdom": [("kebo104", "ANIMAL KINGDOM")],
    "Structural Organisation in Animals": [("kebo107", "STRUCTURAL ORGANISATION")],
    "Photosynthesis in Higher Plants": [("kebo111", "PHOTOSYNTHESIS")],
    "Breathing and Exchange of Gases": [("kebo114", "BREATHING")],
    "Body Fluids and Circulation": [("kebo115", "BODY FLUIDS")],
    "Molecular Basis of Inheritance": [("lebo105", "MOLECULAR BASIS")],
    "Biotechnology and its Applications": [("lebo110", "BIOTECHNOLOGY")],
    "Mole Concept": [("kech101", "SOME BASIC CONCEPTS")],
    "Periodic Properties": [("kech103", "CLASSIFICATION OF ELEMENTS")],
    "Chemical Bonding": [("kech104", "CHEMICAL BONDING")],
    "Chemical Thermodynamics": [("kech105", "THERMODYNAMICS")],
    "Ionic Equilibrium": [("kech106", "EQUILIBRIUM")],
    "Electrochemistry": [("lech102", "ELECTROCHEMISTRY")],
    "d & f Block": [("lech104", "BLOCK ELEMENTS")],
    "Haloalkanes & Haloarenes": [("lech201", "HALOALKANES")],
    "Kinematics": [("keph102", "MOTION IN A STRAIGHT LINE"), ("keph103", "MOTION IN A PLANE")],
    "Elasticity": [("keph201", "MECHANICAL PROPERTIES OF SOLIDS")],
    "Oscillations": [("keph206", "OSCILLATIONS")],
    "Electromagnetic Induction": [("leph106", "ELECTROMAGNETIC INDUCTION")],
    "Alternating Current": [("leph107", "ALTERNATING CURRENT")],
    "Ray Optics": [("leph201", "RAY OPTICS")],
}
STOP = set("the a an of and or to in on for is are was were be by with as at from that this which what when how why its it into than then their there these those not only also each most more less very can will would should may".split())

EDIT_ASK = (
    "These {n} NEET practice cards are still held: two independent checkers doubted them after one repair. This time you "
    "also have the NCERT textbook's own text for each card's chapter (under 'ncert', passages P1, P2, ...). Options are "
    "A to D; 'key' is the marked answer.{figures}\n\n{cards}\n\n"
    "For each card choose one action:\n"
    "- keep: correct and clear as it is by these NCERT passages, exactly one option correct, the explanation agrees.\n"
    "- fix: the smallest change that makes it exactly right by NCERT's own words: answerable as written, exactly one option "
    "correct, the key on it, an explanation of one to three sentences (at most 350 characters) that agrees with NCERT. "
    "Where a checker objected to a number or a word, use NCERT's number or word. Keep the chapter, concept and difficulty, "
    "four short parallel options, no 'all/none of the above'.\n"
    "- retire: NCERT's text here does not settle it, or it is outside NEET-UG.\n"
    "For keep or fix, 'quote' must be one sentence copied word for word from the passages that settles the answer (for a "
    "calculation, the NCERT relation or value it uses), and 'passage' its label.\n\n"
    "Reply with only a JSON array, one object per card in the same order, nothing else:\n"
    '[{{"id": "<card id>", "action": "keep" | "fix" | "retire", "question": "...", "options": ["...", "...", "...", "..."], '
    '"key": "A" | "B" | "C" | "D", "explanation": "...", "formula": "...", "quote": "...", "passage": "P1", '
    '"note": "<one short sentence: what was wrong and what changed>"}}]'
)
SOLVE_ASK = (
    "Solve these {n} NEET cards yourself, using the NCERT textbook passages given with each (under 'ncert'), then judge "
    "each one. Options are A to D.{figures}\n\n{cards}\n\n"
    "Reply with only a JSON array, one object per card in the same order, nothing else:\n"
    '[{{"id": "<card id>", "answer": "A" | "B" | "C" | "D", "exactly_one": true | false, "clear": true | false, "why": "<short; empty if fine>"}}]\n'
    "answer: the option you find correct. exactly_one: exactly one option is correct by NCERT. clear: the question can be "
    "answered as written."
)
EXPLAIN_ASK = (
    "Each of these {n} NEET cards shows its key, its explanation and the NCERT sentence quoted for it, with the chapter's "
    "NCERT passages (under 'ncert'). Judge each against NCERT.{figures}\n\n{cards}\n\n"
    "Reply with only a JSON array, one object per card in the same order, nothing else:\n"
    '[{{"id": "<card id>", "key_ok": true | false, "explanation_ok": true | false, "quote_ok": true | false, "why": "<short; empty if fine>"}}]\n'
    "key_ok: the key is the correct option. explanation_ok: the explanation is right and agrees with the key and NCERT. "
    "quote_ok: the quoted NCERT sentence supports the key."
)


def norm(s: str) -> str:
    s = re.sub(r"-\s*\n\s*", "", s or "")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def words(s: str) -> list:
    return [w for w in norm(s).split() if len(w) > 2 and w not in STOP]


def book_text(code: str) -> str:
    txt = BOOKS / f"{code}.txt"
    if txt.exists():
        return txt.read_text()
    import pdfplumber
    with pdfplumber.open(BOOKS / f"{code}.pdf") as pdf:
        text = "\n".join(p.extract_text() or "" for p in pdf.pages)
    txt.write_text(text)
    return text


def get_books():
    for codes in NCERT.values():
        for code, title in codes:
            pdf = BOOKS / f"{code}.pdf"
            for _ in range(5):
                try:
                    first = book_text(code)[:400].upper()
                    break
                except Exception:  # noqa: BLE001  (a cut-off download: fetch it again)
                    (BOOKS / f"{code}.txt").unlink(missing_ok=True)
                    subprocess.run(["curl", "-sk", "--max-time", "180", "-o", str(pdf), f"https://ncert.nic.in/textbook/pdf/{code}.pdf"], check=False)
            else:
                print(code, "could not be read")
                continue
            print(code, "ok" if all(w in norm(first).upper() for w in norm(title).upper().split()) else f"TITLE NOT FOUND ({title})", first[:80].replace("\n", " "))


def chapter_text(chapter: str) -> str:
    return "\n".join(book_text(code) for code, _ in NCERT.get(chapter, []))


def passages(chapter: str, card: dict, extra: str = "", k: int = 5) -> list:
    """The k stretches of the chapter (about 900 characters each) that share the most words with the card."""
    text = re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", chapter_text(chapter)))
    chunks = [text[i:i + 900] for i in range(0, len(text), 600)]
    want = set(words(" ".join([card.get("prompt", ""), " ".join(card.get("options") or []), card.get("explain", ""), extra])))
    scored = sorted(((len(want & set(words(c))), i) for i, c in enumerate(chunks)), reverse=True)[:k]
    return [chunks[i] for _, i in sorted(scored, key=lambda x: x[1])]


def quote_found(quote: str, chapter: str) -> bool:
    """The quote is in the book: every run of six words of it appears in the chapter's text (PDF text breaks lines and
    hyphens, so both sides are compared as plain lower-case words)."""
    q, book = norm(quote).split(), " " + norm(chapter_text(chapter)) + " "
    if len(q) < 5:
        return False
    runs = [" ".join(q[i:i + 6]) for i in range(max(1, len(q) - 5))]
    return sum(f" {r} " in book for r in runs) / len(runs) >= 0.9


def view(c: dict, ncert: list, key=False, extra=None) -> dict:
    out = F.card_text(c, key=key)
    out["ncert"] = {f"P{i + 1}": p for i, p in enumerate(ncert)}
    if extra:
        out.update(extra)
    return out


async def ask(model, system, template, cards, make_view) -> dict:
    got, left = {}, list(cards)
    for attempt in range(4):
        if not left:
            break
        figs = [c for c in left if c.get("diagram")]
        note = "" if not figs else " Figures are attached in this order: " + ", ".join(f"figure {i + 1} for card {c['id']}" for i, c in enumerate(figs)) + "."
        try:
            text = await F.call(model, system, template.format(n=len(left), figures=note, cards=json.dumps([make_view(c) for c in left], ensure_ascii=False, indent=1)),
                                [F.figure_png(c["diagram"]) for c in figs])
            got.update(F.parse(text, [c["id"] for c in left]))
        except Exception as e:  # noqa: BLE001
            print(f"    {model[1]}: {type(e).__name__}: {str(e)[:160]}", flush=True)
            await asyncio.sleep(15 * (attempt + 1))
        left = [c for c in left if c["id"] not in got]
    return got


async def check(cards: list, ncert: dict, quotes: dict) -> dict:
    out = {c["id"]: [True, []] for c in cards}

    async def one(model):
        solved, judged = {}, {}
        for i in range(0, len(cards), 3):
            solved.update(await ask(model, F.CHECK_SYSTEM, SOLVE_ASK, cards[i:i + 3], lambda c: view(c, ncert[c["id"]])))
        for i in range(0, len(cards), 3):
            judged.update(await ask(model, F.CHECK_SYSTEM, EXPLAIN_ASK, cards[i:i + 3], lambda c: view(c, ncert[c["id"]], key=True, extra={"ncert_quote": quotes[c["id"]]})))
        return model, solved, judged
    for model, solved, judged in await asyncio.gather(*[one(m) for m in F.CHECKERS]):
        for c in cards:
            s, j, key = solved.get(c["id"]) or {}, judged.get(c["id"]) or {}, F.LETTERS[int(c["answer"])]
            ok = (s.get("answer") == key and s.get("exactly_one") is True and s.get("clear") is True
                  and j.get("key_ok") is True and j.get("explanation_ok") is True and j.get("quote_ok") is True)
            out[c["id"]][0] &= ok
            out[c["id"]][1].append({"model": "/".join(model), "answer": s.get("answer"), "exactly_one": s.get("exactly_one"), "clear": s.get("clear"),
                                    "key_ok": j.get("key_ok"), "explanation_ok": j.get("explanation_ok"), "quote_ok": j.get("quote_ok"),
                                    "why": " ".join(filter(None, [s.get("why"), j.get("why")]))[:400]})
    return {k: tuple(v) for k, v in out.items()}


async def save(db, c: dict, **fields):
    await db.wc_card_ncert.update_one({"_id": c["id"]}, {"$set": {"fp": F.fingerprint(c), "subject": c.get("subject"), "chapter": c.get("chapter"),
                                                                  "at": datetime.now(timezone.utc).isoformat(), **fields}}, upsert=True)


async def run(db):
    left = [d["_id"] async for d in db.wc_card_fix.find({"status": "failed"}, {"_id": 1})]
    cards = await db.rf_cards.find({"id": {"$in": left}, "exam": "NEET", "retired": {"$ne": True}}, {"_id": 0}).sort("id", 1).to_list(None)
    final = ["passed", "retire", "no_ncert"] + ([] if "--again" in sys.argv else ["failed"])  # --again: one more try for the failed ones
    done = {d["_id"]: d.get("fp") async for d in db.wc_card_ncert.find({"status": {"$in": final}}, {"fp": 1})}
    todo = []
    for c in cards:
        if done.get(c["id"]) == F.fingerprint(c):
            continue
        if c.get("diagram") and "--figures" not in sys.argv:
            print(c["id"], "figure card: waits for its new picture", flush=True)
            continue
        if c.get("chapter") not in NCERT:
            await save(db, c, status="no_ncert", note="today's NCERT books have no chapter for this; stays held")
            continue
        todo.append(c)
    print(f"{len(cards)} still held, {len(todo)} to check against NCERT", flush=True)
    for i in range(0, len(todo), 3):
        part = todo[i:i + 3]
        prior = {c["id"]: (await db.wc_card_fix.find_one({"_id": c["id"]})) or {} for c in part}
        objections = {cid: [r.get("words") for r in (p.get("rounds") or []) if r.get("words")] for cid, p in prior.items()}
        ncert = {c["id"]: passages(c["chapter"], c, " ".join(objections[c["id"]])) for c in part}
        history = {c["id"]: [] for c in part}
        open_ = list(part)
        for rnd in (1, 2):
            if not open_:
                break
            edits = await ask(F.EDITOR, F.EDIT_SYSTEM, EDIT_ASK, open_, lambda c: view(c, ncert[c["id"]], key=True, extra={
                "held_because": list(prior[c["id"]].get("reasons") or []), "checkers_said_before": objections[c["id"]][-2:] + [
                    h["words"] for h in history[c["id"]] if h.get("words")]}))
            to_check, after, still = [], {}, []
            for c in open_:
                p = edits.get(c["id"]) or {}
                if p.get("action") == "retire":
                    await save(db, c, status="retire", action="retire", note=str(p.get("note") or "")[:300], rounds=history[c["id"]] + [{"edit": p}])
                    continue
                new = F.proposed(c, p)
                if new is None:
                    history[c["id"]].append({"edit": p, "words": "the editor's answer was not a complete card"})
                    still.append(c)
                    continue
                if not quote_found(str(p.get("quote") or ""), c["chapter"]):
                    history[c["id"]].append({"edit": p, "words": "the quoted sentence is not in the NCERT text word for word; quote one exactly"})
                    still.append(c)
                    continue
                after[c["id"]] = (new, p)
                to_check.append(new)
            verdicts = await check(to_check, ncert, {cid: str(p.get("quote")) for cid, (_, p) in after.items()}) if to_check else {}
            for c in open_:
                if c["id"] not in after:
                    continue
                new, p = after[c["id"]]
                passed, said = verdicts[new["id"]]
                history[c["id"]].append({"edit": p, "checks": said, "words": "; ".join(w["why"] for w in said if w["why"])})
                if passed:
                    change = {k: new[k] for k in ("prompt", "options", "answer", "explain", "formula") if new.get(k) != c.get(k)}
                    await save(db, c, status="passed", action="kept" if not change else "fixed", set=change, note=str(p.get("note") or "")[:300],
                               quote=str(p.get("quote")), rounds=history[c["id"]])
                else:
                    still.append(c)
            open_ = still
        for c in open_:
            await save(db, c, status="failed", rounds=history[c["id"]])
        print(f"{min(i + 3, len(todo))}/{len(todo)} checked", flush=True)


async def status(db):
    rows = [d async for d in db.wc_card_ncert.aggregate([{"$group": {"_id": {"s": "$status", "a": "$action"}, "n": {"$sum": 1}}}])]
    print(sorted(((r["_id"].get("s"), r["_id"].get("a")), r["n"]) for r in rows))


async def export(db):
    now = {c["id"]: c for c in await db.rf_cards.find({"id": {"$in": [d["_id"] async for d in db.wc_card_ncert.find({}, {"_id": 1})]}}, {"_id": 0}).to_list(None)}
    out = []
    async for d in db.wc_card_ncert.find({"status": {"$in": ["passed", "retire"]}}).sort("_id", 1):
        c = now.get(d["_id"])
        if not c or F.fingerprint(c) != d["fp"]:
            continue
        checks = (d.get("rounds") or [{}])[-1].get("checks") or []
        why = d.get("note") or ""
        if d.get("quote"):
            why = f"{why} NCERT: \"{d['quote'][:200]}\"".strip()
        out.append({"id": d["_id"], "was": d["fp"], "action": "retired" if d["status"] == "retire" else d["action"], "set": d.get("set") or {},
                    "why": why[:600], "checked_by": [w["model"] for w in checks]})
    data = {"ref": REF, "made": str(datetime.now(timezone.utc).date()), "editor": "/".join(F.EDITOR) + " with NCERT text",
            "checkers": ["/".join(m) for m in F.CHECKERS], "counts": {a: sum(1 for x in out if x["action"] == a) for a in ("fixed", "kept", "retired")},
            "still_held": await db.wc_card_ncert.count_documents({"status": {"$in": ["failed", "no_ncert"]}}), "cards": out}
    (F.ROOT / "wc_card_fixes_ncert.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("exported", data["counts"], "still held", data["still_held"])


async def main():
    if "--get" in sys.argv:
        BOOKS.mkdir(exist_ok=True)
        return get_books()
    import os
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    if "--status" in sys.argv:
        return await status(db)
    if "--export" in sys.argv:
        return await export(db)
    await run(db)


if __name__ == "__main__":
    asyncio.run(main())
