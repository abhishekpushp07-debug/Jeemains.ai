# Witcircle part 1, the safe base (witcircle.py), on its own test database: the student's type, newer wins, every change
# kept, old builds answered as JEE, the owner's switches and safe mode, and the app's switches answer (app_switches.py).
import hashlib
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import pytest
from dotenv import dotenv_values
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # run from /app too (tests/regress_all.sh)
import witcircle as wc  # noqa: E402
from rf_access import rf_user  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_witcircle"
assert NAME.endswith("_t_witcircle") and NAME != ENV["DB_NAME"]  # only its own test database
sync = MongoClient(ENV["MONGO_URL"])[NAME]
TOKEN = "owner-test-session-token-wc-0123456789ab"
WRITE = {"X-Owner-Panel": "1"}
A, B = "player-aaaa-0001", "player-bbbb-0002"


def ms(ago_s=0):
    return int((time.time() - ago_s) * 1000)


@pytest.fixture(scope="module")
def c():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(TOKEN.encode()).hexdigest(), "who": "ow***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(hours=1)})
    db = AsyncMongoClient(ENV["MONGO_URL"])[NAME]
    app = FastAPI()
    app.include_router(wc.make_router(db, rf_user), prefix="/api")

    @app.get("/api/probe")  # what a later part asks: the exam a call is answered for
    async def probe(request: Request):
        return {"exam": await wc.exam_for(db, request), "witcircle": wc.is_witcircle(request), "public": await wc.public(db)}

    wc._cache["value"] = None
    with TestClient(app, base_url="https://testserver") as tc:
        yield tc
    wc._cache["value"] = None
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


def as_(uid):
    return {"X-RF-User": uid}


def owner(**h):
    return {"Cookie": f"jl_owner={TOKEN}", **h}


def test_parse_and_build_mark():
    assert wc.parse_type("neet.11") == ("NEET", "11") and wc.parse_type(" JEE.dropper ") == ("JEE", "dropper")
    for bad in ("", None, "neet", "neet.10", "cbse.12", "jee.12.x", "jee 12"):
        assert wc.parse_type(bad) is None


def test_type_needs_a_player_and_valid_values(c):
    assert c.get("/api/rf/wc/type").status_code == 401  # no verified player (the access guard writes X-RF-User)
    assert c.get("/api/rf/wc/type", headers=as_(A)).json() == {"type": None}
    for body in ({"exam": "CBSE", "cls": "12", "at": ms()}, {"exam": "NEET", "cls": "10", "at": ms()},
                 {"exam": "NEET", "cls": "11", "at": 5}, {"exam": "NEET", "cls": "11", "at": ms(-3600)}):
        assert c.put("/api/rf/wc/type", json=body, headers=as_(A)).status_code == 422
    assert sync.wc_types.count_documents({}) == 0 and sync.wc_type_changes.count_documents({}) == 0


def test_newer_wins_and_every_change_is_kept(c):
    t1, t2, t0 = ms(30), ms(10), ms(60)
    r = c.put("/api/rf/wc/type", json={"exam": "neet", "cls": "11", "at": t1}, headers=as_(A)).json()
    assert r == {"type": {"exam": "NEET", "cls": "11", "at": t1}, "kept": "this"}
    r = c.put("/api/rf/wc/type", json={"exam": "JEE", "cls": "12", "at": t0}, headers=as_(A)).json()  # older: refused
    assert r["kept"] == "newer" and r["type"] == {"exam": "NEET", "cls": "11", "at": t1}
    assert c.put("/api/rf/wc/type", json={"exam": "NEET", "cls": "11", "at": t1}, headers=as_(A)).json()["kept"] == "newer"  # the same
    r = c.put("/api/rf/wc/type", json={"exam": "JEE", "cls": "dropper", "at": t2}, headers=as_(A)).json()
    assert r["kept"] == "this" and c.get("/api/rf/wc/type", headers=as_(A)).json()["type"] == {"exam": "JEE", "cls": "dropper", "at": t2}
    log = list(sync.wc_type_changes.find({"uid": A}, {"_id": 0, "from": 1, "to": 1}).sort("ts", 1))
    assert log == [{"from": None, "to": "neet.11"}, {"from": "neet.11", "to": "jee.dropper"}]
    assert c.get("/api/rf/wc/type", headers=as_(B)).json() == {"type": None}  # each player's own


def test_same_choice_again_only_moves_its_time(c):
    t = ms(5)
    assert c.put("/api/rf/wc/type", json={"exam": "JEE", "cls": "dropper", "at": t}, headers=as_(A)).json()["kept"] == "this"
    assert sync.wc_type_changes.count_documents({"uid": A}) == 2  # no new change: the same exam and class


