from p37a_helpers import *
def test_isolation():
    _, a = guest(); _, b = guest(); _, cc = guest()
    befriend(a, cc)
    c.put("/profile/rank-details", headers=a, json={"jee": {"category": "OBC"}})
    assert c.get("/profile/rank-details", headers=b).json()["jee"] is None
    room = c.post("/rf/challenges", headers=a, json={"exam": "JEE", "picks": [CH], "count": 30, "pids": [pid_of(cc)]}).json()
    assert c.get(f"/rf/challenges/{room['id']}", headers=b).status_code in (403, 404)
    assert c.get("/rf/inbox", headers=b).json().get("items", []) == []
def test_41st_social_429():
    gid, a = guest(); own = code_of(a)
    codes = [c.post("/rf/friends", headers=a, json={"code": own}).status_code for _ in range(41)]
    DB.auth_limits.delete_one({"key": f"social:g:{gid}"})
    assert 429 not in codes[:40] and codes[40] == 429, codes
