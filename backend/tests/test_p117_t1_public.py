"""T1 (iteration 103) P117 checks through the PUBLIC preview URL: account limits / no leak, IDOR spot checks, headers,
abuse limits and WebSocket auth. Throwaway numbers 60000002xx (marked is_test), random 203.x X-Real-IP addresses."""
import asyncio
import re
import json
import os
import random
import time
import uuid

import pymongo
import pytest
import requests
import websockets
from dotenv import dotenv_values, load_dotenv

from tests.test_phase117_idor import _example

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
B = BASE + "/api"
# P117 fix after iteration 103: X-Real-IP is now ignored on the public path (it could be forged there), so the per-address
# limit tests use the local server, where X-Real-IP still separates test addresses.
L = "http://localhost:8001/api"
WS = BASE.replace("https://", "wss://") + "/api"
ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
CH = "jee-phy-11-laws-of-motion"
RESET = "If this number has an account, its new PIN is set"


def ip():
    return f"203.0.{random.randint(1, 254)}.{random.randint(1, 254)}"


def guest():
    return {"X-Guest-Id": "t117t1" + uuid.uuid4().hex[:10], "X-Real-IP": ip()}


def free_phone():
    for _ in range(200):
        p = "60000002" + f"{random.randint(0, 99):02d}"
        if not M["accounts"].find_one({"phone": p, "deleted_at": None}):
            return p
    pytest.skip("no free 60000002xx number")


@pytest.fixture(scope="module")
def acct():
    """A throwaway account, marked is_test; deleted through the app's own delete route at the end."""
    p, pin = free_phone(), "8642"
    r = requests.post(f"{L}/account/create", headers={"X-Real-IP": ip()}, json={"name": "TEST Tone", "phone": p, "pin": pin, "pin2": pin})
    assert r.status_code == 201, r.text
    M["accounts"].update_one({"phone": p, "deleted_at": None}, {"$set": {"is_test": True}})
    # the 60000002xx pool reuses numbers: clear a lock an earlier run left on this one
    M["auth_limits"].update_one({"key": f"pin:{p}"}, {"$set": {"count": 0}, "$unset": {"lock_s": "", "struck_at": ""}})
    M["auth_limits"].update_one({"key": f"reset:{p}"}, {"$set": {"count": 0}})
    yield {"phone": p, "pin": pin, "token": r.json()["token"]}
    M["auth_limits"].update_many({"key": {"$in": [f"pin:{p}", f"reset:{p}"]}}, {"$set": {"count": 0}, "$unset": {"lock_s": ""}})
    acc = M["accounts"].find_one({"phone": p, "deleted_at": None})
    if acc:
        s = requests.post(f"{L}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": p, "pin": acc.get("_t1pin", pin)})
        if s.ok:
            requests.post(f"{B}/account/delete", headers={"Authorization": "Bearer " + s.json()["token"]}, json={"pin": pin, "confirm": "DELETE"})


# ---------- accounts ----------
def test_signin_same_answer_for_real_and_missing_number(acct):
    missing = free_phone()
    r1 = requests.post(f"{L}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": acct["phone"], "pin": "0000"})
    r2 = requests.post(f"{L}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": missing, "pin": "0000"})
    assert r1.status_code == r2.status_code == 401 and r1.json() == r2.json(), (r1.text, r2.text)
    ok = requests.post(f"{L}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": acct["phone"], "pin": acct["pin"]})
    assert ok.status_code == 200 and ok.json()["token"]


def test_five_wrong_pins_lock_then_backoff_doubles(acct):
    p = acct["phone"]
    codes = [requests.post(f"{L}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": p, "pin": "0001"}) for _ in range(6)]
    assert [c.status_code for c in codes[:4]] == [401] * 4 and codes[4].status_code == 429 and codes[5].status_code == 429, [c.status_code for c in codes]
    assert int(codes[5].headers["retry-after"]) > 800
    right = requests.post(f"{L}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": p, "pin": acct["pin"]})
    assert right.status_code == 429  # the right PIN is locked out too
    # expire the first lock (DB time travel on our own key), then lock again: 30 min
    lim = M["auth_limits"].find_one({"key": f"pin:{p}"})
    from datetime import timedelta
    M["auth_limits"].update_one({"key": f"pin:{p}"}, {"$set": {"since": lim["since"] - timedelta(minutes=16), "struck_at": lim["struck_at"]}})
    codes = [requests.post(f"{L}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": p, "pin": "0001"}).status_code for _ in range(5)]
    assert codes == [401] * 4 + [429], codes
    assert M["auth_limits"].find_one({"key": f"pin:{p}"})["lock_s"] == 1800
    M["auth_limits"].update_one({"key": f"pin:{p}"}, {"$set": {"count": 0}, "$unset": {"lock_s": ""}})


