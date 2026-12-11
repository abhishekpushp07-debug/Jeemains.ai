"""Pockets h–p: build data/syllabus/{jee,neet,bitsat}.json from syllabus_spec.py and the NCERT chapter PDFs.

Build time only:  OUT=/tmp/ncert ./content_build/fetch_ncert.sh  then  python -m content_build.build_syllabus
The JSON files are checked in; the server only reads them.
"""
import hashlib
import json
import os
import re
from pathlib import Path

from content_build import syllabus_spec as S
from content_build.ncert_sections import margin_sections, sections

NCERT = Path(os.environ.get("NCERT_DIR", "/tmp/ncert"))
OUT = Path(__file__).resolve().parent.parent / "data" / "syllabus"
SUBJ_CODE = {"Physics": "phy", "Chemistry": "chem", "Mathematics": "math", "Biology": "bio", "English": "eng", "Logical Reasoning": "lr"}
START = {"keph2": 7, "leph2": 8, "kech2": 6, "lech2": 5, "lemh2": 6}
OVERRIDES = json.loads((Path(__file__).resolve().parent / "subtopic_overrides.json").read_text())


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("–", "-")).strip("-")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ncert_ref(code):
    book, n = code[:5], int(code[5:])
    return {"book": S.BOOKS[book] + " (rationalised, 2023-24 onward)", "chapter": START.get(book, 0) + n, "pdf": code,
            "url": f"https://ncert.nic.in/textbook/pdf/{code}.pdf", "sha256": sha(NCERT / f"{code}.pdf")}


def subtopics_for(cid, name, code):
    if code is None:
        names = [(None, t) for t in S.SYLLABUS_SUBTOPICS[name]]
    else:
        ref = ncert_ref(code)
        found = sections(str(NCERT / f"{code}.pdf"), ref["chapter"])
        if code[:4] in ("kemh", "lemh", "kech", "lech"):
            alt = margin_sections(str(NCERT / f"{code}.pdf"), ref["chapter"])
            found = alt if len(alt) >= len(found) else found
        names = [(num, t) for num, t in found if t.lower() != "introduction" and len(t) <= 90]
    ov = OVERRIDES.get(code or name, {})
    if ov.get("set"):
        names = [tuple(x) for x in ov["set"]]
    drop = set(ov.get("drop", []))
    fix = ov.get("rename", {})
    names = [(num, fix.get(num, t)) for num, t in names if num not in drop]
    names += [tuple(x) for x in ov.get("add", [])]
    names.sort(key=lambda x: int(x[0].split(".")[1]) if x[0] else 0)
    return [{"id": f"{cid}-s{i + 1:02d}", "name": t, "section": num} for i, (num, t) in enumerate(names)]


def chapter(exam, subject, cl, code, name, unit, source, order, group=None):
    cid = f"{exam.lower()}-{SUBJ_CODE[subject]}-{cl}-{slug(name)}"
    ch = {"id": cid, "name": name, "exam": exam, "subject": subject, "class": f"Class {cl}", "order": order,
          "ncert": ncert_ref(code) if code else None, "unit": unit, "source": {**source, "unit": unit},
          "subtopics": subtopics_for(cid, name, code)}
    if group:
        ch["group"] = group
    return ch


def classes(chs):
    return [{"name": f"Class {c}", "chapters": [x for x in chs if x["class"] == f"Class {c}"]} for c in (11, 12)]


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    jee, neet = [], []
    for exam, src, out in (("JEE", S.JEE_SOURCE, jee), ("NEET", S.NEET_SOURCE, neet)):
        phy = [chapter(exam, "Physics", cl, code, name, ju if exam == "JEE" else nu, src, i + 1) for i, (cl, code, name, ju, nu) in enumerate(S.PHYSICS)]
        chem = [chapter(exam, "Chemistry", cl, code, name, unit, src, i + 1) for i, (cl, code, name, unit) in enumerate(S.CHEMISTRY)]
        out += [{"name": "Physics", "classes": classes(phy)}, {"name": "Chemistry", "classes": classes(chem)}]
    maths = [chapter("JEE", "Mathematics", cl, code, name, unit, S.JEE_SOURCE, i + 1) for i, (cl, code, name, unit) in enumerate(S.MATHEMATICS)]
    jee.append({"name": "Mathematics", "classes": classes(maths)})
    bio = [chapter("NEET", "Biology", cl, code, name, unit, S.NEET_SOURCE, i + 1, group) for i, (cl, code, name, unit, group) in enumerate(S.BIOLOGY)]
    neet.append({"name": "Biology", "groups": [{"name": g, "classes": classes([c for c in bio if c["group"] == g])} for g in ("Botany", "Zoology")]})
    bitsat = []
    for subj in ("English", "Logical Reasoning"):
        chs = []
        for i, (s, name, subs) in enumerate([b for b in S.BITSAT if b[0] == subj]):
            cid = f"bitsat-{SUBJ_CODE[subj]}-{slug(name)}"
            chs.append({"id": cid, "name": name, "exam": "BITSAT", "subject": subj, "class": None, "order": i + 1, "ncert": None,
                        "unit": f"Part III: {subj}", "source": {**S.BITSAT_SOURCE, "unit": f"Part III: {subj}"},
                        "subtopics": [{"id": f"{cid}-s{k + 1:02d}", "name": t, "section": None} for k, t in enumerate(subs)]})
        bitsat.append({"name": subj, "classes": [{"name": "All", "chapters": chs}]})
    for exam, subjects, src in (("JEE", jee, S.JEE_SOURCE), ("NEET", neet, S.NEET_SOURCE), ("BITSAT", bitsat, S.BITSAT_SOURCE)):
        body = {"exam": exam, "source": src, "subjects": subjects}
        version = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:12]
        (OUT / f"{exam.lower()}.json").write_text(json.dumps({"exam": exam, "version": version, "source": src, "subjects": subjects}, ensure_ascii=False, indent=1))
        n = sum(len(c["chapters"]) for s in subjects for g in (s.get("groups") or [s]) for c in g["classes"])
        print(exam, "chapters", n, "version", version)


if __name__ == "__main__":
    build()
