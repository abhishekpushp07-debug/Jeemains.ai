"""Writes one ChatGPT prompt per backbone chapter (JEE and NEET) into /app/content_kit/prompts/<EXAM>/<chapter_id>.md.
Run:  cd /app/backend && python /app/content_kit/tools/make_prompts.py
No AI is called here: the owner pastes a prompt into ChatGPT, saves the reply as JSON and imports it with
    cd /app/backend && python -m features.witcards.importer <file>.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/app/backend")
from features.content.service import chapter_index  # noqa: E402

KIT = Path("/app/content_kit")
SAMPLES = json.loads((KIT / "samples/sample_phase4.json").read_text())["cards"]
SUBJ = {"Physics": "phy", "Chemistry": "chem", "Mathematics": "math", "Biology": "bio"}

FORMAT = """## Output format (witcard.v1) — reply with ONE JSON object only, no prose
{"format": "witcard.v1", "cards": [ <card>, ... ]}

Each card:
- "id": lowercase a-z 0-9 and hyphens, unique, e.g. "wc-{short}-01"
- "exams": {exams}
- "chapter_id": "{chapter_id}"
- "subtopic_id": one id from the subtopic list below
- "title": at most 70 characters, a sharp claim, not a topic name
- "core": the core idea, AT MOST 60 WORDS, readable in about 15 seconds
- "formula": optional LaTeX (MathJax), one line, only if the idea has a formula
- "diagram": optional vector spec {"w": 40-400, "h": 40-300, "items": [ ... up to 40 ]}
    item "t" is one of: line, vector (arrow), circle, rect, path, arc, angle, label, axes, plot
    coordinates (x, y, x1, y1, x2, y2, cx, cy, pts) stay inside the w × h plate; labels at most 40 characters
    optional "tone": "ink" (default), "accent" (the one thing to notice), "muted" (guides, ground lines)
- "shortcut": the exam shortcut, at most 220 characters
- "insight": the exam insight (how it is examined / what examiners test), at most 220 characters
- "trap": optional common trap, at most 160 characters
- "ncert": NCERT section reference, e.g. "NCERT {book_short} §{example_section}"

## Rules
- Every fact must agree with the NCERT book named above. If unsure, leave the card out.
- No PYQ counts, years-asked statistics or percentages of questions.
- Plain, warm language for a 16-year-old. One idea per card. No clutter.
- Cover the subtopics in NCERT order; 3–6 cards per subtopic.
"""


def prompt(ch: dict) -> str:
    exams = '["JEE", "NEET"]' if ch["exam"] == "JEE" and ch["subject"] in ("Physics", "Chemistry") else f'["{ch["exam"]}"]'
    same = [c for c in SAMPLES if c["chapter_id"].split("-")[1] == SUBJ[ch["subject"]]]
    examples = (same + [c for c in SAMPLES if c not in same])[:3]
    subs = "\n".join(f'- {t["id"]} — §{t.get("section") or "-"} {t["name"]}' for t in ch["subtopics"])
    n = ch.get("ncert") or {}
    book = n.get("book", "NCERT (no single NCERT chapter: use the NTA/NMC syllabus unit and standard NCERT-level facts)")
    head = (f"# Wit Cards — {ch['exam']} · {ch['subject']}{' · ' + ch['group'] if ch.get('group') else ''} · {ch['class']} · {ch['name']}\n\n"
            f"You are writing Wit Cards: tiny, exact, beautiful revision cards for {ch['exam']} students.\n"
            f"Source of truth: {book}, chapter {n.get('chapter', '-')} ({n.get('url', '-')}).\n\n"
            f"## Subtopics of this chapter\n{subs}\n\n")
    fmt = FORMAT
    for k, v in {"short": SUBJ[ch["subject"]] + ch["class"][-2:], "exams": exams, "chapter_id": ch["id"],
                 "book_short": ch["subject"] + " " + ch["class"][-2:], "example_section": ch["subtopics"][0].get("section") or "1.1"}.items():
        fmt = fmt.replace("{" + k + "}", v)
    ex = "\n\n## Three example cards (from other chapters — copy the style, not the content)\n```json\n" + \
         json.dumps(examples, ensure_ascii=False, indent=1) + "\n```\n"
    return head + fmt + ex


def main() -> None:
    idx = chapter_index()
    idx = {k: v for k, v in idx.items() if v["subject"] in SUBJ}
    for ch in idx.values():
        out = KIT / "prompts" / ch["exam"] / f"{ch['id']}.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(prompt(ch))
    print(f"wrote {len(idx)} prompts")


if __name__ == "__main__":
    main()
