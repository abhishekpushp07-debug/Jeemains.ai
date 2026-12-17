"""Phase 62 chemistry kit 3 (root: drawable chemistry families) - computed values are right and layouts are clean."""
import math

import pytest

from features.witcards.engine import kit

SPECS = [
    {"family": "quantum", "n": 3, "l": 1, "ml": -1, "ms": "-"},
    {"family": "wavepacket", "m_kg": 9.11e-31, "dx_m": 1e-10},
    {"family": "radial", "orbitals": ["1s", "2s", "2p"]},
    {"family": "radial", "orbitals": ["3s", "3p", "3d"]},
    {"family": "ptrend", "property": "IE1", "series": "period2"},
    {"family": "ptrend", "property": "EA", "series": "group17"},
    {"family": "bornhaber"},
    {"family": "lechat", "change": "add_A"},
    {"family": "kenu", "phi_eV": [2.3, 4.5]},
    {"family": "buffer", "pKa": 4.76, "salt": 0.2, "acid": 0.1},
    {"family": "ksp", "salt": "AgCl", "Ksp": 1.8e-10, "common": 0.1},
    {"family": "kossel", "metal": "Mg", "nonmetal": "Cl"},
    {"family": "dipole", "molecule": "H2O"},
    {"family": "dipole", "molecule": "CO2"},
    {"family": "kpkc", "Kc": 0.5, "T": 500, "dn": -2},
    {"family": "crt", "E": True},
    {"family": "oildrop"},
    {"family": "debroglie", "n": 4},
]


@pytest.mark.parametrize("spec", SPECS, ids=lambda s: s["family"])
def test_renders_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []
    assert kit.render(spec)[0]


def _meta(spec):
    from features.witcards.engine.kit_mech2 import _m
    g = kit.layout(spec)
    return _m(g)


def test_computed_values():
    assert _meta({"family": "radial", "orbitals": ["1s", "2s", "2p", "3s"]})["nodes"] == {"1s": 0, "2s": 1, "2p": 0}
    assert _meta({"family": "radial", "orbitals": ["3s", "3p", "3d"]})["nodes"] == {"3s": 2, "3p": 1, "3d": 0}
    assert _meta({"family": "kossel", "metal": "Mg", "nonmetal": "Cl"})["formula"] == "MgCl₂"
    assert _meta({"family": "kossel", "metal": "Al", "nonmetal": "O"})["formula"] == "Al₂O₃"
    assert abs(_meta({"family": "bornhaber"})["dfH"] - (-412)) < 1
    assert abs(_meta({"family": "lechat", "change": "add_A"})["K_after"] - 2.0) < 0.02
    assert abs(_meta({"family": "buffer", "pKa": 4.76, "salt": 0.2, "acid": 0.1})["pH"] - 5.061) < 0.01
    assert abs(_meta({"family": "kpkc", "Kc": 0.5, "T": 500, "dn": -2})["Kp"] - 0.5 / (0.0831 * 500) ** 2) < 1e-9
    assert _meta({"family": "dipole", "molecule": "CO2"})["polar"] is False
    assert _meta({"family": "dipole", "molecule": "H2O"})["polar"] is True
    assert _meta({"family": "quantum", "n": 3})["electrons"] == 18


MORE = [{"family": f} for f in ("isoelectronic", "oxides", "mendeleev", "lewisdot", "mooverlap", "statefn", "firstlaw", "dhdu",
                                "heatcurve", "bondenth", "entropy", "dgk", "pshift", "catalyst", "conjugate", "weakacid", "kw", "qsp",
                                "hydrolysis", "hladder", "stotal", "gquad", "radii", "hbond", "fajans", "vseprrep", "bondorder",
                                "blackbody", "sigmapi")] + [{"family": "lewis", "molecule": m} for m in ("H2O", "NH3", "CO2", "N2", "CCl4", "C2H4", "HF")] \
    + [{"family": "overlap", "kind": k} for k in ("s-s", "s-p", "p-p", "pi", "negative", "zero")] \
    + [{"family": "vsepr", "bp": b, "lp": l} for b, l in ((2, 0), (3, 0), (4, 0), (3, 1), (2, 2), (5, 0), (6, 0), (4, 1), (3, 2), (4, 2))] + [{"family": "ptable", "highlight": h} for h in ("metalloids", "nonmetals", "period:4", "group:17", "d")]


