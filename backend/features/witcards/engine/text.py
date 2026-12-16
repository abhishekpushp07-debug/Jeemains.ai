"""Phase 60: card text. Claude Haiku 5.5 drafts from the NCERT outline + OpenStax notes in its own words; GPT 5.5 checks
the physics, numbers, units and signs; a flagged card is fixed once (Haiku) and re-checked, else dropped (REQ-1261)."""
import json
import re

from features.content.service import chapter_index

DRAFT = ("anthropic", "claude-haiku-5-5")
CHECK = ("openai", "gpt-5.5")
PER_SUBTOPIC = 12

# Laws of Motion: subtopic -> NCERT XI (rationalised) Ch 4 section, OpenStax University Physics Vol 1 pages
NCERT = {f"s{i:02d}": f"NCERT Physics XI, 4.{i + 1}" for i in range(1, 11)}
OS = "https://openstax.org/books/university-physics-volume-1/pages/"
OPENSTAX = {"s01": ["5-2-newtons-first-law"], "s02": ["5-2-newtons-first-law"], "s03": ["5-2-newtons-first-law"],
            "s04": ["5-3-newtons-second-law"], "s05": ["5-5-newtons-third-law"], "s06": ["9-3-conservation-of-linear-momentum"],
            "s07": ["6-1-solving-problems-with-newtons-laws"], "s08": ["5-6-common-forces", "6-2-friction"],
            "s09": ["6-3-centripetal-force"], "s10": ["5-7-drawing-free-body-diagrams", "6-1-solving-problems-with-newtons-laws"]}

SYSTEM_DRAFT = ("You write Wit Cards: short, exact revision cards for Indian Class 11 physics students (JEE / NEET). Write in your own "
                "words; never copy sentences from the notes. Use SI units, correct signs and g = 9.8 m/s² unless stated. Reply with JSON only.")
SYSTEM_CHECK = ("You are a strict physics examiner. Check each card for any wrong fact, number, unit, sign, formula or misleading "
                "simplification at Class 11 level. Reply with JSON only.")


def page_notes(run, slugs: list[str], limit: int = 2500) -> str:
    out = []
    for s in slugs:
        h = run.fetch(OS + s) or ""
        body = re.sub(r"(?s)<(script|style|figure|nav|header|footer).*?</\1>", " ", h)
        paras = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip() for p in re.findall(r"(?s)<p[^>]*>(.*?)</p>", body)]
        out.append(" ".join(p for p in paras if len(p) > 80))
    return " ".join(out)[:limit]


def _json(text: str):
    m = re.search(r"\{.*\}|\[.*\]", text, re.S)
    return json.loads(m.group(0)) if m else None


def draft(run, chapter_id: str, sub: dict, old: list[dict]) -> dict | None:
    key = sub["id"].rsplit("-", 1)[1]
    names = "; ".join(t["name"] for t in chapter_index()[chapter_id]["subtopics"])
    olds = [{"id": c["id"], "title": c["title"], "core": c["core"]} for c in old]
    prompt = f"""Chapter: Laws of Motion (NCERT Class 11 Physics, Chapter 4). Chapter outline: {names}.
Subtopic: "{sub['name']}" ({NCERT[key]}).
Existing cards in this subtopic (do not repeat them): {json.dumps(olds, ensure_ascii=False)}
Reference notes from OpenStax University Physics (CC BY 4.0; use only as facts, write your own words): {page_notes(run, OPENSTAX[key])}

Write {PER_SUBTOPIC} NEW cards for this subtopic, each one idea, together covering what a JEE / NEET student must know (laws, formulas,
standard cases, exam shortcuts, classic traps). Fields per card:
- title: <= 55 characters, a crisp statement, not a question
- core: 1 or 2 sentences, at most 22 words in total, the idea itself
- shortcut: <= 170 characters, an exam shortcut or rule of thumb
- insight: <= 170 characters, an everyday picture or the reason behind it
- example: <= 170 characters, a tiny worked example with real numbers and units, computed correctly
- trap: <= 130 characters, a common mistake, or null if there is no real one
- formula: a short LaTeX formula (<= 45 characters, no \\text over 2 words) or null
- group: the id of the figure that illustrates the card (see groups)
Also give "groups": 3 or 4 figure ideas for this subtopic that several cards share, as {{"id": {{"idea": "what the figure shows, one
sentence, concrete (objects, arrows)", "query": "3-5 English search words to find such a diagram on Wikimedia Commons", "labels": ["up to 4
short symbols drawn on it, like F, mg, N"]}}}}, and "existing": {{"<existing id>": "<group id>"}} for every existing card.
Reply as {{"groups": {{...}}, "cards": [...], "existing": {{...}}}}."""
    return _json(run.ai("text", *DRAFT, SYSTEM_DRAFT, prompt, est=0.03))


def check(run, cards: list[dict]) -> dict[int, str]:
    """{index: problem} for flagged cards."""
    if not cards:
        return {}
    view = [{k: c.get(k) for k in ("title", "core", "shortcut", "insight", "example", "trap", "formula")} for c in cards]
    prompt = ("Cards:\n" + json.dumps(list(enumerate(view)), ensure_ascii=False) +
              '\nReply as {"verdicts": [{"i": <index>, "ok": true|false, "problem": "<what is wrong, or empty>"}]} with one verdict per card.')
    # batches checked before the low-effort switch stay cached under their old key (no second spend)
    old = run.cached("ai", run._key("ai", "check", *CHECK, SYSTEM_CHECK, prompt, []))
    params = None if old is not None or len(cards) == 1 else {"reasoning_effort": "low"}
    r = _json(run.ai("check", *CHECK, SYSTEM_CHECK, prompt, est=0.05, params=params)) or {}
    return {v["i"]: v.get("problem") or "flagged" for v in r.get("verdicts", []) if not v.get("ok", True)}


def fix(run, card: dict, problem: str) -> dict | None:
    prompt = (f"This Wit Card was flagged by an examiner: {problem}\nCard: {json.dumps(card, ensure_ascii=False)}\n"
              "Return the corrected card as JSON with the same fields and the same limits (core <= 22 words). Change only what is wrong.")
    return _json(run.ai("text", *DRAFT, SYSTEM_DRAFT, prompt, est=0.01))
