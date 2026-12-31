"""Phase 139 (REQ-13902): the official NMC NEET-UG 2026 syllabus, mapped to every NEET Match chapter.
Source: NMC UGMEB public notice of 22-12-2025, https://nmc.org.in/whats-new/download/431 (fetched 31 Dec 2026; sha256 equal to the
phase-2 archived copy). The PDF text is split into PHYSICS / CHEMISTRY / BIOLOGY units (watermark lines dropped). Each chapter maps
to its unit through content_build/syllabus_spec (the chapter -> NEET unit table used since phase 2), and gets that unit's official
text as its syllabus topics. Output: data/match/nmc2026_neet_map.json (git-tracked; the tile check and the import guard read it).
    cd /app/backend && python3 -m features.match.syllabus139 [pdf]
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PDF = Path("/app/memory/product/phase2/sources/nmc_neet_ug_2026_syllabus.pdf")
OUT = Path("/app/backend/data/match/nmc2026_neet_map.json")
URL = "https://nmc.org.in/whats-new/download/431"
NOISE = re.compile(r"^(-NMC|: Syllabus for NEET UG-2026\.pdf\)|on \d\d/\d\d/\d{4}|NMC\d\d:\d\d|on \d\d/\d\d/|pm|\d+/\d{4}/UGMEB|DFA/\d+ \(Attachment|"
                   r"SYLLABUS FOR NEET \(UG\) - 2026|PHYSICAL CHEMISTRY|INORGANIC CHEMISTRY|ORGANIC CHEMISTRY)$")
HEAD = re.compile(r"^UNITS?\s*([0-9]+|I)\s*:\s*(.+)$", re.I)


def units(pdf: Path = PDF) -> dict:
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    subj, cur, out = None, None, {}
    for raw in txt.splitlines():
        ln = re.sub(r"\s+", " ", raw).strip()
        if not ln or NOISE.match(ln):
            continue
        if ln in ("PHYSICS", "CHEMISTRY", "BIOLOGY"):
            subj, cur = ln.title(), None
            continue
        m = HEAD.match(ln)
        if subj and m:
            n = 1 if m.group(1).upper() == "I" else int(m.group(1))
            cur = (subj, n)
            out[cur] = {"subject": subj, "unit": n, "title": m.group(2).strip().rstrip(":").title(), "text": []}
            continue
        if cur:
            out[cur]["text"].append(ln)
    return {k: {**v, "text": " ".join(v["text"]).replace(" , ,", ",").replace(", ,", ",")} for k, v in out.items()}


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("–", "-")).strip("-")


def chapter_map(pdf: Path = PDF) -> dict:
    sys.path.insert(0, "/app/backend")
    from content_build import syllabus_spec as S
    from features.match import neet134b as W
    U = units(pdf)
    spec = {}
    for row in S.PHYSICS:
        spec[("Physics", _norm(row[2]))] = row[4]
    for row in S.CHEMISTRY:
        spec[("Chemistry", _norm(row[2]))] = row[3]
    for row in S.BIOLOGY:
        spec[("Biology", _norm(row[2]))] = row[3]
    out, miss = {}, []
    for c in W.db()[W.CHAPTERS].find({"exam": "NEET"}, {"_id": 0, "chapter_id": 1, "title": 1, "subject": 1}):
        subj = "Biology" if c["subject"] in ("Botany", "Zoology") else c["subject"]
        u = spec.get((subj, _norm(c["title"])))
        if not u:
            miss.append(c["chapter_id"])
            continue
        nums = [int(x) for x in re.findall(r"Unit (\d+)", u)]
        parts = [U[(subj, n)] for n in nums]
        out[c["chapter_id"]] = {"title": c["title"], "subject": c["subject"], "units": [f"Unit {p['unit']}: {p['title']}" for p in parts],
                                "topics": " ".join(p["text"] for p in parts)}
    return {"source": {"publisher": "National Medical Commission (NMC), UGMEB", "document": "Syllabus for NEET (UG) - 2026, public notice 22-12-2025",
                       "url": URL, "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(), "units": len(U)},
            "chapters": dict(sorted(out.items())), "unmapped": miss}


if __name__ == "__main__":
    m = chapter_map(Path(sys.argv[1]) if len(sys.argv) > 1 else PDF)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(m, indent=1, ensure_ascii=False))
    print(json.dumps({"chapters": len(m["chapters"]), "unmapped": m["unmapped"], **m["source"]}, indent=1))
