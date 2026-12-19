"""Root (iteration 98): JEE Main sections that the syllabus missed (System of Particles 6.4, Thermodynamics 11.3), filled with
coverage-driven depth: facts for THAT section only -> covered / uncovered against the chapter's live cards -> uncovered facts -> cards.
Paid from the repass remainder: hard cap $1.20 in total (approval 'jeefill98'), checked against the ledger before every paid step."""
import json
import sys
from datetime import datetime, timezone

from .core import db

TARGETS = [("jee-phy-11-system-of-particles-and-rotational-motion", "6.4"), ("jee-phy-11-thermodynamics", "11.3")]
CAP, PER = 1.20, 0.0145
OUT = "/app/memory/product/phase62/jeefill98.json"


def _repass() -> float:
    return sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": "repass", "kind": {"$nin": ["reservation", "owner-reservation"]}}, {"usd": 1}))


def main(name: str = "jeefill98", cap: float = CAP, targets=None):
    """name = the approval entry; cap = hard total for this run; targets = [(chapter, section)]."""
    from . import factplan as FP
    from . import figladder
    from . import gold as G
    from . import rollout as R
    from .approvals import check
    from ..importer import chapter_index
    check(name, "repass", cap)
    t0, rep = _repass(), []
    left = lambda: cap - (_repass() - t0)  # noqa: E731
    for ch, sec in targets or TARGETS:
        live = lambda: db()["witcards"].count_documents({"chapter_id": ch, "hidden": {"$ne": True}})  # noqa: E731
        sec_cards = lambda: db()["witcards"].count_documents({"chapter_id": ch, "hidden": {"$ne": True}, "ncert": {"$regex": f" {sec.replace('.', '[.]')} "}})  # noqa: E731
        p = R.run_chapter(ch, 1, PER, only_prep=True)
        k = next(k for k, v in G.SEC.items() if v == sec)
        if left() < 0.10:
            print("JEEFILL stop: cap", flush=True)
            break
        facts = FP.extract(ch, p["secs"], {k: sec}, bucket="repass", cache_key=f"{ch}#{sec}", run_name=f"factsv2-{ch}-{sec}", summary=False, cap=0.06)
        FP.coverage(ch, facts, f"n{live()}", bucket="repass")
        st = {"chapter": ch, "section": sec, "facts": len(facts), "coverage_before": FP.share(facts), "cards_before": sec_cards(), "batches": []}
        for _ in range(3):
            briefs = FP.groups(facts, max(0, min(40, int(left() / (PER * 1.6)))))  # the batch shrinks to what the cap still allows
            n = sum(len(v) for v in briefs.values())
            if not n or FP.share(facts) >= 0.95 or left() < n * PER * 1.6:
                break
            check(f"depth-topup-{ch}", "repass", round(n * PER, 4))
            extra = {k: {"n": n, "section": sec, "name": next(t["name"] for t in chapter_index()[ch]["subtopics"] if t["id"].endswith("-" + k)), "sub": G.SUBTOPIC_OF.get(k)}}
            ftype = {x["fact"]: x.get("type", "") for x in facts}
            G.PLAN_FACTS, G.PLAN_TYPES, G.DEPTH_DG = briefs, {b: ftype.get(b.split(" | ")[0], "") for b in briefs[k]}, figladder.diagrams(ch)
            u0, n0 = _repass(), live()
            try:
                R.topup(ch, extra, PER, bucket="repass")
            finally:
                G.PLAN_FACTS, G.PLAN_TYPES, G.DEPTH_DG = {}, {}, {}
            FP.coverage(ch, facts, f"n{live()}", bucket="repass")
            st["batches"].append({"briefs": n, "added": live() - n0, "coverage": FP.share(facts), "spent": round(_repass() - u0, 4),
                                  "figures": dict(figladder.LAST_MIX)})
            print("JEEFILL", ch, sec, json.dumps(st["batches"][-1]), flush=True)
        st.update({"coverage_after": FP.share(facts), "cards_after": sec_cards(), "at": datetime.now(timezone.utc).isoformat()})
        rep.append(st)
    out = {"approval": name, "cap": cap, "spent": round(_repass() - t0, 4), "sections": rep}
    json.dump(out, open(OUT.replace("jeefill98", name), "w"), indent=1)
    print("JEEFILL-DONE", json.dumps({"spent": out["spent"]}), flush=True)


if __name__ == "__main__":
    from .supervised import require
    require("jeefill98")
    if len(sys.argv) > 3:  # jeefill98 <approval> <cap> <chapter@section> ...
        main(sys.argv[1], float(sys.argv[2]), [tuple(a.split("@")) for a in sys.argv[3:]])
    else:
        main()
    sys.exit(0)
