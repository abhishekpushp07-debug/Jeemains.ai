"""P118 content-integrity check after the 12:52 UTC accidental production-mode start (root, 27 Dec).

Expected vs actual for every content release in the preview DB. Read-only by default; --restore puts back any drifted
release value from the release file itself (the immutable record of what the release set). Never deletes.
    cd /app/backend && python3 /app/memory/product/phase118/integrity118.py [--restore]
"""
import gzip
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, "/app/backend")
from pymongo import MongoClient  # noqa: E402

from features.match.store import content_hash  # noqa: E402

import os  # noqa: E402
# INTEGRITY_MONGO / INTEGRITY_DB: run the same checks on another database (P118: a scratch mongod loaded from the Deploy bundles)
db = MongoClient(os.environ.get("INTEGRITY_MONGO", "mongodb://localhost:27017/"))[os.environ.get("INTEGRITY_DB", "test_database")]
REL = Path("/app/memory/product/phase110/releases")
RESTORE = "--restore" in sys.argv
CUT = "2026-12-27T12:50:00"
out: dict = {}


def get(d, path):
    for p in path.split("."):
        if isinstance(d, list):
            d = d[int(p)] if p.isdigit() and int(p) < len(d) else None
        elif isinstance(d, dict):
            d = d.get(p)
        else:
            return None
    return d


def key(col):
    return "id"


# 1. the four content releases: every fix value and every quarantine still in place
for name in ("r110-1", "p114-rf-jee", "p114-rf-jee-pic", "p115-rf-neet", "p124-bitsat", "p124-giveaway", "p124-followups"):
    r = json.loads((REL / f"{name}.json").read_text())
    ok = bad = skipped = 0
    drift = []
    for f in r["fixes"]:
        if "after" not in f or "+" in f["field"]:  # compound re-renders (formula_svg+glyphs+hash): checked through tex tests
            skipped += 1
            continue
        doc = db[f["col"]].find_one({key(f["col"]): f["id"]}, {"_id": 0, f["field"].split(".")[0]: 1})
        if doc is not None and get(doc, f["field"]) == f["after"]:
            ok += 1
        else:
            bad += 1
            drift.append(f)
    qok = qbad = 0
    qdrift = []
    for q in r["quarantine"]:
        d = db[q["col"]].find_one({"id": q["id"]}, {"_id": 0, "hidden": 1, "hidden_reason": 1, "wc": 1})
        if q["col"] == "witcards":
            good = bool(d and d.get("hidden") and str(d.get("hidden_reason", "")).startswith(("p11", "p12")))
        else:
            wc = (d or {}).get("wc") or {}
            good = bool(d) and wc.get("served") is False and bool(re.match(r"p1[12]\d\S* quarantine", str((wc.get("removed") or {}).get("reason") or "")))
        qok += good
        qbad += not good
        if not good:
            qdrift.append(q["id"])
    if RESTORE:
        for f in drift:
            db[f["col"]].update_one({"id": f["id"]}, {"$set": {f["field"]: f["after"]}})
    out[name] = {"fixes_expected": len(r["fixes"]) - skipped, "fixes_in_place": ok, "fixes_drifted": bad,
                 "compound_fixes_checked_by_tex_tests": skipped, "quarantine_expected": len(r["quarantine"]),
                 "quarantine_in_place": qok, "quarantine_drifted": qdrift, "held_not_applied": len(r["held"]),
                 "restored": len(drift) if RESTORE else 0}

# 1c. P124 card slips: each NCERT fix still in place
if (REL / "p124-cardslips.json").exists():
    ed = json.loads((REL / "p124-cardslips.json").read_text())["edits"]
    ok = sum(1 for e in ed if (db["witcards"].find_one({"id": e["id"]}, {"_id": 0, e["field"]: 1}) or {}).get(e["field"]) == e["after"])
    out["p124-cardslips"] = {"edits_expected": len(ed), "edits_in_place": ok, "edits_drifted": len(ed) - ok}
