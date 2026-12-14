import uuid, httpx
from p34h_helpers import BASE, account
def test_streak_api():
    assert httpx.get(f"{BASE}/witcards/streak/me").status_code == 401
    h = account()
    s = httpx.get(f"{BASE}/witcards/streak/me", headers=h).json()
    for k in ("current","best","today_count","today_done","last7"): assert k in s
    ids = [f"tscheck-card-{uuid.uuid4()}" for _ in range(5)]
    r = httpx.post(f"{BASE}/me/seen", json={"ids": ids[:3], "story": True}, headers=h).json()
    assert r["streak"]["today_count"] == 3
    r = httpx.post(f"{BASE}/me/seen", json={"ids": ids[:3], "story": True}, headers=h).json()
    assert r["streak"]["today_count"] == 3
    r = httpx.post(f"{BASE}/me/seen", json={"ids": ids, "story": True}, headers=h).json()
    assert r["streak"]["today_done"] and r["streak"]["current"] == 1
