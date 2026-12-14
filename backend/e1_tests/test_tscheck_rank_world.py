import sys, httpx, pytest
sys.path.insert(0, "/app/jeelive_reference/backend")
import rank_predictor as ref
B = "http://localhost:8001/api"

def mid(r): return (r[0] + r[1]) / 2

def test_health():
    assert httpx.get(B + "/health").json()["status"] == "ok"
    assert httpx.get(B + "/health/content").json()["status"] == "ok"

def test_187_normal_general():
    d = httpx.post(B + "/rank/estimate", json={"marks": 187}).json()
    assert d["candidates"] == 1538468
    assert abs(mid(d["result"]["crl"]) - 11480) <= 50
    assert {l["level"] for l in d["levels"]} == {"tough", "normal", "easy"}
    assert d["result"]["spread"]

@pytest.mark.parametrize("p,exp", [(99.9, 1537), (99, 15282), (90, 147301)])
def test_percentile_matches_reference(p, exp):
    d = httpx.post(B + "/rank/percentile", json={"percentile": p}).json()
    assert ref.rank_from_pct(p) == exp
    assert abs(mid(d["result"]["crl"]) - exp) <= 1

@pytest.mark.parametrize("m,lvl", [(120, "tough"), (250, "easy"), (60, "normal")])
def test_marks_match_reference(m, lvl):
    d = httpx.post(B + "/rank/estimate", json={"marks": m, "level": lvl}).json()
    p = ref.pct_from_marks(m, lvl)
    lo, hi = d["result"]["percentile"]
    assert lo - 0.06 <= p <= hi + 0.06

def test_obc_pwd_lines():
    d = httpx.post(B + "/rank/estimate", json={"marks": 150, "category": "OBC-NCL", "pwd": True}).json()
    n = [l for l in d["levels"] if l["level"] == "normal"][0]
    assert n["cat_rank"] and n["pwd_rank"]

def test_invalid_marks_rejected():
    assert httpx.post(B + "/rank/estimate", json={"marks": 350}).status_code == 422

def test_chart():
    r = httpx.get(B + "/rank/chart")
    assert r.status_code == 200, r.text[:200]
