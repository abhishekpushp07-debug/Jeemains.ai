"""Root (iteration 97): every card face app-wide becomes the key-fact panel (term large, one key-fact chip, subject glyph). $0.
Run under the watchdog:  python3 -m features.witcards.engine.watchdog reface97 -- python3 -m features.witcards.engine.reface97"""
import re
from collections import Counter

from . import content_audit as A
from . import fallbacks
from .core import db


def main() -> dict:
    W, n = db()["witcards"], Counter()
    for d in W.find({"hidden": {"$ne": True}, "figure.spec.family": "cardface"}, {"_id": 0}):
        bare = re.fullmatch(r"[~\d.,\s–\-to]+\S{0,8}", str((d["figure"].get("spec") or {}).get("chip") or ""))
        if (d["figure"].get("spec") or {}).get("term") and not A.figure_problems(d) and not bare:
            n["already key-fact"] += 1
            continue
        fig = None
        for sp in A.keyfact_specs(d):
            try:
                f = fallbacks.store_spec(sp, "Drawn by Wit Cards from the card")
            except Exception:  # noqa: BLE001 - storage time-out: the next run retries this card
                f = None
            if f and not A.figure_problems(dict(d, figure=f)):
                fig = f
                break
        if not fig:
            n["no key-fact panel (kept, audit reports it)"] += 1
            continue
        W.update_one({"id": d["id"]}, {"$set": {"figure": fig, "figure_prev": d.get("figure")},
                                       "$push": {"figure_history": {"event": "iteration-97: key-fact card face"}}})
        n["key-fact panel"] += 1
    return dict(n)


if __name__ == "__main__":
    from .supervised import require
    require("reface97")
    print("REFACE", main(), flush=True)
