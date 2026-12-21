"""Root (20 Dec): approved TeX / text fixes, explicit per-item edits only (no blanket regex), $0.
 1. units: 11 per-formula rewrites to upright units with a thin space, + H^2SO_4 -> H_2SO_4 (wc-chem12-apae-v3-055)
 2. word subscripts -> \\mathrm{} (\\text{} for a word with a hyphen or space: \\mathrm makes '-' a minus and drops spaces), ONLY
    from WHITELIST (descriptive words; never a 1-2 letter index - mp / bp / eq are root's explicit exceptions)
 3. the floral chip of wc-bio11-mofp-v3-061: rebuilt from the card's own floral formula only if the floral kit validator accepts
    it, else the gist face
 4. two garbled text fields (exact replacements)
Formula edits re-derive formula_svg + glyphs (importer.tex_to_svg / shrink_svg, the 64ex rule) and the card hash; face edits are
re-rendered by store_spec; every change is logged in figure_history / text_history. Locked figures are skipped and listed.
  python -m features.witcards.engine.tex77 [--apply]"""
import hashlib
import json
import re
import sys
from datetime import datetime, timezone

from . import kit  # noqa: F401  -- kit before figgate (import order)
from . import figlock
from .content_audit import keyfact_specs
from .core import db
from .fallbacks import store_spec

OUT = "/app/memory/product/phase76/tex77_result.json"
UNITS = {  # id: [(old, new), ...] - each must match the live formula exactly
    "wc-bio12-srifp-v3-084": [(r"25 \mu m \le d \le 50 \mu m", r"25\,\mu\mathrm{m} \le d \le 50\,\mu\mathrm{m}")],
    "wc-bio12-srifp-v3-080": [(r"25-50 \mu m", r"25\text{–}50\,\mu\mathrm{m}")],
    "wc-bio11-pihp-v3-086": [(r"20-25^{\circ}C", r"20\text{–}25\,^{\circ}\mathrm{C}")],
    "wc-bio11-pihp-v3-087": [(r"30^{\circ}C", r"30\,^{\circ}\mathrm{C}")],
    "wc-phy12-ce-v3-039": [(r"\times 100^{\circ}C", r"\times 100\,^{\circ}\mathrm{C}")],
    "wc-chem12-e-v3-065": [(r"1.35\,V", r"1.35\,\mathrm{V}")],
    "wc-chem12-tdafbe-v3-028": [(r"+0.34\,V", r"+0.34\,\mathrm{V}")],
    "wc-chem12-tdafbe-v3-030": [(r"+1.57\,V", r"+1.57\,\mathrm{V}")],
    "wc-chem12-tdafbe-v3-031": [(r"+0.77V", r"+0.77\,\mathrm{V}")],
    "wc-chem12-pbe-v3-149": [(r"180\,K", r"180\,\mathrm{K}")],
    "wc-chem12-apae-v3-055": [(r"[443K]", r"[443\,\mathrm{K}]"), (r"H^2SO_4", r"H_2SO_4")],
}
CAPWORDS = {"Earth", "Reactants", "Alcohol", "Amine", "Alkane", "Anaphase", "Metaphase", "Daughter", "Noble Gas", "X-ray"}
EXCEPT = {"mp", "bp", "eq", "in"}  # root's whitelist: 2-letter abbreviations named explicitly ("in" = inside / input, only as _{in})
# root (20 Dec): "ex" ONLY where it means external - never whitelisted globally; the 5 reviewed cases (all P_ex, NCERT Thermodynamics
# work / equilibrium against external pressure), applied with run_in(word="ex"). A new _{ex} needs its own review.
EX_REVIEWED = {"wc-chem11-t-v3-010", "wc-chem11-t-v3-011", "wc-chem11-t-v3-012", "wc-chem11-t-v3-013", "wc-chem11-t-v3-016"}
NOT_WORDS = {"a-h", "n-r"}  # index ranges, not words
TEXTS = {
    ("wc-chem11-h-v3-005", "example"): ("the formula is C₁H₂₍₁₎₊₂ = CH₄", "the formula CₙH₂ₙ₊₂ with n = 1 gives CH₄"),
    ("wc-math11-bt-v3-042", "core"): ("ⁿC₍ₙ₋₁₎/₂ and ⁿC₍ₙ₊₁₎/₂", "C(n, (n−1)/2) and C(n, (n+1)/2)"),
}
SUBW = re.compile(r"_\{([A-Za-z][A-Za-z\- ]+)\}")


