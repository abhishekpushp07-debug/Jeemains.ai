# Phase 106: speed meter beacon + sessions API (preview), openapi, portal config
import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
B = f"{BASE_URL}/api/perf/v1"
SID = "TEST_" + uuid.uuid4().hex[:12]


def _post(body, raw=None, ct="application/json"):
    if raw is not None:
        return requests.post(f"{B}/beacon", data=raw, headers={"content-type": ct}, timeout=15)
    return requests.post(f"{B}/beacon", json=body, timeout=15)


def _find(sid):
    r = requests.get(f"{B}/sessions", timeout=20)
    assert r.status_code == 200
    d = r.json()
    return d, next((s for s in d["sessions"] if s["session"] == sid), None)


class TestBeacon:
    def test_good_batch_204_and_stored(self):
        body = {"session": SID, "surface": "web", "channel": "preview", "build": "1.0.0",
                "device": {"model": "TEST phone", "os": "web", "memory_gb": 4, "cores": 8, "width": 390},
                "start": {"kind": "cold", "ms": 3000}, "taps": [40, 60, 16], "opens": [500, 800],
                "frames": {"total": 100, "janky": 10, "scroll_fps": [55, 50]}, "longest": 200, "api": [80, 120],
                "user_id": "u1", "guest_id": "g1", "name": "X", "phone": "999", "email": "a@b.c"}
        r = _post(body)
        assert r.status_code == 204
        d, s = _find(SID)
        assert s is not None
        assert s["surface"] == "web" and s["channel"] == "preview" and s["batches"] == 1
        for k in ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]:
            assert k in s["metrics"] and k in s["scores"]
        assert s["metrics"]["S1"] == 3000 and s["metrics"]["S5"] == 50 and s["metrics"]["S7"] == 10.0
        assert s["metrics"]["S2"] is None
        assert isinstance(s["speed_score"], int)
        assert d["count"] == len(d["sessions"])
        flat = str(s)
        for bad in ["u1", "g1", "999", "a@b.c", "user_id", "guest_id", "email"]:
            assert bad not in flat

    def test_no_user_keys_in_db(self):
        from pymongo import MongoClient
        load_dotenv('/app/backend/.env')
        db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        doc = db["perf_beacons"].find_one({"session": SID}, {"_id": 0})
        assert doc is not None
        assert set(doc.keys()) <= {"session", "surface", "channel", "build", "device", "start", "taps", "opens", "frames", "longest", "api", "at", "screens"}  # P133b: per-screen rows (route segment + timings only)

    @pytest.mark.parametrize("raw,ct", [
        (b"not json", "application/json"), (b"[1,2,3]", "application/json"), (b"null", "application/json"),
        (b"{}", "application/json"), (b'{"session": null}', "application/json"),
        (b'{"session": {"a":1}}', "application/json"), (b"x" * 40000, "application/json"),
        (b'{"session":"TEST_bad","start":"str","frames":[1],"taps":"no","device":5}', "text/plain"),
        (b"", "application/json"),
    ])
    def test_bad_bodies_silent_204(self, raw, ct):
        r = _post(None, raw=raw, ct=ct)
        assert r.status_code == 204

    def test_text_plain_blob_accepted(self):
        # sendBeacon with a Blob may arrive with any content-type; it must still be stored
        sid = SID + "b"
        r = _post(None, raw=('{"session":"%s","taps":[20]}' % sid).encode(), ct="text/plain")
        assert r.status_code == 204
        _, s = _find(sid)
        assert s is not None and s["metrics"]["S3"] == 20


def test_openapi_200():
    r = requests.get(f"{BASE_URL}/api/openapi.json", timeout=20)
    assert r.status_code == 200 and "paths" in r.json()


@pytest.fixture(scope="module", autouse=True)
def cleanup():
    yield
    try:
        from pymongo import MongoClient
        load_dotenv('/app/backend/.env')
        db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        db["perf_beacons"].delete_many({"session": {"$in": [SID, SID + "b", "TEST_bad"]}})
    except Exception:
        pass
