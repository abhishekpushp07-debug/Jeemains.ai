import pytest, g8_helpers as H
@pytest.fixture(scope="module")
def g8o(): return H.owner()
@pytest.fixture(scope="module")
def g8s(): return H.student()
@pytest.fixture(scope="module")
def g8a(): return H.anon()
def test_list_empty(g8s):
    d=g8s.get("/matched").json()["data"]; assert d["mocks"]==[] and d["shifts"]==[] and d["card"]=="off"
def test_paper_404(g8s):
    assert g8s.get("/matched/2027-05-02-s1").status_code==404
def test_owner_apis_403(g8s):
    for p in ["/admin/matched/summary","/admin/matched/review","/admin/matched/issues","/admin/matched/papers","/admin/matched/cards"]:
        assert g8s.get(p).status_code==403,p
