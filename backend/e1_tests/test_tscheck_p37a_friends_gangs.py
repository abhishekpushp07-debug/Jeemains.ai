from p37a_helpers import *
def test_friends_and_gang():
    _, a = guest(); _, b = guest()
    befriend(b, a)
    befriend(a, b)
    inc = c.get("/rf/friends", headers=a).json()["items"]
    assert len(inc) == 1 and inc[0]["name"].startswith("Guest · ") and len(inc[0]["name"]) == 12, inc
    assert len(c.get("/rf/friends", headers=b).json()["items"]) == 1
    g = c.post("/rf/gangs", headers=a, json={"name": "Tscheck Gang", "emblem": "lion"}); assert g.status_code == 200, g.text
    gid = gang_id(g.json())
    det = c.get(f"/rf/gangs/{gid}", headers=a).json()
    assert c.post(f"/rf/gangs/{gid}/join", headers=b, json={"code": det["invite_code"]}).status_code == 200
    mem = c.get(f"/rf/gangs/{gid}", headers=a).json()
    print(str(mem)[:400])
    assert c.post(f"/rf/gangs/{gid}/leave", headers=b).status_code == 200
