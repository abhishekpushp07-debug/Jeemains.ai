"""Phase 62 Maths + Biology kits (root: build while AI calls may be blocked) - clean layouts and computed values."""
import math

import pytest

from features.witcards.engine import kit
from features.witcards.engine.kit_mech2 import _m

SPECS = [{"family": "fplot", "f": "x**2 - 3*x + 2"}, {"family": "fplot", "f": ["sin(x)", "cos(x)"], "x": [0, 6.3]},
         {"family": "conic", "kind": "ellipse", "a": 5, "b": 3}, {"family": "conic", "kind": "parabola", "a": 2},
         {"family": "conic", "kind": "hyperbola", "a": 3, "b": 4}, {"family": "conic", "kind": "circle", "a": 3},
         {"family": "tangent", "f": "x**3", "x0": 1, "normal": True}, {"family": "area", "f": "x**2", "a": 0, "b": 2},
         {"family": "area", "f": "x", "g": "x**2", "a": 0, "b": 1}, {"family": "unitcircle", "deg": 150}, {"family": "trigplot", "fn": "tan"},
         {"family": "numline", "intervals": [["-inf", 1, ")]"], [3, "inf", "[)"]]}, {"family": "ptree"}, {"family": "perm", "n": 5, "r": 3},
         {"family": "matrix"}, {"family": "argand", "a": -2, "b": 3, "conjugate": True}, {"family": "stats"}, {"family": "seq", "kind": "GP", "a": 1, "d": 2},
         {"family": "line2d", "point": [2, 0]}, {"family": "punnett"}, {"family": "punnett", "p1": "AaBb", "p2": "AaBb"}, {"family": "pedigree"},
         {"family": "bcell"}, {"family": "bcell", "kind": "plant", "highlight": "chloroplast"}, {"family": "mitosis", "stage": "anaphase"},
         {"family": "dnapair"}, {"family": "pyramid"}, {"family": "popgrowth"}, {"family": "hardy", "q2": 0.16}]


@pytest.mark.parametrize("spec", SPECS, ids=lambda s: s["family"] + str(s.get("kind", "")))
def test_render_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []
    assert kit.render(spec)[0]


def M(spec):
    return _m(kit.layout(spec))


def test_values():
    assert [round(r, 6) for r in M({"family": "fplot", "f": "x**2 - 3*x + 2"})["roots"]] == [1, 2]
    assert abs(M({"family": "area", "f": "x", "g": "x**2", "a": 0, "b": 1})["area"] - 1 / 6) < 1e-9
    assert abs(M({"family": "area", "f": "x**2", "a": 0, "b": 2})["area"] - 8 / 3) < 1e-9
    assert abs(M({"family": "tangent", "f": "x**3", "x0": 1})["slope"] - 3) < 1e-6
    assert abs(M({"family": "conic", "kind": "ellipse", "a": 5, "b": 3})["e"] - 0.8) < 1e-12
    assert M({"family": "perm", "n": 5, "r": 3})["nPr"] == 60 and M({"family": "perm", "n": 5, "r": 3})["nCr"] == 10
    assert M({"family": "matrix", "M": [[2, 1], [1, 3]]})["det"] == 5
    assert abs(M({"family": "argand", "a": 3, "b": 4})["mod"] - 5) < 1e-12
    assert abs(M({"family": "ptree"})["P"] - 0.16) < 1e-12
    assert abs(M({"family": "stats", "data": [2, 4, 4, 4, 5, 5, 7, 9]})["sd"] - 2) < 1e-12
    assert M({"family": "seq", "kind": "AP", "a": 2, "d": 3, "n": 8})["S"] == 100
    assert M({"family": "punnett", "p1": "AaBb", "p2": "AaBb"})["phenotypes"] == {"dom Adom B": 9, "dom Arec B": 3, "rec Adom B": 3, "rec Arec B": 1}
    assert M({"family": "punnett", "p1": "Aa", "p2": "aa"})["genotypes"] == {"Aa": 1, "aa": 1}
    assert M({"family": "dnapair", "seq": "ATGC"})["complement"] == "TACG"
    h = M({"family": "hardy", "q2": 0.16})
    assert abs(h["q"] - 0.4) < 1e-12 and abs(h["het"] - 0.48) < 1e-12


