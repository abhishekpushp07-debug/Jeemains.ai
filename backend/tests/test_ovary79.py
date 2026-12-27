import pytest
import os
"""Root (20 Dec): source-conflict rule - the NCERT textbook outranks the Lab Manual's reversed ovary-position examples."""
from features.witcards.engine import kit  # noqa: F401  (import order)
from features.witcards.engine.neetplus import CONFLICTS
from features.witcards.engine.textgate99 import check, ovary_conflict


def test_reversal_is_rejected():
    for s in ["Epigynous flowers, e.g., mustard and China rose.", "In mustard the ovary is inferior.",
              "Hypogynous: e.g., sunflower.", "Sunflower has a superior ovary."]:
        assert ovary_conflict(s), s


def test_textbook_statements_pass():
    for s in ["The ovary is superior, e.g., mustard, china rose and brinjal.", "Inferior ovary: guava, cucumber and the ray florets of sunflower.",
              "Mustard and china rose are not epigynous: the textbook lists them as hypogynous, with a superior ovary."]:
        assert not ovary_conflict(s), s


def test_gate_flags_card_field():
    assert check({"id": "x", "core": "Epigynous, e.g., mustard."}).get("ovary_source_conflict") == ["core"]


@pytest.mark.skipif(not os.path.exists("/app/backend/.runlogs/ncert_old/kelm309.txt"),
                    reason="P116 triage (environment): the NCERT run-log text is a local build artefact, not in the repo; absent here")
def test_lab_manual_text_is_patched():
    t = open("/app/backend/.runlogs/ncert_old/kelm309.txt").read()
    for bad, good in CONFLICTS["kelm309"]:
        assert bad in t
    from features.witcards.engine.neetplus import old_text, TOPICS
    pdf, sha, secs = TOPICS[4][1], TOPICS[4][2], TOPICS[4][3]
    s = old_text(pdf, sha, secs)
    assert "e.g., mustard, China rose.\n" not in s and "e.g., sunflower.\n" not in s
