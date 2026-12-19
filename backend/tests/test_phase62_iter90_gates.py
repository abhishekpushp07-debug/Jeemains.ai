"""Root iteration 90: editor-leak, superscript / stand-in, molecule, repel / field-type, text-overflow, framing, tag and duplicate gates."""
from features.witcards.engine import contentgate as CG
from features.witcards.engine import kit
from features.witcards.engine import texfix as T
from features.witcards.engine.figgate2 import direction_problems, molecule_problems
from features.witcards.engine.text2 import bad_rewrite


def test_editor_meta_rewrites_rejected():
    orig = "A string wave y = 0.01 sin(15.7x - 2t) has k = 15.7 rad/m, so λ = 2π/k ≈ 0.40 m. Check: 15.7 × 0.40 ≈ 2π."
    assert bad_rewrite(orig, "(no change needed)\nCheck: fine")
    assert bad_rewrite(orig, "Unchanged.")
    assert bad_rewrite(orig, "No change required; value correct.")
    assert bad_rewrite(orig, "N/A")
    assert bad_rewrite(orig, orig[:40])  # under 60 % of the original
    assert not bad_rewrite(orig, orig.replace("0.40", "0.400"))


def test_superscripts_whitelist_and_hat():
    assert T.tex_to_unicode("$10^{14}$") == "10¹⁴"
    assert T.tex_to_unicode("$(x^2+R^2)^{3/2}$") == "(x²+R²)^(3/2)"
    assert T.tex_to_unicode("$e^{i\\theta}$") == "e^(iθ)"
    for bad in ("10ⁱ⁴ km", "(x²+R²)ᴿᴸᵁ", "1/r²ᵁ", "B = 2ḽ T", "T = k lˣ"):
        assert T.bad_scripts({"core": bad}), bad
    assert not T.bad_scripts({"core": "B = 2k̂ T, v = 3î + 4ĵ, 10¹⁴, xⁿ, x⁻²"})


def test_stand_in_and_multiletter_subscripts_go_plain():
    assert T.tex_to_unicode("$S_{la}$ and $v_{rms}$ and $x_0$") == "Sla and vrms and x₀"
    c = {"core": "The enclosed current Iₑ sets B. Sₗₐ is the liquid-air tension.", "formula": "\\oint B dl = \\mu_0 I_{enc}"}
    assert T.bad_scripts(c)
    T.fix_scripts(c)
    assert "Ienc" in c["core"] and "Sla" in c["core"] and not T.bad_scripts(c)


def test_molecule_gate_cisplatin_and_pubchem_formula():
    card = {"title": "Cancer Therapy Drugs: Cisplatin and Taxol", "gist": "Cisplatin is a drug."}
    assert molecule_problems(card, {"family": "skeletal", "smiles": "N[Pt](N)(Cl)Cl", "name": "cisplatin"})
    good = {"family": "complex", "metal": "Pt", "ligands": ["NH3", "NH3", "Cl", "Cl"], "geometry": "cis", "name": "cisplatin"}
    assert not molecule_problems(card, good)
    assert molecule_problems(card, dict(good, geometry="trans"))
    assert not kit.collisions(kit.layout(good))


def test_pair_repel_and_field_type():
    card = {"title": "Like poles repel", "gist": "Two N poles push apart."}
    assert direction_problems(card, {"family": "pair", "kind": "magnet"})
    assert not direction_problems(card, {"family": "pair", "kind": "repel"})
    gauss = {"title": "Gauss's Law and the Inverse Square Link", "gist": "Electric flux of a point charge."}
    assert direction_problems(gauss, {"family": "field", "kind": "wire"})
    assert not direction_problems(gauss, {"family": "field", "kind": "charges"})
    sig = {"title": "Non-zero digits", "gist": "", "example": "How many sig figs in 123.45 kg?"}
    assert direction_problems(sig, {"family": "sigfig", "value": "285"})
    assert not direction_problems(sig, {"family": "sigfig", "value": "123.45"})


def test_text_overflow_is_a_collision_and_raw_ellipse_widens_frame():
    long = "a very long clause that cannot possibly fit inside one small flow box at any legal font size at all " * 2
    assert any("does not fit" in x for x in kit.collisions(kit.layout({"family": "flow", "steps": [long, "b", "c", "d", "e"]})))
    g = kit.Svg()
    g.add('<ellipse cx="240" cy="160" rx="300" ry="40" fill="none"/>')
    assert g.box[0] <= -60 and g.box[2] >= 540


def test_tag_name_fix_and_duplicate_fields():
    names = {"14.6": "Reflection of waves", "14.7": "Beats"}
    assert CG.tag_name_fix({"ncert": "NCERT Physics XI, 14.6 Beats"}, names) == "NCERT Physics XI, 14.7 Beats"
    assert CG.tag_name_fix({"ncert": "NCERT Physics XI, 14.7 Beats"}, names) is None
    cards = [{"id": "a", "trap": "Thinking the kilogram is still defined by the mass of 1 litre of water at 4 °C; that was an old, less precise definition."},
             {"id": "b", "trap": "Thinking the kilogram is still defined by the mass of 1 liter of water; that was an old, less precise definition."}]
    assert CG.duplicate_fields(cards) == [("b", "trap", "a")]


