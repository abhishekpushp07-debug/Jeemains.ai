"""Root (iteration 96): numbers stated as facts must come from the NCERT text ($0, app-wide).

* core / gist / ncert: a number that is not in the card's NCERT section text (or, failing a section match, the chapter) fails.
* example: a number that is not in the NCERT text, not in the card's own core/formula and not already marked illustrative gets
  the 'Illustrative example:' label automatically.
Run: python3 -m features.witcards.engine.numgate [--fix]  (writes /app/memory/product/phase62/numgate.json)"""
import json
import re
import sys
from collections import Counter, defaultdict

from .core import db

NUM = re.compile(r"(?<![A-Za-z\d.,])\d+(?:[.,]\d+)?(?![A-Za-z\d])")
WORDS = {"two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
         "eleven": "11", "twelve": "12", "hundred": "100", "thousand": "1000", "half": "0.5", "double": "2", "twice": "2"}
TRIVIAL = {"0", "1"}
ILLUS = re.compile(r"\b(illustrative|hypothetical|suppose|assume|let|say|imagine|if)\b", re.I)


def card_nums(t: str) -> set:
    """Iteration 97: on the CARD side only digits are claims ('half', 'two', 'twice' are words, not numbers)."""
    t = re.sub(r"(?<=\d),(?=\d)", "", str(t or "")).replace("–", " ").replace("—", " ").replace("−", " ")
    return {n.rstrip("0").rstrip(".") if "." in n else n for n in (x.replace(",", "") for x in NUM.findall(t))}


def same_phrase(card_text: str, n: str, chapter_text: str) -> bool:
    """A number from ANOTHER section of the same chapter counts only with the same unit / noun after it ('23 chromosomes')."""
    m = re.search(r"(?<![\d.])" + re.escape(n) + r"\s*[-–]?\s*([A-Za-z%°µ]+)", str(card_text or ""))
    unit = m.group(1).rstrip("s") if m else ""
    return bool(m) and re.search(r"(?<![\d.])" + re.escape(n) + r"(?:\s*/\s*\d+)?\s*[-–]?\s*" + re.escape(unit), clean(chapter_text), re.I) is not None


def nums(t: str) -> set:
    t = re.sub(r"(?<=\d),(?=\d)", "", str(t or "")).replace("–", " ").replace("—", " ").replace("−", " ")
    out = {n.replace(",", "") for n in NUM.findall(t)}
    out |= {v for w, v in WORDS.items() if re.search(r"\b" + w + r"\b", t, re.I)}
    return {n.rstrip("0").rstrip(".") if "." in n else n for n in out}


def clean(t: str) -> str:
    """Iteration 97: page furniture is not NCERT data - figure / table numbers, 'Reprint 2026-27', running page heads and section
    numbers are removed before the numbers are read."""
    t = re.sub(r"\b(Figure|Fig\.|Table|Box)\s*\d+(\.\d+)*", " ", str(t or ""))
    t = re.sub(r"Reprint\s*\d{4}\s*-\s*\d{2}", " ", t)
    t = re.sub(r"\b\d+\s+(BIOLOGY|CHEMISTRY|PHYSICS|MATHEMATICS)\b", " ", t)
    t = re.sub(r"\b(CHAPTER|UNIT)\s+\d+", " ", t, flags=re.I)
    return re.sub(r"\b\d+\.\d+(\.\d+)?(?=\s+[A-Z][a-z])", " ", t)  # '2.4 Menstrual Cycle' headings


def ncert_nums(t: str) -> set:
    """The NCERT side is read generously: digit groups without commas (1,50,000), numbers glued to units or a PDF degree 'o'
    (180o, 10cm), and simple fractions as decimals (1/2 -> 0.5), so only numbers truly absent from the text fail."""
    t = re.sub(r"(?<=\d),(?=\d)", "", clean(t))
    out = nums(t) | {n for n in re.findall(r"\d+(?:\.\d+)?", t)}
    for a, b in re.findall(r"\b(\d+)\s*/\s*(\d+)\b", t):
        if int(b):
            out.add(f"{int(a) / int(b):g}")
    return {n.rstrip("0").rstrip(".") if "." in n else n for n in out}


