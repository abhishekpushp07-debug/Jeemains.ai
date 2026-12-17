"""Phase 61, root's gold re-review (iteration_87): the remaining Laws of Motion fixes, through the new code gates.
Reserve bucket, cap $0.40. Content: real traps (v3-050/063/060), Unicode titles (v3-076/077), v3-019 moved to the section of
its idea (4.7), near duplicates confirmed by the dupe gate are hidden and aliased to the card kept. Figures: re-specified /
re-drawn, each through the collision gate + the free-body / direction gates + the per-card judge.
    cd /app/backend && python -m features.witcards.engine.fix61b"""
import json

from . import figures as F
from . import kit
from . import verify as V
from .core import FIG_PREFIX, Run, db
from .gold import OUT, _store_fig, rules

P = "wc-phy11-lom-"
TEXT = {
    "v3-050": {"trap": "Thinking internal forces change no momentum at all: they change each skater's momentum; only the total stays zero."},
    "v3-063": {"trap": "Drawing the forces tail to tail: the polygon test needs every arrow to start at the previous arrow's head."},
    "v3-060": {"trap": "Calling an action-reaction pair 'balanced': those two forces act on different bodies, so they never put one particle in equilibrium."},
    "v3-076": {"title": "Maximum Static Friction: fₛ ≤ μₛN"},
    "v3-077": {"title": "Kinetic Friction: fₖ = μₖN"},
}
MOVE = {"v3-019": "s06"}  # internal forces and the centre of mass belong to 4.7 Conservation of Momentum
FIGS = {
    "v3-016": {"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "shape": "block", "on": "surface", "t": 0.3}],
               "forces": [{"on": "A", "dir": "right", "label": "v", "kind": "velocity"}], "notes": [{"x": 0.5, "y": 0.12, "text": "inertial frame: a = 0"}]},
    "v3-093": "SAME-NO-RADIUS",
    "v3-106": {"family": "movable_pulley"},
    "v3-050": {"family": "pair", "kind": "push", "a": "B 70 kg", "b": "A 50 kg", "label_a": "F on B", "label_b": "F on A", "note": "Δp_A = +175, Δp_B = −175 kg m/s"},
    "08": {"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "shape": "block", "on": "surface", "label": "m"}],
           "forces": [{"on": "A", "dir": "up", "label": "R"}, {"on": "A", "dir": "down", "label": "mg"}, {"on": "A", "dir": "down", "label": "a = 2 m/s²", "kind": "accel"}]},
    "07": "ADD-MG",
    "v3-078": {"family": "mechanics", "surface": {"type": "floor"},
               "bodies": [{"id": "A", "label": "A", "t": 0.25}, {"id": "B", "label": "B", "t": 0.72}],
               "forces": [{"on": "A", "dir": "left", "label": "f₁", "at": "contact"}, {"on": "A", "dir": "up", "label": "N"}, {"on": "A", "dir": "down", "label": "mg"},
                          {"on": "B", "dir": "left", "label": "f₂", "at": "contact"}, {"on": "B", "dir": "up", "label": "N"}, {"on": "B", "dir": "down", "label": "mg"}],
               "notes": [{"x": 0.5, "y": 0.08, "text": "big face A, small face B: f₁ = f₂ = μN"}]},
    "v3-105": "ADD-MG",
    "v3-112": {"family": "mechanics", "surface": {"type": "floor"},
               "bodies": [{"id": "A", "label": "A", "t": 0.3}, {"id": "B", "label": "B", "t": 0.64}], "strings": [{"from": "A", "to": "B"}],
               "forces": [{"on": "B", "dir": "right", "label": "F = 10 N"}, {"on": "A", "dir": "right", "label": "a = 2 m/s²", "kind": "accel"}],
               "notes": [{"x": 0.48, "y": 0.1, "text": "system A + B: T is internal, only F is external"}]},
}
FIGS["v3-096"] = "SAME-NO-RADIUS"
REDRAW = ["v3-075", "03", "v3-104", "v3-020", "04", "v3-009", "v3-026", "v3-027"]


