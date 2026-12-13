# Witcircle part 5, NEET Rank's official tables (wc_rank.py), on its own test database: a table is added once and never
# written over; two different people must check it before it can be turned on; phones see only tables that are on and
# checked, and only from a Witcircle build while NEET is on; every check and switch is logged.
import asyncio
import hashlib
import os
import sys
from datetime import datetime, timedelta, timezone

import pytest
from dotenv import dotenv_values
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # run from /app too (tests/regress_all.sh)
import wc_rank  # noqa: E402
import witcircle as wc  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_wc_rank"
assert NAME.endswith("_t_wc_rank") and NAME != ENV["DB_NAME"]  # only its own test database
sync = MongoClient(ENV["MONGO_URL"])[NAME]
TOKENS = {"a": "owner-test-session-token-rank-a-0123456789", "b": "owner-test-session-token-rank-b-0123456789"}
WRITE = {"X-Owner-Panel": "1"}
MARK = {"X-WC-Build": "1"}
T = "nta_result_2026"


def ensure_fresh():
    """wc_rank.ensure on its own client in its own loop (the module's client stays the TestClient's)."""
    async def go():
        client = AsyncMongoClient(ENV["MONGO_URL"])
        try:
            await wc_rank.ensure(client[NAME])
        finally:
            await client.close()
    asyncio.run(go())



@pytest.fixture(scope="module")
def c():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    for k, tok in TOKENS.items():
        sync.owner_sessions.insert_one({"digest": hashlib.sha256(tok.encode()).hexdigest(), "who": f"{k}***@test",
                                        "expires_at": datetime.now(timezone.utc) + timedelta(hours=1)})
    db = AsyncMongoClient(ENV["MONGO_URL"])[NAME]
    ensure_fresh()
    app = FastAPI()
    app.include_router(wc_rank.make_router(db), prefix="/api")
    app.add_middleware(wc.Mark, db=db)
    wc._cache["value"] = None
    with TestClient(app, base_url="https://testserver") as tc:
        yield tc, db
    wc._cache["value"] = None
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


def owner(k, **h):
    return {"Cookie": f"jl_owner={TOKENS[k]}", **h}


def neet(on=True, safe=False):
    sync.wc_settings.update_one({"_id": "switches"}, {"$set": {"neet": on, "safe": safe}}, upsert=True)
    wc._cache["value"] = None


def test_tables_added_off_and_never_written_over(c):
    tc, db = c
    rows = tc.get("/api/owner/witcircle/rank", headers=owner("a")).json()["tables"]
    assert [t["id"] for t in rows] == [t["_id"] for t in wc_rank.TABLES] and not any(t["on"] or t["checks"] for t in rows)
    assert all(t["source"]["url"].startswith("https://") and t["source"]["pages"] for t in rows)
    sync.wc_rank_tables.update_one({"_id": T}, {"$set": {"title": "kept as the owner has it"}})
    ensure_fresh()  # a restart
    assert sync.wc_rank_tables.find_one({"_id": T})["title"] == "kept as the owner has it"
    sync.wc_rank_tables.update_one({"_id": T}, {"$set": {"title": wc_rank.TABLES[0]["title"]}})


def test_two_people_then_on(c):
    tc, _ = c
    assert tc.get("/api/owner/witcircle/rank").status_code == 401
    assert tc.post("/api/owner/witcircle/rank/check", json={"id": T}, headers=owner("a")).status_code == 403  # the panel's mark
    assert tc.post("/api/owner/witcircle/rank/switch", json={"id": T, "on": True}, headers=owner("a", **WRITE)).status_code == 409
    assert tc.post("/api/owner/witcircle/rank/check", json={"id": T}, headers=owner("a", **WRITE)).json()["can_turn_on"] is False
    assert len(tc.post("/api/owner/witcircle/rank/check", json={"id": T}, headers=owner("a", **WRITE)).json()["checks"]) == 1  # the same person twice: one check
    assert tc.post("/api/owner/witcircle/rank/switch", json={"id": T, "on": True}, headers=owner("a", **WRITE)).status_code == 409
    assert tc.post("/api/owner/witcircle/rank/check", json={"id": T}, headers=owner("b", **WRITE)).json()["can_turn_on"] is True
    assert tc.post("/api/owner/witcircle/rank/switch", json={"id": T, "on": True}, headers=owner("b", **WRITE)).json()["on"] is True
    assert tc.post("/api/owner/witcircle/rank/check", json={"id": "nope"}, headers=owner("a", **WRITE)).status_code == 404
    assert [d["did"] for d in sync.wc_rank_log.find({}, {"_id": 0}).sort("at", 1)] == ["checked", "checked", "on"]


