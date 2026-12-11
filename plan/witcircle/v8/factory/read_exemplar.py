"""Card factory steps 1-2 (collect, read) for NCERT Exemplar (source tier A): the single-answer multiple choice
questions of a chapter and the book's own answer key. Questions with more than one correct answer (Physics "MCQ II",
Chemistry "Type-II") are left out: a card has one key.

Formats (as printed):
  Biology XI    "3. stem" / "a. option" ... ; key in chapter 23: "Chapter 5 : ..." then "1-a; 2-b; ..."
  Chemistry XI  "3. stem" / "(i) option" ... ; key at the end of the unit: "ANSWERS" "I. ... (Type-I)" "1. (ii) 2. (iii)"
  Physics XI    "3.4 stem" / "(a) option" ... ; key in the answers book (keep316): "Chapter 3" then "3.4 (c)"
"""
import re

from pdftext import document_lines

NOISE = re.compile(r"^(\d{4}-\d{2}|\d{1,3}|.*EXEMPLAR PROBLEMS.*|Exemplar Problems.*|Answers|Options:?|.*\d{6,}.*|\d{1,3}\s+[A-Z][A-Za-z ,&]+|[A-Z][A-Za-z ,&]+\s+\d{1,3})$")
PASSAGE = re.compile(r"questions?\s+(\d+)\s+to\s+(\d+)", re.I)
FORMATS = {
    "Biology": {"q": re.compile(r"^(\d{1,2})\.\s+(.*)"), "o": re.compile(r"^([a-d])\.\s+(.*)"),
                "start": re.compile(r"^MULTIPLE CHOICE QUESTIONS"), "stop": re.compile(r"^VERY SHORT ANSWER")},
    "Chemistry": {"q": re.compile(r"^(\d{1,2})\.\s+(.*)"), "o": re.compile(r"^\((i|ii|iii|iv)\)\s*(.*)"),
                  "start": re.compile(r"Multiple Choice Questions \(Type-I\)"), "stop": re.compile(r"Multiple Choice Questions \(Type-II\)|^II\.")},
    "Physics": {"q": re.compile(r"^(\d{1,2})\.(\d{1,2})\s+(.*)"), "o": re.compile(r"^\(([a-d])\)\s*(.*)"),
                "start": re.compile(r"^MCQ I$"), "stop": re.compile(r"^MCQ II$")},
}
ROMAN = {"i": 0, "ii": 1, "iii": 2, "iv": 3}
LETTER = {"a": 0, "b": 1, "c": 2, "d": 3}


def questions(pdf, subject: str) -> list:
    """[{qno, stem, options, figure, page}] in print order, from the first MCQ section only."""
    f = FORMATS[subject]
    lines = document_lines(pdf)
    out, cur, on, last, qx, passage, passages = [], None, False, None, None, None, []
    for page, y, x, t in lines:
        if f["start"].search(t):
            on = True
            continue
        if on and f["stop"].search(t):
            break
        if not on or NOISE.match(t) or (t.isupper() and len(t) > 25):
            continue
        q = f["q"].match(t)
        o = f["o"].match(t) if cur else None
        if passage is not None and not q:  # a passage printed between questions ("Answer the questions 14 to 17 ...")
            passage["text"].append(t)
            continue
        if cur is not None and not q and not o and qx is not None and x <= qx + 2 and cur["options"] and len(cur["options"]) >= 4:
            passage = {"text": [t], "range": None}  # text back at the question margin after four options: not an option
            continue
        if q and passage is not None:
            words = " ".join(passage["text"])
            m = PASSAGE.search(words)
            passage = {"text": words, "range": (int(m.group(1)), int(m.group(2))) if m else None}
            passages.append(passage)
            passage = None
        if q and not o:
            qx = x
            qno = f"{q.group(1)}.{q.group(2)}" if subject == "Physics" else q.group(1)
            cur = {"qno": qno, "stem": [q.groups()[-1]], "options": [], "figure": None, "page": page, "y": y}
            out.append(cur)
        elif o and cur is not None:
            opts = re.split(r"\s*\((?:[a-d]|i{1,3}|iv)\)\s*" if subject != "Biology" else r"\s+[b-d]\.\s+", t)
            if len([p for p in opts if p.strip()]) == 0:  # "(a) (b)" on one line: the options are pictures
                cur["options"].append("")
                cur["figure_options"] = True
            else:
                cur["options"].append(o.group(2))
        elif cur is not None:
            target = cur["options"] if cur["options"] else cur["stem"]
            if last and last[0] == page and y - last[1] > 34 and cur["figure"] is None:  # a tall gap: a figure sits here
                cur["figure"] = {"page": page, "y0": last[1] + 3, "y1": y - 10}
            if target is cur["options"]:
                cur["options"][-1] += " " + t
            else:
                cur["stem"].append(t)
        if cur is not None and last and last[0] == page and y - last[1] > 34 and cur["figure"] is None and (q or o):
            if not q:  # the gap is between the stem and the first option, or between options
                cur["figure"] = {"page": page, "y0": last[1] + 3, "y1": y - 10}
        last = (page, y)
    for c in out:
        c["stem"] = " ".join(c["stem"]).strip()
        for p in passages:  # the book's own passage goes in front of each question it serves
            if p["range"] and p["range"][0] <= int(c["qno"].split(".")[-1]) <= p["range"][1]:
                c["stem"] = p["text"] + " " + c["stem"]
        c["options"] = [" ".join(o.split()) for o in c["options"]]
    return out


def bio_keys(answers_pdf, chapter_no: int) -> dict:
    text = "\n".join(t for _, _, _, t in document_lines(answers_pdf))
    m = re.search(rf"CHAPTER\s+{chapter_no}\s*:.*?\n(.*?)(?=\nCHAPTER\s+\d+\s*:|\Z)", text, re.S | re.I)
    return {n: LETTER[a] for n, a in re.findall(r"(\d+)\s*-\s*([a-d])\b", m.group(1))} if m else {}


def chem_keys(unit_pdf) -> dict:
    text = "\n".join(t for _, _, _, t in document_lines(unit_pdf))
    m = re.search(r"ANSWERS\s*\n.*?\(Type-I\)\s*\n(.*?)(?=\n\s*II\.)", text, re.S)
    return {n: ROMAN[r] for n, r in re.findall(r"(\d+)\.\s*\((i|ii|iii|iv)\)(?!\s*,)", m.group(1))} if m else {}


def phys_keys(answers_pdf, chapter_no: int) -> dict:
    text = "\n".join(t for _, _, _, t in document_lines(answers_pdf))
    m = re.search(rf"Chapter\s+{chapter_no}\s*\n(.*?)(?=\nChapter\s+\d+\s*\n|\Z)", text, re.S)
    keys = {}
    for n, rest in re.findall(rf"^({chapter_no}\.\d+)\s+(.*)$", m.group(1) if m else "", re.M):
        letters = re.findall(r"\(([a-e])\)", rest)
        if len(letters) == 1 and re.fullmatch(r"\([a-e]\)", rest.strip()):
            keys[n] = LETTER.get(letters[0], -1)
    return keys
