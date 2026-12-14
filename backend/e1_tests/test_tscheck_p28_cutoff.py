from p28_helpers import *
def test_cutoff_branch_deterministic():
    a = cut(by="branch", key="Computer Science"); b = cut(by="branch", key="Computer Science")
    assert a.status_code == 200, a.text[:300]
    j = a.json(); assert j["rows"] and a.json() == b.json()
    r = j["rows"][0]; assert r["path"] and len(r["cells"]) == len(j["columns"])
def test_cutoff_bad_key():
    assert cut(by="college", key="all").status_code in (400, 404, 422)
