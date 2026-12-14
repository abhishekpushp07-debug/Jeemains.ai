import httpx
from datetime import datetime, timedelta, timezone
from p34h_helpers import BASE, account
def test_guest_merge_once():
    t = (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date()
    guest = {(t - timedelta(days=i)).isoformat(): 5 for i in range(0, 2)}
    h = account(story_days=guest)
    s = httpx.get(f"{BASE}/witcards/streak/me", headers=h).json()
    assert s["current"] == 2 and s["today_done"], s
    # repeat merge shouldn't sum
    r = httpx.post(f"{BASE}/account/merge", json={"guest_id": "tscheck-x", "story_days": guest}, headers=h)
    s2 = httpx.get(f"{BASE}/witcards/streak/me", headers=h).json()
    assert s2["current"] == 2, (r.status_code, r.text[:200], s2)
