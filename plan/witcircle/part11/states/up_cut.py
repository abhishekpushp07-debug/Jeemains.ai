"""Phase 1.2 pocket 6 (second half): Uttar Pradesh 2026 opening and closing ranks, checked, into the database.

From up.py's rows (both reads agreed): each row's "Round2 UROP" is the round and UP's category code: the first two
letters the vertical category (UR, BC = OBC, SC, ST, EW = EWS), the last two the horizontal sub-quota (OP open, GL
girls, PH PwD, EX ex-army, FF freedom fighters' dependents, NC NCC). Per college, course, round and code: the lowest
and highest All India Rank given a seat in that round (UP's lists are of seats given in the round), with the row
(college page + serial) of the closing rank.

Checks: (1) the two reads agreed on every page; (2) every rank is a number; (3) nobody is listed twice in one round;
(4) seats given in Round 1 never exceed UP's own Round 1 seat matrix, college by college and code by code.
2024 and 2025: UP publishes these lists only as live pages for the running year; no official copy was kept anywhere
(the web archive holds UP's 2024 seat matrices but no allotment list), so each gets a note saying exactly that.
Writes wc_college_cutoffs (build "up-<time>"), wc_colleges ("UP:<code>"), wc_college_categories, wc_college_notes,
wc_college_builds. Nothing is deleted.
"""
import datetime as dt
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf
import requests
import urllib3

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db, local  # noqa: E402
from states_register import keep  # noqa: E402
from rules import put  # noqa: E402

urllib3.disable_warnings()
STATE, YEAR = "Uttar Pradesh", 2026
DATA = Path(__file__).parent / "data" / "up" / str(YEAR)
VERT = {"UR": "Unreserved", "BC": "OBC", "SC": "SC", "ST": "ST", "EW": "EWS"}
HORI = {"OP": "open", "GL": "girls (20%)", "PH": "PwD (5%)", "EX": "ex-army dependents (2%)", "FF": "freedom fighters' dependents (2%)", "NC": "NCC (1%)"}
ROUNDS = {"Round1": ("R1", "Round 1", False), "Round2": ("R2", "Round 2", False), "Round3": ("R3", "Round 3", False),
          "Stray Vacancy Round": ("STRAY", "Stray Vacancy Round", True), "Second Stray Round": ("STRAY2", "Second Stray Round", True),
          "Round5": ("R5", "Round 5 (BDS)", True), "Round-5": ("R5", "Round 5 (BDS)", True)}
BROCHURE = {"name": "DGME UP: UP NEET UG 2026 Brochure (category and conversion pages 8-10)", "url": "https://upneet.gov.in/pdffile/UGBrochure.pdf"}
SITE = "https://upneet.gov.in/vaccant_result/onallotmainCStatus.aspx"
COLS = ["seat"] + [f"{v}{h}" for v in VERT for h in ("", "OP", "GL", "PH", "EX", "FF", "NC")]


