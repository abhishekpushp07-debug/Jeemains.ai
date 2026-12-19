"""Phase 62 (18 Dec): Physics kit 10 (exact values, no collisions) + the Maths per-family matcher."""
import math
import sys

sys.path.insert(0, "/app/backend")
from features.witcards.engine import kit, famfit  # noqa: E402

SPECS = [{"family": "imagerays", "element": e, "f": 10, "u": u} for e, u in (("convex_lens", 30), ("convex_lens", 15), ("concave_lens", 20),
                                                                              ("concave_mirror", 30), ("convex_mirror", 20), ("convex_lens", 10))] + [
    {"family": "prism", "A": 60, "n": 1.5}, {"family": "prism", "A": 60, "n": 1.5, "i": 30}, {"family": "sphref", "R": 20, "u": 30}, {"family": "sphref", "R": 20, "u": 60},
    {"family": "scope", "kind": "microscope", "fo": 1, "fe": 2.5, "L": 20, "image": "near"}, {"family": "scope", "kind": "telescope", "fo": 100, "fe": 5},
    {"family": "scope", "kind": "microscope", "fo": 1, "fe": 2.5, "L": 15}, {"family": "huygens", "kind": "plane"}, {"family": "huygens", "kind": "spherical"},
    {"family": "huygens", "kind": "refraction"}, {"family": "brewster", "n": 1.5}, {"family": "lenz", "pole": "N", "motion": "toward"},
    {"family": "lenz", "pole": "S", "motion": "away"}, {"family": "eddy"}, {"family": "eddy", "slotted": True}, {"family": "lrcurve", "mode": "growth"},
    {"family": "lrcurve", "mode": "decay"}, {"family": "hseries", "series": "balmer"}, {"family": "hseries", "series": "lyman"},
    {"family": "hseries", "series": "paschen"}, {"family": "decaychain"}, {"family": "nzplot", "mark": [[26, 30, "Fe-56"], [6, 8, "C-14", "b-"]]},
    {"family": "fission"}, {"family": "fission", "kind": "fusion"}]


def test_kit10_renders_without_collisions():
    for sp in SPECS:
        assert not kit.validate(sp), sp
        assert not kit.collisions(kit.layout(sp)), sp
        assert kit.render(sp)[0][:4] == b"RIFF"


def test_kit10_numbers():
    m = kit.layout({"family": "imagerays", "element": "convex_lens", "f": 10, "u": 30}).meta
    assert math.isclose(m["v"], 15) and math.isclose(m["m"], -0.5) and m["nature"].startswith("real, inverted")
    m = kit.layout({"family": "imagerays", "element": "concave_mirror", "f": 10, "u": 5}).meta
    assert math.isclose(m["v"], 10) and math.isclose(m["m"], 2) and m["nature"].startswith("virtual, erect")
    assert math.isclose(kit.layout({"family": "prism", "A": 60, "n": 1.5}).meta["dm"], 37.18, abs_tol=0.01)
    assert math.isclose(kit.layout({"family": "brewster", "n": 1.5}).meta["iB"], 56.31, abs_tol=0.01)
    assert kit.layout({"family": "lenz", "pole": "N", "motion": "toward"}).meta["near_face"] == "N"
    assert kit.layout({"family": "lenz", "pole": "N", "motion": "away"}).meta["near_face"] == "S"
    assert math.isclose(kit.layout({"family": "lrcurve", "mode": "growth", "L": 0.5, "R": 10, "E": 5}).meta["I_tau"], 0.5 * (1 - math.exp(-1)))
    assert round(kit.layout({"family": "hseries", "series": "balmer"}).meta["lines"][0][2]) == 656
    d = kit.layout({"family": "decaychain", "A": 238, "Z": 92, "steps": ["a", "b-", "b-", "a"]}).meta
    assert d["chain"][-1] == (230, 90) and d["n_alpha"] == 2 and d["n_beta"] == 2
    assert math.isclose(kit.layout({"family": "fission", "kind": "fusion"}).meta["Q"], 17.59, abs_tol=0.01)
    assert math.isclose(kit.layout({"family": "scope", "kind": "telescope", "fo": 100, "fe": 5}).meta["m"], 20)


