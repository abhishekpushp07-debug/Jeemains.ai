# CEO data pipeline: GET /api/ceo/v2/rapid-fire/summary (ceo_rf_v2.py) on its own test database. Every run writes its
# games on one random day long ago that holds no game yet (nothing is ever deleted, so runs never meet), then checks the
# shared test cases all three projects agreed on. On the real server only what writes nothing: doors and shape.
import asyncio
import os
import random
import sys
import uuid
from datetime import datetime, timedelta, timezone

import pytest
import requests
from dotenv import dotenv_values
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ENV = dotenv_values("/app/backend/.env")
TOKEN = os.environ.get("CEO_API_TOKEN") or ENV.get("CEO_API_TOKEN")
if TOKEN:
    os.environ.setdefault("CEO_API_TOKEN", TOKEN)
import ceo_rf_v2  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
NAME = f"{ENV['DB_NAME']}_t_ceo_rf"
BASE = "http://localhost:8001/api"
sync = MongoClient(ENV["MONGO_URL"])[NAME]


def free_day() -> datetime:
    while True:
        d = datetime(2001, 1, 1, tzinfo=IST) + timedelta(days=random.randrange(7000))
        day, nxt = d.strftime("%Y-%m-%d"), (d + timedelta(days=1)).strftime("%Y-%m-%d")
        lo, hi = d.timestamp(), (d + timedelta(days=2)).timestamp()
        if not (sync.rf_duels.count_documents({"finished_ts": {"$gte": lo, "$lt": hi}}) or sync.rf_daily_plays.count_documents({"day": {"$in": [day, nxt]}})
                or sync.rf_sessions.count_documents({"completed_at": {"$regex": f"^({d.strftime('%Y-%m-%d')}|{(d + timedelta(days=1)).strftime('%Y-%m-%d')})"}})):
            return d


def run(days):
    return asyncio.run(ceo_rf_v2.summary(AsyncMongoClient(ENV["MONGO_URL"])[NAME], days, {}))


def solo(uid, at, offline=False, status="completed"):
    sync.rf_sessions.insert_one({"id": str(uuid.uuid4()), "user_id": uid, "status": status, "created_at": at.astimezone(timezone.utc).isoformat(),
                                 "completed_at": at.astimezone(timezone.utc).isoformat(), **({"offline": True} if offline else {})})


def duel(players, at, status="finished", **kw):
    sync.rf_duels.insert_one({"id": str(uuid.uuid4()), "status": status, "created_ts": at.timestamp() - 60, "finished_ts": at.timestamp(),
                              "players": [{"uid": u, **({"bot": True} if u.startswith("bot-") else {})} for u in players], "mode": "invite", **kw})


def daily(uid, day, exam="JEE", status="done"):
    sync.rf_daily_plays.insert_one({"exam": exam, "day": day, "uid": uid, "test": False, "status": status, "finished_ts": 0})


def test_shared_cases():
    d = free_day()
    day, nxt = d.strftime("%Y-%m-%d"), (d + timedelta(days=1)).strftime("%Y-%m-%d")
    a, b, c = (str(uuid.uuid4()) for _ in range(3))
    guest = f"guest-{uuid.uuid4().hex[:16]}"
    noon = d + timedelta(hours=12)
    # Case 1: two students, one cross-surface duel and one All India Rapid run each, a guest's solo -> 4 games, 2 players, 1 guest
    duel([a, b], noon)
    daily(a, day)
    daily(b, day)
    solo(guest, noon)
    one = run([day])
    data = one["data"]
    assert one["contract_version"] == "jeelive.ceo.execution.v1" and one["source"] == "jlive_app" and one["evidence_state"] == "live"
    assert (data["completed_games"], data["unique_signed_in_players"], data["unique_guest_identities"]) == (4, 2, 1), data
    assert data["by_mode"] == {"solo": 1, "duel": 1, "daily": 2} and sum(data["by_mode"].values()) == data["completed_games"]
    assert data["by_day"] == [{"date": day, "players": 2, "games": 4, "guest_identities": 1}]
    # Next day: a again (range players count once), a forfeit the server finished, a practice bot game, an offline
    # sprint, a TEST-only game, a cancelled duel, an unfinished run, and an All India Rapid run on another exam
    later = d + timedelta(days=1, hours=9)
    duel([a, c], later, winner=c)              # forfeit: finished with a result
    duel([c, "bot-x1"], later, vs_bot=True)    # practice vs bot: a game, the bot never a person
    solo(a, later, offline=True)
    solo("TEST-only-user", later)
    duel([a, b], later, status="cancelled")
    daily(c, nxt, status="playing")
    daily(a, nxt, exam="BITSAT")
    two = run([day, nxt])["data"]
    assert two["unique_signed_in_players"] == 3 and two["completed_games"] == 4 + 4, two
    assert two["by_day"][1] == {"date": nxt, "players": 2, "games": 4, "guest_identities": 0}, two["by_day"]
    assert two["by_mode_detail"]["practice_bot"] == 1 and two["by_mode_detail"]["offline"] == 1 and two["by_mode_detail"]["friend_duel"] == 2


def test_before_coverage_is_unavailable_not_zero():
    out = run(["1990-01-01", "1990-01-02"])
    assert out["evidence_state"] == "unavailable" and out["data"]["completed_games"] is None
    assert out["data"]["by_day"][0] == {"date": "1990-01-01", "players": None, "games": None, "guest_identities": None}


@pytest.mark.skipif(not TOKEN, reason="CEO_API_TOKEN not available")
def test_real_server_doors_and_shape():
    assert requests.get(f"{BASE}/ceo/v2/rapid-fire/summary", timeout=20).status_code == 401
    h = {"Authorization": f"Bearer {TOKEN}"}
    assert requests.get(f"{BASE}/ceo/v2/rapid-fire/summary", params={"from": "2026-01-01", "to": "2027-12-31"}, headers=h, timeout=20).status_code == 400
    r = requests.get(f"{BASE}/ceo/v2/rapid-fire/summary", headers=h, timeout=60)
    assert r.status_code == 200 and "no-store" in r.headers["cache-control"]
    b = r.json()
    assert set(b) == {"contract_version", "source", "generated_at_utc", "data_as_of_utc", "coverage_start", "evidence_state", "data"}
    assert set(b["data"]) >= {"from", "to", "unique_signed_in_players", "completed_games", "unique_guest_identities", "by_day", "by_mode"}
    assert len(b["data"]["by_day"]) == 30 and sum(b["data"]["by_mode"].values()) == b["data"]["completed_games"]
    c = requests.get(f"{BASE}/ceo/v2/rapid-fire/compare", headers=h, timeout=60)
    assert c.status_code == 200 and len(c.json()["data"]["rows"]) == 30


def test_days_to_come_are_null_and_junk_dates_refused():
    today = datetime.now(IST)
    days = [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in (0, 1, 2)]
    out = run(days)
    assert out["data"]["by_day"][1]["games"] is None and out["data"]["by_day"][2]["players"] is None
    assert out["evidence_state"] in ("partial", "unavailable")
    with pytest.raises(Exception) as e:
        ceo_rf_v2._range("2026-12-01", "2026-12-10xyz")
    assert getattr(e.value, "status_code", None) == 400
