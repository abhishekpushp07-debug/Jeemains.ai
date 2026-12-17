"""Phase 61 fix pocket, rule 4: the gold chapter's last concept-flow / unresolved figures replaced with real diagrams.
The specs are written by hand (builder) on the code-drawn templates; each is rendered, kept unique app-wide and judged ALONE
with its own card by the same vision judge as every other figure. Nothing else on the card changes.
    cd /app/backend && python -m features.witcards.engine.fix61figs"""
import json

from . import figures as F
from . import kit
from .core import FIG_PREFIX, Run, db
from .gold import CH, OUT, _store_fig

P = "wc-phy11-lom-"
SPECS = {
    "v3-020": {"family": "coin_card", "note": "coin stays at rest, then falls in"},
    "v3-031": {"family": "mechanics", "surface": {"type": "floor"},
               "bodies": [{"id": "A", "shape": "car", "label": "", "t": 0.3}, {"id": "B", "shape": "ball", "label": "", "on": "free", "x": 0.68, "y": 0.35}],
               "forces": [{"on": "A", "dir": "right", "label": "a = 2 m/s²", "kind": "accel"},
                          {"on": "B", "dir": "down", "label": "mg"}, {"on": "B", "dir": "right", "label": "u_x", "kind": "velocity"}],
               "notes": [{"x": 0.68, "y": 0.08, "text": "after release: a_x = 0"}]},
    "v3-035": {"family": "collision", "before": [{"label": "m", "v": "u = +12 m/s", "dir": "right", "shape": "ball"}],
               "after": [{"label": "m", "v": "v = −12 m/s", "dir": "left", "shape": "ball"}], "before_label": "Before", "after_label": "After"},
    "02": {"family": "rocket", "mass": "m", "v_rel": "v_rel", "thrust": "F = v_rel dm/dt"},
    "04": {"family": "pair", "kind": "contact", "stack": True, "a": "Book", "b": "Table", "label_a": "N on book",
           "label_b": "N on table", "note": "N = N′ = 1.96 N, on different bodies"},
    "v3-046": {"family": "pair", "kind": "magnet", "a": "Magnet A", "b": "Nail B", "label_a": "F on magnet", "label_b": "F on nail", "note": "each acts on a different body"},
    "v3-042": {"family": "pair", "kind": "push", "a": "Piston", "b": "Crankshaft", "label_a": "F on piston", "label_b": "F on crankshaft",
               "note": "internal pair: sum = 0 for the engine"},
    "v3-043": {"family": "pair", "kind": "magnet", "a": "A", "b": "B", "label_a": "5 N on A", "label_b": "5 N on B", "note": "contact or not, forces come in pairs"},
    "v3-038": {"family": "pair", "kind": "gravity", "a": "Stone", "b": "Earth", "label_a": "F on stone", "label_b": "F on Earth", "note": "19.6 N each, opposite"},
    "v3-047": {"family": "walk", "forward": "right", "label_foot": "f on foot", "label_ground": "push on ground", "note": "foot pushes ground back, ground pushes foot forward"},
    "v3-050": {"family": "pair", "kind": "push", "a": "A 50 kg", "b": "B 70 kg", "label_a": "F on A", "label_b": "F on B", "note": "Δp_A = −Δp_B"},
    "v3-051": {"family": "collision", "before": [{"label": "10 kg", "v": "20 m/s", "dir": "right"}],
               "after": [{"label": "6 kg", "v": "0", "dir": "left"}, {"label": "4 kg", "v": "50 m/s", "dir": "right"}],
               "before_label": "Before: P = 200 kg m/s", "after_label": "After: 4 × 50 + 6 × 0 = 200"},
    "06": {"family": "vectors", "axes": False, "chain": True, "resultant": None, "note": "head to tail: the triangle closes, ΣF = 0",
           "vectors": [{"deg": 0, "len": 0.6, "label": "F₁ = 3 N"}, {"deg": 90, "len": 0.8, "label": "F₂ = 4 N"}, {"deg": 233.13, "len": 1.0, "label": "F₃ = 5 N"}]},
    "v3-064": {"family": "axes3d", "f": [0.5, 0.8, 0.7], "label": "F"},
    "v3-066": {"family": "mechanics", "ceiling": True, "bodies": [{"id": "A", "label": "m", "on": "hang", "from_x": 0.38, "angle": 40, "length": 0.6, "angle_label": "θ"}],
               "forces": [{"on": "A", "dir": "string", "label": "T"}, {"on": "A", "dir": "right", "label": "P"}, {"on": "A", "dir": "down", "label": "mg"}]},
    "v3-072": {"family": "rope", "at": 0.5, "force": "F = 50 N", "note": "a = 5 m/s²: T(x) = (M x / L) a = 25 N at x = L/2"},
    "v3-078": {"family": "mechanics", "surface": {"type": "floor"},
               "bodies": [{"id": "A", "label": "big face", "t": 0.25}, {"id": "B", "label": "small face", "t": 0.72}],
               "forces": [{"on": "A", "dir": "left", "label": "f₁", "at": "contact"}, {"on": "A", "dir": "up", "label": "N"},
                          {"on": "B", "dir": "left", "label": "f₂", "at": "contact"}, {"on": "B", "dir": "up", "label": "N"}],
               "notes": [{"x": 0.5, "y": 0.1, "text": "f₁ = f₂ = μN = 10 N"}]},
    "v3-079": {"family": "rolling", "note": "f_r ≈ f_slide / 100: N acts just ahead of the lowest point"},
    "v3-082": {"family": "pair", "kind": "tension", "a": "A 2 kg", "b": "B 3 kg", "label_a": "T on A", "label_b": "T on B", "note": "same T, same a = 3 m/s² (F = 15 N on B)"},
    "v3-092": {"family": "lean", "angle": 40},
    "v3-097": {"family": "circle", "plane": "horizontal", "bodies": [{"id": "P", "at_deg": 60, "label": ""}],
               "forces": [{"on": "P", "dir": "centre", "label": "a_c = 2 m/s²", "kind": "accel"}, {"on": "P", "dir": "tangent", "label": "a_t = 2 m/s²", "kind": "accel"}],
               "radius_label": "R"},
    "v3-112": {"family": "mechanics", "surface": {"type": "floor"},
               "bodies": [{"id": "A", "label": "A", "t": 0.6}, {"id": "B", "label": "B", "t": 0.36}],
               "forces": [{"on": "A", "dir": "right", "label": "F = 10 N"}, {"on": "B", "dir": "right", "label": "a = 2 m/s²", "kind": "accel"}],
               "notes": [{"x": 0.48, "y": 0.1, "text": "system A + B: only F is external"}]},
    "v3-100": {"family": "mechanics", "surface": {"type": "none"}, "bodies": [{"id": "A", "shape": "ball", "label": "m", "on": "free", "x": 0.5, "y": 0.5}],
               "forces": [{"on": "A", "dir": "up", "label": "T = 25 N"}, {"on": "A", "dir": "down", "label": "mg = 20 N"}]},
    "v3-104": {"family": "pair", "kind": "contact", "stack": True, "a": "Block 2 kg", "b": "Cylinder 25 kg", "label_a": "N on block",
               "label_b": "N on cylinder", "note": "never cancel: different bodies"},
    "v3-032": "RERENDER",
    "v3-010": {"family": "double_incline", "angle": 10, "note": "h = 0.2 m on both sides; θ = 10° gives d = 1.15 m"},
    "v3-012": {"family": "mechanics", "surface": {"type": "floor"},
               "bodies": [{"id": "A", "label": "50 kg", "t": 0.28}, {"id": "B", "label": "5 kg", "t": 0.7}],
               "forces": [{"on": "A", "dir": "right", "label": "100 N"}, {"on": "B", "dir": "right", "label": "10 N"}],
               "notes": [{"x": 0.5, "y": 0.1, "text": "same a = 2 m/s²: 10× the inertia needs 10× the force"}]},
    "v3-026": {"family": "graph", "x": {"label": "t (s)", "min": 0, "max": 4}, "y": {"label": "p (kg m/s)", "min": 0, "max": 35},
               "curves": [{"fn": "10+5*x", "label": "slope = Δp/Δt = F"}], "points": [{"x": 0, "y": 10, "label": ""}, {"x": 4, "y": 30, "label": ""}]},
    "v3-068": {"family": "pair", "kind": "push", "a": "Hand", "b": "Wall", "label_a": "F on hand", "label_b": "F on wall",
               "note": "electron clouds repel: contact force is electrical"},
    "v3-105": {"family": "mechanics", "surface": {"type": "table"}, "pulleys": [{"id": "P"}],
               "bodies": [{"id": "A", "label": "m₁", "t": 0.4}, {"id": "B", "label": "m₂", "on": "hang", "pulley": "P", "length": 0.45}],
               "strings": [{"from": "A", "over": "P"}],
               "forces": [{"on": "A", "dir": "string", "label": "T"}, {"on": "A", "dir": "up", "label": "N"},
                          {"on": "B", "dir": "up", "label": "T"}, {"on": "B", "dir": "down", "label": "m₂g"}]},
}


