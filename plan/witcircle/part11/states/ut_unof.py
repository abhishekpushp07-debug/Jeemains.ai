"""Chandigarh and Dadra & Nagar Haveli and Daman & Diu 2024, unofficial copy (owner's rule of 14 Dec 2026: aggregator copies
only for a state whose official lists are found nowhere); 2025 and 2026 noted missing with where they were looked for.

Chandigarh: GMCH-32's own "Selected candidate list MBBS" (gmch.gov.in, educational/list-of-students-admitted-merit-wise-
category-wiseug-pg) stops at 2023; its 2025 / 2026 admission pages carry merit lists, schedules and seat matrices only, and
the Internet Archive holds no later selected list. DNH&DD: NAMO MERI's lists (namomeriadmission.in) sit behind a CAPTCHA
(never got round); no 2024 / 2025 list archived.
Source: neetugguidance.in (Career World, Kota) "Cutoff" pages (ngg.py: kept, read twice, the reads agree): the UT-quota
table for 2024 (closing NEET rank + marks per category). A cell printed "-" or empty is no cutoff. NTA gives no 2024
rank-to-marks curve: the check is that a larger rank never carries more marks within the table.
Writes wc_college_cutoffs (build "<st>-<time>", source "unofficial"), wc_colleges, wc_college_categories, wc_college_notes
(2024 "year-unofficial", 2025 / 2026 "year-missing"), wc_college_builds. Nothing is deleted.

Run: python3 ut_unof.py ch|dn [dry]
"""
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db  # noqa: E402
from rules import put  # noqa: E402

DATA = Path(__file__).parent / "data"
NGG = "https://neetugguidance.in/state-institute.php?colser_id=7&coldesc_id={}"
CFG = {
    "ch": {"state": "Chandigarh", "n": 7, "title": r"State Quota Cutoff 2024", "college": "CH:GMCH32",
           "name": "Government Medical College and Hospital, Sector 32, Chandigarh",
           "missing": {y: ("GMCH-32's selected-candidate lists stop at MBBS 2023 (gmch.gov.in, list of students admitted "
                           f"merit-wise category-wise); its {y} admission page carries merit lists, schedules and seat matrices "
                           "only, and the Internet Archive holds no later list. No copy with closing ranks was found.",
                           "https://gmch.gov.in/educational/list-of-students-admitted-merit-wise-category-wiseug-pg")
                       for y in (2025, 2026)}},
    "dn": {"state": "Dadra and Nagar Haveli and Daman and Diu", "n": 9, "title": r"State Quota 85% Cutoff 2024",
           "college": "DN:NAMOMERI", "name": "NAMO Medical Education & Research Institute, Silvassa",
           "missing": {2025: ("NAMO MERI's 2025 lists are not on namomeriadmission.in now and were not archived; no copy with "
                              "closing ranks was found.", "https://namomeriadmission.in/"),
                       2026: ("namomeriadmission.in lists every 2026 round, but each list page is behind a CAPTCHA image, which "
                              "Witcircle never gets round; no copy with closing ranks was found.", "https://namomeriadmission.in/")}},
}


def cells(st):
    c = CFG[st]
    j = json.loads((DATA / "ngg" / f"{c['n']}.json").read_text())
    assert j["reads_agree"], "the page's two reads differ"
    for t in j["tables"]:
        rows = t["rows"]
        heads = [r for r in rows if r and r[0] == "College Name"]
        if re.search(c["title"], t["title"] + " " + " ".join(rows[0])) and heads:
            cats = heads[0][1:]
            data = rows[rows.index(heads[0]) + 2:]
            assert len(data) == 1, data
            out = []
            for k, cat in enumerate(cats):
                rank, marks = data[0][1 + 2 * k], data[0][2 + 2 * k]
                if rank.strip() in ("", "-"):
                    continue
                m = re.fullmatch(r"(\d+)(?:\((R\d)\))?", rank.strip())
                out.append((cat, int(m.group(1)), int(marks), m.group(2) or "ALL") if m and marks.isdigit() else (cat, rank, marks, None))
            return out, data[0][0]
    raise SystemExit("table not found")


def main():
    st = sys.argv[1]
    dry = "dry" in sys.argv[2:]
    c = CFG[st]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    build = f"{st}-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    got, printed_name = cells(st)
    problems = Counter()
    use = [g for g in got if g[3]]
    for g in got:
        if not g[3]:
            problems[f"cell not a rank / marks: {g}"] += 1
    s = sorted(use, key=lambda g: g[1])
    if any(b[2] > a[2] for a, b in zip(s, s[1:])):
        problems["a larger rank carries more marks"] += 1
    print(build, printed_name, use, dict(problems))
    if dry:
        return
    page = NGG.format(c["n"])
    via = f"neetugguidance.in (Career World, Kota): {c['state']} Cutoff page"
    out = [{"_id": f"{build}:2024:{rnd}:{c['college']}:MBBS:STATE:{cat}", "build": build, "authority": c["state"], "year": 2024,
            "round": rnd, "round_name": "Last closing rank, all rounds" if rnd == "ALL" else f"Round {rnd[1:]}",
            "version": "unofficial copy (aggregator)", "stray": False, "college": c["college"], "course": "MBBS", "quota": "STATE",
            "cat": cat, "open": None, "close": rank, "score": marks, "held": None, "new": None, "rank_kind": "AIR",
            "source": "unofficial", "via": via, "src": {"doc": f"ngg_cut_{c['n']}", "year": 2024, "cat": cat}}
           for cat, rank, marks, rnd in use]
    if out:
        d.wc_college_cutoffs.insert_many(out, ordered=False)
    put(d.wc_colleges, c["college"], {"name": c["name"], "state": c["state"], "authority": c["state"], "build": build, "years": [2024],
                                      "type": "government", "courses": ["MBBS"]}, now)
    for cat, *_ in use:
        put(d.wc_college_categories, f"{c['state']}:{cat}", {"authority": c["state"], "code": cat, "unofficial": True,
             "plain": f"{cat} (the aggregator's column)", "source": {"name": via, "url": page}}, now)
    put(d.wc_college_notes, f"STATE:{c['state']}:2024", {"state": c["state"], "year": 2024, "kind": "year-unofficial",
         "title": f"{c['state']} 2024: unofficial copy",
         "text": f"No official 2024 list with closing ranks was found for {c['name']}. Witcircle shows the UT-quota MBBS closing "
                 "NEET rank and marks per category for 2024 from an aggregator's copy (last round only, no opening ranks; a "
                 "category the aggregator leaves blank is not shown). Marked unofficial everywhere it is shown.",
         "source": {"name": via, "url": page}}, now)
    for y, (why, url) in c["missing"].items():
        put(d.wc_college_notes, f"STATE:{c['state']}:{y}", {"state": c["state"], "year": y, "kind": "year-missing",
             "title": f"{c['state']} {y}: lists not found", "text": why, "source": {"name": c["state"] + " counselling", "url": url}}, now)
    ok = bool(out) and not problems
    d.wc_college_builds.insert_one({"_id": build, "authority": c["state"], "at": now, "ok": ok, "years": [2024], "gaps": [],
                                    "sources": {"2024": "unofficial"}, "checks": {"cells used": len(out)},
                                    "problems": dict(problems), "colleges": 1})
    print(build, "ok" if ok else "NOT ok", len(out), "rows")


if __name__ == "__main__":
    main()
