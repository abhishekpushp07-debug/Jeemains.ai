"""Root (20 Dec follow-ups): _{in} upright beside _{out}; the NCERT-grounded floral formula fixes (flora78)."""
import json
import re
import sys

sys.path.insert(0, "/app/backend")

from features.witcards.engine import kit  # noqa: E402,F401  -- kit before figgate (import order)
from features.witcards.engine import figgate, figlock, textgate99 as TG  # noqa: E402
from features.witcards.engine import flora78 as FL  # noqa: E402
from features.witcards.engine import tex77 as T  # noqa: E402
from features.witcards.engine.core import db  # noqa: E402
from features.witcards.engine.texfix import tex_to_unicode  # noqa: E402

W = db()["witcards"]


def test_in_subscripts_upright():
    r = json.load(open("/app/memory/product/phase76/tex77_in_result.json"))
    assert len(r["changed"]) == 13 and not r["errors"]
    assert W.count_documents({"hidden": {"$ne": True}, "formula": {"$regex": r"_\{in\}"}}) == 0
    for c in r["changed"]:
        d = W.find_one({"id": c["id"]}, {"formula": 1, "formula_svg": 1, "text_history": 1})
        assert "_{\\mathrm{in}}" in d["formula"] and d["formula_svg"]
        assert any("_{in}" in (h.get("event") or "") for h in d["text_history"])
    assert T.whitelisted("in") and not T.whitelisted("ij")


def test_solanaceae_formula_grounded():
    d = W.find_one({"id": FL.SOL_ID})
    assert d["formula"] == FL.SOL_NEW and "Q" not in d["formula"]
    assert tex_to_unicode(d["formula"]) == "⊕ ⚥ K₍₅₎ C₍₅₎ A₅ G₍₂₎"  # NCERT's own notation, no leaked command word
    h = [x for x in d["text_history"] if x.get("field") == "formula"][-1]
    assert h["old"] == FL.SOL_OLD and "5.9 Solanaceae" in h["quote"]["source"] and "⚥ K₍₅₎ C₍₅₎ A₅" in h["quote"]["rendered_page"]
    assert float(re.search(r'width="([\d.]+)ex"', d["formula_svg"]).group(1)) <= 64


def test_solanaceae_floral_figure_locked():
    d = W.find_one({"id": FL.SOL_ID})
    assert d["figure"]["family"] == "floral" and d["figure"].get("key")
    assert kit.validate(FL.SOL_SPEC) == [] and figgate.number_problems(d, FL.SOL_SPEC) == []
    assert figlock.locked(d)
    assert "NCERT formula" in d["figure_history"][-1]["event"]


def test_mustard_bisexual_sign_restored():
    d = W.find_one({"id": FL.MUS_ID})
    assert FL.MUS_NEW in d["core"]
    h = d["text_history"][-1]
    assert "Figure 5.16" in h["quote"]["source"] and h["quote"]["rendered_page"] == "⊕ ⚥ K₂₊₂ C₄ A₂₊₄ G̲₍₂₎"


def test_textgate_clean_on_edited_cards():
    for i in (FL.SOL_ID, FL.MUS_ID):
        assert TG.check(W.find_one({"id": i}, {"_id": 0})) == {}, i


def test_tex_to_unicode_floral_notation():
    assert tex_to_unicode(r"\oplus") == "⊕"
    assert tex_to_unicode(r"\overparen{\mathrm{C}_{(5)}\;\mathrm{A}_{5}}") == "C₍₅₎ A₅"
    assert tex_to_unicode(r"\underline{\mathrm{G}}_{(2)}") == "G₍₂₎"
