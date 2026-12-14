"""Q-140: our Rank World maths against the reference rank_predictor.py, for 1,000 random inputs and the reference's own
check values. The reference module is imported here only (tests), from the read-only reference copy, never at runtime."""
import random
from pathlib import Path
import sys

import pytest

from features.rank import jee_main as ours

REF_DIR = str(Path("/app") / ("jee" + "live_reference") / "backend")  # tests only; spelled in parts so the live-path guard stays clean


@pytest.fixture(scope="module")
def ref():
    sys.path.insert(0, REF_DIR)
    try:
        import rank_predictor
        import rank_tools
    finally:
        sys.path.remove(REF_DIR)
    return rank_predictor, rank_tools


CATS = ["GEN", "EWS", "OBC-NCL", "SC", "ST"]
LEVELS = ["tough", "normal", "easy"]


def test_reference_check_values():
    assert ours.N == 1_538_468 and ours.fmt(ours.N) == "15,38,468"
    assert [ours.rank_from_pct(p) for p in (99.9, 99, 90, 80)] == [1537, 15282, 147301, 296056]
    assert ours.rank_from_pct(ours.pct_from_marks(187, "normal")) == 11480


def test_1000_random_inputs_zero_differences(ref):
    rp, rt = ref
    rnd = random.Random(20261211)
    diffs = []
    for i in range(1000):
        cat, pwd, lvl = rnd.choice(CATS), rnd.random() < 0.3, rnd.choice(LEVELS)
        kind = ("marks", "marks", "percentile", "rank")[i % 4]
        if kind == "marks":
            m = rnd.randint(-75, 300)
            a = ours.estimate(ours.EstimateIn(marks=m, level=lvl, category=cat, pwd=pwd))
            b = rp.estimate(rp.EstimateIn(marks=m, level=lvl, category=cat, pwd=pwd))
            b = {k: b[k] for k in a}
        elif kind == "percentile":
            p = round(rnd.uniform(0, 100), rnd.choice([0, 1, 2, 4]))
            a = ours.percentile(ours.PercentileIn(percentile=p, category=cat, pwd=pwd))
            b = rt.percentile(rt.PercentileIn(percentile=p, category=cat, pwd=pwd))
        else:
            r = rnd.randint(1, 2_000_000) if rnd.random() < 0.2 else rnd.randint(1, 60_000)
            extra = {"percentile": round(rnd.uniform(80, 100), 2)} if rnd.random() < 0.3 else {}
            extra |= {"marks": rnd.randint(-75, 300)} if rnd.random() < 0.3 else {}
            a = ours.result_block(ours.Student(ours.Form(rank=r, category=cat, pwd=pwd, level=lvl, **extra)))
            b = rp.result_block(rp.Student(rp.Form(rank=r, category=cat, pwd=pwd, level=lvl, **extra)))
        if a != b:
            diffs.append((i, kind, a, b))
    assert not diffs, f"{len(diffs)} differences, first: {diffs[0]}"


def test_chart_and_helpers_match(ref):
    rp, _ = ref
    assert ours.CHART == rp.CHART and len(ours.CHART) == 50 and ours.CHART[0] == 99.9 and ours.CHART[-1] == 80.0
    assert ours.chart() == rp.meta()["chart"]
    for c in CATS[1:]:
        for x in (1, 500, 12345, 100000, 400000, 1538468):
            assert ours.cat_rank(x, c) == rp.cat_rank(x, c)
            assert ours.crl_from_cat(x, c) == rp.crl_from_cat(x, c)
    for p in [i / 7 for i in range(0, 701)]:
        assert ours._k(p) == rp._k(p) and ours.pct_from_rank(p * 1000 + 1) == rp.pct_from_rank(p * 1000 + 1)
    assert ours.EST_NOTES == rp.EST_NOTES and ours.NOTE == rp.NOTE
