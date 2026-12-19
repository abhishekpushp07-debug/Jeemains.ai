"""Root (iteration 93, decision 1): the Maths / Biology kit figures that the value-match gate turned into text boxes are redrawn
from each card's own example. A redraw is kept only when it passes every code gate (incl. value-match) AND the per-card vision
judge; otherwise the card keeps its whole-phrase text box. Hard cap $0.90 from the reserve."""
import json
import sys
from collections import Counter, defaultdict

from . import content_audit as A
from . import gold as G
from . import kit as K
from . import rollout as R
from .core import CapReached, Run, db

CAP = float(next((a.split("=")[1] for a in sys.argv if a.startswith("--cap=")), "0.90"))
WHYS: dict = {}
GATES = ("value-match", "line2d", "min-elements", "overflow", "garbled", "dropped", "render")


class _Kit:
    """The kit as _refig_rounds sees it, plus the iteration-93 audit gates on the candidate spec."""
    def __getattr__(self, k):
        return getattr(K, k)

    @staticmethod
    def card_figure_problems(card: dict) -> list[str]:
        sp = card.get("figure") or {}
        extra = [p for p in A.figure_problems(dict(card, figure={"kind": "kit", "family": sp.get("family"), "spec": sp})) if p.startswith(GATES)]
        return K.card_figure_problems(card) + extra


def targets() -> dict:
    W, out = db()["witcards"], defaultdict(list)
    for d in W.find({"hidden": {"$ne": True}, "chapter_id": {"$regex": "^(jee-math|neet-bio)"}}, {"_id": 0}):
        ev = [h for h in d.get("figure_history", []) if str(h.get("event", "")).startswith("iteration-93")]
        if not ev or d.get("iter93_redraw_tried") or (d.get("figure") or {}).get("family") not in A.TEXTFAM:
            continue
        known = any(h.get("old_family") and h["old_family"] not in A.TEXTFAM for h in ev)
        out[d["chapter_id"]].append((0 if known else 1, d))
    return out


def main(only_known: bool) -> dict:
    W = db()["witcards"]
    tg = targets()
    spent, rep = 0.0, {}
    order = sorted(tg, key=lambda ch: -sum(1 for k, _ in tg[ch] if k == 0))
    for ch in order:
        cards = [d for k, d in sorted(tg[ch], key=lambda x: x[0]) if (k == 0 or not only_known)]
        if not cards or spent >= CAP - 0.02:
            continue
        R.run_chapter(ch, 1, 0.01, only_prep=True)
        from .famfit import allowed, SUBJECT
        if SUBJECT[0] == "maths":
            cards = [d for d in cards if allowed(G.FIG_FAMILIES, " ".join(str(d.get(k) or "") for k in ("title", "gist", "core", "formula", "example")))]
        if not cards:
            continue
        run = Run(ch + "-iter93-redraw", cap=min(CAP - spent, 0.02 + 0.006 * len(cards)), bucket="reserve")
        used = {d["figure"]["key"] for d in W.find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})}
        from .core import FIG_PREFIX
        used = {FIG_PREFIX + k for k in used}
        why = "redraw this card's own example as a picture: every number in the figure comes from the card's example (never a template default)"
        todo = [(dict(d, figure=None), why) for d in cards]
        done, stopped = [], None
        from . import figures as F
        try:
            R._refig_rounds(run, todo, done, {}, used, W, F, _Kit(), extra=R.NUM_RULE + "\n" + G.TF_RULE)
        except CapReached as e:
            stopped = str(e)
        W.update_many({"id": {"$in": [d["id"] for d in cards]}}, {"$set": {"iter93_redraw_tried": True}})
        for cid, why in R.WHY.items():
            if cid in {d["id"] for d in cards} and cid not in done:
                WHYS[cid] = why
        for cid in done:
            W.update_one({"id": cid}, {"$push": {"figure_history": {"event": "iteration-93 redraw: from the card's example; value-match + vision judge passed"}}})
        s = run.spent()
        spent += s
        rep[ch] = {"tried": len(cards), "redrawn": len(done), "spent": round(s, 4), "stopped": stopped}
        print(ch, rep[ch], "total", round(spent, 4), flush=True)
    return {"chapters": rep, "spent": round(spent, 4), "why": WHYS}


if __name__ == "__main__":
    r = main("--known" in sys.argv)
    tag = "known" if "--known" in sys.argv else "rest"
    json.dump(r, open(f"/app/memory/product/phase62/iter93_redraw_{tag}.json", "w"), indent=1, default=str)
    print("WHY", Counter(str(v[0])[:40] for v in WHYS.values()).most_common(8))
    print("REDRAW", json.dumps({k: v for k, v in r.items() if k not in ("chapters", "why")}),
          dict(Counter(redrawn=sum(v["redrawn"] for v in r["chapters"].values()), tried=sum(v["tried"] for v in r["chapters"].values()))))
