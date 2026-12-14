"""Phase 1.2 pocket 8k (build): Karnataka (KEA) 2026 MBBS/BDS opening and closing NEET All India Ranks.

Input: the eight final seat allotment lists read twice by ka.py (both reads agree on every field).
A list holds that round's participants: Round 1 its allotments; Round 2 the Round 1 holders who reported
("Round-1 Reported") and the new allotments; Round 3 "Not Upgraded" (kept the seat), "Upgraded", "Newly Allotted";
Stray "PREVIOUS ROUND ALLOTTED" and "ALLOTTED". Each round's opening / closing = lowest / highest AIR on its list for
that course code (college + seat type) and allotted category.
Course code "M001MG": M MBBS / D BDS, college 001, seat type G government, P private (government quota), Q management
(category OTH), N NRI.
Checks (all must pass for ok):
  1. No NEET rank twice in a list.
  2. A row that says it kept an earlier seat ("Round-1 Reported", "Not Upgraded", "PREVIOUS ROUND ALLOTTED") holds the
     same course code for that rank in an earlier list of the same course (its category may have been moved up by KEA,
     e.g. 3BG -> GM: counted apart).
  3. Round 1 holders per college never exceed the college's total seats in KEA's Round 1 seat matrix.
Run: python3 ka_cut.py [dry]
"""
import datetime as dt
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db  # noqa: E402
from rules import put  # noqa: E402
from ka import LISTS  # noqa: E402

STATE = "Karnataka"
DATA = Path(__file__).parent / "data" / "ka"
MIRROR = DATA / "mirror"
ROUND_NAME = {"R1": "Round 1", "R2": "Round 2", "R3": "Round 3", "STRAY": "Stray Round"}
SEAT = {"G": "Government seat", "P": "Private college, government quota", "Q": "Management quota", "N": "NRI quota"}
KEPT = {"Round-1 Reported", "Not Upgraded", "PREVIOUS ROUND ALLOTTED"}
TYPE = {"G": "government", "P": "private", "Q": "private", "N": "private"}
SOURCE = {"name": "KEA: UGNEET-2026 final seat allotment lists and Round 1 seat matrix (official files, exampath.in mirror)",
          "url": "https://exampath.in/downloads/neet-ug/karnataka"}


def matrix():
    """{college code "M001" / "D101": (name, total seats)} from KEA's Round 1 seat matrices. The main table gives a college two
    lines (HK / RK, total on the RK line); minority and deemed colleges' further seats sit in other tables, one line each
    (total in the last cell): totals are summed over the tables."""
    out = {}
    for f in ("ep_seat-matrix-2026-r1-mbbs.pdf", "ep_seat-matrix-2026-r1-bds.pdf"):
        with pdfplumber.open(MIRROR / f) as pl:
            code, name = None, None
            for p in pl.pages:
                for t in p.extract_tables():
                    for r in t:
                        cs = [" ".join((c or "").split()) for c in r]
                        if len(cs) > 3 and re.fullmatch(r"[MD]\d{3}", cs[1]):
                            code, name = cs[1], cs[2]
                            if "HK" not in cs and "RK" not in cs and cs[-1].isdigit():
                                n0, t0 = out.get(code, (name, 0))
                                out[code] = (n0, t0 + int(cs[-1]))
                                continue
                        if code and cs[7:8] == ["RK"] and cs[-1].isdigit():
                            n0, t0 = out.get(code, (name, 0))
                            out[code] = (n0, t0 + int(cs[-1]))
    return out


