import pytest, g8_helpers as H
@pytest.fixture(scope="module")
def g8o(): return H.owner()
@pytest.fixture(scope="module")
def g8s(): return H.student()
@pytest.fixture(scope="module")
def g8a(): return H.anon()
def test_health(g8a):
    r=g8a.get("/health"); d=r.json()["data"]; assert r.status_code==200 and d["service"]=="neetlive.ai" and d["storage_root_ok"]
def test_openapi(g8a,g8o):
    assert g8a.get("/openapi.json").status_code==401
    r=g8o.get("/openapi.json"); assert r.status_code==200 and len(r.json()["paths"])>=501