def whitelisted(w: str) -> bool:
    if w in EXCEPT or w in CAPWORDS or w == "gamma":
        return True
    return len(w) >= 3 and w not in NOT_WORDS and bool(re.fullmatch(r"[a-z]+(?:[ -][a-z]+)*", w))


def wrap_subscripts(f: str) -> tuple[str, list]:
    hits = []

    def rep(m):
        w = m.group(1)
        if not whitelisted(w):
            return m.group(0)
        hits.append(w)
        return "_{\\text{%s}}" % w if re.search(r"[ -]", w) else "_{\\mathrm{%s}}" % w

    return SUBW.sub(rep, f), hits


def _svg(formulas: dict) -> dict:
    from features.witcards.importer import shrink_svg, tex_to_svg
    out = {}
    for i, r in tex_to_svg(formulas).items():
        if r.get("error"):
            out[i] = {"error": r["error"]}
            continue
        wx = float((re.search(r'width="([\d.]+)ex"', r["svg"]) or [0, 0])[1])
        if wx > 64:
            out[i] = {"error": f"too wide {wx:.0f}ex"}
            continue
        out[i] = dict(zip(("svg", "glyphs"), shrink_svg(r["svg"])))
    return out


def run(apply: bool) -> dict:
    W = db()["witcards"]
    now = datetime.now(timezone.utc).isoformat()
    res = {"units": [], "subscripts": [], "floral": None, "texts": [], "errors": [], "locked_skipped": []}
    new_f = {}
    for d in W.find({"hidden": {"$ne": True}, "formula": {"$type": "string"}}, {"_id": 0, "id": 1, "formula": 1}):
        f0 = f = d["formula"]
        for old, new in UNITS.get(d["id"], []):
            if old not in f:
                res["errors"].append({"id": d["id"], "error": f"unit text not found: {old}"})
                continue
            f = f.replace(old, new)
        if f != f0:
            res["units"].append({"id": d["id"], "before": f0, "after": f})
        f2, hits = wrap_subscripts(f)
        if hits:
            res["subscripts"].append({"id": d["id"], "words": hits, "before": f, "after": f2})
        if f2 != f0:
            new_f[d["id"]] = (f0, f2)
    missing = set(UNITS) - {u["id"] for u in res["units"]}
    res["errors"] += [{"id": i, "error": "card / formula not found"} for i in sorted(missing)]
    svgs = _svg({i: v[1] for i, v in new_f.items()}) if new_f else {}
    for i, (f0, f2) in new_f.items():
        s = svgs.get(i) or {"error": "no svg"}
        if s.get("error"):
            res["errors"].append({"id": i, "error": "LaTeX: " + s["error"], "after": f2})
            continue
        if apply:
            d = W.find_one({"id": i}, {"_id": 0})
            doc = {k: v for k, v in d.items() if k not in ("hash", "created_at")}
            doc.update(formula=f2, formula_svg=s["svg"], glyphs=s["glyphs"])
            h = hashlib.sha256(json.dumps(doc, sort_keys=True, default=str).encode()).hexdigest()[:16]
            W.update_one({"id": i}, {"$set": {"formula": f2, "formula_svg": s["svg"], "glyphs": s["glyphs"], "hash": h},
                                     "$push": {"text_history": {"at": now, "field": "formula", "event": "root 20 Dec TeX fix (tex77)", "old": f0}}})
    # 3. the floral chip
    from .kit_bio7 import parse_formula
    d = W.find_one({"id": "wc-bio11-mofp-v3-061"}, {"_id": 0})
    from .texfix import tex_to_unicode
    own = tex_to_unicode(str(d.get("formula") or "")).replace("oplus", "⊕")
    spec = {"family": "floral", "formula": own, "symmetry": "actinomorphic", "sex": "bisexual"}
    errs = kit.validate(spec) if parse_formula(own) else ["floral: the formula does not parse"]
    g = [s for s in keyfact_specs(d) if not s.get("chip")]
    res["floral"] = {"id": d["id"], "card_formula": d.get("formula"), "as_floral": own, "validator": errs, "before": d["figure"]["spec"],
                     "action": "rebuild" if not errs else "gist", "after": None}
    if figlock.locked(d):
        res["locked_skipped"].append(d["id"])
    elif errs and g:
        res["floral"]["after"] = g[0]
        if apply:
            fig = store_spec(g[0], "Drawn by Wit Cards from the card")
            W.update_one({"id": d["id"]}, {"$set": {"figure": fig}, "$push": {"figure_history": {
                "at": now, "event": "root 20 Dec: floral chip demoted to the gist face (the card's formula fails the floral validator: "
                + "; ".join(errs)[:120] + ")", "old_family": "cardface", "old": d.get("figure")}}})
    # 4. texts
    for (i, fld), (old, new) in TEXTS.items():
        t = str((W.find_one({"id": i}, {fld: 1}) or {}).get(fld) or "")
        if old not in t:
            res["errors"].append({"id": i, "error": f"{fld}: text not found"})
            continue
        res["texts"].append({"id": i, "field": fld, "before": old, "after": new})
        if apply:
            W.update_one({"id": i}, {"$set": {fld: t.replace(old, new)},
                                     "$push": {"text_history": {"at": now, "field": fld, "event": "root 20 Dec garbled subscript fix", "old": t}}})
    res["counts"] = {"unit_formulas": len(res["units"]), "subscript_formulas": len(res["subscripts"]),
                     "subscript_words": sum(len(s["words"]) for s in res["subscripts"]), "formulas_changed": len(new_f),
                     "texts": len(res["texts"]), "errors": len(res["errors"]), "floral": res["floral"]["action"]}
    res["applied"] = apply
    if apply:
        json.dump(res, open(OUT, "w"), indent=1, ensure_ascii=False)
    return res


