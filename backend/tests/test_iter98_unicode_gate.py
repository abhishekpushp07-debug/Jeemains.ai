"""Iteration 98: the NCERT-number rewrite may never turn the card's Unicode formulas into ASCII (CO₂ -> CO2)."""
from features.witcards.engine import numfix as F


def test_unicode_tokens_restored_and_gated():
    toks = F._uni_tokens({"core": "CO₂ and H⁺ rise; Ca²⁺ ions; x³"})
    assert {"CO₂", "H⁺", "Ca²⁺", "x³"} <= toks
    assert F.restore("CO2 and H+ rise; Ca2+ ions", toks) == "CO₂ and H⁺ rise; Ca²⁺ ions"
    assert F.unicode_lost("blood CO2 rises", toks) == ["CO₂"]
    assert F.unicode_lost("blood CO₂ rises", toks) == []


def test_hr_is_skipped_during_the_recheck():
    assert F.SKIP == "neet-bio-12-human-reproduction"


def test_paid_passes_check_their_approval_first():
    import pytest
    from features.witcards.engine import approvals as AP
    AP.check("numfix98", "repass", 0.90, facts_only=True, chapters="all-but-hr")
    with pytest.raises(AP.ScopeError):  # the $0.22 overrun: examples were not in the approved scope
        AP.check("numfix98", "repass", 0.90, facts_only=False, chapters="all-but-hr")
    with pytest.raises(AP.ScopeError):
        AP.check("numfix99", "repass", 0.10)
    with pytest.raises(AP.ScopeError):
        AP.check("numfix-depth-neet-bio-12-evolution", "repass", 0.10, facts_only=False, chapters="one-bio")
    AP.check("depth-topup-neet-bio-12-evolution", "biology-depth", 1.33)


def test_lanes_and_paid_calls_are_preview_only(monkeypatch):
    import pytest
    from features.witcards.engine import supervised as S
    from features.witcards.engine.core import Run
    monkeypatch.delenv(S.FLAG, raising=False)
    with pytest.raises(SystemExit) as e:
        S.require("lane")
    assert e.value.code == 3
    with pytest.raises(SystemExit):  # a paid (uncached) model call refuses before the guard books anything
        Run("test-preview-flag", 0.0).ai("text", "gemini", "gemini-3-flash-preview", "s", "never-cached prompt 98", est=0.0)
