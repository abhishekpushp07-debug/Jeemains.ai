"""Iteration-96 gates (root's depth-pilot review): 2-box title flows, callout figures, planning-stage dedup, the NCERT-number
gate's parsing and the spell-check keep-list."""
from features.witcards.engine import content_audit as A, kit, numgate as N, spellgate as S, unique_gate as U


def test_title_flow_fails():
    d = {"id": "t", "chapter_id": "neet-bio-12-human-reproduction", "title": "Leydig cells: the androgen makers",
         "figure": {"kind": "kit", "key": "x", "spec": {"family": "flow", "steps": ["Leydig cells", "Leydig cells secrete androgens"]}}}
    assert any(p.startswith("title-flow") for p in A.figure_problems(d))


def test_callout_highlights_a_real_label_only():
    assert kit.collisions(kit.layout({"family": "femalerep", "callout": "ampulla"})) == []
    assert kit.collisions(kit.layout({"family": "femalerep", "callout": "no-such-part"}))


def test_plan_gate_drops_a_restated_live_idea():
    keep, drop = U.plan_gate("neet-bio-12-human-reproduction", [{"title": "Ovulation is triggered by the LH surge mid-cycle", "gist": ""}])
    assert not keep and drop


def test_key_facts():
    f = U.facts({"title": "LH surge", "gist": "Testes are 4-5 cm long", "core": "Meiosis I ends in prophase II"})
    assert "LH" in f and "lh surge" in f and any("cm" in x for x in f)


def test_number_parsing():
    assert {"150000", "350000"} <= N.ncert_nums("1,50,000 - 3,50,000 platelets")
    assert "0.5" in N.ncert_nums("a ratio of 1/2")
    assert "28" in N.nums("about 28 days")


def test_spell_keep_list():
    assert {"tumefaciens", "poynting", "diammine"} <= S.KEEP
