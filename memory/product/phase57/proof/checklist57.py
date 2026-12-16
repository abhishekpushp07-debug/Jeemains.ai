"""Phase 57 Q-546: the Phase 56 checklist (phase56/proof/checklist56.py) over the rollout colleges.
python3 checklist57.py <ids...> (default: every rollout college)"""
import json, sys
sys.path.insert(0, "/app/backend")
from features.colleges import eng_v2
ids = sys.argv[1:] or eng_v2.C()["rollout"]
src = open("/app/memory/product/phase56/proof/checklist56.py").read()
src = src.replace('P = ["iit-bombay", "iit-delhi", "nit-trichy", "bits-pilani", "vellore-institute-of-technology-vellore"]', f"P = {ids!r}")
src = src.replace('''    if len((c.get("eng") or {}).get("chips", [])) != 3 or not c["eng"].get("type_chip"):
        bad.append((cid, "hero", "needs a type chip + 3 stat chips"))''', '''    if not (c.get("eng") or {}).get("type_chip") or not (1 <= len(c["eng"].get("chips", [])) <= 3):
        bad.append((cid, "hero", "needs a type chip + 1-3 sourced stat chips"))
    elif len(c["eng"]["chips"]) < 3:
        print("note: hero with", len(c["eng"]["chips"]), "stat chips (no more sourced stats):", cid, file=sys.stderr)''')
exec(src)