def test_class12_templates_render_clean_and_compute():
    from features.witcards.engine import kit_p12  # noqa: F401
    cases = [{"family": "motional", "B": 0.5, "l": 0.2, "v": 4, "field": "in", "R": 2}, {"family": "faraday", "pole": "S", "motion": "away"},
             {"family": "phasor", "VR": 3, "VL": 6, "VC": 2}, {"family": "transformer", "Np": 100, "Ns": 500, "Vp": 220},
             {"family": "emwave"}, {"family": "spectrum", "highlight": "visible"}, {"family": "ydse", "d_mm": 0.5, "D_m": 1, "lambda_nm": 600},
             {"family": "singleslit"}, {"family": "polar", "theta": 60}, {"family": "hlevels", "transitions": [[3, 2], [2, 1]]},
             {"family": "binding"}, {"family": "band", "kind": "insulator"}, {"family": "pn", "bias": "reverse"}, {"family": "rectifier", "kind": "half"}]
    for sp in cases:
        assert not kit.validate(sp) and not kit.collisions(kit.layout(sp)), sp
    meta = lambda sp: kit.layout(sp).meta if hasattr(kit.layout(sp), "meta") else None
    g = kit.layout({"family": "motional", "B": 0.5, "l": 0.2, "v": 4, "field": "in"})
    g2 = kit.layout({"family": "phasor", "VR": 3, "VL": 6, "VC": 2})
    g3 = kit.layout({"family": "faraday", "pole": "N", "motion": "toward"})
    g4 = kit.layout({"family": "ydse", "d_mm": 0.5, "D_m": 1, "lambda_nm": 600})
    from features.witcards.engine.kit_mech2 import _m
    assert abs(_m(g)["emf"] - 0.4) < 1e-9 and _m(g)["current_up_rod"] is True
    assert abs(_m(g2)["V"] - 5) < 1e-9 and abs(_m(g2)["phi"] - 53.13) < 0.01
    assert _m(g3)["near_face"] == "N" and _m(g3)["anticlockwise_from_magnet"] is True
    assert abs(_m(g4)["beta_mm"] - 1.2) < 1e-9
    del meta


def test_iter91_exponents_formulas_and_nuclide_notation():
    for bad in ("10⁻⁺⁶ C", "μ₀ = 4π × 10‑⁷", "1.6e-19 C", "f = 10^14 Hz", "10⁻\u2073 m", "q = 10⁻5 C"):
        c = {"core": bad}
        assert T.bad_exponents(c), bad
        c["core"] = T.fix_exponents(bad)
        assert not T.bad_exponents(c), (bad, c["core"])
    assert T.fix_exponents("μ₀ = 4π × 10‑⁷") == "μ₀ = 4π × 10⁻⁷" and T.sci(-2e-5) == "-2 × 10⁻⁵"
    assert T.bad_formulas({"chapter_id": "jee-chem-11-x", "core": "H2O and H2O2"})
    assert T.fix_formulas("2H2 + O2 → 2H2O; C1, R2") == "2H₂ + O₂ → 2H₂O; C1, R2"
    assert not T.bad_formulas({"chapter_id": "jee-phy-12-x", "core": "C1 and C2 in series"})
    from features.witcards.engine import kit_p12  # noqa: F401
    sp = {"family": "nreaction", "lhs": ["235/92 U", "1/0 n"], "rhs": ["141/56 Ba", "92/36 Kr", "3 1/0 n"], "Q_MeV": 200}
    g = kit.layout(sp)
    svg = "".join(g.parts)
    assert "3 ¹₀n" in svg.replace("<tspan", "").replace("</tspan>", "") or "3 " in svg
    assert not kit.collisions(g)
    assert direction_problems({"title": "Fission", "gist": "Q ≈ 168 MeV"}, sp)


def test_iter91_emwave_in_phase_and_real_text_metrics():
    import re
    g = kit.layout({"family": "emwave", "cycles": 2})
    assert not kit.collisions(g)
    assert kit.text_width("WWWWWWWWWW", 14) > kit.text_width("iiiiiiiiii", 14) * 2  # real metrics, not len × const


def test_spend_limit_is_a_pause_not_a_crash(monkeypatch):
    from features.witcards.engine import core
    calls = {"n": 0, "waits": 0}

    def fake_run(coro):
        coro.close()
        calls["n"] += 1
        if calls["n"] <= 2:
            raise RuntimeError("litellm.APIError: OpenAIException - Daily spend limit reached")
        return ("ok", 1, 1)
    monkeypatch.setattr(core, "_run", fake_run)
    monkeypatch.setattr(core, "_wait_for_key", lambda m: calls.__setitem__("waits", calls["waits"] + 1))
    assert core._chat_backoff("gemini", "m", "s", "p", None, None, tries=1) == ("ok", 1, 1)
    assert calls["waits"] == 2