# 1b. P124 neet-rf-gap: every new question of the release served + verified; every p124 quarantine kept unserved (never deleted)
if (REL / "p124-neet-rf-gap.json").exists():
    on = json.loads((REL / "p124-neet-rf-gap.json").read_text())["on"]
    live = db["content_cards"].count_documents({"id": {"$in": on}, "wc.served": True, "verified": 1})
    qn = db["content_cards"].count_documents({"wc.source": "p124-witcards", "wc.removed.reason": {"$regex": "^p124 quarantine"}})
    qserved = db["content_cards"].count_documents({"wc.source": "p124-witcards", "wc.removed.reason": {"$regex": "^p124 quarantine"}, "wc.served": True})
    out["p124-neet-rf-gap"] = {"on_expected": len(on), "on_in_place": live, "on_drifted": len(on) - live, "quarantine_kept": qn, "quarantine_served": qserved}


# 2. the 478 added (437 visible) and 116 changed Wit Cards of r110-1
dv = json.loads((REL / "r110-1.diff_vs_published.json").read_text())["witcards"]
added, changed = dv["added"], dv["changed"]
vis = {d["id"] for d in db.witcards.find({"id": {"$in": added + changed}, "hidden": {"$ne": True}}, {"id": 1})}
have = {d["id"] for d in db.witcards.find({"id": {"$in": added + changed}}, {"id": 1})}
out["witcards_r110_diff"] = {"added_expected": len(added), "added_present": len(set(added) & have), "added_visible_expected": 437,
                             "added_visible": len(set(added) & vis), "changed_expected": len(changed), "changed_present_visible": len(set(changed) & vis)}

# 3. the 11 P116 typesetting fixes (8 tex116 + 3 _{in}) and the 6 r110-1 rendered formulas
from features.witcards.engine.tex116 import EDITS, RESTORE118  # noqa: E402
final = {i: b for i, (a, b) in {**EDITS, **RESTORE118}.items()}
ins = ["wc-phy12-mcam-v3-153", "wc-phy11-mpof-v3-176", "wc-phy11-mpof-v3-184"]
tex_ok = sum(1 for i, b in final.items() if b in (db.witcards.find_one({"id": i}, {"formula": 1}) or {}).get("formula", ""))
in_ok = sum(1 for i in ins if r"_{\mathrm{in}}" in (db.witcards.find_one({"id": i}, {"formula": 1}) or {}).get("formula", ""))
r1 = json.loads((REL / "r110-1.json").read_text())
six = [f["id"] for f in r1["fixes"] if f["field"] == "formula_svg+glyphs+hash"]
six_ok = sum(1 for i in six if (db.witcards.find_one({"id": i}, {"formula_svg": 1}) or {}).get("formula_svg"))
out["typesetting"] = {"tex116_expected": len(final), "tex116_in_place": tex_ok, "in_subscripts_expected": 3, "in_subscripts_in_place": in_ok,
                      "r110_rendered_formulas_expected": len(six), "r110_rendered_formulas_with_svg": six_ok,
                      "live_raw_in_subscripts": db.witcards.count_documents({"hidden": {"$ne": True}, "formula": {"$regex": r"_\{in\}"}})}

# 4. Match P113 + reserve pass
JEE_CH = {"chapter_id": {"$regex": "^jee-"}}
_rp = Path("/app/memory/product/phase134/repack134.json")
_repack = {r["chapter_id"]: r for r in [json.loads(_rp.read_text())]} if _rp.exists() else {}  # P134: NEET's own Match content has its own section below
st = Counter(x["status"] for x in db.match_v1_sets.find(JEE_CH, {"status": 1}))
eq = neq = 0
neq_ids = []
for c in db.match_v1_chapters.find(JEE_CH, {"_id": 0, "chapter_id": 1, "content_hash": 1}):
    p = db.match_v1_packs.find_one({"chapter_id": c["chapter_id"], "created_at": {"$lt": CUT}}, {"_id": 0, "content_hash": 1}, sort=[("created_at", -1)])
    rp = _repack.get(c["chapter_id"])  # P134 follow-up: one documented re-pack (stale hash after P110's fact-id rename)
    if rp and p and p["content_hash"] == rp["old_hash"] and c["content_hash"] == rp["new_hash"]:
        eq += 1
    elif p and p["content_hash"] == c["content_hash"]:
        eq += 1
    else:
        neq += 1
        neq_ids.append(c["chapter_id"])
live_hash_ok = sum(1 for c in db.match_v1_chapters.find(JEE_CH, {"_id": 0, "chapter_id": 1, "content_hash": 1})
                   if content_hash(list(db.match_v1_sets.find({"chapter_id": c["chapter_id"], "status": "published"}, {"_id": 0}))) == c["content_hash"])
