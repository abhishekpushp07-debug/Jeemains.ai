"""Phase 60 fix (iteration_82): replace the weak free figures per card set, audit every free figure with the tightened bar.
Order per set: a figure the chapter already has -> the seeded Commons pool -> AI (text-free, app-drawn labels).
    cd /app/backend && python -m features.witcards.engine.fix60 --cap 3.9"""
import argparse
import json
import math
import re
import urllib.request

from . import figures as F
from .core import CapReached, Run, db
from .repass import STOP, pool
from .run import FIG_URL, main as publish

CH = "jee-phy-11-laws-of-motion"
P = "wc-phy11-lom-"
BLOCK = ["Rectangular_object_with_horizontal_force_on_flat_surface", "Freebodydiagram.jpg", "Torque_at_angle"]
SETS = {  # figure ideas written by the builder per card set (the setup each card needs)
    "block-table": (["s03-05", "s03-12", "s08-09"], "A box resting on a horizontal table: weight arrow down, normal force arrow up.", ["mg", "N"]),
    "friction": (["07", "s08-04", "s08-11", "s04-09"], "A block pulled or pushed along a horizontal floor: applied force, friction opposite to motion, weight and normal force.", ["F", "f", "mg", "N"]),
    "two-blocks": (["s08-12"], "Two blocks side by side on a smooth floor, a hand pushing the first block, the blocks pressing on each other.", ["F", "m₁", "m₂"]),
    "lift": (["08", "s05-12"], "A person standing on a weighing scale inside a lift (elevator) cabin that is accelerating upward.", ["N", "mg", "a"]),
    "rocket": (["s04-10"], "A rocket flying upward with hot exhaust gases streaming out downward from its nozzle.", ["v", "F"]),
    "fbd": (["02", "s04-01", "s04-03", "s04-04", "s04-05", "s04-12"], "A free body diagram of one block with several force arrows and the net force giving acceleration.", ["F", "a", "m"]),
    "equilibrium": (["s07-01", "s07-05", "s07-09", "s07-12"], "A mass hanging at rest from two strings tied at one point: three concurrent forces in equilibrium.", ["T₁", "T₂", "mg"]),
    "incline": (["s04-02", "s04-11"], "A block on a smooth inclined plane at angle θ with its weight and the normal force.", ["mg", "N", "θ"]),
}
STAY_UNLESS_AUDIT_FAILS = {"incline": "Rownia"}  # Rownia.svg is swapped only if the bar rejects it or a clean one passes


def main(cap: float):
    run = Run(CH, cap)
    cards = json.loads(urllib.request.urlopen(f"http://localhost:8001/api/witcards/chapter/{CH}").read())["cards"]
    by_key: dict = {}
    for c in cards:
        by_key.setdefault(c["figure"]["key"], {"fig": c["figure"], "titles": []})["titles"].append(c["title"])
    # 1) the audit: every free figure against the tightened bar, judged on the idea of the cards that use it
    audit = []
    for k, v in by_key.items():
        if v["fig"]["kind"] != "free":
            continue
        run.tag = "audit"
        ok, why = F.judge(run, "; ".join(v["titles"][:3]), FIG_URL + k)
        audit.append({"key": k, "file": (v["fig"].get("source_url") or "").split("File:")[-1], "cards": len(v["titles"]), "pass": ok, "why": why})
    failed = {a["key"] for a in audit if not a["pass"]}
    blocked = {k for k, v in by_key.items() if any(b in (v["fig"].get("source_url") or "") for b in BLOCK)} | failed
    # candidates: the chapter's figures (not blocked) and the seeded pool, ranked by rare shared words
    pl = pool(run)
    toks = lambda t: {w for w in re.findall(r"[a-z]{4,}", t.lower().replace("_", " ")) if w not in STOP}
    own = [{**v["fig"], "small": FIG_URL + k, "page": v["fig"].get("source_url") or "", "title": " ".join(v["titles"])} for k, v in by_key.items() if k not in blocked]
    docs = [toks(c["title"] + " " + c.get("seed", "")) for c in pl] + [toks(c["title"]) for c in own]
    df: dict = {}
    for d in docs:
        for w in d:
            df[w] = df.get(w, 0) + 1
    idf = {w: math.log(len(docs) / n) for w, n in df.items()}
    rank = lambda idea, items, kdocs: [items[i] for s, i in sorted(((sum(idf.get(w, 0) for w in toks(idea) & kdocs[i]), i) for i in range(len(items))), reverse=True)[:4] if s >= 2.0]
    overrides, log = {}, []
    try:
        for name, (ids, idea, labels) in SETS.items():
            run.tag = f"fix-{name}"
            keep = STAY_UNLESS_AUDIT_FAILS.get(name)
            current = next((c["figure"] for c in cards if c["id"] == P + ids[0]), {})
            c = F.pick(run, idea, rank(idea, own, docs[len(pl):]))
            src = "chapter figure"
            if not c:
                c, src = F.pick(run, idea, rank(idea, pl, docs[:len(pl)])), "Commons pool"
            if c and c.get("key") and c["key"] == current.get("key"):
                c = None  # the same figure is no replacement
            if not c and keep and current.get("key") not in failed:
                log.append({"set": name, "result": f"kept {keep}: it passes the bar and no clean alternative passed"})
                continue
            if c:
                if c.get("key"):
                    fig = {k: c[k] for k in ("key", "kind", "source", "credit", "licence", "source_url", "labels") if c.get(k)}
                else:
                    raw = run.fetch(c["big"], binary=True) or run.fetch(c["fallback"], binary=True) or run.fetch(c["small"], binary=True)
                    k, _ = F.store("laws-of-moti", raw)
                    fig = {"key": k, "kind": "free", "source": c["source"], "credit": c["author"], "licence": c["licence"], "source_url": c["page"]}
            else:
                src, fig = "AI", None
                for attempt in range(2):
                    raw = run.image(F.ai_prompt(idea) + (" Remember: no characters of any kind." if attempt else ""))
                    if raw and not F.has_text(run, raw):
                        k, _ = F.store("laws-of-moti", raw)
                        fig = {"key": k, "kind": "ai", "source": "AI (Nano Banana)", "credit": "AI-generated figure, labels drawn by the app", "labels": labels}
                        break
            if fig:
                for i in ids:
                    overrides[P + i] = fig
            log.append({"set": name, "cards": len(ids), "result": src if fig else "no figure", "file": (fig or {}).get("source_url", "").split("File:")[-1] or (fig or {}).get("key")})
    except CapReached as e:
        log.append({"stop": str(e)})
    db()["wc_harvest"].update_one({"_id": f"override:{CH}"}, {"$set": {"kind": "override", "chapter": CH, "value": overrides}}, upsert=True)
    json.dump({"audit": audit, "sets": log}, open("/app/memory/product/phase60/runs/fix60.json", "w"), indent=1)
    print(json.dumps({"audit_failed": [(a["file"][:40], a["why"]) for a in audit if not a["pass"]], "sets": log, "spent": round(run.spent(), 4)}, indent=1, ensure_ascii=False))
    r = publish(CH, cap)
    print(json.dumps({k: r[k] for k in ("status", "published", "total_usd", "free_share", "this_run")}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", type=float, default=3.9)
    main(ap.parse_args().cap)
