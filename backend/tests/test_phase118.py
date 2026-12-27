"""P118: PIN-reset mitigations (REQ-11808), overload backpressure (REQ-11803) and Mongo-down answers (REQ-11804)."""
import asyncio
import random
import uuid

import httpx
import pytest
import pymongo
import requests
from dotenv import dotenv_values
from fastapi import FastAPI

from core import overload

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"


def net():
    return {"X-Real-IP": f"198.18.{random.randint(1, 254)}.{random.randint(1, 254)}"}


def test_reset_by_number_keeps_the_real_device_in_control():
    # an unused throwaway number from a 9,000-number space (the 90 numbers 60000002xx hit the per-number reset limit when
    # suites run back to back); marked is_test below; nothing is deleted
    phone = next(p for p in ("600003" + str(random.randint(1000, 9999)) for _ in range(500))
                 if not M.accounts.find_one({"phone": p}))
    r = requests.post(f"{B}/account/create", headers=net(), json={"name": "Reset Owner", "phone": phone, "pin": "4826", "pin2": "4826"})
    assert r.status_code == 201, r.text
    M.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    real = {"Authorization": f"Bearer {r.json()['token']}"}
    assert requests.get(f"{B}/me", headers=real).json()["pin_reset_notice"] is False
    # someone who knows the number resets the PIN and signs in
    assert requests.post(f"{B}/account/forgot-pin", headers=net(), json={"phone": phone, "pin": "1593", "pin2": "1593"}).status_code == 200
    other = {"Authorization": "Bearer " + requests.post(f"{B}/account/signin", headers=net(), json={"phone": phone, "pin": "1593"}).json()["token"]}
    assert requests.get(f"{B}/me", headers=other).json()["pin_reset_notice"] is False  # the new device isn't told anything
    me = requests.get(f"{B}/me", headers=real)
    assert me.status_code == 200 and me.json()["pin_reset_notice"] is True  # the real device stays in and is told
    # the newcomer can't change the PIN without the current one, and nobody can delete for 7 days
    assert requests.post(f"{B}/account/change-pin", headers=other, json={"pin": "7777", "pin2": "7777"}).status_code in (401, 429)
    d = requests.post(f"{B}/account/delete", headers=real, json={"pin": "1593", "confirm": "DELETE"})
    assert d.status_code == 403 and "paused until" in d.json()["detail"]
    # the real device sets a new PIN at once, without the old one; the other device is signed out
    c = requests.post(f"{B}/account/change-pin", headers=real, json={"pin": "2468", "pin2": "2468"})
    assert c.status_code == 200, c.text
    assert requests.get(f"{B}/me", headers=other).status_code == 401
    assert requests.get(f"{B}/me", headers=real).json()["pin_reset_notice"] is False  # said once
    assert requests.post(f"{B}/account/signin", headers=net(), json={"phone": phone, "pin": "2468"}).status_code == 200
    acc = M.accounts.find_one({"phone": phone, "deleted_at": None})
    assert acc["rewards_hold_until"] and acc["delete_blocked_until"]
    M.accounts.update_one({"_id": acc["_id"]}, {"$set": {"is_test": True}})


def _app(slow=0.0, boom=None):
    app = FastAPI()

    @app.get("/api/x")
    async def x():
        if boom:
            raise boom
        await asyncio.sleep(slow)
        return {"ok": 1}

    @app.get("/api/health")
    async def h():
        return {"ok": 1}

    @app.get("/api/stories/svg/{name}")
    async def svg_(name: str):
        await asyncio.sleep(slow)
        return {"ok": 1}

    @app.post("/api/stories/svg/{name}")
    async def svg_post(name: str):  # same prefix, but a write: still capped
        await asyncio.sleep(slow)
        return {"ok": 1}
    app.add_middleware(overload.Backpressure)
    return app


def test_overload_answers_503_fast_and_health_still_answers(monkeypatch):
    monkeypatch.setattr(overload, "MAX_INFLIGHT", 3)

    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=_app(slow=0.5)), base_url="http://t") as c:
            rs = await asyncio.gather(*[c.get("/api/x") for _ in range(8)], c.get("/api/health"))
            return rs
    rs = asyncio.run(run())
    codes = [r.status_code for r in rs[:8]]
    assert codes.count(200) == 3 and codes.count(503) == 5 and rs[8].status_code == 200
    busy = next(r for r in rs if r.status_code == 503)
    assert busy.headers["retry-after"] == "2" and busy.json()["retry"] is True


