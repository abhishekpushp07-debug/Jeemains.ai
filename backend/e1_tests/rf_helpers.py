import uuid, httpx
API = "http://localhost:8001/api"
LOM = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]


def guest():
    return {"X-Guest-Id": f"rf-test-tscheck-{uuid.uuid4().hex[:10]}"}


def rid():
    return f"tscheck-{uuid.uuid4().hex}"


def sprint(c, h, picks=LOM, count=30):
    r = c.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "count": count, "request_id": rid(), "picks": picks})
    assert r.status_code == 200, r.text[:300]
    return r.json()


def finish(c, h, s, n=5):
    res = [{"card_id": x["id"], "outcome": "correct", "choice": x["answer"], "ms": 900} for x in s["cards"][:n]]
    r = c.post(f"{API}/rf/sessions/{s['id']}/complete", headers=h, json={"results": res})
    assert r.status_code == 200, r.text[:300]
    return r.json()
