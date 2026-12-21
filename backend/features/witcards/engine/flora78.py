"""Root (20 Dec): grounded floral-formula fixes from the cached NCERT Morphology chapter (kebo105.pdf, 2026-27 text), $0.
The PDF draws the floral formulas as vector glyphs, so the text layer keeps only '⊕'; the formula was read from the cached PDF page
rendered at 220 dpi (pdfplumber), and every edit quotes both the text-layer lines and that rendered reading in the card's history.
  python -m features.witcards.engine.flora78 [--apply]"""
import hashlib
import json
import sys
from datetime import datetime, timezone

from . import kit  # noqa: F401  -- kit before figgate (import order)
from . import figgate, figlock
from .core import db
from .fallbacks import store_spec
from .tex77 import _svg

SRC = "https://ncert.nic.in/textbook/pdf/kebo105.pdf (cached wc_harvest 12be5a20a37a02f21aedbf57717e9bc8)"
SOL_QUOTE = {
    "source": SRC + ", page 15, section 5.9 Solanaceae",
    "text_layer": ["Flower: bisexual, actinomorphic", "Calyx: sepals five, united, persistent, valvate aestivation",
                   "Corolla: petals five, united; valvate aestivation", "Androecium: stamens five, epipetalous",
                   "Gynoecium: bicarpellary obligately placed, syncarpous; ovary superior, bilocular, placenta swollen with many ovules, axile",
                   "Floral Formula: ⊕   (the rest of the line is drawn as vector glyphs, not text)"],
    "rendered_page": "Floral Formula: ⊕ ⚥ K₍₅₎ C₍₅₎ A₅ G̲₍₂₎ - an arc over C₍₅₎ A₅ (epipetalous), a line under G (superior ovary)",
}
MUS_QUOTE = {
    "source": SRC + ", page 13, Figure 5.16 (Floral diagram with floral formula, mustard)",
    "text_layer": ["⊕ K2+2 C4 A2+4 G(2)   (the ⚥ glyph is drawn as a vector, so the text layer drops it)",
                   "⚥ for bisexual plants, ⊕ for actinomorphic"],
    "rendered_page": "⊕ ⚥ K₂₊₂ C₄ A₂₊₄ G̲₍₂₎",
}
SOL_ID, MUS_ID = "wc-bio11-mofp-v3-061", "wc-bio11-mofp-v3-160"
SOL_OLD = r"\oplus \text{ } \text{\={Q}} \text{ } K_{(5)} C_{(5)}"
SOL_NEW = r"\oplus\;\text{⚥}\;\mathrm{K}_{(5)}\;\overparen{\mathrm{C}_{(5)}\;\mathrm{A}_{5}}\;\underline{\mathrm{G}}_{(2)}"
SOL_SPEC = {"family": "floral", "formula": "⊕ ⚥ K(5) C(5) A5 G(2)", "symmetry": "actinomorphic", "sex": "bisexual", "epipetalous": True,
            "ovary": "superior", "placentation": "axile", "family_name": "Solanaceae"}
MUS_OLD, MUS_NEW = "⊕ K2+2 C4 A2+4 G(2)", "⊕ ⚥ K2+2 C4 A2+4 G(2)"


def run(apply: bool) -> dict:
    W = db()["witcards"]
    now = datetime.now(timezone.utc).isoformat()
    res = {"solanaceae": {}, "mustard": {}, "errors": []}
    d = W.find_one({"id": SOL_ID}, {"_id": 0})
    if d.get("formula") != SOL_OLD:
        res["errors"].append("Solanaceae formula is not the expected corrupted one - nothing done")
        return res
    s = _svg({SOL_ID: SOL_NEW})[SOL_ID]
    after = {**d, "formula": SOL_NEW}
    errs = kit.validate(SOL_SPEC) + figgate.number_problems(after, SOL_SPEC)
    res["solanaceae"] = {"formula_before": SOL_OLD, "formula_after": SOL_NEW, "svg_error": s.get("error"), "kit_validator": errs,
                         "figure_before": d["figure"].get("spec"), "figure_after": SOL_SPEC if not errs else "unchanged (gist face)",
                         "quote": SOL_QUOTE, "locked": bool(figlock.locked(d))}
    if s.get("error"):
        res["errors"].append("Solanaceae LaTeX: " + s["error"])
    elif apply:
        doc = {k: v for k, v in d.items() if k not in ("hash", "created_at")}
        doc.update(formula=SOL_NEW, formula_svg=s["svg"], glyphs=s["glyphs"])
        h = hashlib.sha256(json.dumps(doc, sort_keys=True, default=str).encode()).hexdigest()[:16]
        W.update_one({"id": SOL_ID}, {"$set": {"formula": SOL_NEW, "formula_svg": s["svg"], "glyphs": s["glyphs"], "hash": h},
                                      "$push": {"text_history": {"at": now, "field": "formula", "old": SOL_OLD, "quote": SOL_QUOTE,
                                                                 "event": "root 20 Dec: grounded floral formula (NCERT 5.9 Solanaceae)"}}})
        if not errs and not figlock.locked(d):
            fig = store_spec(SOL_SPEC, "Drawn by Wit Cards from the NCERT floral formula")
            W.update_one({"id": SOL_ID}, {"$set": {"figure": fig}, "$push": {"figure_history": {
                "at": now, "event": "root 20 Dec: floral kit figure from the NCERT formula (validator + number gate passed)",
                "old_family": (d.get("figure") or {}).get("family"), "old": d.get("figure"), "quote": SOL_QUOTE}}})
            figlock.lock(SOL_ID, "root 20 Dec: NCERT-grounded floral kit figure (Solanaceae)")
    m = W.find_one({"id": MUS_ID}, {"_id": 0, "core": 1})
    core = str(m.get("core") or "")
    if MUS_OLD not in core or MUS_NEW in core:
        res["errors"].append("Mustard core: expected formula not found")
    else:
        res["mustard"] = {"field": "core", "before": MUS_OLD, "after": MUS_NEW, "quote": MUS_QUOTE}
        if apply:
            W.update_one({"id": MUS_ID}, {"$set": {"core": core.replace(MUS_OLD, MUS_NEW)}, "$push": {"text_history": {
                "at": now, "field": "core", "old": core, "quote": MUS_QUOTE, "event": "root 20 Dec: ⚥ restored from NCERT Figure 5.16"}}})
    res["applied"] = apply
    if apply:
        json.dump(res, open("/app/memory/product/phase76/flora78_result.json", "w"), indent=1, ensure_ascii=False)
    return res


if __name__ == "__main__":
    r = run("--apply" in sys.argv)
    print(json.dumps({"errors": r["errors"], "kit_validator": r["solanaceae"].get("kit_validator"), "svg": r["solanaceae"].get("svg_error"),
                      "locked_before": r["solanaceae"].get("locked"), "mustard": bool(r["mustard"])}, ensure_ascii=False))
