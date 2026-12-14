"""Phase 23 (pocket A) backend checks: the Badla read, the lazy arena art, the art budget, the bundle checksums, and no
microphone permission. Run: cd /app/backend && python3 -m pytest tests/test_phase23.py -q"""
import hashlib
import json
import os
import time
import uuid
from pathlib import Path

import requests
from pymongo import MongoClient

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
BASE = "http://localhost:8001/api"
db = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
FRONT = Path("/app/frontend")


def _signin(phone, pin):
    r = requests.post(f"{BASE}/account/signin", json={"phone": phone, "pin": pin})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def _uid(phone):
    return "a:" + str(db["accounts"].find_one({"phone": phone, "is_test": True})["_id"])


def test_badla_guest_refused_and_shape():
    r = requests.get(f"{BASE}/rf/badla?exam=JEE", headers={"X-Guest-Id": "g-p23guest0001"})
    assert r.status_code == 200 and r.json()["items"] == []  # Phase 37a: guests have Badla too
    r = requests.get(f"{BASE}/rf/badla?exam=JEE", headers=_signin(T.phone(1), T.pin(1)))
    assert r.status_code == 200 and r.json()["max"] == 5 and isinstance(r.json()["items"], list)


def test_badla_counts_losses_in_a_row_and_clears_on_a_win():
    me, them = _uid(T.phone(1)), _uid(T.phone(2))
    made_friend = []
    for a, b in ((me, them), (them, me)):
        if not db["rf_friends"].find_one({"uid": a, "fid": b}):
            db["rf_friends"].insert_one({"uid": a, "fid": b, "ts": time.time()}); made_friend.append((a, b))
    ids = []

    def duel(winner, ts):
        d = {"id": f"p23test-{uuid.uuid4()}", "exam": "JEE", "label": "PCM Mixed", "status": "finished", "finished_ts": ts, "winner": winner,
             "picks": [{"subject": "Physics", "chapter": None}], "players": [{"uid": me}, {"uid": them}]}
        db["rf_duels"].insert_one(d); ids.append(d["id"]); return d["id"]
    try:
        now = time.time() + 10_000  # newer than any real match
        duel(them, now + 1); last = duel(them, now + 2)
        h = _signin(T.phone(1), T.pin(1))
        items = requests.get(f"{BASE}/rf/badla?exam=JEE", headers=h).json()["items"]
        mine = [i for i in items if i["match_id"] == last]
        assert mine and mine[0]["streak"] == 2 and mine[0]["left"] == 3 and mine[0]["label"] == "PCM Mixed"
        duel(me, now + 3)  # Badla taken
        items = requests.get(f"{BASE}/rf/badla?exam=JEE", headers=h).json()["items"]
        assert not [i for i in items if i["match_id"] in ids]
    finally:
        db["rf_duels"].delete_many({"id": {"$in": ids}})
        for a, b in made_friend:
            db["rf_friends"].delete_one({"uid": a, "fid": b})


def test_big_arena_scenes_are_lazy_and_cached():
    for name in ("bg_colosseum", "battleground", "daily_trophy", "th_stadium"):
        r = requests.get(f"{BASE}/rf/art/arena/{name}.webp")
        assert r.status_code == 200 and r.headers["content-type"] == "image/webp" and "max-age" in r.headers.get("cache-control", "")
        assert not (FRONT / "assets/arena" / f"{name}.webp").exists()
    assert requests.get(f"{BASE}/rf/art/arena/..%2Fserver.py").status_code in (400, 404)


def test_bundled_rapid_fire_art_within_budget():
    kb = sum(f.stat().st_size for d in ("assets/arena", "assets/avatars") for f in (FRONT / d).glob("*.webp"))
    kb += sum((FRONT / "assets/images" / n).stat().st_size for n in ("pcm-tile.webp", "pcb-tile.webp"))
    assert kb / 1024 <= 1800, kb / 1024
    assert not (FRONT / "assets/avatars/av_panda.webp").exists() and not (FRONT / "assets/avatars/av_einstein.webp").exists()


def test_bundle_checksums_match_files():
    files = json.load(open("/app/backend/data/bundle/files.json"))
    bad = [p for p, h in files.items() if hashlib.sha256(Path("/app/backend", p).read_bytes()).hexdigest() != h]
    assert not bad and len(files) >= 100


def test_no_microphone_permission():
    app = json.load(open(FRONT / "app.json"))["expo"]
    assert ["expo-audio", {"microphonePermission": False}] in app["plugins"]
    assert "android.permission.RECORD_AUDIO" in app["android"]["blockedPermissions"]
    assert "NSMicrophoneUsageDescription" not in app["ios"].get("infoPlist", {})


def test_openapi_lists_badla():
    assert "/api/rf/badla" in requests.get(f"{BASE}/openapi.json").json()["paths"]