def test_a_60_formula_burst_is_never_capped_but_api_routes_still_are(monkeypatch):
    """P119: one student's story opens ~60 formula SVGs at once; those immutable GETs skip the cap, API routes keep it."""
    monkeypatch.setattr(overload, "MAX_INFLIGHT", 3)

    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=_app(slow=0.3)), base_url="http://t") as c:
            return await asyncio.gather(*[c.get(f"/api/stories/svg/f{i}.svg") for i in range(60)],
                                        *[c.get("/api/x") for _ in range(8)], *[c.post(f"/api/stories/svg/p{i}.svg") for i in range(6)])
    rs = asyncio.run(run())
    assert [r.status_code for r in rs[:60]].count(200) == 60  # 0 x 503 for the burst
    api = [r.status_code for r in rs[60:]]
    assert api.count(503) >= 8 and api.count(200) <= 6  # GET /api/x and the POSTs still share the cap of 3


def test_mongo_down_and_hung_routes_become_503(monkeypatch):
    async def run(app):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return await c.get("/api/x")
    r = asyncio.run(run(_app(boom=pymongo.errors.ServerSelectionTimeoutError("no primary"))))
    assert r.status_code == 503 and r.headers["retry-after"] == "5"
    monkeypatch.setattr(overload, "ROUTE_TIMEOUT_S", 0.2)
    r = asyncio.run(run(_app(slow=2)))
    assert r.status_code == 503


def test_real_server_with_mongo_unreachable_answers_503_quickly():
    """A second server on a dead Mongo port: routes answer 503 + Retry-After within the 2 s server-selection timeout."""
    import os
    import subprocess
    import time
    port = 8040 + random.randint(0, 9)
    env = {**os.environ, "MONGO_URL": "mongodb://127.0.0.1:1", "DB_NAME": ENV["DB_NAME"]}
    p = subprocess.Popen(["python", "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
                         cwd="/app/backend", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                requests.get(f"http://127.0.0.1:{port}/api/health", timeout=2)
                break
            except Exception:
                time.sleep(1)
        t = time.time()
        r = requests.get(f"http://127.0.0.1:{port}/api/witcards/counts?exam=JEE", headers={"X-Guest-Id": "t118" + uuid.uuid4().hex[:8]}, timeout=15)
        assert r.status_code == 503 and r.headers.get("retry-after") and time.time() - t < 6, (r.status_code, r.text[:200])
    finally:
        p.terminate()
        try:  # a slow shutdown under a loaded suite is not the behaviour under test
            p.wait(30)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait(10)


def test_mongo_down_serves_the_last_cached_reads(monkeypatch):
    """REQ-11804: with Mongo unreachable, Home counts, a Wit Cards chapter and the Colleges list keep their last answer."""
    from pymongo.errors import ServerSelectionTimeoutError
    from features.colleges import router as colleges
    from features.witcards import importer

    async def run():
        warm = (await importer.counts("JEE"), await importer._chapter_payload("jee-phy-11-laws-of-motion"),
                await colleges._index_body("engineering", 2))

        async def down(*a, **k):
            raise ServerSelectionTimeoutError("mongo down")
        monkeypatch.setattr(importer, "_counts_rows", down)
        monkeypatch.setattr(importer, "_chapter_payload_db", down)
        monkeypatch.setattr(colleges, "build_index", down)
        monkeypatch.setattr(importer, "COUNTS_TTL_S", -1)  # every cached answer is "expired": a rebuild is attempted and fails
        monkeypatch.setattr(colleges, "INDEX_TTL", -1)
        assert await importer.counts("JEE") == warm[0]
        assert (await importer._chapter_payload("jee-phy-11-laws-of-motion"))[0] == warm[1][0]
        assert (await colleges._index_body("engineering", 2))[1] == warm[2][1]
        importer._cache.pop("jee-chem-11-equilibrium", None)  # never served by this worker -> the usual 503 path
        with pytest.raises(ServerSelectionTimeoutError):
            await importer._chapter_payload("jee-chem-11-equilibrium")
    asyncio.run(run())
