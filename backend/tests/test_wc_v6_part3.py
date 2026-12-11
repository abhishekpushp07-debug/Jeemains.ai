# Witcircle v6 Part 3 (NEET Quiz complete), against the running server: Cup Night of each exam (JEE 8 pm PCM, NEET its
# own night, PCB), the Champions Wall per exam, cups and friend challenges NEET against NEET only (an older app is JEE),
# the Friends League and Gang War board per exam, and the per-exam league week (older weeks stay JEE).
# TEST-named throwaway players; nothing is deleted: challenges are cancelled and cups left, like a player would.
import asyncio
import hashlib
import os
import secrets
import sys
import uuid
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
import leagues  # noqa: E402
from cups import IST, night_of  # noqa: E402
from social import make_pid, remember_identity  # noqa: E402

BASE = "http://localhost:8001/api/rf"
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"}
NEET = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}
JEE = {"X-WC-Build": "1", "X-WC-Type": "jee.12"}
PCB = [{"subject": "Botany", "chapter": None}]


async def _make(n=4):
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    tag, users = uuid.uuid4().hex[:6], []
    for k in range(n):
        uid, token = f"TEST-wcp3-{tag}-{k}", secrets.token_urlsafe(24)
        await db.rf_access.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "uid": uid, "sid": "",
                                       "expires_at": datetime.now(timezone.utc) + timedelta(minutes=15)})
        await remember_identity(db, uid, {"name": f"TEST wcp3 {tag} {k}", "phone": f"90020030{k:02d}"})
        users.append({"uid": uid, "pid": make_pid(uid), "h": {**UA, "Authorization": "Bearer " + token}})
    now = datetime.now(timezone.utc)
    for a, b in ((0, 1), (2, 3)):  # friends, both ways
        for x, y in ((a, b), (b, a)):
            await db.rf_friends.insert_one({"uid": users[x]["uid"], "fid": users[y]["uid"], "ts": now.timestamp()})
    return users


@pytest.fixture(scope="module")
def people():
    return asyncio.run(_make())


@pytest.fixture(scope="module")
def http():
    with httpx.Client(base_url=BASE, timeout=30) as c:
        yield c


def test_cup_night_of_each_exam(http, people):
    me = people[0]["h"]
    jee = http.get("/cups/night", headers=me)  # an older app: JEE, as always
    assert jee.status_code == 200, jee.text
    j = jee.json()
    assert j["label"] == "PCM Mixed" and j["exam"] == "JEE" and not j["day"].startswith("NEET-")
    neet = http.get("/cups/night", params={"exam": "NEET"}, headers={**me, **NEET})
    assert neet.status_code == 200, neet.text
    n = neet.json()
    assert n["label"] == "PCB Mixed" and n["exam"] == "NEET" and n["day"] == "NEET-" + j["day"]
    assert n["start_ts"] != j["start_ts"]  # its own calendar
    assert http.get("/cups/night", params={"exam": "NEET"}, headers=me).status_code == 410  # NEET is only for a Witcircle build


def test_night_times():
    ts = datetime(2026, 12, 11, 12, 0, tzinfo=IST).timestamp()
    jd, js = night_of(ts)
    nd, ns = night_of(ts, "NEET")
    assert jd == "2026-12-11" and nd == "NEET-2026-12-11"
    assert datetime.fromtimestamp(ns, IST).hour == int(os.environ.get("RF_CUP_NIGHT_NEET_AT", "21:00").split(":")[0])
    assert ns != js


def test_champions_wall_per_exam(http, people):
    me = people[0]["h"]
    for params, extra in (({}, {}), ({"exam": "NEET"}, NEET)):
        r = http.get("/cups/champions", params=params, headers={**me, **extra})
        assert r.status_code == 200 and "items" in r.json(), r.text


def test_cups_neet_against_neet_only(http, people):
    host, guest = people[0], people[1]
    made = http.post("/cups", json={"kind": "private", "size": 4, "picks": PCB, "pids": [guest["pid"]], "exam": "NEET"}, headers={**host["h"], **NEET})
    assert made.status_code == 200, made.text
    cid = made.json()["id"]
    try:
        assert cid in [c["id"] for c in http.get("/cups", params={"exam": "NEET"}, headers={**host["h"], **NEET}).json()["items"]]
        assert cid not in [c["id"] for c in http.get("/cups", headers=host["h"]).json()["items"]]  # the JEE list
        old = http.post(f"/cups/{cid}/join", headers=guest["h"])  # an older app is JEE
        assert old.status_code == 409 and "NEET cup" in old.json()["detail"], old.text
        jee = http.post(f"/cups/{cid}/join", params={"exam": "JEE"}, headers={**guest["h"], **JEE})
        assert jee.status_code == 409, jee.text
        ok = http.post(f"/cups/{cid}/join", params={"exam": "NEET"}, headers={**guest["h"], **NEET})
        assert ok.status_code == 200, ok.text
    finally:
        for u in (guest, host):
            http.post(f"/cups/{cid}/leave", headers={**u["h"], **NEET})


