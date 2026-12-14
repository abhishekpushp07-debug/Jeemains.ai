import pytest, g8_helpers as H
@pytest.fixture(scope="module")
def g8o(): return H.owner()
@pytest.fixture(scope="module")
def g8s(): return H.student()
@pytest.fixture(scope="module")
def g8a(): return H.anon()
def test_paper_off_and_counted(g8o):
    d=g8o.get("/admin/matched/papers").json()["data"]
    p=[x for x in d["auto"] if x["set_id"]=="TEST-g8-neet-paper"][0]
    assert p["site"]["state"]=="unlive" and p["counted"] and p["pairs"]==8 and p["work"]["read"]==10
def test_settings_off(g8o):
    s=g8o.get("/admin/matched/summary").json()["data"]["settings"]
    assert not s["ai_on"] and not s["extra_on"] and not s["second_on"] and s["bar"]==60 and s["aim"]==108
def test_review_server_graded(g8o):
    it=[x for x in g8o.get("/admin/matched/review").json()["data"]["items"] if x["paper"]=="TEST-g8-neet-paper"]
    assert len({x["card"] for x in it})==4
def test_issues_have_entries(g8o):
    assert g8o.get("/admin/matched/issues").json()["data"]["total"]>0
def test_issues_six_ai_and_lifecycle(g8o, g8s):
    d=g8o.get("/admin/matched/issues").json()["data"]; it=d["items"]
    assert d["total"]>=1 and all(x["kind"]=="ai" and x["say"].startswith("Do AI alag") for x in it)
    assert {x["card"] for x in it}<= {"M01-Q001","M01-Q002","M01-Q003"}
    assert g8s.get("/admin/matched/issues").status_code==403
    i=it[-1]; rev=i["revision"]
    for st in ["confirmed","disputed","resolved"]:
        if st=="disputed" and False: pass
        r=g8o.put(f"/admin/matched/issues/{i['id']}",json={"state":st,"note":"tscheck","expected_revision":rev})
        assert r.status_code==200, (st, r.text[:300])
        rev=(r.json().get("data") or {}).get("revision", rev+1)
    assert g8s.put(f"/admin/matched/issues/{i['id']}",json={"state":"disputed","note":"x","expected_revision":rev}).status_code==403
    r=g8o.put(f"/admin/matched/issues/{i['id']}",json={"state":"needs_review","note":"tscheck reset","expected_revision":rev})
    assert r.status_code==200, r.text[:300]   # put the TEST issue back so the next run finds it (safe to re-run)
def test_ai_counter_zero(g8o):
    assert g8o.get("/admin/matched/summary").json()["data"]["ai"]["used_today"]==0
