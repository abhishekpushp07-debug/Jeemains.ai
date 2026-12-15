"""Phase 1.2 pocket 6b (build): Uttar Pradesh 2024-2026 in one build. 2026 = UP's own lists (the rows of the newest
checked build from up_cut.py, copied unchanged); 2024 and 2025 = the unofficial aggregator copy (up_ngg.py: 2025 HTML,
up_ngg24.py: 2024 PDF), every such row marked source "unofficial" with the page it came from.

Checks before a row is used:
  1. both reads of the page / PDF agreed;
  2. the college is one of UP's own codes (matched by place and name words; data/up/ngg_map.json lists every match);
  3. 2025: the printed NEET score fits NTA's own rank-to-marks points for 2025 (wc_rank_estimate; within 2 marks of its
     band): a row that does not is held out as an aggregator slip and listed under problems;
  4. 2024 (NTA gives no 2024 curve): across the year, a larger AIR never has a score more than 1 mark higher; rows that
     break it are held out.
Writes wc_college_cutoffs (build "up-<time>"), wc_college_categories (aggregator columns), wc_college_notes (2024 and
2025 now say which copy is used; the note's earlier text stays in its history), wc_college_docs (the 2024 PDF kept),
wc_college_builds. Nothing is deleted.

Run: python3 up_unof.py [dry]
"""
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, "/app/backend")
from docs import db  # noqa: E402
from ngg import keep_page  # noqa: E402
from publish import marks_for  # noqa: E402
from rules import put  # noqa: E402
import up_ngg  # noqa: E402

STATE = "Uttar Pradesh"
DATA = Path(__file__).parent / "data"
VIA = "neetugguidance.in (Career World, Kota): Uttar Pradesh Cutoff page"
PAGE = "https://neetugguidance.in/state-institute.php?colser_id=7&coldesc_id=35"
PDF24 = "https://neetugguidance.in/upload_store/668975U.P.%20Cutoff%202024.pdf"
CAT_WORDS = {"UR": "Unreserved", "OBC": "OBC", "EWS": "EWS", "SC": "SC", "ST": "ST"}


def fits_nta(year, air, score):
    m = marks_for(year, air)
    if not m or score is None:
        return True
    lo, hi = min(m["low"], m["high"]), max(m["low"], m["high"])
    return lo - 2 <= score <= hi + 2


def rows_2024(match):
    t = json.loads((DATA / "up" / "ngg24.json").read_text())
    assert t["reads_agree"] and not t["odd"], "2024 reads differ or odd cells"
    out, mapping = [], {}
    for r in t["rows"]:
        kind = "government" if r["mode"] == "gov" else "private"
        minority = None if kind == "government" else r["mode"] == "min"
        if r["name"] not in mapping:
            mapping[r["name"]] = match(r["name"], kind, minority)
        cat = r["cat"]
        if cat == "MIN":
            cat = "JM" if "jain" in r["name"].lower() else "MM"
        elif r["girls"]:
            cat += "-G"
        out.append({"name": r["name"], "college": mapping[r["name"]][0], "kind": kind, "cat": cat, "round": r["round"],
                    "close": r["close"], "score": r["score"], "src": {"page_row": r["sno"], "mode": r["mode"],
                                                                      **({"page": r["page"]} if r.get("page") else {})}})
    return out, mapping


def held_2024(rows):
    """Rows whose score is more than 1 mark above a smaller AIR's score elsewhere in the year (one of the two is a slip):
    the one further from its neighbours is held out."""
    pts = sorted((r["close"], r["score"], i) for i, r in enumerate(rows) if r["score"] is not None)
    bad = set()
    for k in range(1, len(pts) - 1):
        a, b, c = pts[k - 1], pts[k], pts[k + 1]
        if b[1] > a[1] + 1 and b[1] > c[1] + 1 or b[1] < c[1] - 1 and b[1] < a[1] - 1:
            bad.add(b[2])
    return bad


