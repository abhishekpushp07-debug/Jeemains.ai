"""Witcircle v6 Part 2 (pockets 2, 3, 4, 5, 7, 8): the automatic checks of every live NEET card, read only.

    python3 plan/witcircle/v6/part2/card_audit.py [--json out.json]

No AI, no writes. For each NEET card that is not retired it checks:
  options   four options, none empty, all different (case and spaces ignored); the answer is one of them
  duplicate the same question (case, spaces and punctuation ignored) as an earlier card: the later one is an extra
  near       the same question words and the same answer as an earlier card in the chapter: an extra
  chapter   the chapter is one of the 84 NEET chapters; a Biology chapter is Botany or Zoology
  figure    the question asks about a figure, diagram or graph that the card does not carry
  formula   (review only, never held) a chemical formula written with plain digits where subscripts belong
"""
import ast
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from dotenv import dotenv_values
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
import wc_neet  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
DB = MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
FIGURE = re.compile(r"\b((?<!significant )figure|fig\.|adjoining|shown below|shown in the (?:figure|graph|diagram)|in the (?:figure|graph|diagram) (?:shown|given|below))", re.I)  # points at a picture
PLAIN_FORMULA = re.compile(r"\b(?:[A-Z][a-z]?\d+){1,}(?:[A-Z][a-z]?\d*)*\b")  # H2O, CO2, KMnO4 written with plain digits


def options_of(card) -> list:
    o = card.get("options")
    if isinstance(o, str):
        try:
            o = ast.literal_eval(o)
        except (ValueError, SyntaxError):
            return []
    return [str(x) for x in o] if isinstance(o, list) else []


def norm(text: str) -> str:
    """A question for comparing: case and punctuation ignored; Greek letters, superscripts and subscripts kept."""
    return re.sub(r"[\W_]+", " ", str(text).casefold()).strip()


def same_text(text: str) -> str:
    """An option for comparing: only case and spaces ignored ("N > K" and "N < K" stay different)."""
    return " ".join(str(text).casefold().split())


def words(text: str) -> frozenset:
    stop = {"the", "a", "an", "of", "is", "in", "which", "what", "for", "to", "and", "by", "on", "as", "are", "be", "called", "known"}
    return frozenset(w for w in norm(text).split() if w not in stop)


def audit():
    chapters = {s: set(chs) for s, chs in wc_neet.ORDER.items()}
    found = defaultdict(list)  # card id -> [(check, why)]
    seen, near = {}, defaultdict(list)
    cards = list(DB.rf_cards.find({"exam": "NEET", "retired": {"$ne": True}}, {"_id": 0}).sort("id", 1))
    for c in cards:
        cid, opts = c["id"], options_of(c)
        clean = [same_text(o) for o in opts]
        if len(opts) != 4 or any(not x for x in clean) or len(set(clean)) != 4:
            found[cid].append(("options", f"{len(opts)} options, {sum(1 for x in clean if not x)} empty, {4 - len(set(clean)) if len(opts) == 4 else '?'} repeated"))
        try:
            key = int(str(c.get("answer")).strip())
        except ValueError:
            key = -1
        if not 0 <= key < len(opts):
            found[cid].append(("options", f"answer {c.get('answer')!r} is not one of the options"))
        if c.get("chapter") not in chapters.get(c.get("subject"), ()):
            found[cid].append(("chapter", f"{c.get('subject')} / {c.get('chapter')} is not a NEET chapter"))
        elif c.get("subject") == "Biology" and wc_neet.part_of("Biology", c["chapter"]) not in ("Botany", "Zoology"):
            found[cid].append(("chapter", "Biology chapter without Botany or Zoology"))
        if FIGURE.search(c.get("prompt") or "") and not c.get("diagram"):
            found[cid].append(("figure", "the question needs a figure the card does not carry"))
        if c.get("subject") == "Chemistry" and PLAIN_FORMULA.search((c.get("prompt") or "") + " " + " ".join(opts)):
            found[cid].append(("formula", "plain digits in a formula (review only)"))
        q = norm(c.get("prompt"))
        if q in seen:
            found[cid].append(("duplicate", f"the same question as {seen[q]}"))
        else:
            seen[q] = cid
            answer = clean[key] if 0 <= key < len(clean) else ""
            w = words(c.get("prompt"))
            for other_id, other_w, other_answer in near[(c.get("subject"), c.get("chapter"))]:
                if answer and answer == other_answer and w and len(w & other_w) / len(w | other_w) >= 0.85:
                    found[cid].append(("near", f"nearly the same question and answer as {other_id}"))
                    break
            near[(c.get("subject"), c.get("chapter"))].append((cid, w, answer))
    return cards, found


def main():
    cards, found = audit()
    by = defaultdict(int)
    for issues in found.values():
        for check, _ in issues:
            by[check] += 1
    held = [cid for cid, issues in found.items() if any(k != "formula" for k, _ in issues)]
    print(f"live NEET cards {len(cards)}; cards with a finding {len(found)}; to hold {len(held)}; by check {dict(by)}")
    if "--json" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--json") + 1])
        out.write_text(json.dumps({cid: [{"check": k, "why": w} for k, w in issues] for cid, issues in found.items()}, indent=1, ensure_ascii=False))
        print("written", out)


if __name__ == "__main__":
    main()