def test_phones_see_only_checked_tables_that_are_on(c):
    tc, _ = c
    neet(on=True)
    assert tc.get("/api/rank/neet").status_code == 410  # an old build
    got = tc.get("/api/rank/neet", headers=MARK).json()["tables"]
    assert [t["id"] for t in got] == [T] and "checks" not in got[0] and got[0]["source"]["pages"] == "1–2"
    neet(on=False)
    assert tc.get("/api/rank/neet", headers=MARK).status_code == 410
    neet(on=True, safe=True)
    assert tc.get("/api/rank/neet?x=1", headers=MARK).status_code == 410
    neet(on=False)



def run_match(fetch, force=False):
    async def go():
        client = AsyncMongoClient(ENV["MONGO_URL"])
        try:
            return await wc_rank.match_sources(client[NAME], fetch=fetch, force=force)
        finally:
            await client.close()
    return asyncio.run(go())


def test_a_table_opens_once_its_source_is_confirmed(c, monkeypatch):
    tc, _ = c
    C = "nta_qualified_by_category_2026"
    doc = b"%PDF the official press note"
    evidence = {t["_id"]: {"url": t["source"]["url"], "sha256": hashlib.sha256(doc).hexdigest(), "rows": [2] * len(t["rows"]), "ok": True}
                for t in wc_rank.TABLES}
    monkeypatch.setattr(wc_rank, "EVIDENCE", evidence)

    async def changed(url):
        return b"%PDF a different document"
    assert run_match(changed) == [{"id": t["_id"], "ok": False} for t in wc_rank.TABLES]
    assert sync.wc_rank_tables.find_one({"_id": C})["match"]["note"].startswith("The source document has changed")
    neet(on=True)
    assert [t["id"] for t in tc.get("/api/rank/neet", headers=MARK).json()["tables"]] == [T]  # only the two-person table

    async def down(url):
        raise OSError("the site is down")
    assert run_match(down, force=True) == []  # nothing stored: tried again at the next start

    async def same(url):
        return doc
    assert run_match(same) == []  # already matched against this evidence: not read again
    assert run_match(same, force=True) == [{"id": t["_id"], "ok": True} for t in wc_rank.TABLES]
    got = tc.get("/api/rank/neet", headers=MARK).json()["tables"]
    assert [t["id"] for t in got] == [t["_id"] for t in wc_rank.TABLES] and got[1]["row_pages"] == [2] * 7 and got[1]["source"]["pages"] == "2"
    view = {t["id"]: t for t in tc.get("/api/owner/witcircle/rank", headers=owner("a")).json()["tables"]}
    assert view[C]["shown"] and view[C]["match"]["ok"] and view[C]["can_turn_on"] and not view[C]["on"]
    assert tc.post("/api/owner/witcircle/rank/switch", json={"id": C, "on": False}, headers=owner("a", **WRITE)).json()["shown"] is False  # the owner turns it off
    assert [t["id"] for t in tc.get("/api/rank/neet", headers=MARK).json()["tables"]] == [t["_id"] for t in wc_rank.TABLES if t["_id"] != C]
    assert tc.post("/api/owner/witcircle/rank/switch", json={"id": C, "on": True}, headers=owner("a", **WRITE)).json()["shown"] is True  # and on again
    assert [d["did"] for d in sync.wc_rank_log.find({"table": C}, {"_id": 0}).sort("at", 1)] == ["not matched", "matched", "off", "on"]
    neet(on=False)
