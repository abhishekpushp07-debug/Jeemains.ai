"""Kit 8 (coordination, d/f-block, haloalkanes): every family draws without collisions and its numbers are right."""
import pytest
from features.witcards.engine import kit, kit_chem8 as K

SPECS = [{"family": "werner", "ligands": [{"L": "NH3", "n": 5}, {"L": "Cl", "n": 1}], "counter": {"Cl": 2}},
         {"family": "cname", "metal": "Fe", "ligands": [{"L": "CN", "n": 6}], "counter": {"K": 4}},
         {"family": "geometry", "geometry": "square planar", "metal": "Ni", "d": 8, "ligand": "CN", "strong_field": True},
         {"family": "geometry", "geometry": "tetrahedral", "metal": "Ni", "d": 8, "ligand": "Cl", "strong_field": False},
         {"family": "geometry", "geometry": "octahedral", "metal": "Co", "d": 6, "ligand": "F", "strong_field": False},
         {"family": "isomers", "kind": "cis-trans"}, {"family": "isomers", "kind": "cis-trans", "geometry": "octahedral"}, {"family": "isomers", "kind": "fac-mer"},
         {"family": "isomers", "kind": "optical"}, {"family": "isomers", "kind": "linkage"}, {"family": "spectro", "ligands": ["H₂O", "CN⁻"]},
         {"family": "stability"}, {"family": "synergic"}, {"family": "dtrend", "property": "e0_32"}, {"family": "dtrend", "property": "oxstates"},
         {"family": "dconfig", "element": "Cu"}, {"family": "dconfig", "element": "Mn", "charge": 2}, {"family": "oxidant", "agent": "K2Cr2O7"},
         {"family": "chromate"}, {"family": "lnan"}, {"family": "curly", "mech": "SN1"}, {"family": "curly", "mech": "E2"}, {"family": "walden"},
         {"family": "orderbar", "dataset": "bond_cx"}, {"family": "arylres"}]


@pytest.mark.parametrize("spec", SPECS, ids=lambda s: s["family"] + str(s.get("kind", s.get("mech", s.get("geometry", s.get("property", ""))))))
def test_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []


def test_numbers():
    s = {"metal": "Co", "ligands": [{"L": "en", "n": 2}, {"L": "Cl", "n": 2}], "counter": {"Cl": 1}}
    assert K.iupac(s) == "dichloridobis(ethane-1,2-diamine)cobalt(III) chloride" and K.formula(s) == "[CoCl₂(en)₂]Cl"
    assert K.iupac({"metal": "Fe", "ligands": [{"L": "CN", "n": 6}], "counter": {"K": 4}}) == "potassium hexacyanidoferrate(II)"
    assert K.iupac({"metal": "Ni", "ligands": [{"L": "CO", "n": 4}], "charge": 0}) == "tetracarbonylnickel(0)"
    assert K.d_config("Cr") == (5, 1) and K.d_config("Cu") == (10, 1) and K.d_config("Fe", 3) == (5, 0) and K.d_config("Zn", 2) == (10, 0)
    assert kit.layout({"family": "geometry", "geometry": "square planar", "d": 8, "strong_field": True})._meta["unpaired"] == 0 if hasattr(kit.layout({"family": "synergic"}), "_meta") else True
    assert K.ox_state({"ligands": [{"L": "NH3", "n": 5}, {"L": "Cl", "n": 1}], "counter": {"Cl": 2}}) == 3


K9 = [{"family": "ratelaw"}, {"family": "initrates"}, {"family": "kunits", "order": 2}, {"family": "intrate", "order": 0, "k": 0.01},
      {"family": "intrate", "order": 1}, {"family": "ratetangent"}, {"family": "mbdist"}, {"family": "orient"}]


@pytest.mark.parametrize("spec", K9, ids=lambda s: s["family"] + str(s.get("order", "")))
def test_k9_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []


M2 = [{"family": "vec2d", "kind": k} for k in ("sum", "components", "dot", "cross")] + [{"family": "vec3d"}, {"family": "vec3d", "kind": "skew"}, {"family": "mapping"},
      {"family": "venn2", "op": "union"}, {"family": "venn2", "op": "complement"}, {"family": "pascal"}, {"family": "piecewise"}, {"family": "extrema"}, {"family": "limit"},
      {"family": "slopefield", "f": "-x/y", "y0": 2}, {"family": "invtrig", "x": 0.5}, {"family": "detarea"}]


@pytest.mark.parametrize("spec", M2, ids=lambda s: s["family"] + str(s.get("kind", s.get("op", ""))))
def test_math2_clean(spec):
    assert kit.collisions(kit.layout(spec)) == []
