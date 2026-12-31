import httpx
from rf_helpers import API, LOM, guest, registered, rid, sprint
from p14_helpers import play, profile
from acc_helpers import c as acc_client, make, H, drop


def test_offline_rewards_once():
    h = registered(guest())
    with httpx.Client(timeout=30) as c:
        s = sprint(c, guest())
        body = {"request_id": rid(), "exam": "JEE", "picks": LOM, "card_ids": [x["id"] for x in s["cards"]],
                "results": [{"card_id": x["id"], "outcome": "correct", "choice": x["answer"], "ms": 800} for x in s["cards"][:4]]}
        for _ in range(3):
            r = c.post(f"{API}/rf/sessions/offline", headers=h, json=body)
            assert r.status_code == 200, r.text[:300]
        p = profile(c, h)
        assert p["coins"] == 8 and p["xp"] == 40, p


def test_guest_rewards_merge_once():
    h = guest(); gid = h["X-Guest-Id"]
    with httpx.Client(timeout=30) as c:
        play(c, h, "c" * 5)
        g = profile(c, h)
    cl = acc_client()
    _, d = make(cl, pin="5172"); t = d["token"]
    try:
        assert cl.post("/account/merge", json={"guest_id": gid, "exam": "JEE"}, headers=H(t)).status_code == 200
        a = cl.get("/rf/profile", headers=H(t)).json()
        assert (a["xp"], a["coins"], a["diamonds"]["red"], a["diamonds"]["blue"], a["streak"]) == (g["xp"], g["coins"], 1, 1, 1), a
        cl.post("/account/merge", json={"guest_id": gid, "exam": "JEE"}, headers=H(t))
        b = cl.get("/rf/profile", headers=H(t)).json()
        assert (b["xp"], b["coins"]) == (a["xp"], a["coins"])
    finally:
        drop(cl, t, "5172")