def _strip_tag(ncert: str) -> str:
    return re.sub(r"^NCERT[^,]*,\s*(\d+(\.\d+)*\s*)+", "", str(ncert or ""))


def chapter_texts(ch: str) -> tuple:
    import os
    fp = f"/app/backend/.runlogs/ncert_secs/{ch}.json"
    if os.path.exists(fp):
        secs = json.load(open(fp))
    else:
        from . import rollout as R
        p = R.run_chapter(ch, 1, 0.01, only_prep=True)
        secs = {str(k): str(v or "") for k, v in (p.get("secs") or {}).items()}
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        json.dump(secs, open(fp, "w"))
    return secs, " ".join(secs.values())


def scan(fix: bool = False) -> dict:
    W = db()["witcards"]
    rep, fails, labelled = defaultdict(Counter), [], []
    for ch in sorted(W.distinct("chapter_id", {"hidden": {"$ne": True}})):
        try:
            secs, whole = chapter_texts(ch)
        except Exception as e:  # noqa: BLE001
            rep["_no_text"][ch] += 1
            print("NO TEXT", ch, str(e)[:80], flush=True)
            continue
        if not whole.strip():
            rep["_no_text"][ch] += 1
            continue
        subj = ch.split("-")[1]
        subj = {"math": "math", "phy": "phy", "chem": "chem", "bio": "bio"}.get(subj, subj)
        allnums = ncert_nums(whole)
        for d in W.find({"chapter_id": ch, "hidden": {"$ne": True}}):
            m = re.search(r"(\d+\.\d+(?:\.\d+)?)", str(d.get("ncert") or ""))
            sec = secs.get(m.group(1)) if m else None
            ok = ncert_nums(sec) if sec else allnums  # iteration 97: the card's OWN section text (the chapter only if untagged)
            rep[subj]["cards"] += 1
            bad = {f: sorted(n for n in card_nums(_strip_tag(d.get(f)) if f == "ncert" else d.get(f)) - ok - TRIVIAL
                             if not same_phrase(d.get(f), n, whole)) for f in ("core", "gist", "ncert")}
            bad = {f: v for f, v in bad.items() if v}
            if bad:
                rep[subj]["fact_number_not_in_ncert"] += 1
                fails.append({"id": d["id"], "bad": bad})
            ex = str(d.get("example") or "")
            if "Check:" in ex:  # root (iteration 98): no "Check: ..." lines in examples, app-wide
                from .textsafe import strip_from  # iteration 100: `Check:[^.]*` stopped inside '1.44' and broke the decimal
                ex = strip_from(ex, "Check:")
                rep[subj]["check_line_removed"] += 1
                if fix:
                    W.update_one({"_id": d["_id"]}, {"$set": {"example": ex}})
            if re.match(r"(?i)illustrative( only| example)?\s*:", ex) and not ex.startswith("Illustrative example:"):
                ex2 = re.sub(r"(?i)^illustrative( only| example)?\s*:\s*", "Illustrative example: ", ex)
                rep[subj]["label_normalised"] += 1
                if fix:
                    W.update_one({"_id": d["_id"]}, {"$set": {"example": ex2}})
                ex = ex2
            # iteration 97: an example number must be in the section text or the card's own formula; else it is hypothetical
            exbad = sorted(nums(re.sub(r"Check:.*$", "", ex)) - ok - nums(d.get("formula")) - TRIVIAL)
            if exbad and not ex.startswith("Illustrative example:"):
                if re.search(r"\bNCERT\b", ex):
                    rep[subj]["example_cites_ncert_unverified"] += 1
                rep[subj]["example_labelled"] += 1
                labelled.append(d["id"])
                if fix:
                    W.update_one({"_id": d["_id"]}, {"$set": {"example": "Illustrative example: " + ex, "example_prev": ex}})
        print("NUMGATE", ch, dict(rep[subj]), flush=True)
    out = {"per_subject": {k: dict(v) for k, v in rep.items()}, "fact_fails": fails, "examples_labelled": labelled}
    json.dump(out, open("/app/memory/product/phase62/numgate.json", "w"), indent=1)
    return out


if __name__ == "__main__":
    r = scan("--fix" in sys.argv)
    print("DONE", json.dumps(r["per_subject"]), len(r["fact_fails"]), flush=True)
