"""Chemistry Kit families: RDKit molecules from validated SMILES, schemes, energy profiles, configurations, MO, cells, titration."""
import pytest

from features.witcards.engine import kit
from features.witcards.engine.kit_chem import configuration, ph_curve


def _g(spec):
    g = kit.layout(spec)
    assert kit.collisions(g) == [], kit.collisions(g)[:2]
    return g.meta


def test_molecules_from_validated_smiles():
    m = _g({"family": "skeletal", "smiles": "C[C@H](N)C(=O)O", "name": "L-alanine"})
    assert m["formula"] == "C₃H₇NO₂" and m["stereo"]
    assert _g({"family": "skeletal", "resonance": ["[O-]C=O", "O=C[O-]"]})["same_formula"]
    with pytest.raises(ValueError):
        kit.layout({"family": "skeletal", "smiles": "C1CC"})  # unclosed ring: not a molecule


def test_scheme_balance_and_curly_arrows():
    assert _g({"family": "scheme", "reactants": ["[OH-]", "CBr"], "products": ["CO", "[Br-]"], "arrows": [[[0, 0], [1, 0]], [[1, 0, 1], [1, 1]]]})["balanced"]
    assert not _g({"family": "scheme", "reactants": ["CBr"], "products": ["CO"]})["balanced"]


def test_energy_profile():
    m = _g({"family": "energy", "levels": [0, 90, -40], "names": ["R", "TS", "P"]})
    assert (m["Ea"], m["dH"], m["exothermic"]) == (90, -40, True)


def test_configurations_and_mo():
    assert configuration(24)["3d"] == 5 and configuration(24)["4s"] == 1  # Cr exception
    assert configuration(29)["3d"] == 10 and configuration(26)["3d"] == 6
    assert _g({"family": "boxes", "Z": 24})["unpaired"] == 6 and _g({"family": "boxes", "Z": 8})["unpaired"] == 2
    o2, n2 = _g({"family": "mo", "Z": 8}), _g({"family": "mo", "Z": 7})
    assert (o2["bond_order"], o2["paramagnetic"]) == (2, True) and (n2["bond_order"], n2["paramagnetic"]) == (3, False)
    assert _g({"family": "mo", "Z": 5})["paramagnetic"]  # B2: π² unpaired


def test_lattice_titration_cell_colligative_apparatus():
    assert _g({"family": "unitcell", "type": "fcc"})["Z"] == 4 and abs(_g({"family": "unitcell", "type": "bcc"})["packing"] - 0.680) < 1e-3
    assert abs(ph_curve(0.1, 25, 0.1, None, [25])[0] - 7) < 0.01  # strong-strong equivalence at pH 7
    w = _g({"family": "titration", "Ca": 0.1, "Va": 25, "Cb": 0.1, "Ka": 1.8e-5})
    assert w["veq"] == 25 and 8.5 < w["ph_eq"] < 9 and abs(w["ph0"] - 2.87) < 0.02
    assert abs(_g({"family": "cell", "E_anode": -0.76, "E_cathode": 0.34})["E"] - 1.10) < 1e-9
    assert abs(_g({"family": "colligative", "Kb": 0.52, "m": 1})["dTb"] - 0.52) < 1e-12
    assert abs(_g({"family": "apparatus", "initial": 2.5, "final": 27.3})["titre"] - 24.8) < 1e-9
    assert _g({"family": "apparatus", "kind": "electrolysis"})["cations_to"] == "cathode"
    assert _g({"family": "trend", "elements": ["Li", "Na", "K"], "values": [520, 496, 419]})["max"] == "Li"


def test_sbc_templates():
    assert _g({"family": "particles", "kinds": ["solid", "liquid", "gas"]})["kinds"] == ["solid", "liquid", "gas"]
    m = _g({"family": "composition", "compounds": [{"name": "CO", "parts": [["C", 12], ["O", 16]]}, {"name": "CO₂", "parts": [["C", 12], ["O", 32]]}]})
    assert m["ratio"] == [1, 2] and abs(m["percent"][1][1] - 72.727) < 1e-3  # multiple proportions 1 : 2
    lim = _g({"family": "limiting", "A": ["H₂", 2, 5], "B": ["O₂", 1, 2]})
    assert (lim["limiting"], lim["left"]) == ("O₂", 1.0)
    assert _g({"family": "molemap", "mass": 36, "M": 18})["moles"] == 2