def test_maths_matcher_keeps_venn2_to_two_set_ideas():
    famfit.SUBJECT[0] = "maths"
    try:
        assert famfit.fits("venn2", "P(A ∪ B) = P(A) + P(B) − P(A ∩ B)")
        assert not famfit.fits("venn2", "Axiom 1: for any event E, P(E) ≥ 0")
        assert not famfit.fits("venn2", "Odds in favour a:b give P(E) = a/(a + b)")
        assert famfit.fits("venn", "Sample space S is the universal set of all outcomes")
        assert famfit.fits("conic", "Ellipse: sum of focal distances is 2a")
        assert "venn2" not in famfit.allowed(("venn2", "stats"), "Mean of grouped data")
    finally:
        famfit.SUBJECT[0] = None
    assert famfit.fits("venn2", "anything at all")  # other subjects: no maths rules


M3 = [{"family": "dirangles", "dr": [2, 3, 6]}, {"family": "dirangles", "dr": [1, -2, 2], "reverse": True}, {"family": "dr2pt", "P": [1, 0, 1], "Q": [3, 4, 3]},
      *({"family": "vecalg", "kind": k} for k in ("add", "sub", "scale", "equal", "collinear", "zero", "loop", "magnitude")),
      {"family": "incline", "m": -1.5}, {"family": "incline", "kind": "perp", "m": 2}, {"family": "incline", "kind": "vertical"}, {"family": "incline", "theta": 120},
      {"family": "shiftorigin"}, {"family": "centroid"}, *({"family": "rates", "shape": k} for k in ("circle", "square", "cube", "sphere", "rectangle"))]


def test_math3_renders_and_computes():
    for sp in M3:
        assert not kit.validate(sp), sp
        assert not kit.collisions(kit.layout(sp)), sp
    dc = kit.layout({"family": "dirangles", "dr": [2, 3, 6]}).meta["dc"]
    assert [round(v, 4) for v in dc] == [round(2 / 7, 4), round(3 / 7, 4), round(6 / 7, 4)]
    assert kit.layout({"family": "dirangles", "dr": [2, 3, 6], "reverse": True}).meta["dc"][0] < 0
    assert kit.layout({"family": "dr2pt", "P": [1, 0, 1], "Q": [3, 4, 3]}).meta["dr"] == [2, 4, 2]
    assert kit.layout({"family": "vecalg", "kind": "loop"}).meta["rows"][-1][1] == [0, 0, 0]
    assert kit.layout({"family": "vecalg", "kind": "collinear", "a": [1, 2, 3], "b": [2, 4, 6]}).meta["verdict"].endswith("collinear")
    assert round(kit.layout({"family": "incline", "m": -1.5}).meta["theta"], 1) == 123.7
    assert kit.layout({"family": "centroid"}).meta["G"] == (3, 2)
    assert kit.layout({"family": "shiftorigin", "h": 2, "k": 1, "P": [5, 4]}).meta["new"] == (3, 3)
    assert "62.8" in kit.layout({"family": "rates", "shape": "circle", "x": 5, "dxdt": 2}).meta["lines"][1]
    famfit.SUBJECT[0] = "maths"
    try:
        assert famfit.fits("rates", "Rate of change of cube volume w.r.t. time: dV/dt = 3x² (dx/dt)")
        assert famfit.fits("dirangles", "Fundamental DC identity: the sum of squares l² + m² + n² always equals 1")
        assert famfit.fits("incline", "Slope is undefined for vertical lines because tan 90° is undefined")
        assert not famfit.fits("rates", "Constant function: f'(x) = 0 for all x in an interval")
    finally:
        famfit.SUBJECT[0] = None


