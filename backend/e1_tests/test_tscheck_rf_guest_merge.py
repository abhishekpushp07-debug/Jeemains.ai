import httpx
from rf_helpers import API, guest, sprint, finish
from acc_helpers import c as acc_client, make, H, drop


def test_guest_sprints_merge_once():
    h = guest(); gid = h["X-Guest-Id"]
    with httpx.Client(timeout=30) as c:
        ids = {sprint_and(c, h) for _ in range(2)}
    cl = acc_client()
    _, d = make(cl, pin="5172")
    t = d["token"]
    try:
        r = cl.post("/account/merge", json={"guest_id": gid, "exam": "JEE"}, headers=H(t)); assert r.status_code == 200, r.text
        r = cl.post("/account/merge", json={"guest_id": gid, "exam": "JEE"}, headers=H(t)); assert r.json()["merged"] is False
        items = cl.get("/rf/history", params={"exam": "JEE"}, headers=H(t)).json()["items"]
        got = [x["id"] for x in items]
        assert sorted(got) == sorted(ids), got
    finally:
        drop(cl, t, "5172")


def sprint_and(c, h):
    s = sprint(c, h); finish(c, h, s); return s["id"]
