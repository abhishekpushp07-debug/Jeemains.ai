import uuid, httpx
API = "http://localhost:8001/api"
PH = {1: ("6000000101", "1357"), 2: ("6000000102", "2468"), 3: ("6000000103", "3579")}


def client():
    return httpx.Client(base_url=API, timeout=30)


def signin(c, n):
    phone, pin = PH[n]
    r = c.post("/account/signin", json={"phone": phone, "pin": pin})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def me_pid(c, h):
    r = c.get("/rf/players/me", headers=h)
    assert r.status_code == 200, r.text
    return r.json()["pid"]


def guest(prefix="tscheck-p144"):
    return {"X-Guest-Id": f"{prefix}-{uuid.uuid4().hex[:10]}"}
