"""Iteration-97 gates: key-fact card face, callout leader lines, same-entity dedup, strict 'Asked in' links, number parsing,
lane supervision."""
import subprocess
import sys

from features.witcards.engine import content_audit as A, kit, numgate as N, pyqlink as P, unique_gate as U


def _fig(sp):
    return {"id": "t", "chapter_id": "neet-bio-12-human-reproduction", "title": "Isthmus: the narrow end", "gist": "", "core": "",
            "figure": {"kind": "kit", "key": "x", "spec": sp}}


def test_old_card_face_fails_and_key_fact_passes():
    assert any("old-cardface" in p for p in A.figure_problems(_fig({"family": "cardface", "title": "Isthmus", "line": "The narrow end."})))
    assert not A.figure_problems(_fig({"family": "cardface", "term": "Isthmus", "chip": "Narrowest part of the oviduct", "subject": "bio"}))
    assert any("repeats" in p for p in A.figure_problems(_fig({"family": "cardface", "term": "Isthmus", "chip": "Isthmus region", "subject": "bio"})))


def test_callout_needs_a_leader_to_its_part():
    assert kit.collisions(kit.layout({"family": "femalerep", "callout": "isthmus"})) == []
    assert any("leader" in p for p in kit.collisions(kit.layout({"family": "malerep", "callout": "testis"})))


def test_same_entity_facets():
    assert U.same_entity("Epididymis: Storage and Location", "Epididymis: Storage and Transport")
    assert U.same_entity("Vasa Efferentia: The Connecting Ductule System", "The Intratesticular Duct Path",
                         "Sperms move from seminiferous tubules into the vasa efferentia through a network called the rete testis.")


def test_asked_in_needs_the_cards_subject():
    q = {"prompt": "Which enzyme forms the peptide bond?", "options": "['Peptidyl transferase', 'Ligase']", "answer": "0", "explain": ""}
    assert not P.subject_ok({"title": "Aminoacylation of tRNA: The Charging Phase"}, q)
    q2 = {"prompt": "The part of Fallopian tube closest to the ovary is", "options": "['Isthmus', 'Infundibulum']", "answer": "1", "explain": ""}
    assert P.subject_ok({"title": "Infundibulum: the funnel"}, q2)


def test_card_numbers_are_digits_and_page_furniture_is_not_ncert():
    assert N.card_nums("half of the chromosomes, two sets") == set()
    assert "34" not in N.ncert_nums("Reprint 2026-27 34 BIOLOGY Figure 2.9 shows")
    assert N.same_phrase("each with 23 chromosomes", "23", "the spermatid has 23 chromosomes")


def test_a_lane_refuses_to_run_unsupervised():
    r = subprocess.run([sys.executable, "features/witcards/engine/lane.py", "jee-phy-12-experimental-skills"], capture_output=True, text=True, cwd="/app/backend")
    assert r.returncode == 3 and "REFUSED" in r.stderr
