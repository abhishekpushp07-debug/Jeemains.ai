"""Andaman & Nicobar Islands 2024-2026, unofficial copy (owner's rule of 14 Dec 2026: aggregator copies only for a state
whose official lists are found nowhere). ANIIMS, Port Blair is the UT's only MBBS college; its UT-quota counselling lists
(A&N Directorate of Health Services) are not reachable from this server and not archived; ANIIMS's NMC "students
admitted" list for 2025-26 (data/an/pdf) mixes All India and UT seats without saying which, so it gives no UT cutoff.

Source: neetugguidance.in (Career World, Kota), A&N "Cutoff" page (coldesc_id=2, kept and read twice by ngg.py): 2026 UT
quota closing AIR per category and round (R1-R3); its PDF "A & N CUTOFF 2024 2025": last closing AIR + score per category.
The PDF is read twice (PyMuPDF's table finder, pdfplumber's tables); the two must agree cell for cell.
Checks before a row is used: 2025 score within NTA's rank-to-marks band (publish.marks_for, 2 marks slack); 2024 (no NTA
curve) a score far off both neighbours in AIR order (up_unof.held_2024) or more than 15 marks off the line through its two
neighbours (score against log AIR) is held out. 2026 prints no score.
Writes wc_college_cutoffs (build "an-<time>", source "unofficial" on every row), wc_colleges, wc_college_categories,
wc_college_notes (one per year, kind "year-unofficial"), wc_college_docs (the PDF), wc_college_builds. Nothing is deleted.

Run: python3 an_unof.py [dry]
"""
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pdfplumber
import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, "/app/backend")
from docs import db  # noqa: E402
from ngg import keep_page  # noqa: E402
from publish import marks_for  # noqa: E402
from rules import put  # noqa: E402
from up_unof import held_2024  # noqa: E402

STATE = "Andaman and Nicobar Islands"
DATA = Path(__file__).parent / "data"
PDF = DATA / "an" / "unofficial" / "an_cutoff_2024_2025_neetugguidance.pdf"
PDF_URL = "https://neetugguidance.in/upload_store/959810A%20&%20N%20CUTOFF%202024%202025.pdf"
PAGE = "https://neetugguidance.in/state-institute.php?colser_id=7&coldesc_id=2"
VIA = "neetugguidance.in (Career World, Kota): Andaman & Nicobar Islands Cutoff page"
COLLEGE = "AN:ANIIMS"
NAME = "Andaman & Nicobar Islands Institute of Medical Sciences, Port Blair"
CATS = ("Category 1", "Category 2", "Category 3A", "Category 3B", "Category 3AB", "Category 4", "Category 5", "EWS")


def pdf_rows(tables):
    """[(year, cat, air, score)] from the PDF's two tables (2025 first, as printed), one data row each."""
    data = [r for t in tables for r in t if r and (r[0] or "").strip().isdigit()]
    out = []
    for year, r in zip((2025, 2024), data):
        cs = [(c or "").strip() for c in r]
        for k, cat in enumerate(CATS):
            out.append((year, cat, int(cs[2 * k]), int(cs[2 * k + 1])))
    return out, len(data)


def rows_2026():
    j = json.loads((DATA / "ngg" / "2.json").read_text())
    assert j["reads_agree"], "the A&N page's two reads differ"
    t = next(t for t in j["tables"] if "State Quota Cutoff 2026" in t["title"])
    assert [c.strip() for c in t["rows"][0]] == list(CATS), t["rows"][0]
    cells = t["rows"][2]
    out, odd = [], []
    for k, cat in enumerate(CATS):
        text = cells[2 * k]
        for air, rnd in re.findall(r"(\d+|-)\s*(R\d)", text):
            if air != "-":
                out.append((rnd, cat, int(air)))
        if re.sub(r"(\d+|-)\s*R\d", "", text).strip():
            odd.append(f"2026 {cat}: {text!r}")
    return out, odd


def off_line(pts, slack=15):
    """2024 (no NTA curve): indexes of points whose score is more than `slack` marks off the line through its two neighbours
    in AIR order (score against log AIR), worst first, one at a time until none is. pts = [(air, score)]."""
    import math
    live, bad = sorted(range(len(pts)), key=lambda i: pts[i][0]), set()
    while len(live) >= 3:
        worst, k_w = 0, None
        for k in range(1, len(live) - 1):
            (a, sa), (b, sb), (c, sc) = (pts[live[k - 1]], pts[live[k]], pts[live[k + 1]])
            f = (math.log(b) - math.log(a)) / (math.log(c) - math.log(a))
            off = abs(sb - (sa + f * (sc - sa)))
            if off > worst:
                worst, k_w = off, k
        if worst <= slack:
            break
        bad.add(live.pop(k_w))
    return bad


