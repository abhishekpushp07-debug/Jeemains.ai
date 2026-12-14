"""Per authority: latest ok build, cutoffs, years with data, years noted missing, rounds noted missing (true completeness view)."""
import sys
sys.path.insert(0, "/app/plan/witcircle/part11/mcc")
from docs import db  # noqa: E402

d = db()
auths = sorted(d.wc_college_builds.distinct("authority"))
for a in auths:
    b = next(d.wc_college_builds.find({"authority": a, "ok": True}).sort("at", -1).limit(1), None)
    if not b:
        print(f"{a:28} no ok build")
        continue
    n = d.wc_college_cutoffs.count_documents({"build": b["_id"]})
    yrs = sorted(d.wc_college_cutoffs.distinct("year", {"build": b["_id"]}))
    ym = sorted(x.get("year") for x in d.wc_college_notes.find({"state": a, "kind": "year-missing"}))
    rm = [f"{x.get('year')} {x.get('round')}" for x in d.wc_college_notes.find({"state": a, "kind": "round-missing"})]
    gaps = b.get("gaps") or []
    print(f"{a:28} {b['_id']:24} {n:6} yrs {yrs} ym {ym} gaps {len(gaps)}: {', '.join(gaps)[:150]}")