def main():
    run = Run("jee-phy-11-laws-of-motion-fix87", cap=0.40, bucket="reserve")
    g = json.load(open(OUT))
    cards = {c["id"]: c for c in g["cards"]}
    W = db()["witcards"]
    rep = {"text": [], "moved": [], "dupes": [], "figures": {}}
    tags = {d["subtopic_id"].rsplit("-", 1)[1]: d["ncert"] for d in W.find({"chapter_id": "jee-phy-11-laws-of-motion", "hidden": {"$ne": True}}, {"subtopic_id": 1, "ncert": 1})}
    for k, ch in TEXT.items():
        W.update_one({"id": P + k}, {"$set": ch})
        cards[P + k].update(ch)
        rep["text"].append(k)
    for k, sub in MOVE.items():
        d = W.find_one({"id": P + k})
        new_sub = d["subtopic_id"].rsplit("-", 1)[0] + "-" + sub
        W.update_one({"id": P + k}, {"$set": {"subtopic_id": new_sub, "ncert": tags[sub]}})
        cards[P + k].update({"subtopic_id": new_sub, "ncert": tags[sub]})
        rep["moved"].append((k, tags[sub]))
    # near-duplicate gate on the live chapter: code candidates, Haiku confirms; the dropped card is hidden + aliased
    live = list(W.find({"chapter_id": "jee-phy-11-laws-of-motion", "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "example": 1, "aliases": 1}))
    pairs = V.dupe_candidates(live)
    for keep, drop, _ in V.dupe_judge(run, live, pairs, "p61-fix87"):
        a, b = live[keep], live[drop]
        if W.find_one({"id": b["id"], "hidden": True}) or W.find_one({"id": a["id"], "hidden": True}):
            continue
        W.update_one({"id": b["id"]}, {"$set": {"hidden": True}})
        W.update_one({"id": a["id"]}, {"$addToSet": {"aliases": {"$each": [b["id"]] + list(b.get("aliases") or [])}}})
        rep["dupes"].append({"kept": a["id"], "hidden": b["id"], "titles": (a["title"], b["title"])})
    rep["dupe_candidates"] = len(pairs)
    used = {FIG_PREFIX + d["figure"]["key"] for d in W.find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})}
    run.tag = "p61-fix87-vision"
    for k in list(FIGS) + REDRAW:
        cid = P + k
        spec = FIGS.get(k, "SAME")
        old = json.loads(json.dumps(g["specs"][cid]))
        if spec == "SAME":
            spec = old
        elif spec == "SAME-NO-RADIUS":
            spec = {**old, "radius_label": ""}
        elif spec == "ADD-MG":
            spec = old
            for b in spec["bodies"]:
                if not any(f.get("on") == b["id"] and f.get("dir") == "down" and "g" in str(f.get("label")) for f in spec["forces"]):
                    spec["forces"].append({"on": b["id"], "dir": "down", "label": "m₁g" if b.get("label") == "m₁" else ("m₂g" if b.get("label") == "m₂" else "mg")})
        c = dict(cards[cid], **{f: W.find_one({"id": cid})[f] for f in ("title", "example", "core", "gist")})
        probs = kit.card_figure_problems(dict(c, figure=spec)) + kit.collisions(kit.layout(spec))
        if probs or not _store_fig(c, spec, used, False):
            rep["figures"][k] = {"pass": False, "why": probs[:3] or c.get("_collide") or "render / duplicate"}
            continue
        ok, why = F.judge_kit(run, c, f"http://localhost:8001/api/witcards/fig/{c['_fig']['key']}")
        rep["figures"][k] = {"pass": ok, "why": why, "key": c["_fig"]["key"]}
        if ok:
            W.update_one({"id": cid}, {"$set": {"figure": c["_fig"]}})
            g["specs"][cid] = spec
            cards[cid]["figure"] = c["_fig"]
    g["fix61b"] = rep
    json.dump(g, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    # every gate over the live chapter
    gates = {"rules": [], "figure": [], "collisions": []}
    for d in W.find({"chapter_id": "jee-phy-11-laws-of-motion", "hidden": {"$ne": True}}, {"_id": 0}):
        spec = g["specs"].get(d["id"])
        r = [x for x in rules(d, "") if not x.startswith(("core ", "copied"))]
        if r:
            gates["rules"].append((d["id"][13:], r))
        f = kit.card_figure_problems(dict(d, figure=spec))
        if f:
            gates["figure"].append((d["id"][13:], f))
        if kit.collisions(kit.layout(spec)):
            gates["collisions"].append(d["id"][13:])
    print(json.dumps({"text": rep["text"], "moved": rep["moved"], "dupes": rep["dupes"], "candidates": len(pairs),
                      "figures": {k: (v["pass"], str(v["why"])[:90]) for k, v in rep["figures"].items()}, "gates": gates}, ensure_ascii=False, indent=0))
    print("spent", round(run.spent(), 4))


if __name__ == "__main__":
    main()