rx = re.compile(r"^(md|m3|mq|mf)-[A-Za-z0-9-]+\.[A-Za-z0-9]+$")
malformed = sum(1 for x in db.match_v1_sets.find({"status": "published"}, {"_id": 0, "fact_pool.fact_id": 1}) for f in x["fact_pool"] if not rx.match(f["fact_id"]))
out["match"] = {"published_expected": 4088, "published": st.get("published", 0), "quarantined_expected": 183, "quarantined": st.get("quarantined", 0),
                "retired_expected": 171, "retired": st.get("retired", 0), "chapters": eq + neq, "chapter_hash_equals_last_pre_12_50_pack": eq,
                "chapters_not_equal": neq_ids, "chapter_hash_equals_its_live_sets": live_hash_ok, "malformed_fact_ids": malformed}
NEET_CH = {"chapter_id": {"$regex": "^neet-"}}
_rel134 = json.loads(Path("/app/memory/product/phase134/work/release.json").read_text())
_p134b = Path("/app/memory/product/phase134b/work/release.json")  # P134b writer release (mf-neetw-…), on top of P134's
_rel134b = json.loads(_p134b.read_text()) if _p134b.exists() else {"published": [], "quarantined": []}
_p139r4 = Path("/app/memory/product/phase139/work/r4/release.json")  # P139 round 4: a pending release (published after hand review)
_rel139r4 = json.loads(_p139r4.read_text()) if _p139r4.exists() else {"published": [], "quarantined": [], "pending": []}
# P139 round 5 (Physics reuse + writing) and the Chemistry JEE->NEET reuse: the same pending -> published records
for _r in ("r5", "chemreuse", "p143"):
    _p = Path(f"/app/memory/product/phase139/work/{_r}/release.json")
    _x = json.loads(_p.read_text()) if _p.exists() else {}
    for _k in ("published", "quarantined", "pending"):
        _rel139r4[_k] = list(_rel139r4.get(_k, [])) + list(_x.get(_k, []))
_rel134b = {"published": _rel134b["published"] + _rel139r4.get("published", []), "quarantined": _rel134b["quarantined"] + _rel139r4.get("quarantined", [])}
_pub = sorted(set(_rel134["published"]) | set(_rel134b["published"]))
sn = Counter(x["status"] for x in db.match_v1_sets.find(NEET_CH, {"status": 1}))
out["p134-neet-match"] = {"published_expected": len(_pub), "published": sn.get("published", 0),
                          "on_drifted": db.match_v1_sets.count_documents({"set_id": {"$in": _pub}, "status": {"$ne": "published"}}),
                          "quarantined_expected": len(set(_rel134["quarantined"]) | set(_rel134b["quarantined"])), "quarantined": sn.get("quarantined", 0),
                          "pending_expected": len(_rel139r4.get("pending", [])), "pending": sn.get("pending", 0),
                          "chapters": db.match_v1_chapters.count_documents(NEET_CH),
                          "chapter_hash_equals_its_live_sets": sum(1 for c in db.match_v1_chapters.find(NEET_CH, {"_id": 0}) if content_hash(
                              list(db.match_v1_sets.find({"chapter_id": c["chapter_id"], "status": "published"}, {"_id": 0}))) == c["content_hash"]),
                          "portal_neet": bool((db.match_flags.find_one({"flag": "portal"}) or {}).get("NEET", False))}

# 5. NEET state data (files, never in the DB) and the stories
ns = Path("/app/backend/data/rank/neet_state")
idx = json.loads((ns / "index.json").read_text())
on = sorted(s.get("code") for s in (idx.get("states") or []) if s.get("published") or s.get("on"))
out["neet_state"] = {"files": sorted(p.name for p in ns.iterdir()), "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(ns.iterdir())},
                     "states_on": on, "touched_by_the_incident": "no (files on disk; the incident wrote only the DB)"}
latest = {}
for d in db.story_rings.find({}, {"_id": 0, "id": 1, "version": 1, "slides": 1}):
    if d["id"] not in latest or d["version"] > latest[d["id"]]["version"]:
        latest[d["id"]] = d
slides = sum(len(d["slides"]) for d in latest.values())
out["stories"] = {"rings": len(latest), "slides_served": slides}
print(json.dumps(out, indent=1, default=str))