def main():
    dry = "dry" in sys.argv[1:]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    build = "an-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    data = PDF.read_bytes()
    doc = pymupdf.open(stream=data)
    a, na = pdf_rows([t.extract() for p in doc for t in p.find_tables().tables])
    with pdfplumber.open(PDF) as pl:
        b, nb = pdf_rows([t for p in pl.pages for t in p.extract_tables()])
    checks, problems = Counter(), Counter()
    if a != b or na != 2:
        problems["the PDF's two reads differ (or not two data rows)"] += 1
    checks["2024 / 2025 cells, both reads equal"] = len(a) if a == b else 0
    use = []
    rows24 = [(air, s) for y, _, air, s in a if y == 2024]
    bad24 = held_2024([{"close": x, "score": s} for x, s in rows24]) | off_line(rows24)
    i24 = 0
    for y, cat, air, s in a:
        if y == 2024:
            held = i24 in bad24
            i24 += 1
        else:
            m = marks_for(2025, air)
            held = bool(m) and not (min(m["low"], m["high"]) - 2 <= s <= max(m["low"], m["high"]) + 2)
        if held:
            problems[f"{y} held out: {cat} AIR {air} score {s} (off the rank-to-marks line)"] += 1
            continue
        use.append((y, "ALL", cat, air, s))
    r26, odd = rows_2026()
    for o in odd:
        problems[o] += 1
    use += [(2026, rnd, cat, air, None) for rnd, cat, air in r26]
    checks["rows used"] = len(use)
    print(build, dict(checks), dict(problems))
    for u in use:
        print("  ", u)
    if dry:
        return
    keep_page(d, "ngg_an_2024_2025_pdf", PDF_URL, data, STATE, kind="unofficial_pdf", mime="application/pdf", ext="pdf")
    names = {"ALL": "Last closing rank, all rounds", "R1": "Round 1", "R2": "Round 2", "R3": "Round 3"}
    out = [{"_id": f"{build}:{y}:{rnd}:{COLLEGE}:MBBS:STATE:{cat}", "build": build, "authority": STATE, "year": y, "round": rnd,
            "round_name": names[rnd], "version": "unofficial copy (aggregator)", "stray": False, "college": COLLEGE, "course": "MBBS",
            "quota": "STATE", "cat": cat, "open": None, "close": air, "score": s, "held": None, "new": None, "rank_kind": "AIR",
            "source": "unofficial", "via": VIA,
            "src": {"doc": "ngg_an_2024_2025_pdf" if y < 2026 else "ngg_cut_2", "year": y, "cat": cat}} for y, rnd, cat, air, s in use]
    d.wc_college_cutoffs.insert_many(out, ordered=False)
    put(d.wc_colleges, COLLEGE, {"name": NAME, "state": STATE, "authority": STATE, "build": build, "years": [2024, 2025, 2026],
                                 "type": "government", "courses": ["MBBS"]}, now)
    for cat in CATS:
        put(d.wc_college_categories, f"{STATE}:{cat}", {"authority": STATE, "code": cat, "source": {"name": VIA, "url": PAGE},
             "plain": f"{cat} (the A&N Administration's local category, as the aggregator prints it)", "unofficial": True}, now)
    for y, src in ((2024, {"name": VIA + " (PDF of the page, 2024 / 2025)", "url": PDF_URL}),
                   (2025, {"name": VIA + " (PDF of the page, 2024 / 2025)", "url": PDF_URL}), (2026, {"name": VIA, "url": PAGE})):
        put(d.wc_college_notes, f"STATE:{STATE}:{y}", {"state": STATE, "year": y, "kind": "year-unofficial",
             "title": f"Andaman & Nicobar Islands {y}: unofficial copy",
             "text": "The A&N Directorate of Health Services' UT-quota lists for ANIIMS are not reachable from this server and "
                     "were not archived. Witcircle shows ANIIMS's UT-quota MBBS closing ranks for this year from an aggregator's "
                     "copy (closing All India Rank per A&N category" + (" and round; no score" if y == 2026 else ", with score, last "
                     "round only") + "; no opening ranks). Marked unofficial everywhere it is shown.", "source": src}, now)
    ok = not [k for k in problems if " held out: " not in k] and sum(v for k, v in problems.items() if " held out: " in k) <= 2
    d.wc_college_builds.insert_one({"_id": build, "authority": STATE, "at": now, "ok": bool(ok and out), "years": [2024, 2025, 2026],
                                    "gaps": [], "sources": {"2024": "unofficial", "2025": "unofficial", "2026": "unofficial"},
                                    "checks": dict(checks), "problems": dict(problems), "colleges": 1})
    print(build, "ok" if ok else "NOT ok", len(out), "rows")


if __name__ == "__main__":
    main()
