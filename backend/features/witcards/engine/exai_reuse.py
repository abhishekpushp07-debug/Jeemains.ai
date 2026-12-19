"""Root (18 Dec): the 90 retired ex-AI Laws of Motion cards stay hidden; their 44 web images are offered as extra candidates to the live v3
card each one aliases to. Same rubric (one scoring call per v3 card: the donors' images + the card's current figure); a swap only when a
donor scores >= 8 on concept and clarity (clean >= 6) AND beats the current figure; never the same image twice in the chapter."""
import json
import sys
from datetime import datetime, timezone

from . import webimg as WI
from .core import FIG_PREFIX, CapReached, Run, db


def _cand(fig: dict) -> dict:
    return {"blob": FIG_PREFIX + fig["key"], "key": fig["key"], "source": fig.get("source") or "", "page": fig.get("source_url") or "",
            "licence": fig.get("licence") or "", "author": fig.get("author") or "", "tier": 1 if fig.get("kind") == "free" else 3,
            "site": fig.get("source"), "fig": fig}


def run(cap: float) -> dict:
    W = db()["witcards"]
    rows = json.load(open("/app/memory/product/phase62/ai_cards_retired.json"))["rows"]
    donors = {d["id"]: d for d in W.find({"id": {"$in": [r["id"] for r in rows]}, "figure.kind": {"$in": ["free", "owned"]}}, {"_id": 0})}
    by_target: dict = {}
    for t in W.find({"hidden": {"$ne": True}, "aliases": {"$in": list(donors)}}, {"_id": 0}):
        by_target[t["id"]] = (t, [donors[a] for a in t["aliases"] if a in donors])
    ch_keys = {d["figure"]["key"] for d in W.find({"chapter_id": "jee-phy-11-laws-of-motion", "hidden": {"$ne": True}, "figure.key": {"$exists": True}},
                                                 {"figure.key": 1})}
    r = Run("webimg-exai-reuse-" + datetime.now(timezone.utc).strftime("%m%d%H%M"), cap=cap, bucket="webimg")
    r.tag = "webimg-exai-reuse"
    out = {"targets": len(by_target), "donor_images": len(donors), "swapped": [], "kept": 0, "stopped": None}
    for tid, (t, ds) in by_target.items():
        pool = [_cand(d["figure"]) for d in ds if d["figure"]["key"] not in ch_keys]
        if not pool:
            continue
        cur = {"blob": FIG_PREFIX + t["figure"]["key"], "key": t["figure"]["key"], "source": "current", "page": "current", "tier": 0}
        idea = f"{t['title']}. {str(t.get('core') or '')[:220]}"
        try:
            scored = WI.score(r, idea, [cur] + pool[:7])
        except CapReached as e:
            out["stopped"] = str(e)
            break
        now = next((c for c in scored if c["key"] == cur["key"]), None)
        best = next((c for c in scored if c["key"] != cur["key"] and c["scores"]["concept"] >= 8 and c["scores"]["clarity"] >= 8
                     and c["scores"]["clean"] >= 6), None)
        if not best or (now and best["total"] <= now["total"]) or best["key"] in ch_keys:
            out["kept"] += 1
            continue
        fig = {k: v for k, v in best["fig"].items() if k not in ("score", "score_total", "why", "runner_up")}
        fig = {**fig, "score": best["scores"], "score_total": best["total"], "why": best["why"],
               "runner_up": {"source": "previous figure", "page": t["figure"].get("source_url") or t["figure"].get("family"), "total": now and now["total"]}}
        W.update_one({"id": tid}, {"$set": {"figure": fig, "figure_prev": {**t["figure"], "_prev": t.get("figure_prev")}},
                                   "$push": {"figure_history": {"at": datetime.now(timezone.utc).isoformat(), "event": "ex-AI donor image (scored higher)"}}})
        ch_keys.add(best["key"])
        out["swapped"].append({"id": tid, "title": t["title"], "new": best["total"], "old": now and now["total"], "src": fig.get("source_url")})
    out["spent"] = round(r.spent(), 4)
    return out


if __name__ == "__main__":
    print("REUSE", json.dumps(run(float(sys.argv[1]) if len(sys.argv) > 1 else 0.4), ensure_ascii=False))
