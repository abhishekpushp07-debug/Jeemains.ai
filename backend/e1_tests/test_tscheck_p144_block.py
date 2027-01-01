from p144_helpers import client, signin, me_pid

PICKS = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]


def test_block_refuses_duel_and_friend_then_unblock():
    with client() as c:
        h1, h2 = signin(c, 1), signin(c, 2)
        p1, p2 = me_pid(c, h1), me_pid(c, h2)
        code1 = c.get("/rf/friends/code", headers=h1).json()["code"]
        friends_before = any(f.get("pid") == p2 for f in (c.get("/rf/friends", headers=h1).json().get("items") or []))
        try:
            r = c.post("/moderation/block", headers=h1, json={"pid": p2})
            assert r.status_code == 200, r.text
            bl = c.get("/moderation/blocks", headers=h1).json()["blocked"]
            assert any(b["pid"] == p2 and b.get("name") == "Test Bharat" for b in bl), bl
            d = c.post("/rf/challenges", headers=h2, json={"exam": "JEE", "pids": [p1], "picks": PICKS})
            assert d.status_code == 403, d.text
            f = c.post("/rf/friends", headers=h2, json={"code": code1})
            assert f.status_code in (403, 404), f.text  # by_code hides blocked players
        finally:
            u = c.delete(f"/moderation/block/{p2}", headers=h1)
            assert u.status_code == 200, u.text
            if friends_before:
                c.post("/rf/friends", headers=h2, json={"code": code1})
        assert not any(b["pid"] == p2 for b in c.get("/moderation/blocks", headers=h1).json()["blocked"])


def test_guest_gets_401():
    with client() as c:
        g = {"X-Guest-Id": "tscheck-p144-guest401"}
        h2 = signin(c, 2)
        p2 = me_pid(c, h2)
        assert c.post("/moderation/block", headers=g, json={"pid": p2}).status_code == 401
        assert c.post("/moderation/report", headers=g, json={"pid": p2, "reason": "Spam"}).status_code == 401
