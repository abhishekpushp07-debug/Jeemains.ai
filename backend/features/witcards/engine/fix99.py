"""Root (iteration 99): $0 repairs for the textgate99 hits. Every old figure is kept in figure_history; text edits record the old value."""
import re
import sys
from datetime import datetime, timezone

from . import textgate99 as TG
from .content_audit import keyfact_specs
from .core import db
from .fallbacks import store_spec
from .gold import concept_figure
from .texfix import tex_to_unicode

MAP = {k: v for k, v in TG.LATEX.items() if v}
NOW = lambda: datetime.now(timezone.utc).isoformat()  # noqa: E731
HAND = {  # the four cards root named (iteration_99 report)
    "wc-math11-s-v3-026": {"example": "Illustrative example: Data: 1, 2, 9. Median = 2. M.D.(2) = (|1-2|+|2-2|+|9-2|)/3 = (1+0+7)/3 = 2.67. "
                                      "Try the mean (4): M.D.(4) = (|1-4|+|2-4|+|9-4|)/3 = (3+2+5)/3 = 3.33. 2.67 < 3.33."},
    "wc-math11-tf-v3-012": {"example": "Illustrative example: Convert 40° 20′ to radians. Step 1: 20′ = 20/60 = 1/3 degree. Step 2: total = "
                                       "40 + 1/3 = 121/3 degrees. Step 3: (121/3) × (π/180) = 121π/540 radians. Step 4: 121π/540 ≈ 0.70 rad."},
}


def _latex_fix(t: str) -> str:
    def rep(m):
        if m.group(2) and m.group(2) in MAP:
            return f"{m.group(1)} {MAP[m.group(2)]} {m.group(3)}"
        if m.group(5) and m.group(5) in MAP:
            return f"{m.group(4)} {MAP[m.group(5)]} {m.group(6)}"
        return m.group(0)
    for _ in range(3):
        t2 = TG.LATEX_RE.sub(rep, t)
        if t2 == t:
            break
        t = t2
    return t


def _fig(W, c, spec, why):
    if c.get("figure_locked"):
        # root (iteration 100): a named fix owns this figure. Phase 136: same family too - the worked-angle pass read
        # sin(-30°) as 30° and flipped the two locked trig figures (tf-v3-116/-168) back every postgate cycle (278 history rows)
        return False
    fig = store_spec(spec, "Drawn by Wit Cards from the card")
    if not fig:
        return False
    W.update_one({"id": c["id"]}, {"$set": {"figure": fig}, "$push": {"figure_history": {
        "at": NOW(), "event": f"iteration-99: {why}", "old_family": (c.get("figure") or {}).get("family"), "old": c.get("figure")}}})
    return True


def _cardface(W, c, why):
    """Root (iteration 101): a typed chip (number / formula / symbol / noun phrase), else no chip - the key term and the whole gist."""
    for sp in keyfact_specs(c):
        if sp["chip"] and TG.chip_bad(sp["chip"]):
            continue
        if _fig(W, c, sp, why + ("" if sp["chip"] else " (no typed chip: term + whole gist)")):
            return "cardface" if sp["chip"] else "gist"
    return None


def run(apply: bool) -> dict:
    W = db()["witcards"]
    flagged = TG.scan()
    out = {"hand": [], "latex_text": [], "flow_rebuilt": [], "cardface": [], "angle": [], "left": {}}
    for i, edits in HAND.items():
        old = W.find_one({"id": i}, {"example": 1})
        if apply and old.get("example") != edits["example"]:
            W.update_one({"id": i}, {"$set": edits, "$push": {"text_history": {"at": NOW(), "event": "iteration-99 hand fix", "old": old.get("example")}}})
        out["hand"].append(i)
    for i, g in flagged.items():
        c = W.find_one({"id": i}, {"_id": 0})
        sp = (c.get("figure") or {}).get("spec") or {}
        fields = [f for f in g.get("latex_word", []) if f != "figure"]
        if fields:
            new = {f: _latex_fix(str(c.get(f) or "")) for f in fields}
            if apply:
                W.update_one({"id": i}, {"$set": new, "$push": {"text_history": {"at": NOW(), "event": "iteration-99 LaTeX word -> symbol",
                                                                                   "old": {f: c.get(f) for f in fields}}}})
            out["latex_text"].append(i)
            c.update(new)
        fam = sp.get("family")
        bad_fig = ("figure" in g.get("latex_word", []) or "figure" in g.get("paren", []) or g.get("title_step") or g.get("weak_step"))
        if fam == "flow" and bad_fig:
            spec = concept_figure({**c, "formula": tex_to_unicode("$" + c["formula"] + "$") if c.get("formula") else None} if False else c)
            spec["steps"] = [_latex_fix(tex_to_unicode(s) if "\\" in s else s) for s in spec.get("steps") or []]
            if len(spec["steps"]) >= 2 and not TG.check({**c, "figure": {"spec": spec}}).get("title_step") and \
                    not any(TG._weak(s) for s in spec["steps"][1:]) and (not apply or _fig(W, c, spec, "flow boxes rebuilt (notation kept, no aside)")):
                out["flow_rebuilt"].append(i)
            elif not apply or _cardface(W, c, "flow could not be rebuilt cleanly -> key-fact card face"):
                out["cardface"].append(i)
            else:
                out["left"][i] = g
        elif fam == "cardface" and g.get("weak_chip"):
            r = _cardface(W, c, "weak chip rebuilt") if apply else "cardface"
            (out["cardface"].append(i) if r else out["left"].__setitem__(i, g))
        elif g.get("angle_fig"):
            ang = sorted(TG._angles(str(c.get("example") or "")) or TG._angles(c["title"]))[0]
            d, m = int(ang), round((ang - int(ang)) * 60)
            spec = {**sp, "deg": ang, "caption": (f"Worked angle: {d}° {m}′" if m else f"Worked angle: {d}°")}
            if not apply or _fig(W, c, spec, "angle figure set to the card's worked angle"):
                out["angle"].append(i)
            else:
                out["left"][i] = g
        elif set(g) - {"latex_word"}:
            out["left"][i] = g
    return out


if __name__ == "__main__":
    import json
    from collections import Counter
    from .supervised import require_preview
    require_preview("fix99")
    r = run("--apply" in sys.argv)
    print(json.dumps({k: len(v) for k, v in r.items()}))
    print("left by gate", Counter(k for v in r["left"].values() for k in v))
    json.dump(r, open("/app/memory/product/phase62/fix99.json", "w"), indent=1, ensure_ascii=False, default=str)
