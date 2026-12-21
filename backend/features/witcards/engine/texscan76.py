"""Root (20 Dec): REPORT ONLY, no changes. (1) LaTeX command words leaked without a backslash, and garbled / doubled subscripts, in
live chip faces and card formula fields; (2) typeset formulas with a unit set in math italic right after a number.
  python -m features.witcards.engine.texscan76"""
import json
import re

from .core import db

CMDS = ("oplus otimes times cdot frac dfrac tfrac sqrt mu alpha beta gamma delta Delta theta lambda Lambda pi sigma Sigma omega Omega "
        "epsilon varepsilon phi Phi rho tau eta nu kappa chi psi zeta xi rightarrow leftarrow Rightarrow to infty sum int oint partial "
        "nabla pm mp leq geq neq approx propto circ degree text mathrm left right vec hat bar overline underline dot ddot ce rm "
        "longrightarrow rightleftharpoons equiv sim cong perp parallel angle triangle cdots ldots").split()
GREEK_TEXT = {"alpha", "beta", "gamma", "delta", "pi", "sigma", "omega", "theta", "lambda", "mu", "nu", "rho", "tau", "phi", "chi",
              "psi", "eta", "kappa", "zeta", "xi", "epsilon"}
MATHCH = set("=+−-×·/^_(){}[]<>≤≥≈∝→⇌0123456789₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹²³√∫∑Δ")
WORD = re.compile(r"(?<![\\A-Za-z])(" + "|".join(sorted(CMDS, key=len, reverse=True)) + r")(?![A-Za-z])")
TEXTARG = re.compile(r"\\(?:text|mathrm|textrm|operatorname|mbox|textbf|textit|mathbf|ce)\s*\{[^{}]*\}")
GARBLE = [("subscript parentheses ₍ ₎", re.compile(r"[₍₎]")), ("superscript parentheses ⁽ ⁾ next to subscripts", re.compile(r"[⁽⁾][₀-₉]|[₀-₉][⁽⁾]")),
          ("doubled subscript (LaTeX _{_ / __ / _{} / x_a_b)", re.compile(r"_\s*\{\s*_|__|_\{\s*\}|_[A-Za-z0-9]_[A-Za-z0-9]")),
          ("Unicode subscript inside LaTeX _{...}", re.compile(r"_\{[^}]*[₀-₉][^}]*\}")),
          ("ASCII _ in a plain-text chip", re.compile(r"[A-Za-z)]_[\w{(]"))]
UNIT_MULTI = r"(?:\\mu\s*\{?\s*m\}?|μm|µm|mm|cm|nm|km|pm|kg|mg|mol|kJ|eV|keV|MeV|kPa|Pa|atm|mL|Hz|kHz|MHz|kW|mA|mV|kV|ms|μs|ns|°C|\^\s*\{?\\circ\}?\s*C|\\Omega|Ω|K\^\{-1\})"
UNIT_SINGLE = r"(?:m|g|s|K|J|L|V|A|N|C|W|T)"
NUMUNIT = re.compile(r"(?<![A-Za-z_^\\{])(\d+(?:\.\d+)?)(\s*(?:\\,|\\;|\\:|\\ |~)?\s*)(" + UNIT_MULTI + "|" + UNIT_SINGLE + r")(?![A-Za-z{])")


def _ctx(s: str, a: int, b: int, w: int = 3) -> bool:
    """Is the match next to math (within w chars on either side)?"""
    left, right = s[max(0, a - w):a], s[b:b + w]
    return any(ch in MATHCH for ch in left + right)


def leaked(s: str, plain: bool) -> list:
    if not s:
        return []
    t = s if plain else TEXTARG.sub(lambda m: " " * len(m.group(0)), s)
    out = []
    for m in WORD.finditer(t):
        w = m.group(1)
        near = _ctx(t, m.start(), m.end())
        if plain:  # a chip: an English word is fine unless it sits in math (or between single-letter symbols)
            single = re.search(r"(^|\s)[A-Za-z](\s|$)", t[max(0, m.start() - 3):m.start()] + " " + t[m.end():m.end() + 3])
            if not (near or single) or (w in GREEK_TEXT and not near) or w in ("to", "text", "left", "right", "dot", "bar", "circ", "angle",
                                                                                  "triangle", "parallel", "degree", "rm"):
                continue
        else:  # LaTeX: any bare command word outside \text{} renders as italic letters
            if w in ("to",) and not near:
                continue
        out.append(w)
    return out


