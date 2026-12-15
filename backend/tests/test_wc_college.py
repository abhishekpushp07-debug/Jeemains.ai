# Witcircle NEET college data (wc_college.py), on its own test database: only the signed-in owner sees MCC's numbers,
# each with its document and page; the newest passing build is the one shown; a hold is written with its history and
# logged, and releasing it adds to that history (nothing is deleted).
import hashlib
import os
import sys
from datetime import datetime, timedelta, timezone

import pytest
from dotenv import dotenv_values
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wc_college  # noqa: E402
import witcircle as wc  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_wc_college"
assert NAME.endswith("_t_wc_college") and NAME != ENV["DB_NAME"]  # only its own test database
sync = MongoClient(ENV["MONGO_URL"])[NAME]
TOKEN = "owner-test-session-token-college-0123456789"
OWNER = {"Cookie": f"jl_owner={TOKEN}"}
WRITE = {**OWNER, "X-Owner-Panel": "1"}
KEY = "2025:R1:200502:MBBS:OS:OPEN"


def cut(build, close, page):
    return {"_id": f"{build}:{KEY}", "build": build, "authority": "MCC", "year": 2025, "round": "R1", "round_name": "Round 1",
            "version": "final", "stray": False, "college": "200502", "course": "MBBS", "quota": "OS", "cat": "OPEN",
            "open": 1, "close": close, "held": 50, "new": 50, "src": {"doc": "mcc_2025_R1", "page": page, "sno": 50}}


@pytest.fixture(scope="module")
def tc():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(TOKEN.encode()).hexdigest(), "who": "o***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(hours=1)})
    sync.wc_college_docs.insert_one({"_id": "mcc_2025_R1", "url": "https://mcc.example/r1.pdf"})
    sync.wc_colleges.insert_many([{"_id": "200502", "name": "AIIMS, New Delhi", "state": "Delhi", "authority": "MCC", "build": "b2"},
                                  {"_id": "x2024:old", "name": "An older name", "authority": "MCC", "build": "b1"}])  # not in the shown build
    sync.wc_college_cutoffs.insert_many([cut("b1", 40, 2), cut("b2", 48, 3), cut("b3", 99, 9)])
    sync.wc_college_builds.insert_many([{"_id": "b1", "authority": "MCC", "at": "2026-12-01T00:00:00+00:00", "ok": True},
                                        {"_id": "b2", "authority": "MCC", "at": "2026-12-02T00:00:00+00:00", "ok": True},
                                        {"_id": "b3", "authority": "MCC", "at": "2026-12-03T00:00:00+00:00", "ok": False}])
    app = FastAPI()
    db = AsyncMongoClient(ENV["MONGO_URL"])[NAME]
    app.include_router(wc_college.make_router(db), prefix="/api")
    app.add_middleware(wc.Mark, db=db)
    wc._cache["value"] = None
    with TestClient(app, base_url="https://testserver") as c:
        yield c
    wc._cache["value"] = None
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


def test_only_the_owner(tc):
    assert tc.get("/api/owner/witcircle/college").status_code == 401
    assert tc.get("/api/owner/witcircle/college/cutoffs?year=2025&round=R1").status_code == 401
    assert tc.post("/api/owner/witcircle/college/hold", json={"key": KEY, "held": True}, headers=OWNER).status_code == 403


def test_newest_passing_build_with_its_page(tc):
    s = tc.get("/api/owner/witcircle/college", headers=OWNER).json()
    assert s["active"] == "b2" and s["colleges"] == 1
    assert s["rounds"] == [{"year": 2025, "round": "R1", "name": "Round 1", "stray": False, "version": "final", "rows": 1, "seats": 50}]
    rows = tc.get("/api/owner/witcircle/college/cutoffs?year=2025&round=R1&college=aiims", headers=OWNER).json()["rows"]
    assert len(rows) == 1 and rows[0]["close"] == 48 and rows[0]["name"] == "AIIMS, New Delhi"
    assert rows[0]["source"] == {"doc": "mcc_2025_R1", "page": 3, "url": "https://mcc.example/r1.pdf#page=3"} and rows[0]["key"] == KEY


def test_hold_and_release_keep_their_history(tc):
    assert tc.post("/api/owner/witcircle/college/hold", json={"key": "2025:R1:999999:MBBS:OS:OPEN", "held": True}, headers=WRITE).status_code == 404
    assert tc.post("/api/owner/witcircle/college/hold", json={"key": KEY, "held": True, "why": "page unclear"}, headers=WRITE).json()["held"] is True
    assert tc.get("/api/owner/witcircle/college/cutoffs?year=2025&round=R1", headers=OWNER).json()["rows"][0]["held"] is True
    assert tc.post("/api/owner/witcircle/college/hold", json={"key": KEY, "held": False}, headers=WRITE).status_code == 200
    h = sync.wc_college_holds.find_one({"_id": KEY})
    assert h["held"] is False and [x["held"] for x in h["history"]] == [True, False]
    assert sync.wc_college_log.count_documents({"key": KEY}) == 2
    assert tc.get("/api/owner/witcircle/college", headers=OWNER).json()["held"] == 0