def main():
    dry = "dry" in sys.argv[1:]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    build = "up-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    old = d.wc_college_builds.find_one({"authority": STATE, "ok": True}, sort=[("at", -1)])
    colleges = {c["_id"][3:]: (c["name"], c.get("type")) for c in d.wc_colleges.find({"authority": STATE})}
    match = up_ngg.matcher(colleges)
    page = json.loads((DATA / "ngg" / "35.json").read_text())
    assert page["reads_agree"], "2025 page reads differ"
    r25, p25, map25 = up_ngg.rows_2025(page, match)
    r24, map24 = rows_2024(match)
    checks, problems = Counter(), Counter()
    unmatched = sorted({k for k, v in {**map25, **map24}.items() if not v[0]})
    (DATA / "up" / "ngg_map.json").write_text(json.dumps({"2025": map25, "2024": map24}, indent=1, ensure_ascii=False))
    for p in p25:
        problems[f"2025 page: {p}"] += 1
    use = []
    for year, rows in ((2025, r25), (2024, r24)):
        hold = held_2024(rows) if year == 2024 else {i for i, r in enumerate(rows) if not fits_nta(2025, r["close"], r["score"])}
        for i, r in enumerate(rows):
            checks[f"{year} rows"] += 1
            if not r["college"]:
                problems[f"{year} college not matched: {r['name'][:60]}"] += 1
                continue
            if i in hold:
                checks[f"{year} held out (score does not fit)"] += 1
                problems[f"{year} held out: {r['name'][:40]} {r['cat']} {r['round']} {r['close']}/{r['score']}"] += 1
                continue
            use.append((year, r))
    # one value per (year, round, college, cat): the page prints each once; a repeat would be a reading fault
    keys = Counter((y, r["round"], r["college"], r["cat"]) for y, r in use)
    for k, n in keys.items():
        if n > 1:
            problems[f"twice: {k}"] += 1
    checks["unofficial rows used"] = len(use)
    held_out = sum(v for k, v in checks.items() if "held out" in k)
    print(build, dict(checks), "unmatched", unmatched)
    for k, v in list(problems.items())[:30]:
        print("  ", v, k)
    if dry:
        return
    ok = not [k for k in problems if not k.startswith(("2024 held out", "2025 held out"))] and held_out <= 10
    if not dry:
        keep_page(d, "ngg_up_2024_pdf", PDF24, (DATA / "up" / "unofficial" / "up_cutoff_2024_neetugguidance.pdf").read_bytes(), STATE,
                  kind="unofficial_pdf", mime="application/pdf", ext="pdf")
    out = []
    # 2026, UP's own lists, unchanged (only the official rows: the latest ok build may itself be one of these builds)
    for r in d.wc_college_cutoffs.find({"build": old["_id"], "source": {"$ne": "unofficial"}}):
        r["_id"] = build + r["_id"][len(old["_id"]):]
        r["build"] = build
        r["source"] = "official"
        out.append(r)
    checks["2026 official rows copied"] = len(out)
    for year, r in use:
        out.append({"_id": f"{build}:{year}:{r['round']}:UP:{r['college']}:MBBS:STATE:{r['cat']}", "build": build, "authority": STATE,
                    "year": year, "round": r["round"], "round_name": up_ngg.ROUND_NAME[r["round"]],
                    "version": "unofficial copy (aggregator)", "stray": r["round"] in ("STRAY", "SPECIAL_STRAY"),
                    "college": f"UP:{r['college']}", "course": "MBBS", "quota": "STATE", "cat": r["cat"], "open": None,
                    "close": r["close"], "score": r["score"], "held": None, "new": None, "rank_kind": "AIR", "source": "unofficial",
                    "via": VIA, "src": {"doc": "ngg_cut_35" if year == 2025 else "ngg_up_2024_pdf", **r["src"]}})
    d.wc_college_cutoffs.insert_many(out, ordered=False)
    for c, w in CAT_WORDS.items():
        for g in ("", "-G"):
            put(d.wc_college_categories, f"{STATE}:{c}{g}", {"authority": STATE, "code": c + g, "source": {"name": VIA, "url": PAGE},
                                                            "plain": f"{w}{', girls seats' if g else ''} (aggregator's column; UP's own sub-quota codes not printed)",
                                                            "unofficial": True}, now)
    for c, w in (("OPEN", "Private college, open seats (all categories, UROP)"), ("MM", "Muslim minority seats"), ("JM", "Jain minority seats")):
        put(d.wc_college_categories, f"{STATE}:{c}", {"authority": STATE, "code": c, "plain": w, "source": {"name": VIA, "url": PAGE},
                                                     "unofficial": True}, now)
    for y, src in ((2024, {"name": VIA + " (PDF of the page, 2024)", "url": PDF24}), (2025, {"name": VIA, "url": PAGE})):
        put(d.wc_college_notes, f"STATE:{STATE}:{y}", {"state": STATE, "year": y, "kind": "year-unofficial",
             "title": f"Uttar Pradesh {y}: unofficial copy",
             "text": f"DGME UP keeps its allotted-candidates list only for the running year, and no official copy of the {y} list was "
                     "archived. Witcircle shows UP's MBBS state-quota closing ranks for that year from an aggregator's copy "
                     "(closing All India Rank and score per college, category and round as the aggregator prints them; no BDS, no "
                     "opening ranks). Marked unofficial everywhere it is shown.", "source": src}, now)
    ok = ok and len(out) > checks["2026 official rows copied"]
    d.wc_college_builds.insert_one({"_id": build, "authority": STATE, "at": now, "ok": ok, "years": [2024, 2025, 2026],
                                    "year_cover": {"2026": "data", "2025": "unofficial", "2024": "unofficial"},
                                    "sources": {"2026": "official", "2025": "unofficial", "2024": "unofficial"},
                                    "checks": dict(checks), "problems": dict(problems), "colleges": len({r["college"] for r in out}),
                                    "after": old["_id"]})
    print(build, "ok" if ok else "NOT ok", len(out), "rows")


if __name__ == "__main__":
    main()
