"""T1 iteration 179: account deletion with the website's one-step door (account_deletion.py) and the relay key
(jl_transport.relay_headers). In-process, SCRATCH database (<DB_NAME>_deletion_selftest), the website stood in at
canonical_request level, so the REAL sign_in / website_delete / end_session code runs. No real account is touched."""
import asyncio
import json
import logging
import time
import uuid

import pytest
from multidict import CIMultiDict

from tests.test_account_deletion import scratch  # noqa: F401  (also loads .env)
import account_deletion  # noqa: E402
import jl_transport  # noqa: E402
import review_accounts  # noqa: E402
from jl_transport import Upstream  # noqa: E402

PIN = "8642"


def run(coro):
    return asyncio.run(coro)


class Site:
    """Stands in for the website: auth/phone signs in, me/account/delete answers `door`, auth/logout is recorded."""
    def __init__(self, uid):
        self.uid, self.door, self.calls = uid, (404, {}), []

    async def __call__(self, client, method, url, *, path, params, body, headers):
        self.calls.append((path, body, dict(headers or {})))
        if path == "auth/phone":
            return Upstream(200, CIMultiDict([("set-cookie", "jl_session=abc123; Path=/; HttpOnly")]),
                            json.dumps({"data": {"id": self.uid, "name": "TEST T1", "phone": "+916000000000"}, "error": None, "meta": {"api_version": "1"}}).encode())
        if path == account_deletion.WEBSITE_DOOR:
            if isinstance(self.door, Exception):
                raise self.door
            status, data = self.door
            return Upstream(status, CIMultiDict({"retry-after": "900"}), json.dumps({"data": data, "error": {"message": "site says no"} if status >= 400 else None, "meta": {"api_version": "1"}}).encode())
        return Upstream(200, CIMultiDict(), b"{}")  # auth/logout

    def paths(self):
        return [c[0] for c in self.calls]


@pytest.fixture
def site(monkeypatch):
    holder = {}

    def make(uid):
        s = Site(uid)
        monkeypatch.setattr(account_deletion, "canonical_request", s)
        holder["s"] = s
        return s
    monkeypatch.setattr(account_deletion, "track_server", lambda *a, **k: None)  # never reach the real dashboard
    return make


async def ask(uid_door, site_factory, uid, phone):
    s = site_factory(uid)
    s.door = uid_door
    client, db, http = await scratch()
    await db.rf_profiles.insert_one({"uid": uid, "name": "TEST T1", "coins": 1})
    try:
        r = await http.post("/api/account/delete-request", json={"phone": phone, "pin": PIN, "confirm": "DELETE"})
        prof = await db.rf_profiles.count_documents({"uid": uid})
        reqs = await db.account_deletions.find({"uid": uid}, {"_id": 0}).to_list(10)
        return r, s, prof, reqs
    finally:
        await db.rf_profiles.delete_many({"uid": uid})
        await http.aclose()
        await client.close()


def _phone(k=0):
    return "6" + str(int(time.time() * 1000) + k)[-9:]


@pytest.mark.parametrize("status,code", [(409, 409), (403, 401), (429, 429)])
def test_refusal_erases_nothing_and_ends_session(site, status, code):
    uid = f"TEST-del-t1-{uuid.uuid4().hex[:8]}"
    r, s, prof, reqs = run(ask((status, None), site, uid, _phone(status)))
    assert r.status_code == code and "Nothing was deleted" in r.json()["detail"], r.text
    assert prof == 1 and reqs == []
    assert s.paths() == ["auth/phone", "me/account/delete", "auth/logout"]
    assert "jl_session=abc123" in s.calls[-1][2].get("Cookie", "")
    if status == 429:
        assert r.headers.get("retry-after") == "900"


@pytest.mark.parametrize("door,state,web", [((200, {"deleted": True, "purge_after": "2026-12-30"}), "owner_completed", "deleted"),
                                            ((404, None), "owner_pending", "pending"), ((405, None), "owner_pending", "pending"),
                                            ((500, None), "owner_pending", "pending"), ((200, {"deleted": False}), "owner_pending", "pending")])