B2 = [{"family": "dominance"}, {"family": "dominance", "kind": "codominance"}, {"family": "abo"}, {"family": "abo", "p1": "IAIB", "p2": "ii"},
      *({"family": "sexdet", "kind": k} for k in ("XY", "XO", "ZW", "haplodiploid")), {"family": "repfork"}, {"family": "dogma", "reverse": True},
      {"family": "lacoperon"}, {"family": "lacoperon", "lactose": True}, {"family": "cellcycle"}, {"family": "divstrip"}, {"family": "divstrip", "division": "mitosis"},
      {"family": "foodchain"}, {"family": "foodchain", "kind": "number"}]


def test_bio2_renders_and_computes():
    for sp in B2:
        assert not kit.validate(sp), sp
        assert not kit.collisions(kit.layout(sp)), sp
    assert kit.layout({"family": "dominance"}).meta["ratio"] == [1, 2, 1]
    assert kit.layout({"family": "abo", "p1": "IAi", "p2": "IBi"}).meta["groups"] == {"AB": 1, "A": 1, "B": 1, "O": 1}
    assert kit.layout({"family": "abo", "p1": "IAIB", "p2": "ii"}).meta["groups"] == {"A": 2, "B": 2}
    assert kit.layout({"family": "dogma", "coding": "ATGTTTGGCTAA"}).meta["aa"] == ["Met", "Phe", "Gly", "Stop"]
    assert round(kit.layout({"family": "cellcycle"}).meta["shares"]["M"], 3) == round(1 / 24, 3)
    assert kit.layout({"family": "divstrip"}).meta["stages"][-1] == ("4 gametes", 2, 1)
    assert kit.layout({"family": "foodchain", "kind": "number", "counts": [1, 2000, 100, 5]}).meta["shape"].startswith("spindle")
    assert kit.layout({"family": "lacoperon", "lactose": True}).meta["on"] is True


B3 = [{"family": f} for f in ("heart", "ecg", "nephron", "actionpot", "synapse", "sarcomere", "alveolus", "o2curve", "zscheme", "calvin", "resp",
                              "menstrual", "embryosac", "digestive", "eye", "ear", "stomata", "dblfert", "ncycle", "gel", "pcr", "rdna", "antibody")] + [
    {"family": "zscheme", "kind": "cyclic"}, {"family": "ecg", "hr": 60}, {"family": "menstrual", "days": 30}, {"family": "o2curve", "p50": 22}]


def test_bio3_renders_and_computes():
    for sp in B3:
        assert not kit.validate(sp), sp
        assert not kit.collisions(kit.layout(sp)), sp
    assert kit.layout({"family": "resp"}).meta["total"] == 38
    assert kit.layout({"family": "calvin"}).meta == {"ATP": 18, "NADPH": 12} or kit.layout({"family": "calvin"}).meta["ATP"] == 18
    assert kit.layout({"family": "pcr", "cycles": 3}).meta["copies"] == 8
    assert kit.layout({"family": "menstrual", "days": 30}).meta["ovulation"] == 16
    assert kit.layout({"family": "embryosac"}).meta["nuclei"] == 8
    assert abs(kit.layout({"family": "ecg", "hr": 75}).meta["rr"] - 0.8) < 1e-9
    assert kit.layout({"family": "gel"}).meta["father_match"] == {"Father": True}
    sm = kit.layout({"family": "sarcomere"}).meta
    assert sm["contracted"]["H"] == 0.0 and sm["contracted"]["I"] == 0.4 and sm["relaxed"]["I"] == 0.9


def test_chem10_amines_pblock():
    from features.witcards.engine import kit_chem10  # noqa: F401
    for sp in [{"family": "basicity"}, {"family": "diazo", "reagent": "CuCN"}, {"family": "hinsberg", "amine": "2"},
               {"family": "grouptrend", "property": "egain", "group": "17"}, {"family": "oxoacid", "acid": "H₃PO₂"},
               {"family": "vsepr", "bp": 5, "lp": 1, "A": "Br", "X": "F"}, {"family": "vsepr", "bp": 7, "lp": 0, "A": "I", "X": "F"}]:
        assert not kit.validate(sp) and not kit.collisions(kit.layout(sp)), sp
    assert kit.layout({"family": "basicity"}).meta["order"][0] == "(C₂H₅)₂NH"
    assert kit.layout({"family": "grouptrend", "property": "egain", "group": "17"}).meta["breaks"] == ["Cl"]
    assert kit.layout({"family": "oxoacid", "acid": "H₃PO₃"}).meta == {"basicity": 2, "os": 3}
    assert kit.layout({"family": "vsepr", "bp": 5, "lp": 1}).meta["shape"] == "square pyramidal"


