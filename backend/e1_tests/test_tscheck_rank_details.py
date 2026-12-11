import time, uuid, random, httpx
B = "http://localhost:8001/api"
J = {"marks": "187", "pct": "", "rank": "", "level": "normal", "category": "GEN", "female": False, "pwd": False, "state": None}

def g(): return {"X-Guest-Id": "tscheck-rank-" + uuid.uuid4().hex[:12]}

def test_validation_messages():
    h = g()
    for k, v, msg in [("marks", "400", "−75 se 300"), ("pct", "101", "0 se 100"), ("rank", "0", "1 se 20,00,000")]:
        r = httpx.put(B + "/profile/rank-details", headers=h, json={"jee": {**J, k: v}, "at": time.time() * 1000})
        assert r.status_code == 422 and msg in r.text, r.text[:300]

def test_save_clear_and_merge():
    h = g(); gid = h["X-Guest-Id"]
    r = httpx.put(B + "/profile/rank-details", headers=h, json={"jee": J, "at": time.time() * 1000})
    assert r.status_code == 200 and r.json()["jee"]["marks"] == "187"
    for _ in range(20):
        phone = "6000" + f"{random.randint(100000,999999)}"
        c = httpx.post(B + "/account/create", json={"name": "tscheck rank", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": gid})
        if c.status_code in (200, 201): break
    assert c.status_code in (200, 201), c.text[:300]
    a = {"Authorization": "Bearer " + c.json()["token"]}
    httpx.post(B + "/account/merge", headers=a, json={"guest_id": gid, "exam": "JEE"})
    d = httpx.get(B + "/profile/rank-details", headers=a).json()
    assert d["jee"] and d["jee"]["marks"] == "187", d
    # another "browser": fresh signin
    t2 = httpx.post(B + "/account/signin", json={"phone": phone, "pin": "5172"}).json()["token"]
    assert httpx.get(B + "/profile/rank-details", headers={"Authorization": "Bearer " + t2}).json()["jee"]["marks"] == "187"
    r = httpx.put(B + "/profile/rank-details", headers=a, json={"jee": None, "at": time.time() * 1000 + 5})
    assert r.json()["jee"] is None
