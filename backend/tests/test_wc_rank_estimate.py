"""NEET Rank World's estimators (wc_rank_estimate.py): pure arithmetic on NTA's own numbers, no database."""
import pytest
from fastapi import HTTPException

import wc_rank_estimate as e


def test_official_points_come_back_exactly():
    # NTA's own counts at its own marks: 2026 key data (213 marks: 9,96,935) and 2025's bands
    assert e.count_at(2026, 213)[0] == 996935
    assert e.count_at(2025, 651)[0] == 73
    assert e.by_marks(2026, 715, "UR/EWS", False)["rank"]["mid"] == 2


def test_rank_falls_as_marks_rise_and_ranges_hold_the_middle():
    for year in (2026, 2025):
        last = None
        for m in range(680 if year == 2026 else 650, 150, -10):
            r = e.by_marks(year, m, "UR/EWS", False)
            if not r["ok"]:
                continue
            k = r["rank"]
            assert k["low"] <= k["mid"] <= k["high"]
            if last is not None:
                assert k["mid"] >= last
            last = k["mid"]


def test_rank_to_marks_meets_the_official_table():
    # 2026's marks at rank 50,000 (toppers list p. 14): 535
    got = e.by_rank(2026, 50000)
    assert got["ok"] and got["marks"]["low"] <= 535 <= got["marks"]["high"]


def test_qualifying_and_years_without_numbers():
    r = e.by_marks(2026, 200, "UR/EWS", False)
    assert r["qualifies"] == {"ok": False, "cutoff": 213}
    assert e.by_marks(2026, 200, "OBC", False)["qualifies"]["ok"]
    assert not e.by_marks(2024, 400, "UR/EWS", False)["ok"]  # 2024 has no marks bands
    assert not e.by_marks(2025, 700, "UR/EWS", False)["ok"]  # above 2025's top score


def test_percentile_and_bad_input():
    assert e.by_percentile(2026, 99.5)["rank"]["mid"] == 10000
    with pytest.raises(HTTPException):
        e.estimate(e.EstimateIn(mode="marks", value=721))
    with pytest.raises(HTTPException):
        e.estimate(e.EstimateIn(mode="marks", value=500, category="GEN"))
    out = e.estimate(e.EstimateIn(mode="rank", value=25000))
    assert [y["year"] for y in out["years"]] == [2026, 2025, 2024] and out["estimate"] is True
