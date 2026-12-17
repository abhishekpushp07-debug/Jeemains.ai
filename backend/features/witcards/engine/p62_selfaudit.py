"""Root (iteration 89) self-audit: 30 random live figures from Phase 62 batch 2 + 3, each checked by every code gate (incl. the
geometry gate) on its stored spec and by the per-card vision judge on the live rendered image. Lists every defect."""
import json
import random
import sys

sys.path.insert(0, "/app/backend")
from features.witcards.engine import figures as F  # noqa: E402
from features.witcards.engine import kit  # noqa: E402
from features.witcards.engine.core import Run, db  # noqa: E402

B2 = ["motion-in-a-plane", "work-energy-and-power", "system-of-particles-and-rotational-motion", "gravitation", "mechanical-properties-of-solids"]
B3 = ["mechanical-properties-of-fluids", "thermal-properties-of-matter", "thermodynamics", "kinetic-theory", "oscillations"]
W = db()["witcards"]
pool = []
for c in B2 + B3:
    ch = "jee-phy-11-" + c
    try:
        specs = json.load(open(f"/app/memory/product/phase62/{ch}.json")).get("specs") or {}
    except FileNotFoundError:
        continue
    for d in W.find({"chapter_id": ch, "hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"_id": 0}):
        if specs.get(d["id"]):
            pool.append((ch, d, specs[d["id"]]))
random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 89).shuffle(pool)
run = Run("p62-selfaudit", cap=0.05, bucket="physics")
run.tag = "p62-selfaudit-vision"
rows = []
for ch, d, sp in pool[:30]:
    gate = kit.card_figure_problems(dict(d, figure=sp))
    ok, why = F.judge_kit(run, dict(d, figure=sp), f"http://localhost:8001/api/witcards/fig/{d['figure']['key']}")
    rows.append({"id": d["id"], "family": sp.get("family"), "gate": gate[:2], "judge_ok": ok, "judge": "" if ok else why[:160]})
bad = [r for r in rows if r["gate"] or not r["judge_ok"]]
print(json.dumps({"sampled": len(rows), "defects": len(bad), "spent": round(run.spent(), 4), "rows": rows}, ensure_ascii=False, indent=1))