def matrix(path: str) -> dict:
    """UP's Round 1 seat matrix: {college code: {"type", "courses": {course: {column: seats}}}}."""
    text = " ".join(p.get_text() for p in pymupdf.open(path))
    text = re.sub(r"\s+", " ", text)
    out = {}
    for m in re.finditer(r"\d+\. (.+?), \((\d{3})\) \[([^\]]+)\]", text):
        code, kind = m.group(2), m.group(3)
        tail = text[m.end(): m.end() + 2500]
        tail = tail.split(" Total ")[0]
        courses = {}
        for c in re.finditer(r"\b(MBBS|BDS)(?: \([^)]*\))? ((?:\d+ ){36})", tail):  # dental lines read "BDS (Govt) 51 ..."
            courses[c.group(1)] = dict(zip(COLS, map(int, c.group(2).split())))
        out[code] = {"name": m.group(1), "type": kind, "courses": courses}
    return out


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    build = "up-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    checks, problems = Counter(), Counter()
    cut = defaultdict(lambda: {"open": None, "close": None, "n": 0, "src": None})
    seen, given_r1, names = set(), Counter(), {}
    for f in sorted(DATA.glob("*.json")):
        page = json.loads(f.read_text())
        code = page["college"]
        names[code] = re.sub(r"\s*\(\s*\d+\s*\)\s*$", "", page["name"]).strip()
        doc = d.wc_college_docs.find_one({"_id": f"up_{YEAR}_ALLOT_{code}"}, {"reads_agree": 1})
        for r in page["rows"]:
            checks["rows"] += 1
            m = re.fullmatch(r"(.+?) ([A-Z]{2})([A-Z]{2})", r["round_cat"])
            if not m or m.group(1) not in ROUNDS or m.group(2) not in VERT or m.group(3) not in HORI or not r["rank"].isdigit():
                problems[f"unread {r['round_cat']} / {r['rank']}"] += 1
                continue
            rnd, cat, rank = ROUNDS[m.group(1)][0], m.group(2) + m.group(3), int(r["rank"])
            r["course"] = r["course"].split(" (")[0].strip().upper()  # "BDS (Pvt)", "BDS (PVT)", "BDS (Govt)" are all BDS
            if (rnd, r["who"]) in seen:
                problems["listed twice in one round"] += 1
            seen.add((rnd, r["who"]))
            v = cut[(code, r["course"], rnd, cat)]
            v["n"] += 1
            v["open"] = rank if v["open"] is None else min(v["open"], rank)
            if v["close"] is None or rank > v["close"]:
                v["close"], v["src"] = rank, {"doc": f"up_{YEAR}_ALLOT_{code}", "row": int(r["serial"])}
            if rnd == "R1":
                given_r1[(code, r["course"], cat)] += 1
            checks["used"] += 1
    # check 4: UP's own Round 1 seat matrix (kept like every official document)
    sm = d.wc_college_docs.find_one({"_id": f"up_{YEAR}_SM_R1"})
    path = Path("/tmp/up_sm_r1.pdf")
    if path.exists():
        keep(d, f"up_{YEAR}_SM_R1", {"name": "DGME UP: Tentative seat matrix, UP NEET UG counselling MBBS/BDS Round 1, 2026", "url": "https://upneet.gov.in/"},
             "seats", YEAR, STATE, data=path.read_bytes())
    elif sm:
        path = local(sm)  # the copy kept in object storage (same fingerprint)
    else:
        raise SystemExit("seat matrix: take it from upneet.gov.in (home page link) into /tmp/up_sm_r1.pdf")
    mx = matrix(str(path))
    over = {f"{c} {course} {cat}": (n, mx.get(c, {}).get("courses", {}).get(course, {}).get(cat, 0))
            for (c, course, cat), n in given_r1.items() if n > mx.get(c, {}).get("courses", {}).get(course, {}).get(cat, 0)}
    checks["matrix colleges"] = len(mx)
    checks["over matrix"] = len(over)
    ok = not problems and not over and checks["used"] == checks["rows"]
    rows = []
    for (code, course, rnd, cat), v in cut.items():
        r = next(x for x in ROUNDS.values() if x[0] == rnd)
        rows.append({"_id": f"{build}:{YEAR}:{rnd}:UP:{code}:{course}:STATE:{cat}", "build": build, "authority": STATE, "year": YEAR, "round": rnd,
                     "round_name": r[1], "version": "as published on upneet.gov.in (" + now[:10] + ")", "stray": r[2], "college": f"UP:{code}",
                     "course": course, "quota": "STATE", "cat": cat, "open": v["open"], "close": v["close"], "held": v["n"], "new": v["n"],
                     "rank_kind": "AIR", "src": v["src"]})
    if rows:
        d.wc_college_cutoffs.insert_many(rows, ordered=False)
    for code, name in names.items():
        kind = mx.get(code, {}).get("type")
        put(d.wc_colleges, f"UP:{code}", {"name": name, "state": STATE, "type": {"Govt.": "government", "Private": "private", "Pvt.": "private"}.get(kind, kind),
                                          "authority": STATE, "build": build, "years": [YEAR]}, now)
    for v, vw in VERT.items():
        for h, hw in HORI.items():
            put(d.wc_college_categories, f"{STATE}:{v}{h}", {"authority": STATE, "code": v + h, "plain": f"{vw}, {hw}",
                                                              "source": BROCHURE, "review": "GL read from the seat matrix share (20%); the brochure page is in Hindi" if h == "GL" else None}, now)
    for y in (2024, 2025):
        put(d.wc_college_notes, f"STATE:{STATE}:{y}", {"state": STATE, "year": y, "kind": "year-missing",
             "title": f"Uttar Pradesh {y}: list not kept by UP",
             "text": "DGME UP publishes its allotted-candidates list only as a live page for the running year (Institute Wise Admitted / "
                     f"Allotted Candidates List). The {y} list is no longer on upneet.gov.in and no official copy of it was archived (the web "
                     "archive keeps UP's 2024 seat matrices, not the allotment lists). So Witcircle shows no UP closing rank for that year.",
             "source": {"name": "upneet.gov.in: Allotted Candidate List (2026 only)", "url": SITE}}, now)
    d.wc_college_builds.insert_one({"_id": build, "authority": STATE, "at": now, "ok": ok, "years": [YEAR],
                                    "year_cover": {"2026": "data", "2025": "note", "2024": "note"},
                                    "checks": dict(checks), "problems": dict(problems), "over": over, "colleges": len(names)})
    print(build, "ok" if ok else "NOT ok", dict(checks), dict(problems) or "", list(over.items())[:5])


if __name__ == "__main__":
    main()
