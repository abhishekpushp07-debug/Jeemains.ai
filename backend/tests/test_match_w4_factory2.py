"""Phase 93 (Match W4): factory v2 $0 parts - screen, subject canon, escalation, calibration switch, cross-subject ambiguity."""
import json

from features.match import factory2 as f2
from features.match import lint, multi


def _card(i, title, formula="", gist="g", trap="t", chip=""):
    return {"id": f"wc-x-{i}", "chapter_id": "jee-chem-11-thermodynamics", "title": title, "formula": formula, "gist": gist, "trap": trap,
            "core": "", "figure": {"spec": {"chip": chip}} if chip else {}}


def test_screen_logs_every_skip_with_a_reason():
    cs = [_card(1, "Example 26: Limit change"), _card(2, "Derivation of the Kirchhoff equation"), _card(3, "Steps to balance a redox equation"),
          _card(4, "Grignard's Doctoral Thesis of 1901"), _card(5, "Hess's Law of constant heat summation", "ΔrH = ΣΔfH(p) − ΣΔfH(r)"),
          _card(6, "Hess's Law of constant heat summation", "ΔrH = ΣΔfH(p) − ΣΔfH(r)"), _card(7, "Lattice enthalpy", gist="", trap="")]
    el, sk = f2.screen(cs, "Chemistry")
    why = {s["card"]: s["reason"] for s in sk}
    assert why == {"wc-x-1": "worked_example", "wc-x-2": "long_derivation", "wc-x-3": "procedure_only", "wc-x-4": "history_trivia",
                   "wc-x-6": "near_duplicate", "wc-x-7": "no_tileable_field"}
    assert [c["id"] for c in el] == ["wc-x-5"] and all(s["reason"] for s in sk)
    assert next(s for s in sk if s["card"] == "wc-x-6")["of"] == "wc-x-5"


def test_chemistry_and_maths_canon():
    C = lambda t: lint.subject_fix(t, "Chemistry")  # noqa: E731
    assert C("Fe3+ is d5") == "Fe³⁺ is d⁵" and C("SO4 2- ion") == "SO₄²⁻ ion" and C("[Co(NH3)6]3+") == "[Co(NH₃)₆]³⁺"
    assert C("N2 + 3H2 <=> 2NH3") == "N₂ + 3H₂ ⇌ 2NH₃" and C("1s2 2s2 2p6") == "1s² 2s² 2p⁶" and C("sp3d2") == "sp³d²"
    assert C("Kₚ = Kc(RT)^Δn") == "Kp = Kc(RT)^Δn" and C("Δᵣ H° < 0") == "ΔrH° < 0" and C("E°₍cell₎ > 0") == "E°cell > 0" and C("DeltafusH° > 0") == "ΔfusH° > 0"
    M = lambda t: lint.subject_fix(t, "Mathematics")  # noqa: E731
    assert M("x != 0 => y >= 0") == "x ≠ 0 ⇒ y ≥ 0" and M("sin^-1 x") == "sin⁻¹ x" and M("a <=> b") == "a ⇔ b"
    assert lint.tex_residue("binomnr = 2ⁿ") and lint.tex_residue("DeltafusH°") and not lint.tex_residue("right angle") and not lint.tex_residue("Fraction")
    assert "tex_residue" in lint.fact_flags("Σ binomnr = 2ⁿ") and lint.matrix_layout("[[1,0],[0,1]]") and not lint.matrix_layout("Identity matrix: AI = A")


def test_escalation_rules():
    R = lambda t, s="Chemistry", trap=False: f2.risks(t, s, trap)  # noqa: E731
    assert "number" in R("1 L·atm = 101.325 J") and "order" in R("ΔvapH° > ΔfusH°") and "reaction" in R("RX + KCN → RCN")
    assert "named_reaction" in R("Wurtz reaction gives alkanes") and "trap" in R("Adiabatic: q = 0", trap=True)
    assert R("Isolated: no mass or energy") == [] and "ratio" not in R("Open system: exchanges mass")  # the "Label:" colon is no ratio
    assert {"identity", "condition_domain"} <= set(R("Domain: x ≠ 0", "Mathematics") + R("∫ sec²x dx = tan x + C", "Mathematics"))


