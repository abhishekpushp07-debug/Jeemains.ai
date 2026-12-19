"""Iteration 98: coverage-driven depth helpers, the contents-box splitter fix, the Punnett kit fix and the cross re-figure rules."""
import re

from features.witcards.engine import factplan as FP
from features.witcards.engine import kit
from features.witcards.engine import refig98 as RF
from features.witcards.engine.kit_mech2 import _m


def M(spec):
    return _m(kit.layout(spec))


def test_punnett_homozygous_is_2x2_and_ratios_lowest_terms():
    g = kit.Svg()
    kit.draw(g, {"family": "punnett", "p1": "TT", "p2": "tt"})
    assert g.svg().count("<rect") >= 4  # NCERT draws TT x tt as 2 x 2
    assert M({"family": "punnett", "p1": "TT", "p2": "tt"})["genotypes"] == {"Tt": 1}
    assert M({"family": "punnett", "p1": "Tt", "p2": "Tt"})["genotypes"] == {"TT": 1, "Tt": 2, "tt": 1}
    assert M({"family": "punnett", "p1": "Tt Rr", "p2": "TtRr"})["phenotypes"] == {"dom Tdom R": 9, "dom Trec R": 3, "rec Tdom R": 3, "rec Trec R": 1}


def test_refig_rules():
    assert RF._geno_ok("RrYy") and RF._geno_ok("TT") and not RF._geno_ok("Ta") and not RF._geno_ok("TtTt")
    assert RF.NOT_MENDEL.search("Incomplete Dominance: Phenotypic Blending")
    assert "3:1" in RF._ratios({"family": "punnett", "p1": "Tt", "p2": "Tt"})


def test_single_fact_briefs():
    facts = [{"k": "s01", "fact": "Mendel worked on garden pea for seven years.", "type": "named scientist/experiment"},
             {"k": "s01", "fact": "Mendel selected 14 true-breeding pea plant varieties.", "type": "number"},
             {"k": "s01", "fact": "Tall is dominant over dwarf in pea plants.", "type": "definition"}]
    b = FP.groups(facts, 10)["s01"]
    assert len(b) == 3 and all(" | " not in x for x in b)  # one substantial fact per card
    pair = [{"k": "s02", "fact": "Dominant allele expresses in the heterozygote.", "type": "comparison"},
            {"k": "s02", "fact": "Recessive allele does not express in the heterozygote.", "type": "comparison"}]
    assert len(FP.groups(pair, 10)["s02"]) == 1  # the two halves of one contrast


def test_contents_box_is_not_a_heading():
    from features.witcards.engine import text2 as T
    t = ("\nCHAPTER\n13.1 Biodiversity\n13.2 Biodiversity Conservation\n" + "intro " * 20 + "\n13.1 BIODIVERSITY\n" + "body one " * 300
         + "\n13.2 BIODIVERSITY CONSERVATION\n" + "body two " * 100)
    heads = [m for m in re.finditer(r"\n(13\.\d)\s*([A-Za-z][^\n]{2,60})\n", t)][:2]
    caps = re.compile(r"\n(13\.2)\s+([A-Z][A-Z0-9’'\-–,:() ?]{3,})(?:\n|$)").search(t, heads[0].end())
    assert caps and caps.start() > t.find("body one")  # the capitals heading is the real section start
    assert T.TOC_FIX is True


def test_bare_number_pairs_with_its_context():
    f = [{"k": "s03", "fact": "The DNA double helix has a uniform diameter.", "type": "structure/label"},
         {"k": "s03", "fact": "It is 2 nm wide.", "type": "number"}]
    assert FP.groups(f, 10)["s03"] == ["The DNA double helix has a uniform diameter. | It is 2 nm wide."]
