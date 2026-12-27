"""Phase 107/108 checks over the PUBLIC preview URL (health/deep, owner reads, beacon rate limit, crash counts, colleges v2)."""
import json
import os
import uuid

import pytest
import requests
from dotenv import dotenv_values, load_dotenv

load_dotenv('/app/mobile/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api"
TOKEN = dotenv_values("/app/backend/.env").get("OWNER_ADMIN_TOKEN")
H = {"X-Owner-Token": TOKEN}


def _db():
    from pymongo import MongoClient
    e = dotenv_values("/app/backend/.env")
    return MongoClient(e["MONGO_URL"])[e["DB_NAME"]]


# health
def test_health_deep():
    r = requests.get(f"{BASE}/health/deep", timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert d["ok"] is True and d["checks"]["db"]["ok"] is True and d["mode"] == "preview"


def test_openapi():
    assert requests.get(f"{BASE}/openapi.json", timeout=30).status_code == 200


# owner reads
@pytest.mark.parametrize("p", ["sessions", "errors"])
def test_owner_404(p):
    assert requests.get(f"{BASE}/perf/v1/owner/{p}", timeout=30).status_code == 404
    assert requests.get(f"{BASE}/perf/v1/owner/{p}", headers={"X-Owner-Token": "wrongtoken123"}, timeout=30).status_code == 404
    assert requests.get(f"{BASE}/perf/v1/owner/{p}", headers={"X-Owner-Token": TOKEN[:-1] + "x"}, timeout=30).status_code == 404


def test_owner_sessions_ok():
    r = requests.get(f"{BASE}/perf/v1/owner/sessions", headers=H, timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert set(d["by_surface"]) == {"web", "native"}
    for row in d["sessions"]:
        assert "session" not in row


def test_owner_errors_ok():
    r = requests.get(f"{BASE}/perf/v1/owner/errors", headers=H, timeout=30)
    assert r.status_code == 200
    assert isinstance(r.json()["errors"], list)


# beacon
def test_beacon_bad_bodies_204():
    for body in ["", "not json", "[]", json.dumps({"x": 1}), "a" * 40000]:
        assert requests.post(f"{BASE}/perf/v1/beacon", data=body, headers={"Content-Type": "text/plain"}, timeout=30).status_code == 204


def test_beacon_rate_limit_and_crashes():
    sid = "TEST_t107-" + uuid.uuid4().hex[:10]
    name = "TEST_Err_" + uuid.uuid4().hex[:6]
    body = json.dumps({"v": 1, "session": sid, "surface": "native", "start": {"kind": "cold", "ms": 1500},
                       "device": {"model": "TEST", "memory_gb": 4, "width": 390, "os": "x", "cores": 8},
                       "crashes": [{"name": name, "screen": "/t107", "surface": "web", "build": "t"}]})
    try:
        for _ in range(25):
            assert requests.post(f"{BASE}/perf/v1/beacon", data=body, headers={"Content-Type": "text/plain"}, timeout=30).status_code == 204
        stored = _db().perf_beacons.count_documents({"session": sid})
        errs = requests.get(f"{BASE}/perf/v1/owner/errors", headers=H, timeout=30).json()["errors"]
        n = sum(e["count"] for e in errs if e["name"] == name)
        print("stored", stored, "crash count", n)
        assert stored <= 20 and stored >= 1
        assert n == stored
        rows = requests.get(f"{BASE}/perf/v1/owner/sessions", headers=H, timeout=30).json()["sessions"]
        mine = [r for r in rows if (r.get("device") or {}).get("model") == "TEST"]
        print("owner row device:", mine[:1])
        assert mine and all("session" not in r for r in mine)
    finally:
        _db().perf_crashes.delete_many({"name": name})
        _db().perf_beacons.delete_many({"session": sid})


# colleges v2
@pytest.mark.parametrize("st", ["engineering", "medical"])
def test_colleges_v2(st):
    r = requests.get(f"{BASE}/colleges/index", params={"stream": st, "v": 2}, timeout=60)
    assert r.status_code == 200
    d = r.json()
    rows = d.get("colleges") or d.get("rows") or d.get("items") or []
    assert rows
    for row in rows:
        assert not ({"hero", "hero_thumb", "preview"} & set(row)), row.keys()
        assert row.get("name")


@pytest.mark.parametrize("st", ["engineering", "medical"])
def test_colleges_v1(st):
    r = requests.get(f"{BASE}/colleges/index", params={"stream": st, "v": 1}, timeout=60)
    assert r.status_code == 200
    d = r.json()
    rows = d.get("colleges") or d.get("rows") or d.get("items") or []
    assert rows and rows[0].get("name")