def test_calibration_switches_the_subject_to_pro(tmp_path, monkeypatch):
    monkeypatch.setattr(f2, "CKPT", str(tmp_path))
    for ch, (n, k) in {"a": (40, 39), "b": (40, 38)}.items():
        json.dump({"stats": {"calib_sampled": n, "calib_agree": k, "calib_disagree": []}}, open(tmp_path / f"{ch}.json", "w"))
    c = f2.calibration("chem", ["a", "b"])
    assert c["sampled"] == 80 and c["agree"] == 77 and c["agreement"] == round(77 / 80, 4) and c["all_pro"] is True  # 96.25% < 97%
    json.dump({"stats": {"calib_sampled": 40, "calib_agree": 40, "calib_disagree": []}}, open(tmp_path / "b.json", "w"))
    assert f2.calibration("chem", ["a", "b"])["all_pro"] is False  # 98.75%


def test_flash_tri_state_and_pro_rules():
    assert f2._yes("yes") and f2._yes(True) and not f2._yes("unsure") and not f2._yes("no")
    assert '"yes", "no" or "unsure"' in f2.FLASH_TAIL and "false_of_lookalike" in f2.PRO_TAIL and "q0" in f2.V2_VERIFY
    assert f2._sampled("s", "t") in (True, False) and sum(f2._sampled("s", str(i)) for i in range(4000)) in range(900, 1100)  # ~25%


def _set(sid, anchor, facts):
    return {"set_id": sid, "anchor": {"text": anchor}, "fact_pool": [{"text": t} for t in facts]}


def test_cross_subject_ambiguity_physics_chemistry():
    phy = {"chapter": "jee-phy-11-thermodynamics", "sets": [_set("mf-p1", "ΔU = Q − W", ["Isothermal: ΔU = 0"]), _set("mf-p2", "Kelvin-Planck statement", ["No engine is 100% efficient"])]}
    chem = {"chapter": "jee-chem-11-thermodynamics", "sets": [_set("mf-c1", "ΔU = q + w", ["Isolated: ΔU = 0"]), _set("mf-c2", "Hess's law", ["ΔrH is path independent"])]}
    ex = multi.exclusions([phy, chem])
    assert ex == ["mf-p1"]  # first law in both subjects: the later chapter's colliding set is left out
    same = {"chapter": "jee-phy-11-kinetic-theory", "sets": [_set("mf-k1", "pV = nRT", ["Ideal gas law"])]}
    assert multi.exclusions([phy, same]) == []  # within one subject only the exact keys apply (W5b behaviour unchanged)


def test_writer_rules_carry_the_subject_canon():
    r = f2.writer_rules("Chemistry")
    assert "H₂SO₄" in r and "⇌" in r and "NO structural drawings" in r and "EXACTLY ONE entry per cluster" in r and "force" not in r.lower().split("tile check")[0]
    m = f2.writer_rules("Mathematics")
    assert "NO matrices" in m and "rearrangement" in m


def test_circle_fit_port_matches_the_app():
    """phase 94b: tilefit.circle_fits is the port of src/match/ui/tileText.ts - every anchor the app reported as a circle misfit at 340 misses."""
    import os
    from features.match import tilefit
    p = "/app/memory/product/phase94b/anchor_circle_misfits.json"
    if os.path.exists(p):
        d = json.load(open(p))
        assert all(not tilefit.circle_fits(m["text_raw"]) for m in d["misfits"])
        assert all(m["circle_at_340"]["size"] < 12 or m["circle_at_340"]["squeeze"] < 0.72 for m in d["misfits"])
    assert tilefit.circle_fits("tₐ = tᵣ") and tilefit.circle_fits("SN1 reaction") and not tilefit.circle_fits("B = (μ₀/(4π))(2m/r³)")
    assert lint.circle_tighten("K = ½kA² sin²(ωt + φ)") == "K = ½kA² sin²(ωt+φ)" and lint.circle_tighten("vₜ = (2r²(σ − ρ)g) / 9η") == "vₜ = (2r²(σ−ρ)g)/(9η)"
    assert lint.circle_tighten("∮ E⃗ · dl⃗ = −dΦB/dt") == "∮ E⃗·dl⃗ = −dΦB/dt"  # a unary minus after a relation keeps its space
