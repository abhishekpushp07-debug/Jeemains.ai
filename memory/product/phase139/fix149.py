"""Phase 139: root's review iteration_149 fixes ($0, no model calls). Run once: python3 /app/memory/product/phase139/fix149.py
1. reviewed sibling pairs (match_conflicts, sources p134b:sibling, so w10 keeps them) for tiles that also fit a live sibling anchor:
   Lenticels / Woody stems (root) + the true pairs of the chapter-wide two-fit re-run (36 lexical hits, 7 real; rest = shared generic words)
2. live sets from not_in_neet cards -> quarantined "outside NMC NEET 2026 syllabus"
3. a set whose card is Beyond NCERT / NEET PYQ / pre-2023 is always tagged (no card in the pool has an ncert_review note proving the
   current NCERT, so no provenance changes); apae-v3-126 (methanol metabolism beyond NCERT 7.4) tagged by hand
4. e-v3-086: drop "Beats thermal plants: 40%" (muddled; fuel cells are ~70 %) -> under 2 tiles -> quarantined
"""
import json
import re
import sys
from datetime import datetime, timezone

sys.path.insert(0, "/app/backend")
from features.match import neet134b as W  # noqa: E402
from features.match.conflicts import pair_id  # noqa: E402

d, now = W.db(), datetime.now(timezone.utc)
P = "mf-neetw-wc-"
PAIRS = [("bio11-rip-v3-001", "bio11-rip-v3-003", "Lenticels tiles 'Site: woody bark of stems', 'Woody parts: gas exchange' fit Woody stems"),
         ("bio11-ncac-v3-083", None, "Pons tile 'Tracts: cerebellum ↔ cortex' names Cerebellum"),
         ("bio11-pihp-v3-026", None, "NADPH tile 'Calvin cycle: reducing agent' names Melvin Calvin"),
         ("chem12-b-v3-141", None, "Enzymes tile 'Maltase cannot use lactose' is true of Lactose"),
         ("bio12-poiav-v3-047", None, "Pleiotropy tile 'One mutation causes syndrome' fits Point mutation"),
         ("chem12-akaca-v3-143", None, "Formic acid tile 'IUPAC name: methanoic acid' fits Carbonyl IUPAC naming"),
         ("chem12-akaca-v3-144", None, "Acetic acid tile 'IUPAC name: ethanoic acid' fits Carbonyl IUPAC naming")]
OTHER = {"bio11-ncac-v3-083": "Cerebellum", "bio11-pihp-v3-026": "Melvin Calvin", "chem12-b-v3-141": "Lactose",
         "bio12-poiav-v3-047": "Point mutation", "chem12-akaca-v3-143": "Carbonyl IUPAC naming", "chem12-akaca-v3-144": "Carbonyl IUPAC naming"}
out = {"pairs": 0, "not_in_neet_quarantined": 0, "tagged": 0, "tiles_dropped": 0, "quarantined": []}
for a, b, why in PAIRS:
    x = d[W.SETS].find_one({"set_id": P + a}, {"chapter_id": 1})
    bid = P + b if b else d[W.SETS].find_one({"chapter_id": x["chapter_id"], "status": "published", "anchor.text": OTHER[a]}, {"set_id": 1})["set_id"]
    pid = pair_id(P + a, bid)
    d["match_conflicts"].update_one({"pair_id": pid}, {"$set": {"a": min(P + a, bid), "b": max(P + a, bid), "chapter_id": x["chapter_id"], "active": True,
                                                              "reasons": ["sibling anchors (p139 iteration_149): " + why], "sources": ["p134b:sibling"]},
                                                     "$setOnInsert": {"at": now}}, upsert=True)
    out["pairs"] += 1
chs, log = set(), W._log()


def quarantine(sid: str, why: str):
    x = d[W.SETS].find_one({"set_id": sid}, {"chapter_id": 1})
    d[W.SETS].update_one({"set_id": sid}, {"$set": {"status": "quarantined", "quarantine": {"at": now.isoformat(), "release": "p139-iteration149", "why": [why]}}})
    chs.add(x["chapter_id"])
    if sid in log["published"]:
        log["published"].remove(sid)
    log["quarantined"] = sorted(set(log["quarantined"]) | {sid})
    out["quarantined"].append(sid)


BEY = re.compile(r"pre-2023|Beyond|PYQ|NEET 20|question", re.I)
for s in list(d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0, "set_id": 1, "chapter_id": 1, "source_card_ids": 1, "beyond_ncert": 1})):
    cards = list(d["witcards"].find({"id": {"$in": s.get("source_card_ids") or []}}, {"_id": 0, "ncert": 1, "beyond_ncert": 1, "not_in_neet": 1, "source_line": 1, "ncert_review": 1}))
    if any(c.get("not_in_neet") for c in cards):
        quarantine(s["set_id"], "outside NMC NEET 2026 syllabus (card not_in_neet)")
        out["not_in_neet_quarantined"] += 1
        continue
    b = [c for c in cards if (c.get("beyond_ncert") or BEY.search(str(c.get("ncert", "")))) and not c.get("ncert_review")]
    if b and not s.get("beyond_ncert"):
        src = (b[0].get("source_line") or b[0].get("ncert") or "").split(" · ")[0].replace("Beyond NCERT - ", "")[:90]
        d[W.SETS].update_one({"set_id": s["set_id"]}, {"$set": {"beyond_ncert": {"source": src, "by": "p139 iteration_149 card rule", "at": now.isoformat()}}})
        chs.add(s["chapter_id"])
        out["tagged"] += 1
m = d[W.SETS].find_one({"set_id": P + "chem12-apae-v3-126"}, {"chapter_id": 1, "beyond_ncert": 1})
if not m.get("beyond_ncert"):
    d[W.SETS].update_one({"_id": m["_id"]}, {"$set": {"beyond_ncert": {"source": "standard textbook (methanol → methanal → methanoic acid)", "by": "p139 iteration_149 hand", "at": now.isoformat()}}})
    chs.add(m["chapter_id"])
    out["tagged"] += 1
e = d[W.SETS].find_one({"set_id": P + "chem12-e-v3-086"}, {"_id": 0})
keep = [f for f in e["fact_pool"] if f["text"] != "Beats thermal plants: 40%"]
if len(keep) < len(e["fact_pool"]):
    d[W.SIDE].insert_one({"set_id": e["set_id"], "chapter_id": e["chapter_id"], "release": "p139-iteration149", "at": now.isoformat(),
                          "quarantined_facts": [{"text": "Beats thermal plants: 40%", "why": "iteration_149: muddled (fuel cells ~70 %, thermal ~40 %)"}]})
    d[W.SETS].update_one({"set_id": e["set_id"]}, {"$set": {"fact_pool": keep}})
    out["tiles_dropped"] += 1
    chs.add(e["chapter_id"])
    if len(keep) < 2:
        quarantine(e["set_id"], "iteration_149: under 2 good tiles after the fuel-cell tile drop")
p = W.WORK / "release.json"
p.write_text(json.dumps(log, indent=1))
for ch in sorted(chs):
    W.refresh_chapter(d, ch)
print(json.dumps(out))