def test_door_answers(site, door, state, web):
    uid = f"TEST-del-t1-{uuid.uuid4().hex[:8]}"
    r, s, prof, reqs = run(ask(door, site, uid, _phone(door[0])))
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["state"] == state and body["website_account"] == web and body["rapid_fire_erased"] is True
    assert prof == 0 and len(reqs) == 1 and s.paths()[-1] == "auth/logout"
    door_call = [c for c in s.calls if c[0] == "me/account/delete"][0]
    assert json.loads(door_call[1]) == {"pin": PIN} and "jl_session=abc123" in door_call[2]["Cookie"]


def test_door_transport_error_falls_back(site):
    uid = f"TEST-del-t1-{uuid.uuid4().hex[:8]}"
    r, s, prof, reqs = run(ask(asyncio.TimeoutError(), site, uid, _phone(7)))
    assert r.status_code == 200 and r.json()["state"] == "owner_pending" and s.paths()[-1] == "auth/logout"


def test_review_a_refused_and_b_c_never_call_door(site):
    ids = list(review_accounts.ACCOUNTS)
    a = [u for u in ids if "delete" in (review_accounts.ACCOUNTS[u].get("blocks") or [])]
    others = [u for u in ids if u not in a]
    assert a and others
    r, s, prof, reqs = run(ask((200, {"deleted": True}), site, a[0], _phone(11)))
    assert r.status_code == 403 and prof == 1 and reqs == [] and "me/account/delete" not in s.paths() and s.paths()[-1] == "auth/logout"

    async def clean(uid):
        client, db, http = await scratch()
        await db.account_deletions.delete_many({"uid": uid})  # only the scratch DB rows this test just made
        await http.aclose()
        await client.close()
    for k, uid in enumerate(others):
        try:
            r, s, prof, reqs = run(ask((200, {"deleted": True}), site, uid, _phone(20 + k)))
            assert r.status_code == 200 and r.json()["website_account"] == "pending", r.text
            assert "me/account/delete" not in s.paths() and s.paths()[-1] == "auth/logout"
        finally:
            run(clean(uid))


def test_pin_never_logged_or_stored(site, caplog):
    caplog.set_level(logging.DEBUG)
    uid = f"TEST-del-t1-{uuid.uuid4().hex[:8]}"
    r, s, prof, reqs = run(ask((500, None), site, uid, _phone(31)))
    assert r.status_code == 200
    assert PIN not in caplog.text and PIN not in json.dumps(reqs, default=str) and PIN not in r.text


def test_retry_after_owner_pending_then_website_deletes(site):
    """First request while the door is 404 (owner_pending), then the door opens: a retry closes it as owner_completed."""
    uid = f"TEST-del-t1-{uuid.uuid4().hex[:8]}"
    phone = _phone(41)
    r1, *_ = run(ask((404, None), site, uid, phone))
    r2, s, prof, reqs = run(ask((200, {"deleted": True}), site, uid, phone))
    assert r1.json()["state"] == "owner_pending"
    assert r2.status_code == 200 and r2.json()["request_id"] == r1.json()["request_id"] and r2.json()["state"] == "owner_completed"


def test_relay_headers_edges(monkeypatch):
    monkeypatch.delenv("APP_SERVER_KEY", raising=False)
    h = {"X-Forwarded-For": "1.2.3.4"}
    assert jl_transport.relay_headers(h) is h and jl_transport.relay_headers(None) is None
    monkeypatch.setenv("APP_SERVER_KEY", "x" * 23)
    assert jl_transport.relay_headers(h) == {"X-Forwarded-For": "1.2.3.4"}
    monkeypatch.setenv("APP_SERVER_KEY", "  " + "k" * 24 + "  ")
    out = jl_transport.relay_headers(h)
    assert out["X-JL-Relay"] == "k" * 24 and out["X-JeeLive-Student-IP"] == "1.2.3.4" and h == {"X-Forwarded-For": "1.2.3.4"}
    assert "X-JeeLive-Student-IP" not in jl_transport.relay_headers({"Accept": "a"})
    assert jl_transport.relay_headers(None) == {"X-JL-Relay": "k" * 24}