def test_bio3_neural_breathing():
    for f in ("neuron", "restmem", "brain", "reflexarc", "resptract", "breathmech", "lungvol", "gastrans", "diffmem"):
        assert not kit.validate({"family": f}) and not kit.collisions(kit.layout({"family": f})), f
    g = kit.layout({"family": "lungvol", "TV": 500, "IRV": 2500, "ERV": 1000, "RV": 1100})
    assert kit.layout({"family": "breathmech", "tv": 500, "rate": 12}).meta["minute_volume"] == 6000
    assert kit.layout({"family": "restmem"}).meta["net_out"] == 1
    assert g.meta["VC"] == 4000 and g.meta["TLC"] == 5100 and g.meta["FRC"] == 2100


def test_bio3_excretion():
    for f in ("kidney", "countercurrent", "raas", "gfr"):
        assert not kit.validate({"family": f}) and not kit.collisions(kit.layout({"family": f})), f
    m = kit.layout({"family": "gfr"}).meta
    assert m["filtrate_L"] == 180.0 and m["urine_L"] == 1.8
    assert kit.layout({"family": "countercurrent"}).meta["fold"] == 4


def test_bio4_loco_photo_resp():
    from features.witcards.engine import kit_bio4
    for f in kit_bio4.NEW:
        assert not kit.validate({"family": f}) and not kit.collisions(kit.layout({"family": f})), f
    assert kit.layout({"family": "skeleton"}).meta["total"] == 206
    assert kit.layout({"family": "glycolysis"}).meta == {"net_atp": 2, "nadh": 2}
    assert kit.layout({"family": "krebs", "turns": 2}).meta["NADH"] == 6
    assert kit.layout({"family": "ets", "nadh": 10, "fadh": 2}).meta["atp"] == 34
    assert kit.layout({"family": "rq"}).meta["fat"] == 0.7


def test_bio5():
    from features.witcards.engine import kit_bio5
    for f in kit_bio5.NEW:
        assert not kit.validate({"family": f}) and not kit.collisions(kit.layout({"family": f})), f
    assert kit.layout({"family": "plasmid", "site": "BamHI"}).meta["inactivated"] == "tetR"
    assert kit.layout({"family": "plasmid", "site": "PstI"}).meta["inactivated"] == "ampR"
    assert kit.layout({"family": "gameto"}).meta["n"] == 23 and kit.layout({"family": "insulin"}).meta["total"] == 51


def test_bio5_loco():
    for f in ("filaments", "ribcage", "muscletypes"):
        assert not kit.validate({"family": f}) and not kit.collisions(kit.layout({"family": f})), f
    assert kit.layout({"family": "ribcage"}).meta["pairs"] == 12


def test_bio5_photo_history():
    for f in ("belljar", "halfleaf", "chromato"):
        assert not kit.validate({"family": f}) and not kit.collisions(kit.layout({"family": f})), f
    assert kit.layout({"family": "chromato"}).meta["order"][0] == "carotene"


def test_bio6():
    from features.witcards.engine import kit_bio6
    for f in kit_bio6.NEW:
        assert not kit.validate({"family": f}) and not kit.collisions(kit.layout({"family": f})), f
    assert kit.layout({"family": "restriction"}).meta == {"palindrome": True, "overhang": 4}


def test_bio6_cellcycle():
    for f in ("dnacontent", "prophase1", "cytokinesis", "semtubule", "follicle", "mammary", "fertilise", "placenta", "gonadaxis"):
        assert not kit.validate({"family": f}) and not kit.collisions(kit.layout({"family": f})), f
    assert kit.layout({"family": "dnacontent", "diploid": 8}).meta["after_meiosis"] == 4