def garbled(s: str, plain: bool) -> list:
    return [name for name, rx in GARBLE if s and rx.search(s) and (plain or not name.startswith("ASCII"))
            and not (not plain and name.startswith("subscript parentheses") is False and False)]


def unit_hits(f: str) -> tuple[list, list]:
    """(multi-letter unit hits, single-letter hits) after a number, outside \\text/\\mathrm."""
    t = TEXTARG.sub(lambda m: " " * len(m.group(0)), f or "")
    multi, single = [], []
    for m in NUMUNIT.finditer(t):
        u = m.group(3)
        ambiguous = u in ("mg", "ms", "mL", "pm")  # also a product of 1-letter symbols (6mg = 6·m·g): human review, like m / g / s
        (multi if re.fullmatch(UNIT_MULTI, u) and not ambiguous else single).append(m.group(0).strip())
    return multi, single


def run() -> dict:
    W = db()["witcards"]
    res = {"chips_scanned": 0, "formulas_scanned": 0, "leak_chip": 0, "leak_formula": 0, "garble_chip": 0, "garble_formula": 0,
           "leak_words": {}, "garble_kinds": {}, "leak_examples": [], "garble_examples": [],
           "unit_formulas_multi": 0, "unit_formulas_single_only": 0, "unit_tokens": {}, "unit_examples": [], "unit_single_examples": []}
    for d in W.find({"hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "chapter_id": 1, "formula": 1, "figure.family": 1,
                                                 "figure.spec.chip": 1}):
        chip = ((d.get("figure") or {}).get("spec") or {}).get("chip") if (d.get("figure") or {}).get("family") == "cardface" else None
        for where, s, plain in (("chip", chip, True), ("formula", d.get("formula") if isinstance(d.get("formula"), str) else None, False)):
            if not s:
                continue
            res[f"{where}s_scanned"] += 1
            lk, gb = leaked(s, plain), garbled(s, plain)
            if lk:
                res[f"leak_{where}"] += 1
                for w in lk:
                    res["leak_words"][w] = res["leak_words"].get(w, 0) + 1
                if len(res["leak_examples"]) < 40:
                    res["leak_examples"].append({"id": d["id"], "where": where, "words": lk, "text": s[:120]})
            if gb:
                res[f"garble_{where}"] += 1
                for g in gb:
                    res["garble_kinds"][g] = res["garble_kinds"].get(g, 0) + 1
                if len(res["garble_examples"]) < 40:
                    res["garble_examples"].append({"id": d["id"], "where": where, "kinds": gb, "text": s[:120]})
        f = d.get("formula") if isinstance(d.get("formula"), str) else ""
        if f:
            mu, si = unit_hits(f)
            if mu:
                res["unit_formulas_multi"] += 1
                if len(res["unit_examples"]) < 40:
                    res["unit_examples"].append({"id": d["id"], "title": d.get("title", "")[:50], "hits": mu[:4], "formula": f[:120]})
            elif si:
                res["unit_formulas_single_only"] += 1
                if len(res["unit_single_examples"]) < 40:
                    res["unit_single_examples"].append({"id": d["id"], "title": d.get("title", "")[:50], "hits": si[:4], "formula": f[:120]})
            for h in mu:
                u = re.sub(r"^[\d.]+\s*(\\,|\\;|\\:|\\ |~)?\s*", "", h)
                res["unit_tokens"][u] = res["unit_tokens"].get(u, 0) + 1
    return res


if __name__ == "__main__":
    r = run()
    json.dump(r, open("/app/memory/product/phase76/texscan76_report.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in r.items() if not k.endswith("examples")}, ensure_ascii=False))
