import httpx
from rf_helpers import API, LOM, age, guest, rid


def play(c, h, pattern, mode=None):
    body = {"exam": "JEE", "count": 30, "request_id": rid(), "picks": LOM}
    if mode:
        body["mode"] = mode
    s = c.post(f"{API}/rf/sessions", headers=h, json=body)
    assert s.status_code == 200, s.text[:300]
    s = s.json()
    age(s["id"])
    res = []
    for x, o in zip(s["cards"], pattern):
        if o == "c":
            res.append({"card_id": x["id"], "outcome": "correct", "choice": x["answer"], "ms": 900})
        elif o == "w":
            res.append({"card_id": x["id"], "outcome": "incorrect", "choice": (x["answer"] + 1) % 4, "ms": 900})
    r = c.post(f"{API}/rf/sessions/{s['id']}/complete", headers=h, json={"results": res})
    assert r.status_code == 200, r.text[:300]
    return s, r.json()


def profile(c, h):
    r = c.get(f"{API}/rf/profile", headers=h)
    assert r.status_code == 200, r.text[:200]
    return r.json()