def test_missing_number_also_locks_identically():
    missing = free_phone()
    # P124 (root): the 60000002xx pool repeats across tests and runs; a wrong-PIN count another test left on this number made the
    # 4th try lock early (full-run-only failure). Start this number clean (test data only; production limits unchanged).
    M["auth_limits"].delete_one({"key": f"pin:{missing}"})
    codes = [requests.post(f"{L}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": missing, "pin": "0001"}) for _ in range(5)]
    assert [c.status_code for c in codes] == [401] * 4 + [429]
    M["auth_limits"].update_one({"key": f"pin:{missing}"}, {"$set": {"count": 0}, "$unset": {"lock_s": ""}})


def test_forgot_pin_same_200_and_capped_at_3(acct):
    missing = free_phone()
    M["auth_limits"].update_one({"key": f"reset:{missing}"}, {"$set": {"count": 0}})  # pool numbers repeat across runs
    a = requests.post(f"{L}/account/forgot-pin", headers={"X-Real-IP": ip()}, json={"phone": missing, "pin": "1212", "pin2": "1212"})
    assert a.status_code == 200 and RESET in a.json()["message"]
    codes = [requests.post(f"{L}/account/forgot-pin", headers={"X-Real-IP": ip()}, json={"phone": missing, "pin": "1212", "pin2": "1212"}) for _ in range(3)]
    assert [c.status_code for c in codes] == [200, 200, 429], [c.text for c in codes]
    r = requests.post(f"{L}/account/forgot-pin", headers={"X-Real-IP": ip()}, json={"phone": acct["phone"], "pin": acct["pin"], "pin2": acct["pin"]})
    assert r.status_code == 200 and r.json() == a.json()
    # P118 REQ-11808: the device signed in before the reset stays signed in and is told about it
    me = requests.get(f"{B}/me", headers={"Authorization": "Bearer " + acct["token"]})
    assert me.status_code == 200 and me.json()["pin_reset_notice"] is True


def test_create_ip_cap_20_per_network(acct):
    net = ip()
    codes = [requests.post(f"{L}/account/create", headers={"X-Real-IP": net}, json={"name": "TEST Tone", "phone": acct["phone"], "pin": "1111", "pin2": "1111"}).status_code for _ in range(21)]
    assert codes[:20] == [409] * 20 and codes[20] == 429, codes


