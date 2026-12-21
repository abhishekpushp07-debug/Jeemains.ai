"""Owner (iteration 104, owner-topup-200 item 2): visual repass, all subjects, from 'visual-repass' ($44). Existing text boxes and
key-fact card faces get a real figure wherever a better one exists, at the same >= 8 bar:
  1) a kit drawing with the card's own values (rollout.refigure on EVERY text figure: re-spec with the chapter's families, code gates,
     per-card vision judge);
  2) else a web image (webimg.find: concept >= 8 AND clarity >= 8);
  3) else the figure stays (the AI rung comes only after the reviewed pilot).
Every improved figure is locked (figlock) with the old one in figure_prev. Chapters still being filled are done after their fill.
Run under the watchdog:  python -m features.witcards.engine.watchdog vrepass -- python -m features.witcards.engine.vrepass"""
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone

from . import figlock
from . import figures as F
from . import rollout as R
from .core import CapReached, Run, db

OUT = "/app/memory/product/phase62/vrepass104.json"
PER = 0.012  # per text card: kit re-spec share + judge + web search / vision scoring
TEXTF = set(R.G.TEXT_FAMILIES) | {"textbox"}


def subj(ch: str) -> str:
    return "bio" if ch.startswith("neet-bio") else ch.split("-")[1] if ch.startswith("jee-") else ch.split("-")[1]


def share() -> dict:
    out = {}
    for c in db()["witcards"].find({"hidden": {"$ne": True}}, {"chapter_id": 1, "figure.family": 1}):
        s = subj(c.get("chapter_id") or "x-x")
        o = out.setdefault(s, Counter())
        o["cards"] += 1
        fam = (c.get("figure") or {}).get("family")
        o["cardface"] += fam == "cardface"
        o["text"] += fam in TEXTF or not fam
    return {s: {**v, "cardface_share": round(v["cardface"] / v["cards"], 3), "text_share": round(v["text"] / v["cards"], 3)} for s, v in out.items()}


def busy() -> set:
    """Chapters a depth / fill lane still owns (never repassed under a running fill)."""
    from . import bio_targets as T
    from . import depth_lane as L
    from . import jeefill104 as J
    done_bio = {d["chapter"] for d in json.load(open(L.OUT))}
    b = {c for c in T.targets() if c not in done_bio}
    for which, f in (("chem-phy", "_jeefill104"), ("maths", "_jeefill104_maths")):
        p = f"/app/memory/product/phase62/depth_progress{f}.json"
        fin = json.load(open(p)) if os.path.exists(p) else {}
        b |= {c for c, _ in J.plan(which) if c not in fin}
    b |= {"jee-math-11-introduction-to-three-dimensional-geometry", "jee-math-12-differential-equations", "jee-math-11-statistics", "jee-math-11-sets"}
    return b


def chapter(ch: str, cap: float, tag: str = "") -> dict:
    from . import webimg as WI
    from .approvals import check
    W = db()["witcards"]
    istext = lambda d: (d.get("figure") or {}).get("family") in TEXTF or not d.get("figure")  # noqa: E731
    before = {d["id"]: (d.get("figure") or {}).get("key") for d in W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "figure": 1}) if istext(d)}
    check(f"visual-repass-{ch}{tag}", "visual-repass", round(cap, 3))
    R.REFIG_ALL = True
    try:
        webable = W.count_documents({"id": {"$in": list(before)}, "hidden": {"$ne": True}, "figure_locked": {"$ne": True}, "vr104_tried": {"$ne": True}})
        share = 0.5 if webable else 1.0  # root (20 Dec): no card left for the web step -> the whole cap goes to the kits
        rf = R.refigure(ch, round(cap * share, 3), tag="-vr104" + tag, bucket="visual-repass")  # a second pass (tag) has its own spend name
    finally:
        R.REFIG_ALL = False
    left = round(cap - (rf.get("spent") or 0), 3)
    run = Run(f"visual-repass-{ch}{tag}", max(0.0, left), bucket="visual-repass")
    pages = {d["figure"].get("source_url") for d in W.find({"figure.source_url": {"$exists": True}}, {"figure.source_url": 1})}
    n_web, stopped = 0, rf.get("stopped")
    s = WI.subject_of(ch)
    try:
        for d in list(W.find({"id": {"$in": list(before)}, "hidden": {"$ne": True}, "figure_locked": {"$ne": True}, "vr104_tried": {"$ne": True}}, {"_id": 0})):  # a list: the web step is slow, a cursor would time out
            if not istext(d):
                continue  # the kit re-spec already drew it
            W.update_one({"id": d["id"]}, {"$set": {"vr104_tried": True}})  # root: a card that failed kit + web is never re-paid
            x = WI.find(run, s, f"{d['title']}. {d.get('gist') or ''}", WI.queries(d["title"], str(d.get("ncert") or ""), str(d.get("core") or "")[:200], "", s))
            if not x or x["page"] in pages:
                continue
            raw = WI.raw_of(run, x)
            if not raw:
                continue
            key, _ = F.store(ch.split("-", 3)[-1][:12], raw)
            if W.find_one({"figure.key": key}):
                continue
            W.update_one({"id": d["id"]}, {"$set": {"figure": WI.figure_of(x, key), "figure_prev": d.get("figure")},
                                           "$push": {"figure_history": {"at": datetime.now(timezone.utc).isoformat(), "event": "iteration 104 visual repass: web >= 8"}}})
            pages.add(x["page"])
            n_web += 1
    except CapReached as e:
        stopped = str(e)
    n_kit = 0
    for d in W.find({"id": {"$in": list(before)}}, {"_id": 0, "id": 1, "figure": 1}):
        if (d.get("figure") or {}).get("key") != before[d["id"]] and not istext(d):
            figlock.lock(d["id"], "iteration 104 visual repass: better figure (kit / web >= 8)")
            n_kit += (d.get("figure") or {}).get("kind") == "kit"
    live = W.count_documents({"chapter_id": ch, "hidden": {"$ne": True}})
    after = sum(1 for d in W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"figure.family": 1}) if istext(d))
    return {"chapter": ch, "cards": live, "text_before": len(before), "text_after": after, "kit": n_kit, "web": n_web,
            "spent": round((rf.get("spent") or 0) + run.spent(), 4), "stopped": stopped}


def main():
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    out.setdefault("share_before", share())
    json.dump(out, open(OUT, "w"), indent=1)
    W = db()["witcards"]
    while True:
        skip = busy() | set(out.get("chapters", {}))
        cnt = Counter(d["chapter_id"] for d in W.find({"hidden": {"$ne": True}, "figure_locked": {"$ne": True}, "vr104_tried": {"$ne": True}, "$or": [
            {"figure.family": {"$in": sorted(TEXTF)}}, {"figure": None}]}, {"chapter_id": 1}) if d.get("chapter_id") and d["chapter_id"] not in skip)
        cnt = Counter({c: n for c, n in cnt.items() if n >= 5})
        if not cnt:
            break
        ch, n = cnt.most_common(1)[0]
        try:
            o = chapter(ch, round(min(1.0, n * PER), 3))
        except CapReached as e:
            print("VREPASS-CAP", str(e)[:160], flush=True)
            break
        out.setdefault("chapters", {})[ch] = o
        out["share_now"] = share()
        json.dump(out, open(OUT, "w"), indent=1)
        print("VREPASS", json.dumps(o), flush=True)
    print("VREPASS-END", json.dumps(out.get("share_now")), flush=True)


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("visual repass")
    main()
