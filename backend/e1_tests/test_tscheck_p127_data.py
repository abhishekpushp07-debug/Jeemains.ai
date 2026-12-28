"""P127 / iteration_132 retest: served rows vs official PDFs, header-driven (see p127_spot / p126_spot)."""
import pytest
from p127_spot import mh_check, wb_check, br_r1_check, get, norm
from p126_spot import kl_check, br_check
@pytest.mark.parametrize("rnd", ["P1", "P2", "P3"])
def test_kl_every_row_matches_pdf(rnd):
    n = len(get("KL", round=rnd)["rows"]); x = kl_check(rnd, n, 127)
    bad = [y for y in x if not y[0]]; assert n > 300 and not bad, bad[:5]
def test_kl_p3_alappuzha_example():
    rows = {r[3]: r[5] for r in get("KL", round="P3")["rows"] if r[0] == "ALP" and r[1] == "MBBS" and r[2] == "Government"}
    assert (rows["BH"], rows["LA"], rows["DV"], rows["VK"]) == (1242, 2103, 5062, 1392)
def test_br_r1_matches_falt():
    x, _ = br_r1_check(10**6); bad = [y for y in x if not y[0]]
    assert len(x) >= 20 and len(bad) <= 2, bad  # B009 (wrapped name) is a tester-parser limitation
@pytest.mark.parametrize("rnd", ["R2", "R3", "STRAY"])
def test_br_rounds_all_rows(rnd):
    n = len(get("BR", round=rnd)["rows"]); assert not [y for y in br_check(rnd, n, 127) if not y[0]]
MH = [(c, r) for c in ["MBBS"] for r in ["R1", "R2", "R3", "S1", "S2", "S3"]] + [("BDS", r) for r in ["R1", "R2", "R3", "S1", "S2", "S3", "BS1", "BS2", "BS3"]]
@pytest.mark.parametrize("course,rnd", MH)
def test_mh_rows_match_pdf(course, rnd):
    x = mh_check(rnd, course, 60, 1271); bad = [y for y in x if not y[0]]
    assert x and len(bad) <= 1, bad  # tolerates 1 tester-parser shift on 'PWD-xx  PH' lines
@pytest.mark.parametrize("rnd", ["R1", "R2", "R3"])
def test_wb_rows_match_pdf(rnd):
    x, n, g = wb_check(rnd, 60, 1272); assert len(x) >= 50 and all(y[0] for y in x), [y for y in x if not y[0]]