def test_expression_whitelist():
    from features.witcards.engine.kit_math import fexpr
    assert abs(fexpr("sin(pi/2) + x^2")(2) - 5) < 1e-12
    for bad in ("__import__('os')", "x.__class__", "open('f')", "(lambda: 1)()"):
        with pytest.raises((ValueError, SyntaxError)):
            fexpr(bad)


C5 = [{"family": "ratecurve", "order": n} for n in (0, 1, 2)] + [{"family": "arrhenius"}, {"family": "magmoment"}, {"family": "lanthanoid"},
      {"family": "cft", "d": 6, "strong_field": True}, {"family": "cft", "d": 6, "strong_field": False}, {"family": "cft", "d": 4, "geometry": "tetrahedral"},
      {"family": "snmech"}, {"family": "snmech", "mech": "SN1"}]


@pytest.mark.parametrize("spec", C5, ids=lambda s: s["family"] + str(s.get("order", s.get("mech", s.get("d", "")))))
def test_chem5_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []


def test_chem5_values():
    assert abs(M({"family": "ratecurve", "order": 1, "k": 0.1})["t_half"] - math.log(2) / 0.1) < 1e-12
    assert abs(M({"family": "magmoment", "d": 5})["mu"] - math.sqrt(35)) < 1e-12
    assert M({"family": "cft", "d": 6, "strong_field": True})["unpaired"] == 0
    assert M({"family": "cft", "d": 6, "strong_field": False})["unpaired"] == 4
    assert abs(M({"family": "arrhenius", "points": [[300, 1e-3], [310, 2e-3]]})["Ea_kJ"] - 8.314 * math.log(2) / (1 / 300 - 1 / 310) / 1000) < 1e-9


C6 = [{"family": "she"}, {"family": "condcell"}, {"family": "kohlrausch", "lambda_m": 48.15}, {"family": "faradaylaw"}]
C6 += [{"family": "electrolysis", "electrolyte": e} for e in ("NaCl(aq)", "NaCl(l)", "H2SO4(dil)", "H2SO4(conc)", "CuSO4(Cu)", "AgNO3(Ag)")]
C6 += [{"family": "battery", "kind": k} for k in ("dry cell", "mercury cell", "lead storage", "fuel cell")] + [{"family": "dgcell"}]


@pytest.mark.parametrize("spec", C6, ids=lambda s: s["family"] + str(s.get("electrolyte", s.get("kind", ""))))
def test_chem6_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []


def test_chem6_values():
    assert abs(M({"family": "faradaylaw", "I": 2, "t_s": 965})["mass"]["Cu"] - 1930 / 96487 / 2 * 63.5) < 1e-12
    assert abs(M({"family": "kohlrausch"})["lambda0"] - 390.5) < 1e-9
    assert abs(M({"family": "condcell", "l_cm": 1, "A_cm2": 1.25, "R_ohm": 1500, "c": 0.01})["lambda_m"] - 0.8 / 1500 * 1000 / 0.01) < 1e-9
    assert abs(M({"family": "dgcell", "n": 2, "E0": 1.10})["dG"] - (-2 * 96487 * 1.10 / 1000)) < 1e-9


C7 = [{"family": "concunits"}, {"family": "vplower", "w2": 10, "w1": 90, "M1": 18}, {"family": "vpcurves"}, {"family": "vanthoff"},
      {"family": "vanthoff", "n": 3}, {"family": "vanthoff", "kind": "association", "n": 2, "alpha": 0.8}, {"family": "tonicity", "kind": "hypotonic"},
      {"family": "revosmosis"}, {"family": "onchange"}, {"family": "onchange", "reactants": ["Cl2", "OH⁻"], "products": ["Cl⁻", "ClO⁻", "H2O"]}]


@pytest.mark.parametrize("spec", C7, ids=lambda s: s["family"] + str(s.get("kind", s.get("n", ""))))
def test_chem7_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []


def test_chem7_values():
    assert abs(M({"family": "vanthoff", "kind": "association", "n": 2, "alpha": 0.8})["i"] - 0.6) < 1e-12
    assert abs(M({"family": "vplower", "w2": 10, "w1": 90, "M1": 18, "x2": 0.02})["M2"] - 100) < 1e-9
    assert M({"family": "onchange", "reactants": ["Cl2", "OH⁻"], "products": ["Cl⁻", "ClO⁻", "H2O"]})["kinds"] == ["disp"]
    assert M({"family": "onchange", "reactants": ["CaCO3"], "products": ["CaO", "CO2"]})["redox"] is False
