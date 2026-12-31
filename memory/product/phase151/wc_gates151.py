"""iteration_151 ($0): quarantine the served Wit Cards that break a standing content gate. They are hidden, never deleted,
with a reason. Revert with `python -m content_build.quality revert p151-wc-gates`. Every chapter keeps >= WC_MIN live cards."""
import json, sys
from datetime import datetime, timezone
sys.path.insert(0, "/app/backend")
from content_build.quality import LOGS, WC_MIN, db, export, release_notes

BAD = {
    "wc-bio12-srifp-pyq-003": "beyond-NCERT term 'pseudogamy' in a P62h NCERT-clean chapter (test_no_beyond_ncert_terms_srfp_rh)",
    "wc-phy11-w-v3-114": "its example is a copy of wc-phy11-w-v3-113's (Example 14.3 steel wire), not about bulk modulus (test_no_duplicate_traps_examples)",
    "wc-chem12-pbe-v3-178": "split decimal in the example (test_no_split_decimals_or_unbalanced)",
    "wc-math11-set-v3-082": "unbalanced bracket in the core (test_no_split_decimals_or_unbalanced)",
    "wc-chem12-prtpc-v3-292": "lab value with units but no source line (test_lab_units_source_and_fragments)",
    "wc-math12-raf-v3-079": "flow step is a fragment that points at a textbook example number ('In Example 20, ...') (test_p62e_flow_steps_whole_clauses)",
    "wc-phy12-epac-v3-091": "flow steps are fragments ('For calculation, always use the 10^-12 multiplier') (test_p62e_flow_steps_whole_clauses)",
}
rel = "p151-wc-gates"
d = db(); at = datetime.now(timezone.utc).isoformat()
log = {"release": rel, "at": at, "fixes": [], "quarantine": [], "held": []}
for i, why in BAD.items():
    x = d.witcards.find_one({"id": i}, {"_id": 0, "hidden": 1, "hidden_reason": 1, "chapter_id": 1})
    if not x or x.get("hidden"):
        continue
    live = d.witcards.count_documents({"chapter_id": x["chapter_id"], "hidden": {"$ne": True}})
    if live - 1 < WC_MIN:
        log["held"].append({"col": "witcards", "id": i, "why": [why], "chapters": [x["chapter_id"]]}); continue
    d.witcards.update_one({"id": i}, {"$set": {"hidden": True, "hidden_reason": f"p151 gate ({rel}): {why}"}})
    log["quarantine"].append({"col": "witcards", "id": i, "why": [why], "before": {"hidden": x.get("hidden", False), "hidden_reason": x.get("hidden_reason")}, "chapters": [x["chapter_id"]]})
(LOGS / f"{rel}.json").write_text(json.dumps(log, indent=1, ensure_ascii=False))
diff = export(rel)
print(json.dumps({"quarantined": len(log["quarantine"]), "held": len(log["held"]), "notes": str(release_notes(rel, log, diff))}))