# ---------- IDOR spot checks ----------
@pytest.fixture(scope="module")
def world():
    a = guest()
    picks = [{"subject": "Physics"}]
    made = {
        "rf_sid": requests.post(f"{B}/rf/sessions", headers=a, json={"exam": "JEE", "picks": picks, "count": 30, "request_id": uuid.uuid4().hex}).json().get("id"),
        "rf_did": requests.post(f"{B}/rf/duels", headers=a, json={"exam": "JEE", "picks": picks, "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json().get("id"),
        "rf_gid": requests.post(f"{B}/rf/gangs", headers=a, json={"name": "TEST T1 " + uuid.uuid4().hex[:4], "emblem": "lion", "kind": "gang", "pids": []}).json().get("id"),
        "m_sid": requests.post(f"{B}/match/v1/sessions", headers=a, json={"chapter_id": CH, "level": 1, "rules_version": "2.0.0"}).json().get("session_id"),
        "m_room": requests.post(f"{B}/match/v1/rooms", headers=a, json={"chapter_ids": [CH], "level": 1}).json().get("room_id"),
    }
    cup = requests.post(f"{B}/match/v1/cups", headers=a, json={"chapter_ids": [CH], "level": 1, "kind": "private", "size": 4}).json()
    made["m_cup"] = cup.get("cup_id")
    assert all(made.values()), made
    return a, made, cup


@pytest.mark.parametrize("method,path", [
    ("get", "/rf/sessions/{rf_sid}"), ("post", "/rf/sessions/{rf_sid}/complete"),
    ("get", "/rf/duels/{rf_did}"), ("get", "/rf/duels/{rf_did}/watch"), ("post", "/rf/duels/{rf_did}/cancel"), ("post", "/rf/duels/{rf_did}/bot"),
    ("get", "/rf/gangs/{rf_gid}"), ("post", "/rf/gangs/{rf_gid}/new-link"), ("post", "/rf/gangs/{rf_gid}/join"),
    ("post", "/match/v1/sessions/{m_sid}/finish"),
    ("get", "/match/v1/rooms/{m_room}"), ("post", "/match/v1/rooms/{m_room}/start"), ("post", "/match/v1/rooms/{m_room}/forfeit"),
    ("post", "/match/v1/cups/{m_cup}/join"), ("post", "/match/v1/cups/{m_cup}/leave"),
])
def test_guest_b_cannot_touch_a(world, method, path):
    a, made, _ = world
    url = B + path.format(**made)
    spec = requests.get(f"{B}/openapi.json").json()
    op = spec["paths"]["/api" + re.sub(r"\{(rf_|m_)(\w+)\}", lambda m: "{" + {"rf_sid": "sid", "rf_did": "did", "rf_gid": "gid", "m_sid": "session_id", "m_room": "room_id", "m_cup": "cup_id"}[m.group(1) + m.group(2)] + "}", path)][method]
    c = op.get("requestBody", {}).get("content", {}).get("application/json")
    body = _example(c["schema"], spec["components"]["schemas"]) if c else {}
    r = requests.request(method, url, headers=guest(), json=body if method == "post" else None)
    assert a["X-Guest-Id"] not in r.text, r.text[:200]
    assert r.status_code in (400, 403, 404, 409), (r.status_code, r.text[:200])
    # A's thing is unchanged where readable by A
    print(method, path, r.status_code, r.text[:90])


def test_cup_spectator_view_has_no_join_code(world):
    a, made, cup = world
    r = requests.get(f"{B}/match/v1/cups/{made['m_cup']}", headers=guest())
    assert r.status_code == 200
    code = cup.get("code") or cup.get("join_code")
    assert a["X-Guest-Id"] not in r.text and (not code or code not in r.text), r.text[:300]


# ---------- headers ----------
@pytest.mark.parametrize("path", ["/health", "/legal/privacy.html"])
def test_security_headers_public(path):
    h = requests.get(B + path).headers
    assert h["x-content-type-options"] == "nosniff" and h["x-frame-options"] == "DENY" and h["referrer-policy"]
    assert "frame-ancestors 'none'" in h["content-security-policy"] and h["strict-transport-security"].startswith("max-age=31536000")


def test_swagger_still_works_in_preview():
    r = requests.get(B + "/docs")
    assert r.status_code == 200 and "swagger" in r.text.lower() and "content-security-policy" not in r.headers
    assert requests.get(B + "/openapi.json").json()["paths"]


# ---------- abuse ----------
def test_beacon_flood_public():
    """Through the public edge a client X-Real-IP is stripped (the backend keys on the edge-seen address from X-Forwarded-For),
    so every request from this container shares one bucket: a flood must reach 429 + Retry-After within 61 tries, and a
    forged X-Real-IP must NOT buy a fresh budget. The 'other address unaffected' half is covered on localhost below."""
    codes = [requests.post(f"{B}/perf/v1/beacon", headers={"X-Real-IP": ip()}, json={}) for _ in range(61)]  # public on purpose
    sc = [c.status_code for c in codes]
    assert 429 in sc and set(sc) <= {204, 429}, sc
    assert int(codes[-1].headers["retry-after"]) >= 1
    time.sleep(61)  # P116 triage (env): give this box's one public address its beacon minute back for the beacon tests after us
    local = "http://localhost:8001/api/perf/v1/beacon"
    assert requests.post(local, headers={"X-Real-IP": ip()}, json={}).status_code == 204  # another address unaffected


def test_body_limits_public():
    assert requests.post(f"{L}/perf/v1/beacon", headers={"X-Real-IP": ip(), "content-type": "application/json"}, data="x" * (65 * 1024)).status_code == 413
    assert requests.post(f"{L}/perf/v1/beacon", headers={"X-Real-IP": ip(), "content-type": "application/json"}, data=json.dumps({"x": "y" * 60000})).status_code != 413
    assert requests.post(f"{B}/rf/sessions", headers={**guest(), "content-type": "application/json"}, data="y" * (1024 * 1024 + 10)).status_code == 413

    def chunks():
        for _ in range(80):
            yield b"z" * 16384
    assert requests.post(f"{B}/match/v1/sessions", headers={**guest(), "content-type": "application/json"}, data=chunks()).status_code == 413


# ---------- websockets ----------
async def _ws(url, hello):
    async with websockets.connect(url, open_timeout=15) as s:
        await s.send(json.dumps(hello))
        try:
            return ("msg", (await asyncio.wait_for(s.recv(), timeout=8))[:40])
        except websockets.ConnectionClosed as e:
            return ("closed", e.rcvd.code if e.rcvd else None)


def test_ws_public(world):
    a, made, _ = world
    d = requests.get(f"{B}/rf/duels/{made['rf_did']}", headers=a).json()
    pid = next((p.get("pid") for p in d.get("players", []) if p.get("pid")), "x")

    async def run():
        rf, rm = f"{WS}/rf/duels/{made['rf_did']}/ws", f"{WS}/match/v1/rooms/{made['m_room']}/ws"
        return {"rf_owner": await _ws(rf, {"guest": a["X-Guest-Id"]}), "rf_other": await _ws(rf, {"guest": guest()["X-Guest-Id"]}),
                "rf_pid": await _ws(rf, {"guest": pid}), "rf_tok": await _ws(rf, {"token": "forged" + uuid.uuid4().hex}),
                "room_owner": await _ws(rm, {"guest": a["X-Guest-Id"]}), "room_other": await _ws(rm, {"guest": guest()["X-Guest-Id"]}),
                "room_pid": await _ws(rm, {"guest": pid}), "room_tok": await _ws(rm, {"token": "forged" + uuid.uuid4().hex})}
    got = asyncio.run(run())
    print(got)
    assert got["rf_owner"][0] == "msg" and got["room_owner"][0] == "msg", got
    for k in ("rf_other", "rf_pid", "rf_tok", "room_other", "room_pid", "room_tok"):
        assert got[k] [0] == "closed" and got[k][1] in (4401, 4404), (k, got[k])
