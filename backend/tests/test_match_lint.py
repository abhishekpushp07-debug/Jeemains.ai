"""Phase 90 pilot v2: the $0 Match content lint (features/match/lint.py) - root's 20 Dec sample-sheet findings as fixtures."""
from features.match.lint import anchor_flags, fact_flags, fix


def test_label_tiles_flagged():
    for t in ["System method", "Height consistency", "Basis of statics", "Mass as the measure", "Rule Limitation", "Energy minimization",
              "Symmetrical distribution", "Isoelectronic species", "Cl radius comparison", "Average Position", "Resolve N horizontally", "Head-on overlap"]:
        assert "label_tile" in fact_flags(t), t


def test_teaching_tiles_clean():
    for t in ["Unit: N·s", "Lift accel ↑: N = m(g + a)", "N₂: bond order 3", "Cl: rcov 99 pm < rvdW 180 pm", "Static friction opposes relative slipping",
              "Electrons are shared", "Area under F−t graph", "Rest ≡ Uniform linear motion"]:
        assert fact_flags(t) == [], t


def test_underscore_is_a_hard_lint_and_repairs():  # root 21 Dec: no "_" in any tile; "__" is a question blank
    from features.match.lint import notation
    for raw, fixed in [("Cl: r_cov 99 pm < r_vdW 180 pm", "Cl: rcov 99 pm < rvdW 180 pm"), ("F_B = ρ V g", "Fb = ρ V g"), ("N_b = N_a ⇒ Instability", "Nb = Na ⇒ Instability"),
                       ("E(π2p_-x,y) < E(σ2p_z)", "E(π2px,y) < E(σ2pz)")]:
        assert "underscore" in fact_flags(raw) and notation(raw)[0].replace("\u00ad", "") == fixed and "underscore" not in fact_flags(fixed), raw
    assert "underscore" not in fact_flags("Static friction is a __ force")


def test_notation_fixes():
    assert fix("N = m(g - a)")[0] == "N = m(g − a)"
    assert fix("Bond order = ½(Nb - Na)")[0] == "Bond order = ½(Nb − Na)"
    assert fix("a = (m₁-m₂)g / (m₁+m₂)")[0] == "a = (m₁−m₂)g / (m₁+m₂)"
    assert fix("H2O is bent")[0] == "H₂O is bent" and fix("CO2 is linear")[0] == "CO₂ is linear"
    assert fix("sp3d2 hybrid")[0] == "sp³d² hybrid"
    for keep in ["T-shaped", "s-p mixing", "Head-on overlap", "Strength-/Length", "L30"]:
        assert fix(keep)[0] == keep, keep


def test_ascii_subscript_flagged():
    assert "ascii_subscript" in fact_flags("rA + rB")


def test_worked_calc_anchor():
    assert "worked_calc" in anchor_flags("Total e⁻ = 6 + 2(1) = 8")
    assert "worked_calc" in anchor_flags(fix("V = 8 - ndots (for n > 4)")[0])
    for ok in ["F = ma", "tanθ = v²/(rg)", "Bond order", "E = mc²", "H₂O Lewis structure", "N = m(g ± a)"]:
        assert anchor_flags(ok) == [], ok


def test_mixed_subscript_flagged():
    assert "mixed_subscript" in anchor_flags("R − fcart = (mₕ + mc)a")
    assert "mixed_subscript" in fact_flags("mₕ + m_c")
    for ok in ["R − fcart = (mh + mc)a", "m₁u₁ + m₂u₂ = m₁v₁ + m₂v₂", "F_drag = Weight", "Σ nᵢ zᵢ = 0"]:
        assert "mixed_subscript" not in anchor_flags(ok) + fact_flags(ok), ok


def test_store_gate_needs_all_three_verdicts():
    from features.match.pilot2 import gate_verified
    ok = {"entailed": True, "this_anchor": True, "teaches": True}
    V = {"c1": {"facts": {"a": ok, "b": ok, "c": {**ok, "teaches": False}}}}
    s = [{"set_id": "md-c1", "fact_pool": [{"text": t, "source_quote": t} for t in "abcd"]}]  # d: no verdict (merge-added)
    log = []
    out = gate_verified(s, V, log)
    assert [f["text"] for f in out[0]["fact_pool"]] == ["a", "b"] and len(log) == 2
    assert gate_verified([{"set_id": "md-c1", "fact_pool": [{"text": "a", "source_quote": "a"}, {"text": "d", "source_quote": "d"}]}], V, []) == []


def test_soft_hyphen_only_where_needed():  # root 21 Dec (iteration_117): one balanced point, only in a word that cannot fit squeezed
    from features.match import tilefit as T
    for t in ["Inextensible string", "Newton's third law", "Acceleration due to gravity"]:
        h = T.soft_hyphenate(t)
        assert all(w.count(T.SHY) <= 1 for w in h.split()) and T.fits(h), h
    assert T.SHY not in T.soft_hyphenate("Inextensible string") and T.SHY not in T.soft_hyphenate("Newton's third law")
    assert T.soft_hyphenate("Electrovalence").count(T.SHY) == 1
    assert T.soft_hyphenate(T.soft_hyphenate("Paramagnetism of O₂")) == T.soft_hyphenate("Paramagnetism of O₂")  # idempotent