def main():
    run = Run(CH + "-v3", cap=3.6, bucket="p61")
    run.tag = "p61-gold-vision"
    g = json.load(open(OUT))
    cards = {c["id"]: c for c in g["cards"]}
    used = {FIG_PREFIX + d["figure"]["key"] for d in db()["witcards"].find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})}
    res = dict(g.get("fix61figs") or {})
    for short, spec in SPECS.items():
        cid = P + short
        if (res.get(cid, {}).get("pass") or res.get(cid, {}).get("live_by_builder")) and (g["specs"].get(cid) == spec or spec == "RERENDER"):
            continue  # already live with this spec
        c = dict(cards[cid])
        if spec == "RERENDER":  # live spec drawn again after the frame fix (it was cropped), judged again
            spec = g["specs"][cid]
        probs = kit.card_figure_problems(dict(c, figure=spec))
        if probs or not _store_fig(c, spec, used, False):
            res[cid] = {"pass": False, "why": "; ".join(probs) or "render / duplicate"}
            continue
        ok, why = F.judge_kit(run, c, f"http://localhost:8001/api/witcards/fig/{c['_fig']['key']}")
        res[cid] = {"pass": ok, "why": why, "key": c["_fig"]["key"]}
        if ok:
            db()["witcards"].update_one({"id": cid}, {"$set": {"figure": c["_fig"]}})
            cards[cid]["figure"] = c["_fig"]
            g["specs"][cid] = spec
    g["fix61figs"] = res
    json.dump(g, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({k: (v["pass"], v["why"]) for k, v in res.items()}, ensure_ascii=False, indent=0))
    print("pass", sum(v["pass"] for v in res.values()), "of", len(res), "| spent", round(run.spent(), 4))


if __name__ == "__main__":
    main()