@pytest.mark.parametrize("spec", MORE, ids=lambda s: s["family"] + str(s.get("highlight", s.get("molecule", s.get("kind", s.get("bp", "")))))+str(s.get("lp", "")))
def test_more_render_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []


def test_more_values():
    assert abs(_meta({"family": "dhdu", "dU_kJ": -10, "dn_g": -2, "T": 298})["dH"] - (-10 - 2 * 8.314e-3 * 298)) < 1e-9
    assert abs(_meta({"family": "bondenth"})["dH"] - (435.8 + 242 - 2 * 431)) < 1e-9
    assert abs(_meta({"family": "dgk", "K": 1e3, "T": 298})["dG"] - (-8.314e-3 * 298 * math.log(1e3))) < 1e-6
    assert _meta({"family": "pshift"})["shift"] == "right"
    assert _meta({"family": "qsp", "Q": 1e-8, "K": 1.8e-10})["state"].startswith("precipitate")
    assert abs(_meta({"family": "hydrolysis", "type": "SA-WB", "C": 0.1, "pKb": 4.75})["pH"] - 5.125) < 1e-9
    assert abs(_meta({"family": "firstlaw", "q": 500, "w": -200})["dU"] - 300) < 1e-9


def test_bonding_thermo_values():
    assert _meta({"family": "lewis", "molecule": "N2"})["shared"] == [3, 3]
    assert _meta({"family": "sigmapi", "molecule": "C2H2"})["pi"] == 2
    assert abs(_meta({"family": "stotal", "dH": -92.4, "dS": -198.3, "T": 298})["S_total"] - (-198.3 + 92400 / 298)) < 1e-6


B2 = [{"family": "oxnum", "formula": "Cr₂O₇²⁻"}, {"family": "eseries"}, {"family": "halfrxn", "ox": ["Al", "Al³⁺", 3], "red": ["Cu²⁺", "Cu", 2]},
      {"family": "inductive"}, {"family": "cstab"}, {"family": "cleave"}, {"family": "newman", "phi": 0}, {"family": "alkanebp"},
      {"family": "alkanebp", "kind": "branching"}, {"family": "raoult", "deviation": "positive"}, {"family": "raoult"}, {"family": "henry"},
      {"family": "osmosis"}, {"family": "molarcond"}, {"family": "nernst"}, {"family": "bohr"}, {"family": "bohr", "ni": 3, "nf": 2}]


@pytest.mark.parametrize("spec", B2, ids=lambda s: s["family"] + str(s.get("kind", s.get("deviation", ""))))
def test_batch2_render_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []


def test_oxidation_numbers():
    from features.witcards.engine.kit_chem4 import oxidation_numbers as O
    for f, el, v in (("K2Cr2O7", "Cr", 6), ("MnO₄⁻", "Mn", 7), ("Cr₂O₇²⁻", "Cr", 6), ("NH4+", "N", -3), ("H2SO4", "S", 6), ("KClO3", "Cl", 5),
                     ("NaH", "H", -1), ("OF2", "O", 2)):
        on, _, _ = O(f)
        assert on[el] == v, (f, on)
    assert abs(_meta({"family": "eseries", "couples": ["Zn²⁺/Zn", "Cu²⁺/Cu"]})["E_cell"] - 1.10) < 1e-9
    assert _meta({"family": "halfrxn", "ox": ["Al", "Al³⁺", 3], "red": ["Cu²⁺", "Cu", 2]})["electrons"] == 6
    assert abs(_meta({"family": "osmosis", "C": 0.1, "T": 298})["pi"] - 0.1 * 0.0831 * 298) < 1e-9
    assert _meta({"family": "newman", "phi": 60})["conformation"] == "staggered"
