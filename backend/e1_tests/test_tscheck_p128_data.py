"""P128 (Q-12801): every served TN row vs official Selection Committee PDFs, header-driven (p128_spot)."""
import pytest
from p128_spot import check
@pytest.mark.parametrize("course,rnd", [(c, r) for c in ["MBBS", "BDS"] for r in ["R1", "R2", "R3", "STRAY"]])
def test_tn_every_row_matches_pdf(course, rnd):
    res, groups = check(rnd, course)
    bad = [x for x in res if not x[0]]
    served = {tuple(x[1][:4]) for x in res}
    assert res and not bad, bad[:5]
    assert not [k for k in groups if k not in served]  # no PDF group missing from the served file
