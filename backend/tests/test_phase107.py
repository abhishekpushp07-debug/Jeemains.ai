"""Phase 107 (launch safety net) + Phase 108 (colleges names only) API checks against the running backend."""
import json
import os
import uuid

import httpx
from dotenv import dotenv_values

B = "http://localhost:8001/api"
TOKEN = os.environ.get("OWNER_ADMIN_TOKEN") or dotenv_values("/app/backend/.env").get("OWNER_ADMIN_TOKEN")


def test_openapi_public():
    assert httpx.get(f"{B}/openapi.json", timeout=30).status_code == 200


def test_health_deep():
    d = httpx.get(f"{B}/health/deep", timeout=30).json()
    assert d["ok"] is True and d["checks"]["db"]["ok"] and d["mode"] in ("preview", "production")
    assert d["checks"]["colleges"]["count"] > 0


def test_owner_reads_404_without_token():
    for p in ("sessions", "errors"):
        assert httpx.get(f"{B}/perf/v1/owner/{p}", timeout=30).status_code == 404
        assert httpx.get(f"{B}/perf/v1/owner/{p}", headers={"X-Owner-Token": "not-the-token"}, timeout=30).status_code == 404


def test_owner_sessions_no_personal_data():
    r = httpx.get(f"{B}/perf/v1/owner/sessions", headers={"X-Owner-Token": TOKEN}, timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert set(d["by_surface"]) == {"web", "native"}
    for row in d["sessions"]:
        assert "session" not in row  # no session ids
        assert set(row["device"]) <= {"model", "os", "memory_gb", "cores", "width"}


def test_beacon_rate_limit_and_crash_counts():
    sid = "t107-" + uuid.uuid4().hex[:10]
    body = json.dumps({"v": 1, "session": sid, "surface": "web", "crashes": [{"name": "T107Error-" + sid, "screen": "/t107", "surface": "web", "build": "t"}]})
    for _ in range(25):
        assert httpx.post(f"{B}/perf/v1/beacon", content=body, headers={"Content-Type": "text/plain"}, timeout=30).status_code == 204
    errs = httpx.get(f"{B}/perf/v1/owner/errors", headers={"X-Owner-Token": TOKEN}, timeout=30).json()["errors"]
    n = sum(e["count"] for e in errs if e["name"] == "T107Error-" + sid)  # P116 triage (env): the 7-day error list kept every earlier run's T107Error
    assert 1 <= n <= 20  # capped at 20 batches / session / 10 min
    from pymongo import MongoClient
    e = dotenv_values("/app/backend/.env")
    db = MongoClient(e["MONGO_URL"])[e["DB_NAME"]]
    db.perf_crashes.delete_many({"name": {"$regex": "^T107Error"}})
    db.perf_beacons.delete_many({"session": sid})


def test_colleges_index_v2_names_only():
    for st in ("engineering", "medical"):
        d = httpx.get(f"{B}/colleges/index", params={"stream": st, "v": 2}, timeout=60).json()
        rows = d.get("colleges") or d.get("rows") or d.get("items") or []
        assert rows, d.keys()
        for r in rows:
            assert not ({"hero", "hero_thumb", "preview"} & set(r))
            assert r.get("name")
