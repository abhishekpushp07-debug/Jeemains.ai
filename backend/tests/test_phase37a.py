"""Phase 37a: every feature works without signing in (REQ-861..879). Gates removed, guest handle and name safety,
account-only actions still gated, guest isolation, the guest → account merge for every new record type (run twice,
exactly once, conflicts keep the account's), and the shared social rate limits."""
import os
import sys
import uuid

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(__file__))
from phones import free_phone  # noqa: E402

B = "http://localhost:8001/api"
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
CH = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}


def guest() -> tuple[str, dict]:
    gid = "p37" + uuid.uuid4().hex[:14]
    return gid, {"X-Guest-Id": gid}


def code_of(h: dict) -> str:
    r = requests.get(f"{B}/rf/friends/code", headers=h)
    assert r.status_code == 200, r.text
    return r.json()["code"]


def befriend(a: dict, b: dict) -> None:
    r = requests.post(f"{B}/rf/friends", headers=a, json={"code": code_of(b)})
    assert r.status_code == 200, r.text


def pid_of(h: dict) -> str:
    return requests.get(f"{B}/rf/players/me", headers=h).json()["pid"]


def create_account(guest_id: str = "") -> tuple[dict, str]:
    for _ in range(5):
        phone = free_phone()
        r = requests.post(f"{B}/account/create", json={"name": "Tsf Merge", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": guest_id or None})
        if r.status_code != 409:
            break
    assert r.status_code in (200, 201), r.text
    acc = DB["accounts"].find_one({"phone": phone, "deleted_at": None})
    DB["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"is_test": True}})  # cleaned up by cleanup_tests
    return {"Authorization": "Bearer " + r.json()["token"]}, str(acc["_id"])


# ---------- gates removed ----------
def test_guest_friends_feed_badla_inbox_and_handle():
    _, a = guest()
    _, b = guest()
    for path in ("/rf/friends", "/rf/feed", "/rf/badla?exam=JEE", "/rf/inbox", "/rf/gangs"):
        assert requests.get(B + path, headers=a).status_code == 200, path
    befriend(a, b)
    names = [f["name"] for f in requests.get(f"{B}/rf/friends", headers=b).json()["items"]]
    assert len(names) == 1 and names[0].startswith("Guest · ") and len(names[0]) == len("Guest · ") + 4  # REQ-871
    prof = requests.get(f"{B}/rf/players/me", headers=a).json()
    assert prof.get("friend_code"), prof  # a guest has a Friend Code (B7)


def test_guest_display_name_uses_the_same_filter():
    _, a = guest()
    assert requests.post(f"{B}/rf/profile/name", headers=a, json={"name": "Chutiya"}).status_code == 400
    r = requests.post(f"{B}/rf/profile/name", headers=a, json={"name": "Asha Glass"})
    assert r.status_code == 200 and r.json()["name"] == "Asha Glass"
    _, b = guest()
    befriend(b, a)
    assert [f["name"] for f in requests.get(f"{B}/rf/friends", headers=b).json()["items"]] == ["Asha Glass"]


def test_guest_gangs_create_join_leave():
    _, a = guest()
    _, b = guest()
    befriend(a, b)
    r = requests.post(f"{B}/rf/gangs", headers=a, json={"name": "Glass Gang", "emblem": "lion"})
    assert r.status_code == 200, r.text
    gid = r.json()["id"] if "id" in r.json() else r.json()["gang"]["id"]
    code = requests.get(f"{B}/rf/gangs/{gid}", headers=a).json()["invite_code"]
    assert requests.post(f"{B}/rf/gangs/{gid}/join", headers=b, json={"code": code}).json() == {"ok": True}
    assert any(g["id"] == gid for g in requests.get(f"{B}/rf/gangs", headers=b).json()["items"])
    assert requests.post(f"{B}/rf/gangs/{gid}/leave", headers=b).status_code == 200


def test_guest_code_duel_room_and_friends_cup():
    _, a = guest()
    _, b = guest()
    befriend(a, b)
    d = requests.post(f"{B}/rf/duels", headers=a, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex})
    assert d.status_code == 200 and d.json().get("code"), d.text
    j = requests.post(f"{B}/rf/duels/join", headers=b, json={"code": d.json()["code"], "exam": "JEE"})
    assert j.status_code == 200 and j.json()["status"] == "ready", j.text
    room = requests.post(f"{B}/rf/challenges", headers=a, json={"exam": "JEE", "picks": [CH], "count": 30, "pids": [pid_of(b)]})
    assert room.status_code == 200, room.text
    cid = room.json()["id"]
    assert requests.post(f"{B}/rf/challenges/{cid}/accept", headers=b).status_code == 200
    cup = requests.post(f"{B}/rf/cups", headers=a, json={"kind": "private", "exam": "JEE", "picks": [CH], "size": 4, "invite_pids": [pid_of(b)]})
    assert cup.status_code != 401, cup.text


def test_account_only_actions_stay_gated():
    _, a = guest()
    assert requests.post(f"{B}/account/change-pin", headers=a, json={"current_pin": "1111", "pin": "2222", "pin2": "2222"}).status_code == 401


# ---------- isolation (REQ-879) ----------
def test_one_guest_cannot_read_another():
    _, a = guest()
    _, b = guest()
    _, c = guest()
    befriend(a, c)
    requests.put(f"{B}/profile/rank-details", headers=a, json={"jee": {"category": "OBC"}})
    assert requests.get(f"{B}/profile/rank-details", headers=b).json()["jee"] is None  # b never sees a's details
    assert requests.get(f"{B}/rf/friends", headers=b).json()["items"] == []  # b sees only its own (empty) list
    room = requests.post(f"{B}/rf/challenges", headers=a, json={"exam": "JEE", "picks": [CH], "count": 30, "pids": [pid_of(c)]}).json()
    assert requests.get(f"{B}/rf/challenges/{room['id']}", headers=b).status_code in (403, 404)
    assert requests.post(f"{B}/rf/challenges/{room['id']}/accept", headers=b).status_code in (403, 404)
    assert requests.get(f"{B}/rf/inbox", headers=b).json().get("items", []) == []


# ---------- merge (REQ-873/874), run twice ----------
@pytest.mark.parametrize("run", [1, 2])
def test_merge_every_new_record_type_exactly_once(run):
    gid, g = guest()
    _, friend = guest()
    befriend(g, friend)
    gang = requests.post(f"{B}/rf/gangs", headers=g, json={"name": f"Merge Gang {run}", "emblem": "lion"}).json()
    gang_id = gang.get("id") or gang["gang"]["id"]
    DB["rf_profiles"].update_one({"uid": f"g:{gid}"}, {"$set": {"coins": 70, "owned": ["frame-gold"], "equipped": {"frame": "frame-gold"},
                                                               "exam_stats": {"JEE": {"xp": 300, "wins": 2}}, "cups_won": 1}}, upsert=True)
    DB["rf_week_stats"].insert_one({"uid": f"g:{gid}", "week": "2026-W51", "xp": 120, "wins": 1})
    DB["rf_daily_plays"].insert_one({"exam": "JEE", "day": "2026-12-20", "uid": f"g:{gid}", "test": True, "status": "done", "correct": 7, "ms": 1000})
    h, aid = create_account(gid)
    a = f"a:{aid}"
    ap = DB["rf_profiles"].find_one({"uid": a})
    assert ap["coins"] >= 70 and "frame-gold" in ap["owned"] and ap["equipped"]["frame"] == "frame-gold"
    assert ap["exam_stats"]["JEE"]["xp"] >= 300 and ap["cups_won"] >= 1
    assert DB["rf_friends"].find_one({"uid": a, "fid": DB["rf_friends"].find_one({"fid": a})["uid"]})
    assert DB["rf_gangs"].find_one({"id": gang_id, "members.uid": a, "leader_uid": a})
    assert DB["rf_week_stats"].find_one({"uid": a, "week": "2026-W51"})["xp"] == 120
    assert DB["rf_daily_plays"].find_one({"uid": a, "day": "2026-12-20"})
    assert not DB["rf_friends"].find_one({"uid": f"g:{gid}"})
    before = DB["rf_profiles"].find_one({"uid": a})
    again = requests.post(f"{B}/account/merge", headers=h, json={"guest_id": gid, "exam": "JEE"}).json()
    assert again["merged"] is False  # exactly once: a retry adds nothing
    after = DB["rf_profiles"].find_one({"uid": a})
    assert after["coins"] == before["coins"] and after["exam_stats"] == before["exam_stats"] and after["owned"] == before["owned"]


def test_merge_conflict_keeps_the_account_gang():
    h, aid = create_account()
    mine = requests.post(f"{B}/rf/gangs", headers=h, json={"name": "Account Gang", "emblem": "lion"}).json()
    mine_id = mine.get("id") or mine["gang"]["id"]
    gid, g = guest()
    other = requests.post(f"{B}/rf/gangs", headers=g, json={"name": "Guest Gang", "emblem": "lion"}).json()
    other_id = other.get("id") or other["gang"]["id"]
    r = requests.post(f"{B}/account/merge", headers=h, json={"guest_id": gid, "exam": "JEE"})
    assert r.status_code == 200 and r.json()["merged"] is True
    assert DB["rf_gangs"].find_one({"id": mine_id, "members.uid": f"a:{aid}"})
    left = DB["rf_gangs"].find_one({"id": other_id})
    assert not any(m["uid"] in (f"a:{aid}", f"g:{gid}") for m in left["members"])


# ---------- safety (REQ-877) ----------
def test_social_actions_are_capped_per_player():
    gid, a = guest()
    own = code_of(a)
    codes = [requests.post(f"{B}/rf/friends", headers=a, json={"code": own}).status_code for _ in range(41)]
    assert codes[:40] == [400] * 40 and codes[40] == 429
    DB["auth_limits"].delete_one({"key": f"social:g:{gid}"})


def test_bulk_guests_from_one_ip_are_capped():
    ip = f"203.0.113.{uuid.uuid4().int % 250}"
    DB["auth_limits"].delete_one({"key": f"social_ip:{ip}"})
    got = []
    for _ in range(151):
        _, g = guest()
        g["X-Forwarded-For"] = ip
        got.append(requests.post(f"{B}/rf/friends", headers=g, json={"code": "ZZZZZZZZ"}).status_code)
    assert 429 not in got[:150] and got[150] == 429
    DB["auth_limits"].delete_one({"key": f"social_ip:{ip}"})