def test_old_builds_and_switches(c):
    neet = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}
    assert c.get("/api/probe").json() == {"exam": "JEE", "witcircle": False, "public": {"safe": False, "neet": True, "choose": True, "confirm": True, "brand": True}}  # everything on by default
    assert c.get("/api/probe", headers=neet).json()["exam"] == "NEET"  # NEET is on (the default)
    assert c.get("/api/owner/witcircle/switches").status_code == 401
    assert c.post("/api/owner/witcircle/switches", json={"neet": True}, headers=owner()).status_code == 403  # not from the page
    for bad in ({"neet": "yes"}, {"colour": True}, {}, {"neet": True, "x": 1}):
        assert c.post("/api/owner/witcircle/switches", json=bad, headers=owner(**WRITE)).status_code == 422
    assert c.post("/api/owner/witcircle/switches", json={"neet": True}, headers=owner(**WRITE)).json()["switches"] == {"safe": False, "neet": True, "choose": True, "confirm": True, "brand": True}
    assert c.get("/api/probe", headers=neet).json()["exam"] == "NEET"
    assert c.get("/api/probe", headers={"X-WC-Type": "neet.12"}).json()["exam"] == "JEE"  # no build mark: an old build, today's answers
    assert c.get("/api/probe", headers={"X-WC-Build": "x", "X-WC-Type": "neet.12"}).json()["exam"] == "JEE"  # a mark it cannot read
    assert c.get("/api/probe", headers={"X-WC-Build": "1", "X-WC-Type": "jee.11"}).json()["exam"] == "JEE"
    assert c.post("/api/owner/witcircle/switches", json={"safe": True}, headers=owner(**WRITE)).status_code == 200
    p = c.get("/api/probe", headers=neet).json()
    assert p["exam"] == "JEE" and p["public"] == {"safe": True, "neet": False, "choose": False, "confirm": False, "brand": False}  # safe mode wins over every switch
    assert c.post("/api/owner/witcircle/switches", json={"safe": False, "neet": False}, headers=owner(**WRITE)).status_code == 200
    log = [d["changes"] for d in sync.wc_switch_log.find({}, {"_id": 0}).sort("at", 1)]
    assert log == [{"neet": True}, {"safe": True}, {"safe": False, "neet": False}] and all(
        d["by"] == "ow***@test" for d in sync.wc_switch_log.find())


def test_nothing_is_deleted(c):
    assert sync.wc_type_changes.count_documents({}) == 2 and sync.wc_types.count_documents({}) == 1 and sync.wc_switch_log.count_documents({}) == 3
    for idx in list(sync.wc_type_changes.index_information().values()) + list(sync.wc_switch_log.index_information().values()):
        assert "expireAfterSeconds" not in idx


def test_control_room_history_students_company(c):
    for path in ("/api/owner/witcircle/history", "/api/owner/witcircle/students"):
        assert c.get(path).status_code == 401  # the owner's sign-in only
    got = c.get("/api/owner/witcircle/students", headers=owner()).json()
    assert sum(got["counts"].values()) == got["total"] == 1  # the one student who chose, in their exam and class
    assert len(got["counts"]) == 6
    assert c.get("/api/app/company").json() == {"name": "Witcircle"}  # until the owner writes the real one
    assert c.post("/api/owner/witcircle/company", json={"name": "Acme Learning Pvt Ltd"}, headers=owner()).status_code == 403  # not from the page
    assert c.post("/api/owner/witcircle/company", json={"name": " "}, headers=owner(**WRITE)).status_code == 422
    assert c.post("/api/owner/witcircle/company", json={"name": "x", "y": 1}, headers=owner(**WRITE)).status_code == 422
    assert c.post("/api/owner/witcircle/company", json={"name": "  Acme   Learning Pvt Ltd "}, headers=owner(**WRITE)).json() == {"name": "Acme Learning Pvt Ltd"}
    assert c.get("/api/app/company").json() == {"name": "Acme Learning Pvt Ltd"}
    sync.wc_neet_chapter_log.insert_one({"changes": [{"subject": "Biology", "chapter": "Ecosystem", "on": False}], "by": "ow***@test", "at": datetime.now(timezone.utc)})
    hist = c.get("/api/owner/witcircle/history", headers=owner()).json()["history"]
    assert [h["what"] for h in hist[:2]] == ["chapters", "switches"] and hist[1]["change"]["changes"] == {"company": "Acme Learning Pvt Ltd"}
    assert all(h["at"] and h["by"] for h in hist) and len(hist) == 5  # the three switch changes, the company, the chapter
    assert sync.wc_switch_log.count_documents({}) == 4  # every change kept



def test_app_switches_keeps_every_old_key():
    import asyncio

    import app_switches
    old = {"pictures", "matched", "classes", "keep", "background", "stores", "tags", "contacts"}
    got = asyncio.run(app_switches.switches())
    assert old <= set(got) and set(got) - old == {"witcircle"} and set(got["witcircle"]) == {"safe", "neet", "choose", "confirm", "brand"}
