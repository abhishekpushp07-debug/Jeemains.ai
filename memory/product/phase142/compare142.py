"""Phase 142 Q-14201/Q-14202/JRN-14208: compare the Formula API with the witcards collection for EVERY JEE + NEET chapter.
Independent of the router: reads Mongo directly, asks the live API (http://localhost:8001) and checks
- completeness: every distinct formula (normalised) of the chapter's live cards is on the page (100%),
- accuracy: each item's title / gist / formula image equals its card's stored field (0 mismatches),
- safety: 0 hidden, retired (alias) or hide-listed cards, 0 duplicate formulas, facts <= 20 and none is a formula card,
- the chooser counts equal the page counts.  Run: python3 memory/product/phase142/compare142.py"""
import json
import re
import statistics
import sys
import urllib.request

from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
from features.content.service import chapter_index  # noqa: E402
from features.stories import hidelist  # noqa: E402

db = MongoClient("mongodb://localhost:27017")["test_database"]
API = "http://localhost:8001/api"
get = lambda p: json.loads(urllib.request.urlopen(API + p, timeout=30).read())  # noqa: E731
norm = lambda f: re.sub(r"\\[,;:!]|\s+|\\left|\\right", "", f or "")  # noqa: E731
holds = {}
for h in db.story_hide.find({}, {"_id": 0}):
    holds.setdefault(h["card_id"], []).append(h)


def held(c, exam):
    hh = hidelist.text_hash(str(c.get("title") or "").strip(), str(c.get("gist") or "").strip(), str(c.get("formula") or "").strip() or None)
    return any(hidelist.keep_out(e, hh) for e in holds.get(c["id"], []) if e["ring"].startswith(exam.lower() + "-"))


rep = {"chapters": 0, "formula_cards_expected": 0, "formula_shown": 0, "missing": [], "text_mismatch": [], "bad_cards": [], "dup": [],
       "facts_bad": [], "count_mismatch": [], "per_exam": {}}
counts = {e: get(f"/formula/chapters?exam={e}")["chapters"] for e in ("JEE", "NEET")}
for ch in chapter_index().values():
    if ch["exam"] not in ("JEE", "NEET"):
        continue
    q = {"links": ch["id"], "exams": ch["exam"]}
    allc = {c["id"]: c for c in db.witcards.find(q, {"_id": 0, "id": 1, "title": 1, "gist": 1, "formula": 1, "formula_svg": 1, "hidden": 1, "alias_of": 1, "not_in_neet": 1})}
    live = {i: c for i, c in allc.items() if not c.get("hidden") and "alias_of" not in c and not (ch["exam"] == "NEET" and c.get("not_in_neet")) and not held(c, ch["exam"])}
    want = {norm(c["formula"]) for c in live.values() if str(c.get("formula") or "").strip() and c.get("formula_svg")}
    page = get(f"/formula/chapter/{ch['id']}")
    items = [x for t in page["topics"] for x in t["items"]]
    rep["chapters"] += 1
    got = {}
    for x in items + page["facts"]:
        c = allc.get(x["id"])
        if not c or x["id"] not in live:
            rep["bad_cards"].append((ch["id"], x["id"]))
            continue
        if x["title"] != (c.get("title") or "") or x["gist"] != (c.get("gist") or "") or x.get("svg", None) != (c.get("formula_svg") or None if x in items else None):
            rep["text_mismatch"].append((ch["id"], x["id"]))
    for x in items:
        k = norm(allc[x["id"]]["formula"]) if x["id"] in allc else None
        if k in got:
            rep["dup"].append((ch["id"], x["id"], got[k]))
        got[k] = x["id"]
    miss = want - set(got)
    if miss:
        rep["missing"].append((ch["id"], len(miss)))
    for x in page["facts"]:
        if x["id"] in live and str(live[x["id"]].get("formula") or "").strip():
            rep["facts_bad"].append((ch["id"], x["id"]))
    if len(page["facts"]) > 20:
        rep["facts_bad"].append((ch["id"], "more than 20"))
    cc = counts[ch["exam"]].get(ch["id"])
    if (cc or {"formulas": 0, "facts": 0}) != {"formulas": len(items), "facts": len(page["facts"])}:
        rep["count_mismatch"].append((ch["id"], cc, len(items), len(page["facts"])))
    rep["formula_cards_expected"] += len(want)
    rep["formula_shown"] += len(set(got) & want)
    rep["per_exam"].setdefault(ch["exam"], []).append((len(items), ch["id"]))
out = {k: (v if not isinstance(v, list) else {"n": len(v), "first": v[:5]}) for k, v in rep.items() if k != "per_exam"}
out["completeness_pct"] = round(100 * rep["formula_shown"] / max(1, rep["formula_cards_expected"]), 3)
for e, xs in rep["per_exam"].items():
    n = [a for a, _ in xs]
    out[f"{e}_formulas_min_median_max"] = [min(n), statistics.median(n), max(n), max(xs)[1]]
    out[f"{e}_no_formula_chapters"] = sum(1 for a in n if a == 0)
print(json.dumps(out, indent=1))