if __name__ == "__main__":
    r = run("--apply" in sys.argv)
    print("TEX77", json.dumps(r["counts"]), "errors:", json.dumps(r["errors"], ensure_ascii=False)[:800])
    print("floral", json.dumps(r["floral"]["validator"], ensure_ascii=False), r["floral"]["as_floral"])


def run_in(apply: bool, word: str = "in") -> dict:
    """Root (20 Dec, follow-up): only the _{in} subscripts (E_in beside E_out), re-derived exactly as run()."""
    W = db()["witcards"]
    now = datetime.now(timezone.utc).isoformat()
    todo = {}
    for d in W.find({"hidden": {"$ne": True}, "formula": {"$regex": r"_\{%s\}" % word}}, {"_id": 0, "id": 1, "formula": 1}):
        todo[d["id"]] = (d["formula"], d["formula"].replace("_{%s}" % word, "_{\\mathrm{%s}}" % word))
    if word == "ex":  # external only: the reviewed cards, never a new unreviewed _{ex}
        todo = {i: v for i, v in todo.items() if i in EX_REVIEWED}
    svgs = _svg({i: v[1] for i, v in todo.items()}) if todo else {}
    res = {"changed": [], "errors": []}
    for i, (f0, f2) in todo.items():
        s = svgs.get(i) or {"error": "no svg"}
        if s.get("error"):
            res["errors"].append({"id": i, "error": s["error"]})
            continue
        res["changed"].append({"id": i, "before": f0, "after": f2, "count": f0.count("_{%s}" % word)})
        if apply:
            d = W.find_one({"id": i}, {"_id": 0})
            doc = {k: v for k, v in d.items() if k not in ("hash", "created_at")}
            doc.update(formula=f2, formula_svg=s["svg"], glyphs=s["glyphs"])
            h = hashlib.sha256(json.dumps(doc, sort_keys=True, default=str).encode()).hexdigest()[:16]
            W.update_one({"id": i}, {"$set": {"formula": f2, "formula_svg": s["svg"], "glyphs": s["glyphs"], "hash": h},
                                     "$push": {"text_history": {"at": now, "field": "formula", "event": "root 20 Dec TeX fix (tex77 _{%s})" % word, "old": f0}}})
    return res
