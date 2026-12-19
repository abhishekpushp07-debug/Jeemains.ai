"""Root (18 Dec): repass of the live Biology chapters after Kit 3, capped in total. Lever 2: the preflight's already-scored web picks
and kit verdicts are reused - a text-box card takes its idea's web pick (scored >= 8 concept / clarity against that idea, free now) or its
idea's verified kit spec (code gates + the per-card judge, the only paid step); then, while the cap lasts, refigure() re-specifies what
is left with the chapter's families (Kit 3 included). Usage: python -m features.witcards.engine.bio_repass 0.60 ch1 ch2 ..."""
import glob
import json
import sys
from datetime import datetime, timezone

from . import figures as F
from . import kit, webimg
from . import rollout as R
from .core import CapReached, FIG_PREFIX, Run, db

TX = {"flow", "compare", "tree", "cycle", "timeline", "steps", "table", "textbox"}


def _w(t: str) -> set:
    return {w for w in webimg.words(t) if len(w) > 3}


def _match(cards: list, ideas: list) -> dict:
    """Card id -> idea, by word overlap of the card's title + gist with the idea (each idea used once, best pairs first)."""
    pairs = []
    for c in cards:
        cw = _w(f"{c['title']} {c.get('gist', '')}")
        for i in ideas:
            iw = _w(i)
            if iw:
                pairs.append((len(cw & iw) / len(iw), c["id"], i))
    out, used = {}, set()
    for s, cid, i in sorted(pairs, reverse=True):
        if s >= 0.35 and cid not in out and i not in used:
            out[cid] = i
            used.add(i)
    return out


def chapter(ch: str, cap: float) -> dict:
    W = db()["witcards"]
    R.run_chapter(ch, 1, 0.01, only_prep=True)
    cf = json.load(open(glob.glob(f"/app/**/{ch}.json.capflight.json", recursive=True)[0]))
    live = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}))
    istext = lambda d: not d.get("figure") or (d.get("figure") or {}).get("family") in R.G.TEXT_FAMILIES  # noqa: E731
    before = sum(1 for d in live if istext(d))
    txt = [d for d in live if istext(d)]
    web = {i: c for i, c in (cf.get("web") or {}).items() if c}
    kits = {i: sp for i, sp in (cf.get("specs") or {}).items() if sp.get("family") not in TX}
    m = _match(txt, list(web) + list(kits))
    run = Run(ch + "-bio3-repass", cap=cap, bucket="biology")
    run.tag = R.G.PRE + "-bio3-repass"
    used_pages = {d["figure"]["source_url"] for d in W.find({"figure.source_url": {"$exists": True}}, {"figure.source_url": 1})}
    used_keys = {d["figure"]["key"] for d in W.find({"figure.key": {"$exists": True}}, {"figure.key": 1})}
    used = {FIG_PREFIX + k for k in used_keys}
    n_web = n_kit = 0
    stopped = None
    try:
        for c in txt:
            i = m.get(c["id"])
            if not i:
                continue
            now = datetime.now(timezone.utc).isoformat()
            if i in web and web[i]["page"] not in used_pages:  # lever 2: the preflight's scored pick, free
                raw = webimg.raw_of(run, web[i])
                try:
                    key, _ = F.store(ch.split("-", 3)[-1][:12], raw) if raw else (None, 0)
                except Exception:  # noqa: BLE001
                    key = None
                if key and key not in used_keys:
                    used_keys.add(key)
                    used_pages.add(web[i]["page"])
                    W.update_one({"id": c["id"]}, {"$set": {"figure": webimg.figure_of(web[i], key), "figure_prev": c.get("figure")},
                                                   "$push": {"figure_history": {"at": now, "event": "bio3 repass: preflight web pick"}}})
                    n_web += 1
                    continue
            if i in kits:  # the verified kit spec: code gates + the per-card judge
                sp = kits[i]
                if kit.card_figure_problems(dict(c, figure=sp)) or not R.G._store_fig(c, sp, used, False):
                    continue
                ok, _why = F.judge_kit(run, c, f"http://localhost:8001/api/witcards/fig/{c['_fig']['key']}")
                if ok:
                    W.update_one({"id": c["id"]}, {"$set": {"figure": c["_fig"], "figure_prev": c.get("figure")},
                                                   "$push": {"figure_history": {"at": now, "event": "bio3 repass: preflight kit spec"}}})
                    n_kit += 1
    except CapReached as e:
        stopped = str(e)
    rf = None
    left_cap = round(cap - run.spent(), 3)
    if not stopped and left_cap > 0.04:
        rf = R.refigure(ch, left_cap, tag="-bio3-refig", bucket="biology")
    now = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "figure.family": 1}))
    after = sum(1 for d in now if istext(d))
    spent = round(run.spent() + ((rf or {}).get("spent") or 0), 4)
    return {"chapter": ch, "cards": len(live), "text_before": before, "share_before": round(before / len(live), 3), "matched": len(m),
            "web_reused": n_web, "kit_reused": n_kit, "refigured": (rf or {}).get("replaced"), "text_after": after,
            "share_after": round(after / len(now), 3), "spent": spent, "stopped": stopped or (rf or {}).get("stopped")}


if __name__ == "__main__":
    from .supervised import require
    require("bio_repass")  # root (iteration 96): lanes run only under the watchdog
    total = float(sys.argv[1])
    chs = sys.argv[2:]
    spent = 0.0
    for k, ch in enumerate(chs):
        cap = round((total - spent) / (len(chs) - k), 3)
        o = chapter(ch, cap)
        spent += o["spent"]
        print("REPASS", json.dumps(o), flush=True)
    print("TOTAL", round(spent, 4), flush=True)
