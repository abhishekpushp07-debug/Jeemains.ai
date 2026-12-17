"""Phase 62 (root, item 5): Units and Measurement $0-AI figure pass - text-structured figures replaced with the measurement
templates (only the per-card vision judge spends). Specs are set by hand from each card's own numbers.
    cd /app/backend && python -m features.witcards.engine.fix62units"""
import json

from . import figures as F
from . import kit
from .core import FIG_PREFIX, Run, db
from .gold import _store_fig

CH = "jee-phy-11-units-and-measurement"
OUT = f"/app/memory/product/phase62/{CH}.json"
P = "wc-phy11-uam-v3-"
SF = lambda v, t=None: {"family": "sigfig", "value": v, **({"title": t} if t else {})}
D = lambda terms, note=None: {"family": "dims", "terms": terms, **({"note": note} if note else {})}
SPECS = {
    "015": SF("2.64", "reliable digits + the first uncertain one"), "016": SF("1.62", "more significant figures = more precise"),
    "018": SF("2.308 × 10^-1", "unit change: same significant figures"), "019": SF("285.6"), "020": SF("2.307"), "021": SF("0.0045"),
    "022": SF("0.002308"), "023": SF("4600"), "024": SF("1.23 × 10^4", "12300 written to show 3 significant figures"), "025": SF("4.700"),
    "026": SF("3.500"), "027": SF("4.700 × 10^3"), "028": SF("4.7 × 10^-3"), "029": SF("2.0300"), "041": SF("1.20 × 10^2", "1.20 m = 1.20 × 10² cm"),
    "030": {"family": "magnitude", "a": 3.2, "b": 6}, "031": {"family": "magnitude", "a": 4.7, "b": 3}, "032": {"family": "magnitude", "a": 5.8, "b": 2},
    "038": {"family": "rounding", "value": "1.743", "keep": 2}, "039": {"family": "rounding", "value": "3.1416", "keep": 2},
    "036": {"family": "rounding", "value": "663.821", "keep": 1, "note": "sum: fewest decimal places is 227.2 g (1 dp)"},
    "037": {"family": "rounding", "value": "4.7833", "keep": 1, "note": "5.74 / 1.2: fewest sig figs is 2, so 4.8 g/cm³"},
    "034": SF("3.142", "π kept to more digits than the data"),
    "017": {"family": "vernier", "reading_mm": 23.4},
    "011": {"family": "parallax", "baseline": "ds (arc)", "distance": "r", "object": "centre", "note": "dθ = ds / r  (radian)"},
    "013": {"family": "parallax", "baseline": "arc = r", "distance": "r", "object": "centre", "note": "1 radian: the arc equals the radius"},
    "042": D([{"name": "[F]", "M": 1, "L": 1, "T": -2}], "[F] = M L T⁻²"),
    "044": D([{"name": "F", "M": 1, "L": 1, "T": -2}, {"name": "W = mg", "M": 1, "L": 1, "T": -2}]),
    "045": D([{"name": "v", "L": 1, "T": -1}, {"name": "u + a t", "L": 1, "T": -1}], "every term: L T⁻¹"),
    "047": D([{"name": "x", "L": 1}, {"name": "v t²", "L": 1, "T": 1}]),
    "048": D([{"name": "E", "M": 1, "L": 2, "T": -2}, {"name": "m v²", "M": 1, "L": 2, "T": -2}], "balanced ✓ yet the ½ cannot be checked"),
    "050": D([{"name": "ΔL / L"}], "dimensionless: M⁰ L⁰ T⁰"),
    "052": D([{"name": "KE (joule)", "M": 1, "L": 2, "T": -2}, {"name": "KE (erg)", "M": 1, "L": 2, "T": -2}]),
    "053": D([{"name": "T", "T": 1}, {"name": "√(l / g)", "T": 1}]),
    "055": D([{"name": "F", "M": 1, "L": 1, "T": -2}, {"name": "m v² / r", "M": 1, "L": 1, "T": -2}]),
    "056": D([{"name": "ω t"}], "sin(ωt): ωt must be dimensionless"),
    "058": D([{"name": "½ m v² (energy)", "M": 1, "L": 2, "T": -2}, {"name": "m a (force)", "M": 1, "L": 1, "T": -2}]),
    "059": D([{"name": "s", "L": 1}, {"name": "u t + ½ a t²", "L": 1}]),
}


def main(CH=CH, P=P, SPECS=SPECS, OUT=OUT, redo_all=False, cap=0.05):
    run = Run(CH + "-figpass", cap=cap, bucket="physics")
    run.tag = "p62-uam-figpass-vision"
    o = json.load(open(OUT))
    W = db()["witcards"]
    used = {FIG_PREFIX + d["figure"]["key"] for d in W.find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})}
    redo = set(SPECS) if redo_all else {k for k, v in o.get("figpass", {}).items() if not (isinstance(v, dict) and v["pass"])} | (set(SPECS) - set(o.get("figpass", {})))
    res = {k: v for k, v in o.get("figpass", {}).items() if k not in redo}
    for short, spec in SPECS.items():
        if short not in redo:
            continue
        cid = P + short
        d = W.find_one({"id": cid, "hidden": {"$ne": True}}, {"_id": 0})
        if not d:
            res[short] = "not live"
            continue
        c = dict(d)
        hits = kit.collisions(kit.layout(spec)) or kit.card_figure_problems(dict(c, figure=spec))
        if hits or not _store_fig(c, spec, used, False):
            res[short] = f"gate: {hits[:1] or c.get('_collide') or 'duplicate'}"
            continue
        ok, why = F.judge_kit(run, c, f"http://localhost:8001/api/witcards/fig/{c['_fig']['key']}")
        res[short] = {"pass": ok, "why": why[:90]}
        if ok:
            W.update_one({"id": cid}, {"$set": {"figure": c["_fig"]}})
            o["specs"][cid] = spec
    o["figpass"] = res
    json.dump(o, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    live = list(W.find({"chapter_id": CH, "hidden": {"$ne": True}}, {"id": 1}))
    text = sum(1 for x in live if (o["specs"].get(x["id"]) or {}).get("family") in ("compare", "flow", "tree", "venn"))
    print(json.dumps({k: (v if isinstance(v, str) else (v["pass"], v["why"][:60])) for k, v in res.items()}, ensure_ascii=False))
    print("live", len(live), "text figures", text, f"({100 * text / len(live):.0f} %)", "spent", round(run.spent(), 4))


if __name__ == "__main__":
    main()
