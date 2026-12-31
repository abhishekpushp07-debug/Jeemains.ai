"""P117 REQ-11709 / JRN (deletion sweep): a signed-in student plays the way the app does (Rapid Fire sprint, Match round, a gang,
a cup, a duel invite, dream college), deletes the account, and then EVERY collection outside the content/aggregate list is
searched for any of the student's ids (account uid, merged guest uid, guest id, Match player ids) in the owner fields and the
nested seat/player/member fields. Nothing personal may remain; shared records may keep an opaque seat id only."""
import os
import sys
import time
import uuid

import httpx
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(__file__))
from phones import free_phone  # noqa: E402
from core.config import DB_NAME, MONGO_URL  # noqa: E402
from features.accounts.purge import SKIP  # noqa: E402

API = "http://localhost:8001/api"
CH = "jee-phy-11-laws-of-motion"
NESTED = ("uid", "user_id", "account_id", "player_id", "fid", "bid", "guest_id", "owner", "owner_uid", "creator", "host", "by",
          "players.uid", "seats.uid", "members.uid", "members", "uids", "pids.uid")


def test_deleted_student_leaves_nothing_personal_anywhere():
    db = MongoClient(MONGO_URL)[DB_NAME]
    phone, gid = free_phone(), "t117del" + uuid.uuid4().hex[:10]
    # iteration_151: a name unique to this run. With the fixed "Del Sweep", the sweep below also matched the live (never
    # deleted) account of an earlier run that stopped before its delete step, and reported that account's own profile.
    name = "Del Sweep " + "".join(chr(97 + b % 26) for b in uuid.uuid4().bytes[:5])
    c = httpx.Client(base_url=API, timeout=30, headers={"X-Real-IP": f"203.1.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}"})
    g = {"X-Guest-Id": gid}
    assert c.post("/match/v1/sessions", headers=g, json={"chapter_id": CH, "level": 1, "rules_version": "2.0.0"}).status_code == 201  # guest-era play
    r = c.post("/account/create", json={"name": name, "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": gid})
    assert r.status_code == 201, r.text
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    aid = db.accounts.find_one({"phone": phone, "deleted_at": None})["_id"]
    made = {
        "rf": c.post("/rf/sessions", headers=h, json={"exam": "JEE", "picks": [{"subject": "Physics"}], "count": 30, "request_id": uuid.uuid4().hex}).status_code,
        "match": c.post("/match/v1/sessions", headers=h, json={"chapter_id": CH, "level": 1, "rules_version": "2.0.0"}).status_code,
        "gang": c.post("/rf/gangs", headers=h, json={"name": "Sweep " + uuid.uuid4().hex[:5], "emblem": "lion", "kind": "gang", "pids": []}).status_code,
        "cup": c.post("/match/v1/cups", headers=h, json={"chapter_ids": [CH], "level": 1, "kind": "private", "size": 4}).status_code,
        "duel": c.post("/rf/duels", headers=h, json={"exam": "JEE", "picks": [{"subject": "Physics"}], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).status_code,
        "dream": c.put("/colleges/dream/me", headers=h, json={"college_id": "iit-bhu-varanasi", "at": int(time.time() * 1000)}).status_code,
    }
    assert all(s in (200, 201) for s in made.values()), made
    from features.accounts.router import PURGE_ID_HOOKS
    uids = [f"a:{aid}", f"g:{gid}"]
    ids = uids + [hk(u) for hk in PURGE_ID_HOOKS for u in uids] + [gid, str(aid), aid, phone, name]
    assert c.post("/account/delete", headers=h, json={"pin": "5172", "confirm": "DELETE"}).status_code == 200
    left = {}
    for name in db.list_collection_names():
        if name in SKIP or name.startswith("system."):
            continue
        q = {"$or": [{f: {"$in": ids}} for f in NESTED] + [{"_id": {"$in": ids}}, {"_id": {"$regex": "^(" + "|".join(uids) + "):"}},
                                                         {"phone": phone}, {"name": name}]}
        n = db[name].count_documents(q, limit=5)
        if n:
            left[name] = n
    a = db.accounts.find_one({"_id": aid})
    assert a["deleted_at"] and not ({"phone", "name", "pin_hash", "code_hash"} & set(a)), a
    assert db.sessions.count_documents({"account_id": aid, "revoked_at": None}) == 0
    assert left == {}, f"personal rows left after deletion: {left}"