def test_challenges_neet_against_neet_only(http, people):
    host, friend = people[2], people[3]
    made = http.post("/challenges", json={"pids": [friend["pid"]], "picks": PCB, "exam": "NEET"}, headers={**host["h"], **NEET})
    assert made.status_code == 200, made.text
    cid = made.json()["id"]
    try:
        old = http.post(f"/challenges/{cid}/accept", headers=friend["h"])
        assert old.status_code == 409 and "NEET challenge" in old.json()["detail"], old.text
        assert http.post(f"/challenges/{cid}/accept", params={"exam": "JEE"}, headers={**friend["h"], **JEE}).status_code == 409
        ok = http.post(f"/challenges/{cid}/accept", params={"exam": "NEET"}, headers={**friend["h"], **NEET})
        assert ok.status_code == 200, ok.text
    finally:
        http.post(f"/challenges/{cid}/cancel", headers={**host["h"], **NEET})
    jee = http.post("/challenges", json={"pids": [friend["pid"]], "picks": [{"subject": "Physics", "chapter": None}]}, headers=host["h"])
    assert jee.status_code == 200, jee.text  # an older app still challenges in JEE
    http.post(f"/challenges/{jee.json()['id']}/cancel", headers=host["h"])


def test_leagues_per_exam(http, people):
    me = people[0]["h"]
    j = http.get("/league/friends", headers=me)
    n = http.get("/league/friends", params={"exam": "NEET"}, headers={**me, **NEET})
    assert j.status_code == n.status_code == 200, (j.text, n.text)
    assert j.json()["exam"] == "JEE" and n.json()["exam"] == "NEET"
    assert http.get("/league/friends", params={"exam": "NEET"}, headers=me).status_code == 410
    g = http.get("/league/gangwar", params={"exam": "NEET"}, headers={**me, **NEET})
    assert g.status_code == 200 and isinstance(g.json()["items"], list), g.text


def test_league_week_per_exam():
    old = {"week_stats": {"week": "2026-W49", "xp": 120, "wins": 3}}
    assert leagues.exam_week(old, "JEE", "2026-W49")["xp"] == 120  # an older week: the shared one, all JEE then
    assert leagues.exam_week(old, "NEET", "2026-W49")["xp"] == 0
    split = {**old, "league_weeks": {"NEET": {"2026-W50": {"xp": 40, "wins": 1}}}}
    assert leagues.exam_week(split, "NEET", "2026-W50")["xp"] == 40
    assert leagues.exam_week(split, "JEE", "2026-W50")["xp"] == 0  # NEET play never counts in the JEE league
    assert leagues.claim_key("JEE", "2026-W49") == "f:2026-W49" and leagues.claim_key("NEET", "2026-W49") == "f:NEET:2026-W49"



def test_practice_against_the_bot_is_neet(http, people):
    """Part 3 pocket 9: a NEET student's practice match against the bot deals NEET cards of the part chosen."""
    me = {**people[2]["h"], **NEET}
    d = http.post("/duels", json={"subject": "Botany", "mode": "invite", "name": "TEST bot", "request_id": uuid.uuid4().hex, "exam": "NEET", "count": 30}, headers=me)
    assert d.status_code == 200, d.text
    did = d.json()["id"]
    b = http.post(f"/duels/{did}/bot", headers=me)
    assert b.status_code == 200, b.text
    v = b.json()
    assert v["vs_bot"] is True and len(v["players"]) == 2 and any(p["bot"] for p in v["players"])
    cards = asyncio.run(_duel_cards(did))
    assert len(cards) == 30 and {c["exam"] for c in cards} == {"NEET"} and {c["subject"] for c in cards} == {"Biology"}
    assert all(c["chapter"] in BOTANY for c in cards)
    http.post(f"/duels/{did}/forfeit", headers=me)  # the player leaves, like a student would; the record stays


async def _duel_cards(did):
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    d = await db.rf_duels.find_one({"id": did}, {"card_ids": 1})
    return await db.rf_cards.find({"id": {"$in": d["card_ids"]}}, {"_id": 0, "exam": 1, "subject": 1, "chapter": 1}).to_list(None)


import wc_neet  # noqa: E402
BOTANY = {ch for ch, part in wc_neet.PART.items() if part == "Botany"}
