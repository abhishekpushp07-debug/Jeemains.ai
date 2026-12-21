"""Root (20 Dec): approved TeX / text fixes (tex77) + the new gates - rules and the live result."""
import json
import re
import sys

sys.path.insert(0, "/app/backend")
import pytest  # noqa: E402

from features.witcards.engine import kit  # noqa: E402,F401  -- kit before figgate (import order)
from features.witcards.engine import chips101 as X  # noqa: E402
from features.witcards.engine import tex77 as T  # noqa: E402
from features.witcards.engine import texscan76 as S  # noqa: E402
from features.witcards.engine import textgate99 as TG  # noqa: E402
from features.witcards.engine.core import db  # noqa: E402

R = json.load(open(T.OUT))
W = db()["witcards"]


@pytest.mark.parametrize("w", ["cell", "total", "avg", "opt", "max", "net", "ext", "rms", "obs", "parallel", "right", "left", "gamma",
                               "X-ray", "mp", "bp", "eq", "Noble Gas", "non-bonded"])
def test_whitelisted(w):
    assert T.whitelisted(w)


@pytest.mark.parametrize("w", ["i", "j", "ij", "n", "0", "12", "sp", "eg", "ex", "AB", "PQ", "Cu", "Hg", "AgBr", "DNA", "MO", "a-h", "C-F"])
def test_never_touched(w):
    assert not T.whitelisted(w)


def test_wrap_subscripts():
    assert T.wrap_subscripts(r"E_{cell} = E_{right} - E_{left}")[0] == r"E_{\mathrm{cell}} = E_{\mathrm{right}} - E_{\mathrm{left}}"
    assert T.wrap_subscripts(r"f_{gamma} > f_{X-ray}")[0] == r"f_{\mathrm{gamma}} > f_{\text{X-ray}}"  # \mathrm would make '-' a minus
    assert T.wrap_subscripts(r"a_{ij} + x_{n} + S_{AB} + E_{Cu}")[0] == r"a_{ij} + x_{n} + S_{AB} + E_{Cu}"
    assert T.wrap_subscripts(r"T_{\mathrm{mp}}")[0] == r"T_{\mathrm{mp}}"  # never wrapped twice


EXPECT = {"wc-bio12-srifp-v3-084": r"25\,\mu\mathrm{m} \le d \le 50\,\mu\mathrm{m}", "wc-chem12-e-v3-065": r"1.35\,\mathrm{V}",
          "wc-chem12-tdafbe-v3-031": r"+0.77\,\mathrm{V}", "wc-chem12-pbe-v3-149": r"180\,\mathrm{K}", "wc-bio11-pihp-v3-086": r"20\text{–}25\,^{\circ}\mathrm{C}",
          "wc-phy12-ce-v3-039": r"100\,^{\circ}\mathrm{C}", "wc-chem12-apae-v3-055": r"[443\,\mathrm{K}]"}


def test_unit_rewrites_live():
    assert R["counts"]["unit_formulas"] == 11 and R["errors"] == []
    for i, s in EXPECT.items():
        assert s in W.find_one({"id": i})["formula"], i
    f = W.find_one({"id": "wc-chem12-apae-v3-055"})["formula"]
    assert "H_2SO_4" in f and "H^2SO_4" not in f
    assert "E_{\\mathrm{cell}}" in W.find_one({"id": "wc-chem11-rr-v3-080"})["formula"]


def test_changed_formulas_rederived():
    ids = {u["id"] for u in R["units"]} | {s["id"] for s in R["subscripts"]}
    assert len(ids) == R["counts"]["formulas_changed"] == 571
    for d in W.find({"id": {"$in": list(ids)}}, {"formula": 1, "formula_svg": 1, "glyphs": 1, "text_history": 1, "id": 1}):
        assert d["formula_svg"] and d["glyphs"], d["id"]
        wx = float(re.search(r'width="([\d.]+)ex"', d["formula_svg"]).group(1))
        assert wx <= 64, (d["id"], wx)
        h = [x for x in d.get("text_history") or [] if x.get("field") == "formula" and "tex77" in x.get("event", "")]
        assert h and h[-1]["old"] != d["formula"], d["id"]


def test_floral_chip_demoted():
    d = W.find_one({"id": "wc-bio11-mofp-v3-061"})
    assert R["floral"]["validator"] and R["floral"]["action"] == "gist"  # the corrupted formula failed the floral validator
    ev = [h.get("event", "") for h in d["figure_history"]]
    assert any("floral chip demoted" in e for e in ev)
    # superseded by root's follow-up (flora78): the NCERT-grounded formula now carries a real, locked floral-kit figure
    assert d["figure"]["family"] == "floral" and "NCERT formula" in ev[-1]


def test_text_fields_fixed():
    ex = W.find_one({"id": "wc-chem11-h-v3-005"})["example"]
    assert "the formula CₙH₂ₙ₊₂ with n = 1 gives CH₄" in ex and "₍" not in ex
    core = W.find_one({"id": "wc-math11-bt-v3-042"})["core"]
    assert "C(n, (n−1)/2) and C(n, (n+1)/2)" in core and "₍" not in core


def test_chip_gate_new_rules():
    assert X.chip_defect("oplus =Q K₍₅₎ C₍₅₎").startswith("leaked LaTeX word")
    assert X.chip_defect("K₍₅₎ C₍₅₎") == "garbled subscript"
    assert X.chip_defect("x cdot y = 1").startswith("leaked LaTeX word")
    assert X.chip_defect("alpha decay") == ""  # an English word, not in math
    assert X.kind("oplus =Q K₍₅₎ C₍₅₎") is None


def test_formula_unit_gate_flags_only():
    assert TG.check({"formula": r"25 \mu m \le d"}).get("formula_unit") == ["25 \\mu m"]
    assert TG.check({"formula": r"E = 1.35\,V"}).get("unit_review") == ["1.35\\,V"]  # single letter: a human decides
    assert TG.check({"formula": r"T = 6mg"}).get("unit_review") == ["6mg"]  # 6·m·g, never a hard flag
    assert not TG.check({"formula": r"25\,\mu\mathrm{m} \le d \le 50\,\mu\mathrm{m}"})
    assert not TG.check({"formula": r"1s < 2s < 2p"}).get("formula_unit")


def test_no_live_defects_left():
    r = S.run()
    assert r["unit_formulas_multi"] == 0 and r["leak_chip"] == 0 and r["garble_chip"] == 0 and r["garble_formula"] == 0
    bad = [d["id"] for d in W.find({"figure.family": "cardface", "figure.spec.chip": {"$nin": ["", None]}, "hidden": {"$ne": True}},
                                   {"id": 1, "figure.spec.chip": 1}) if X.chip_defect(d["figure"]["spec"]["chip"])]
    assert bad == []


def test_ex_is_reviewed_cases_only():
    # root (20 Dec): _{ex} only where it means external - never a global whitelist word
    assert not T.whitelisted("ex") and len(T.EX_REVIEWED) == 5 and all(i.startswith("wc-chem11-t-v3-") for i in T.EX_REVIEWED)