PHONE = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}


def neet(on=True):
    sync.wc_settings.update_one({"_id": "switches"}, {"$set": {"neet": on, "safe": False}}, upsert=True)
    wc._cache["value"] = None


def test_tools_stay_closed_until_mcc_and_all_36_are_covered(tc):
    neet(False)
    assert tc.get("/api/college/neet/pack", headers=PHONE).status_code == 410  # NEET off
    neet(True)
    assert tc.get("/api/college/neet/pack").status_code == 410  # not a Witcircle build
    assert tc.get("/api/college/neet/pack", headers=PHONE).status_code == 423  # MCC alone is not enough
    states = wc_college.STATES
    sync.wc_college_builds.insert_many([{"_id": f"s-{i}", "authority": s, "at": "2026-12-05T00:00:00+00:00", "ok": True,
                                         "years": [2024, 2025, 2026]} for i, s in enumerate(states[:-1])])
    sync.wc_college_notes.insert_one({"_id": "LD", "kind": "no-data", "state": states[-1], "text": "no seats of its own"})  # no source: not enough
    cov = tc.get("/api/owner/witcircle/college", headers=OWNER).json()["coverage"]
    assert cov["covered"] == 35 and not cov["complete"]
    assert tc.get("/api/college/neet/pack", headers=PHONE).status_code == 423
    # never armed early: turning the tools on while coverage is incomplete is refused (and not written)
    assert tc.post("/api/owner/witcircle/college/tools", json={"on": True}, headers=WRITE).status_code == 409
    sync.wc_college_notes.update_one({"_id": "LD"}, {"$set": {"source": {"url": "https://example.gov/notice.pdf"}}})
    assert tc.get("/api/owner/witcircle/college", headers=OWNER).json()["coverage"]["complete"] is True


def test_a_build_with_a_missing_year_or_round_is_not_whole(tc):
    s = wc_college.STATES[0]  # covered by the test above; a newer build of it misses 2025 and 2026's Round 2
    sync.wc_college_builds.insert_one({"_id": "s-new", "authority": s, "at": "2026-12-06T00:00:00+00:00", "ok": True,
                                       "years": [2024, 2026], "gaps": ["2026 R2"]})
    cov = tc.get("/api/owner/witcircle/college", headers=OWNER).json()["coverage"]
    assert cov["states"][s] == "gaps" and cov["gaps"] == [s] and not cov["complete"]
    sync.wc_college_notes.insert_one({"_id": "y25", "kind": "year-missing", "state": s, "year": 2025, "text": "not published"})
    assert tc.get("/api/owner/witcircle/college", headers=OWNER).json()["coverage"]["states"][s] == "gaps"  # the round still open
    sync.wc_college_notes.insert_one({"_id": "r2", "kind": "round-missing", "state": s, "year": 2026, "round": "R2", "text": "removed"})
    cov = tc.get("/api/owner/witcircle/college", headers=OWNER).json()["coverage"]
    assert cov["states"][s] == "data" and cov["complete"] is True


def test_the_pack_for_a_phone(tc):
    assert tc.get("/api/college/neet/pack", headers=PHONE).status_code == 423  # covered, but never open by itself
    assert tc.post("/api/owner/witcircle/college/tools", json={"on": True}, headers=WRITE).json() == {"on": True, "open": True}
    p = tc.get("/api/college/neet/pack?cats=obc,nonsense", headers=PHONE)
    assert p.status_code == 200, p.text
    body = p.json()
    assert body["build"] == "b2" and body["cats"] == ["OBC", "OPEN"]
    assert body["cut"] == [[2025, "R1", "200502", "MBBS", "OS", "OPEN", 1, 48, 50, None, "mcc_2025_R1", 3]]
    assert body["colleges"] == [["200502", "AIIMS, New Delhi", "Delhi", None]]
    assert tc.get("/api/college/neet/pack?have=b2", headers=PHONE).json() == {"build": "b2", "same": True}
    tc.post("/api/owner/witcircle/college/hold", json={"key": KEY, "held": True}, headers=WRITE)
    assert tc.get("/api/college/neet/pack", headers=PHONE).json()["cut"] == []  # a held number leaves every phone
    tc.post("/api/owner/witcircle/college/hold", json={"key": KEY, "held": False}, headers=WRITE)
    assert tc.post("/api/owner/witcircle/college/tools", json={"on": False}, headers=WRITE).json() == {"on": False, "open": False}
    assert tc.get("/api/college/neet/pack", headers=PHONE).status_code == 423
    assert tc.post("/api/owner/witcircle/college/tools", json={"on": True}, headers=WRITE).json()["open"] is True
    assert [x["on"] for x in sync.wc_settings.find_one({"_id": "college_tools"})["history"]] == [True, False, True]
    neet(False)
