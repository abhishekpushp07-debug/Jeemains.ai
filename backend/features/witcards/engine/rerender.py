"""Iteration 94: after a kit drawing changes (box text fitted with real metrics, kidney cortex label), re-render every live kit figure
from its stored spec; a figure is replaced only when its image changed AND the new one passes every audit gate. $0."""
from collections import Counter

from . import content_audit as A
from . import fallbacks
from .core import db


def main() -> dict:
    W, n = db()["witcards"], Counter()
    for d in W.find({"hidden": {"$ne": True}, "figure.kind": "kit", "figure.spec": {"$exists": True}}, {"_id": 0}):
        try:
            fig = fallbacks.store_spec(d["figure"]["spec"], d["figure"].get("credit") or "Drawn by Wit Cards from the card's figure spec")
        except Exception as e:  # a storage time-out keeps the old figure; the next run retries
            n["storage error (kept, retry)"] += 1
            print("  storage", d["id"], str(e)[:80], flush=True)
            continue
        if not fig:
            n["render failed (kept)"] += 1
            continue
        if fig["key"] == d["figure"].get("key"):
            n["unchanged"] += 1
            continue
        if A.figure_problems(dict(d, figure=fig)):
            n["new render fails a gate (kept old)"] += 1
            continue
        W.update_one({"id": d["id"]}, {"$set": {"figure": {**d["figure"], **fig}},
                                       "$push": {"figure_history": {"event": "iteration-94: re-rendered (box text fitted / kidney label)"}}})
        n["re-rendered " + fig["family"]] += 1
    return dict(n)


if __name__ == "__main__":
    print("RERENDER", main())
