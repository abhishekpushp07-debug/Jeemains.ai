# Phase 34h Story streak: IST day edges, the 5-card threshold, the quiet reset after a missed day, the guest merge
# (the longer run wins, never the sum), and an idempotent re-sync. Pure rules + the live API.
import os
import uuid
from datetime import date, datetime, timedelta, timezone

import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from features.witcards.streak import GOAL, best_run, current_run, ist_today, merged, summary  # noqa: E402
from phones import free_phone  # noqa: E402

load_dotenv("/app/frontend/.env")

BASE = os.environ.get("EXPO_PUBLIC_BACKEND_URL").rstrip("/") + "/api"
D = lambda s: date.fromisoformat(s)  # noqa: E731


def test_ist_day_edges():
    assert ist_today(datetime(2026, 12, 12, 18, 29, 59, tzinfo=timezone.utc)) == D("2026-12-12")  # 23:59:59 IST
    assert ist_today(datetime(2026, 12, 12, 18, 30, 0, tzinfo=timezone.utc)) == D("2026-12-13")   # 00:00 IST
    assert ist_today(datetime(2026, 12, 31, 20, 0, tzinfo=timezone.utc)) == D("2027-01-01")


def test_five_card_threshold():
    assert GOAL == 5
    t = D("2026-12-13")
    assert summary({"2026-12-13": 4}, today=t)["today_done"] is False
    assert summary({"2026-12-13": 4}, today=t)["current"] == 0
    s = summary({"2026-12-13": 5}, today=t)
    assert s["today_done"] and s["current"] == 1 and s["today_count"] == 5 and len(s["last7"]) == 7 and s["last7"][-1]["done"]


def test_run_counts_and_quiet_reset_after_a_missed_day():
    days = {"2026-12-10": 5, "2026-12-11": 7, "2026-12-12": 5}
    assert current_run(days, D("2026-12-13")) == 3        # today not yet done: yesterday's run is still safe
    assert current_run({**days, "2026-12-13": 6}, D("2026-12-13")) == 4
    assert current_run(days, D("2026-12-14")) == 0        # a whole day missed: back to 0, quietly
    assert summary(days, today=D("2026-12-14"))["best"] == 3  # best is kept
    assert best_run({"2026-12-01": 5, "2026-12-02": 2, "2026-12-03": 5, "2026-12-04": 5}) == 2


def test_merge_keeps_the_longer_run_never_the_sum():
    t = D("2026-12-13")
    acc = {"2026-12-12": 5, "2026-12-13": 5}                       # account run 2
    guest = {"2026-12-09": 5, "2026-12-10": 5, "2026-12-11": 5}     # guest run ended (2026-12-12 missed): current 0
    days, floor = merged(acc, 0, guest, t)
    assert current_run(days, t) == 2 and floor == 3
    guest2 = {"2026-12-10": 5, "2026-12-11": 5, "2026-12-12": 5, "2026-12-13": 5}  # guest run 4 beats the account's 2
    days2, _ = merged(acc, 0, guest2, t)
    assert current_run(days2, t) == 4                               # 4, not 2 + 4


def _account(story_days=None):
    phone = free_phone()
    body = {"name": "TEST Streak", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": f"tscheck-{uuid.uuid4()}"}
    if story_days is not None:
        body["story_days"] = story_days
    r = requests.post(f"{BASE}/account/create", json=body, timeout=30)
    assert r.status_code in (200, 201), r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_api_threshold_and_idempotent_resync():
    h = _account()
    assert requests.get(f"{BASE}/witcards/streak/me", timeout=30).status_code == 401
    s0 = requests.get(f"{BASE}/witcards/streak/me", headers=h, timeout=30).json()
    assert s0["current"] == 0 and s0["today_count"] == 0 and s0["today_done"] is False and len(s0["last7"]) == 7
    ids = [f"tscheck-card-{uuid.uuid4()}" for _ in range(5)]
    r = requests.post(f"{BASE}/me/seen", json={"ids": ids[:4], "story": True}, headers=h, timeout=30).json()
    assert r["streak"]["today_count"] == 4 and r["streak"]["today_done"] is False
    # a seen card outside the stories (the favourites deck) does not count
    requests.post(f"{BASE}/me/seen", json={"ids": [f"tscheck-card-{uuid.uuid4()}"]}, headers=h, timeout=30)
    r = requests.post(f"{BASE}/me/seen", json={"ids": ids, "story": True}, headers=h, timeout=30).json()  # 4 again + 1 new
    assert r["streak"]["today_count"] == 5 and r["streak"]["today_done"] and r["streak"]["current"] == 1
    for _ in range(2):  # re-sync of the same ids: nothing more counts
        r = requests.post(f"{BASE}/me/seen", json={"ids": ids, "story": True}, headers=h, timeout=30).json()
        assert r["streak"]["today_count"] == 5
    s = requests.get(f"{BASE}/witcards/streak/me", headers=h, timeout=30).json()
    assert s["current"] == 1 and s["best"] == 1 and s["last7"][-1]["count"] == 5


def test_api_guest_merge_takes_the_guest_run():
    t = ist_today()
    guest = {(t - timedelta(days=i)).isoformat(): 6 for i in range(1, 4)}  # 3 days up to yesterday (today still safe)
    guest[(t + timedelta(days=3)).isoformat()] = 9                           # a future day from the phone is ignored
    h = _account(story_days=guest)
    s = requests.get(f"{BASE}/witcards/streak/me", headers=h, timeout=30).json()
    assert s["current"] == 3 and s["best"] == 3 and s["today_done"] is False
