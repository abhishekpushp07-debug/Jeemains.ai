from p28_helpers import *
J = {"marks": "", "pct": "", "rank": "15000", "level": "normal", "category": "OBC-NCL", "female": True, "pwd": False, "state": "Rajasthan"}
def test_change_inputs_details_unchanged():
    h = guest()
    assert httpx.put(B + "/profile/rank-details", headers=h, json={"jee": J, "at": time.time()*1000}).status_code == 200
    a = cut(by="college", key="25").json(); b = cut(by="college", key="25", category="GEN", female=False).json()
    assert [r["path"] for r in a["rows"]] != [r["path"] for r in b["rows"]]
    d = httpx.get(B + "/profile/rank-details", headers=h).json()["jee"]
    assert d["category"] == "OBC-NCL" and d["female"] is True and d["rank"] == "15000", d