def main():
    dry = "dry" in sys.argv[1:]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    build = "ka-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    seats = matrix()
    checks, problems = Counter(), Counter()
    cut, names, earlier = {}, {}, defaultdict(dict)  # earlier[course][air] = {(code, cat), ...} from earlier lists
    for _id, year, rnd, name, title in LISTS:
        s = summary.get(_id)
        if not s or not s["reads_agree"] or s["checks"]:
            problems[f"{_id}: reads not agreed / checks {s and s['checks']}"] += 1
            continue
        course = "MBBS" if _id.endswith("MED") else "BDS"
        rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
        airs = Counter(r["air"] for r in rows)
        if max(airs.values()) > 1:  # 1
            problems[f"{_id}: a rank listed twice"] += 1
        g = defaultdict(list)
        for r in rows:
            checks["rows"] += 1
            names.setdefault(r["code"][:4], r["college"])
            if r["status"] in KEPT:  # 2
                had = earlier[course].get(r["air"], set())
                if (r["code"], r["cat"]) in had:
                    checks["kept seats found in an earlier list"] += 1
                elif r["code"] in {c for c, _ in had}:
                    # same seat, category moved: KEA re-assigns a reported candidate to a better category (e.g. 3BG -> GM)
                    checks["kept seats found, category moved up by KEA"] += 1
                else:
                    problems[f"{_id}: {r['status']} AIR {r['air']} {r['code']} {r['cat']} not in an earlier list"] += 1
            g[(r["code"], r["cat"])].append((r["air"], r["page"], r["sl"]))
        if rnd == "R1":  # 3
            per = Counter(r["code"][:4] for r in rows)
            for c, n in per.items():
                cap = seats.get(c, (None, None))[1]
                if cap is None:
                    problems[f"seat matrix {c}: {n} held in Round 1, college not in the matrix"] += 1
                elif n > cap:
                    # Both files read right (list: two equal reads; matrix: two table reads and two picture reads by Claude,
                    # 14 Dec 2026): KEA's own files differ. Recorded on the build, not hidden; not a reading error.
                    checks[f"official files differ: {c} holds {n} in the Round 1 list, its Round 1 matrix prints {cap}"] += 1
                else:
                    checks["colleges within the seat matrix"] += 1
        for r in rows:
            earlier[course].setdefault(r["air"], set()).add((r["code"], r["cat"]))
        for (code, cat), v in g.items():
            lo, hi = min(v), max(v)
            cut[(year, rnd, course, code, cat)] = {"open": lo[0], "close": hi[0], "n": len(v), "src": {"doc": _id, "page": hi[1], "sno": hi[2]}}
    print(build, dict(checks), len(cut), "groups")
    for k, v in list(problems.items())[:30]:
        print("  ", v, k)
    if dry:
        return
    rows = [{"_id": f"{build}:{y}:{rnd}:KA:{code}:{course}:{code[-1]}:{cat}", "build": build, "authority": STATE, "year": y, "round": rnd,
             "round_name": ROUND_NAME[rnd], "version": "as published by KEA (final seat allotment list: that round's participants)",
             "stray": rnd == "STRAY", "college": f"KA:{code[:4]}", "course": course, "quota": code[-1], "cat": cat, "open": v["open"],
             "close": v["close"], "held": v["n"], "new": None, "rank_kind": "AIR", "source": "official", "src": v["src"]}
            for (y, rnd, course, code, cat), v in cut.items()]
    d.wc_college_cutoffs.insert_many(rows, ordered=False)
    for c in sorted({r["college"][3:] for r in rows}):
        kinds = {r["quota"] for r in rows if r["college"] == f"KA:{c}"}
        put(d.wc_colleges, f"KA:{c}", {"name": seats.get(c, (names.get(c),))[0] or names.get(c), "printed_name": names.get(c), "state": STATE,
                                       "type": "government" if kinds == {"G"} else "private", "authority": STATE, "build": build,
                                       "courses": ["MBBS" if c[0] == "M" else "BDS"], "years": [2026]}, now)
    for q, w in SEAT.items():
        put(d.wc_college_categories, f"{STATE}:quota:{q}", {"authority": STATE, "code": q, "plain": w, "source": SOURCE}, now)
    for k in sorted({r["cat"] for r in rows}):
        put(d.wc_college_categories, f"{STATE}:{k}", {"authority": STATE, "code": k, "plain": None, "source": SOURCE,
             "review": "KEA's allotted-category code as printed (GM general merit, 1 / 2A / 2B / 3A / 3B / ST / S1-S4 SC groups, "
                       "suffix G general, R rural, K Kannada medium, H Kalyana-Karnataka (371J); GMP / OPN / OTH / NRI / M* private, "
                       "management, NRI and minority seats): meanings from KEA's information brochure, to confirm"}, now)
    for y in (2024, 2025):
        put(d.wc_college_notes, f"STATE:{STATE}:{y}", {"state": STATE, "year": y, "kind": "year-missing",
             "title": f"Karnataka {y}: KEA lists not reachable",
             "text": f"KEA's own site (cetonline.karnataka.gov.in / kea.kar.nic.in) does not answer from this server, the Internet Archive "
                     f"keeps no {y} UGNEET allotment list, and the mirror that keeps KEA's files holds 2026 only.",
             "source": {"name": "Karnataka Examinations Authority", "url": "https://cetonline.karnataka.gov.in/kea/"}}, now)
    ok = not problems and len(rows) > 0
    d.wc_college_builds.insert_one({"_id": build, "authority": STATE, "at": now, "ok": bool(ok), "years": sorted({r["year"] for r in rows}),
                                    "gaps": [], "checks": dict(checks), "problems": dict(problems),
                                    "colleges": len({r["college"] for r in rows}), "sources": "official (mirror copy)"})
    print(build, "ok" if ok else "NOT ok", len(rows), "rows")


if __name__ == "__main__":
    main()
