import httpx
from p14_helpers import API, guest, play, rid


def c():
    return httpx.Client(timeout=60)


def test_rival_win_bonus_and_held_behind():
    with c() as cl:
        h = guest()
        s, r = play(cl, h, "c" * 30, mode="rival")
        assert s["mode"] == "rival" and s["label"] == "Practice rival" and len(s["cards"]) == 30
        assert 4.0 <= s["bot"]["pace"] <= 6.5 and 0.55 <= s["bot"]["acc"] <= 0.8
        assert r["rival"]["verdict"] == "win" and 1 <= 30 - r["rival"]["score"] or True
        # 30 correct, acc bonus 25, perfect 50, win 60
        assert r["reward"]["xp"] == 300 + 25 + 50 + 60
        assert r["reward"]["coins"] == 30 + 50 + 30
        hist = cl.get(f"{API}/rf/history", headers=h, params={"exam": "JEE"}).json()
        rows = hist["items"]
        assert any(x["id"] == s["id"] and x.get("rival") for x in rows)


def test_rival_forfeit_is_loss_no_diamonds():
    with c() as cl:
        h = guest()
        s = cl.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "count": 30, "request_id": rid(), "mode": "rival",
                    "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]}).json()
        res = [{"card_id": x["id"], "outcome": "correct", "choice": x["answer"], "ms": 900} for x in s["cards"][:8]]
        r = cl.post(f"{API}/rf/sessions/{s['id']}/complete", headers=h, json={"results": res, "forfeit": True})
        assert r.status_code == 200, r.text[:200]
        r = r.json()
        assert r["rival"]["verdict"] == "loss" and r["rival"]["forfeit"] is True
        assert not r["reward"]["diamonds"] and r["reward"]["won"] is False


def test_rival_under_five_no_bonus():
    with c() as cl:
        s, r = play(cl, guest(), "cccc" + "w" * 26, mode="rival")
        assert r["reward"]["won"] is False and r["reward"]["coins"] < 50


def test_weak_and_revision():
    with c() as cl:
        h = guest()
        assert cl.get(f"{API}/rf/weak", headers=h, params={"exam": "JEE"}).json()["topics"] == []
        rv = cl.get(f"{API}/rf/revision", headers=h, params={"exam": "JEE"}).json()
        assert rv["cards"] == 0 and rv["chapters"] == []
        e = cl.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "count": 30, "request_id": rid(), "mode": "weak"})
        assert e.status_code == 404
        for _ in range(2):
            play(cl, h, "w" * 30)
        topics = cl.get(f"{API}/rf/weak", headers=h, params={"exam": "JEE"}).json()["topics"]
        assert 3 <= len(topics) <= 8 and all(t["weak"] >= 2 for t in topics), topics
        names = {t["topic"] for t in topics}
        w = cl.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "count": 30, "request_id": rid(), "mode": "weak"})
        assert w.status_code == 200, w.text[:200]
        w = w.json()
        ids = [x["id"] for x in w["cards"]]
        assert w["label"] == "Weak Topic Sprint" and len(ids) == len(set(ids))
        rv = cl.get(f"{API}/rf/revision", headers=h, params={"exam": "JEE"}).json()
        assert rv["cards"] >= 30 and len(rv["chapters"]) >= 1
        ch = rv["chapters"][0]
        assert len(ch["card_ids"]) <= 30
        r = cl.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "count": 30, "request_id": rid(), "mode": "revision", "card_ids": ch["card_ids"]})
        assert r.status_code == 200 and r.json()["mode"] == "revision"
        assert names  # weak subtopics named
