"""Phase 71 retest (iteration_80): client_ip via the PUBLIC preview URL (real IP, spoofing), guest cap 429 (never another
guest's id), offline RF pay cap (3/day, no diamonds, played_at bounds), online honest round still pays.
Cleans up by exact id / exact key."""
import os
import random
import string
import time
import uuid
from datetime import datetime, timedelta, timezone

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/mobile/.env')
load_dotenv('/app/backend/.env')
PUB = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api'
LOC = 'http://localhost:8001/api'
TAG = ''.join(random.choices(string.digits, k=6))
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
CREATED = {"guests": [], "limit_keys": [], "sessions": [], "offline_pay": []}
MYIP = requests.get("https://api.ipify.org", timeout=20).text.strip()
LB = "34.111.104.211"


@pytest.fixture(scope="session", autouse=True)
def cleanup():
    before = DB["auth_limits"].find_one({"key": f"guest_ip:{MYIP}"})
    yield
    for g in CREATED["guests"]:
        DB["guests"].delete_one({"guest_id": g})
        for c in ("rf_day_stats", "rf_profiles", "rf_week_stats", "rf_awards"):
            DB[c].delete_many({"uid": f"g:{g}"})
            DB[c].delete_many({"_id": {"$regex": f"^g:{g}"}})
        DB["rf_offline_pay"].delete_many({"uid": f"g:{g}"})
    for s in CREATED["sessions"]:
        DB["rf_sessions"].delete_one({"id": s})
    for k in CREATED["limit_keys"]:
        DB["auth_limits"].delete_one({"key": k})


def gid(n):
    g = f"TEST_p71r_{TAG}_{n}_{uuid.uuid4().hex[:6]}"
    CREATED["guests"].append(g)
    return g


def registered(n):
    """P116 triage (stale): since root 20 Dec an unregistered or over-cap guest is never paid offline, so the offline-pay tests
    register their guest first, from a fresh test address whose 5-a-day budget is untouched."""
    g, ip = gid(n), f"10.{uuid.uuid4().int % 200 + 20}.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}"
    requests.post(f"{LOC}/guest", json={"guest_id": g}, headers={"X-Forwarded-For": ip}, timeout=30)
    CREATED["limit_keys"].append(f"guest_ip:{ip}")
    NET[g] = ip  # ... and plays from that address, so the 6-a-network offline cap counts only this test's rounds
    return g


NET: dict = {}


# ---------- FIX 1 + FIX 2: client_ip through the public URL, guest cap ----------
@pytest.mark.skip(reason="P116 triage (stale): superseded by root 20 Dec - past the cap a guest gets 200 + limited/over_cap, never 429; "
                         "covered by test_phase71_security.py (the guest-cap test at its line ~120)")
class TestGuestCapPublic:
    def test_01_real_ip_used_and_cap(self):
        """Fill my real IP's bucket to 5 through the public URL, then the next new id is 429 without any guest_id."""
        key = f"guest_ip:{MYIP}"
        CREATED["limit_keys"] += [key, "guest_ip:1.2.3.4", "guest_ip:9.9.9.9"]
        lb0 = (DB["auth_limits"].find_one({"key": f"guest_ip:{LB}"}) or {}).get("count")
        codes = []
        for i in range(8):
            g = gid(f"c{i}")
            r = requests.post(f"{PUB}/guest", json={"guest_id": g}, timeout=30)
            codes.append((r.status_code, r.json()))
            d = DB["auth_limits"].find_one({"key": key})
            if d and d["count"] >= 5 and r.status_code == 429:
                break
        print("codes", [c for c, _ in codes])
        st, body = codes[-1]
        assert st == 429, codes
        assert "Too many new guests from this network today" in body["detail"]
        assert "guest_id" not in body and not body.get("reused")
        # stored ip for the created ones is my real egress IP, not the LB
        ok = [g for g, (s, _) in zip(CREATED["guests"][-len(codes):], codes) if s == 200]
        assert ok, "no guest created"
        assert DB["guests"].find_one({"guest_id": ok[0]})["ip"] == MYIP
        assert (DB["auth_limits"].find_one({"key": f"guest_ip:{LB}"}) or {}).get("count") == lb0
        # refused id not stored
        assert DB["guests"].find_one({"guest_id": CREATED["guests"][-1]}) is None
        TestGuestCapPublic.known = ok[0]

    def test_02_known_guest_still_200(self):
        r = requests.post(f"{PUB}/guest", json={"guest_id": self.known}, timeout=30)
        assert r.status_code == 200 and r.json()["ok"] and not r.json().get("guest_id"), r.text

    def test_03_spoofed_leftmost_xff_same_bucket(self):
        g = gid("spoof")
        r = requests.post(f"{PUB}/guest", json={"guest_id": g}, headers={"X-Forwarded-For": "9.9.9.9"}, timeout=30)
        assert r.status_code == 429, r.text
        assert DB["auth_limits"].find_one({"key": "guest_ip:9.9.9.9"}) is None

    def test_04_spoofed_x_real_ip(self):
        """client_ip trusts X-Real-IP first: does the ingress pass a client-sent one through?"""
        g = gid("xreal")
        r = requests.post(f"{PUB}/guest", json={"guest_id": g}, headers={"X-Real-IP": "1.2.3.4"}, timeout=30)
        print("x-real-ip spoof ->", r.status_code)
        assert r.status_code == 429, f"X-Real-IP spoof bypassed the cap: {r.status_code} {r.text}"

    def test_05_other_ip_unaffected(self):
        oip = f"10.181.{int(TAG[:3]) % 250}.{int(TAG[3:]) % 250}"
        CREATED["limit_keys"].append(f"guest_ip:{oip}")
        g = gid("other")
        r = requests.post(f"{LOC}/guest", json={"guest_id": g}, headers={"X-Forwarded-For": oip}, timeout=30)
        assert r.status_code == 200, r.text
        assert DB["guests"].find_one({"guest_id": g})["ip"] == oip



def test_06_index():  # P116: still valid, so it lives outside the superseded (skipped) class
    names = [i["name"] for i in DB["guests"].list_indexes()]
    assert "guest_ip_recent" in names, names


# ---------- client_ip unit ----------
class TestClientIpUnit:
    def _ip(self, xff=None, real=None):
        import sys
        sys.path.insert(0, "/app/backend")
        from features.accounts.router import client_ip

        class R:
            pass
        r = R()
        h = {}
        if xff is not None:
            h["x-forwarded-for"] = xff
        if real:
            h["x-real-ip"] = real
        r.headers = h
        r.client = type("C", (), {"host": "127.0.0.1"})()
        return client_ip(r)

    def test_cases(self):
        assert self._ip("5.6.7.8") == "5.6.7.8"
        assert self._ip(f"34.16.56.64, {LB}") == "34.16.56.64"
        assert self._ip(f"9.9.9.9, 34.16.56.64, {LB}") == "34.16.56.64"
        assert self._ip(f"9.9.9.9, 34.16.56.64, 162.158.1.1, 10.0.0.5, {LB}") == "34.16.56.64"
        assert self._ip(None) == "127.0.0.1"


# ---------- FIX 3: offline RF pay ----------
def _bank():
    return requests.get(f"{LOC}/rf/bank/part", params={"exam": "JEE", "subject": "Physics"}, timeout=30).json()["cards"]


def _offline(g, cards, n, played_at="now"):
    body = {"request_id": f"p71r{TAG}{n}{uuid.uuid4().hex[:4]}", "exam": "JEE", "card_ids": [c["id"] for c in cards],
            "results": [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 600} for c in cards]}
    if played_at == "now":
        body["played_at"] = datetime.now(timezone.utc).isoformat()
    elif played_at is not None:
        body["played_at"] = played_at
    r = requests.post(f"{LOC}/rf/sessions/offline", json=body, headers={"X-Guest-Id": g, "X-Forwarded-For": NET.get(g, "10.182.0.1")}, timeout=30)
    assert r.status_code == 200, r.text
    d = r.json()
    CREATED["sessions"].append(d["id"])
    return d


class TestOfflinePay:
    def test_daily_cap(self):
        g = registered("off")
        cards = _bank()
        xps, dia = [], []
        for i in range(5):
            d = _offline(g, cards[i * 10:(i + 1) * 10], i)
            rw = d.get("reward") or {}
            xps.append(rw.get("xp", 0))
            dia.append(rw.get("diamonds") or rw.get("gems"))
            s = DB["rf_sessions"].find_one({"id": d["id"]})
            if i >= 3:
                assert s.get("unpaid") == "daily_cap", s.get("unpaid")
                assert d["summary"]["correct"] == 10  # still scored + saved
            else:
                assert not s.get("unpaid")
        print("offline xp", xps, "diamonds", dia)
        assert all(x > 0 for x in xps[:3]) and all(x == 0 for x in xps[3:]), xps
        prof = DB["rf_profiles"].find_one({"uid": f"g:{g}"}) or DB["rf_profiles"].find_one({"_id": f"g:{g}"}) or {}
        assert not any((prof.get("diamonds") or {}).values()), prof.get("diamonds")

    def test_played_at_future_and_old(self):
        g = registered("pat")
        cards = _bank()
        fut = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
        old = (datetime.now(timezone.utc) - timedelta(days=8)).isoformat()
        for n, p in (("f", fut), ("o", old)):
            d = _offline(g, cards[:10], n, p)
            assert (d.get("reward") or {}).get("xp", 0) == 0, d.get("reward")
            assert DB["rf_sessions"].find_one({"id": d["id"]}).get("unpaid") == "played_at"
        # within 5 min in the future still pays
        d = _offline(g, cards[10:20], "ok", (datetime.now(timezone.utc) + timedelta(minutes=2)).isoformat())
        assert (d.get("reward") or {}).get("xp", 0) > 0

    def test_idempotent_same_request(self):
        g = registered("idem")
        cards = _bank()[:10]
        body = {"request_id": f"p71ridem{TAG}", "exam": "JEE", "card_ids": [c["id"] for c in cards], "played_at": datetime.now(timezone.utc).isoformat(),
                "results": [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 3000} for c in cards]}
        r1 = requests.post(f"{LOC}/rf/sessions/offline", json=body, headers={"X-Guest-Id": g, "X-Forwarded-For": NET[g]}, timeout=30).json()
        r2 = requests.post(f"{LOC}/rf/sessions/offline", json=body, headers={"X-Guest-Id": g, "X-Forwarded-For": NET[g]}, timeout=30).json()
        CREATED["sessions"].append(r1["id"])
        assert r1["id"] == r2["id"]
        assert DB["rf_offline_pay"].find_one({"uid": f"g:{g}"})["n"] == 1


class TestOnlineStillPays:
    def test_honest(self):
        g = gid("on")
        h = {"X-Guest-Id": g, "X-Forwarded-For": "10.183.0.1"}
        CREATED["limit_keys"].append("guest_ip:10.183.0.1")
        r = requests.post(f"{LOC}/rf/sessions", json={"exam": "JEE", "count": 30, "picks": [{"subject": "Physics"}], "request_id": f"p71ron{TAG}x"}, headers=h, timeout=30)
        s = r.json()
        CREATED["sessions"].append(s["id"])
        time.sleep(6)
        res = [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 2500} for c in s["cards"][:10]]
        d = requests.post(f"{LOC}/rf/sessions/{s['id']}/complete", json={"results": res}, headers=h, timeout=30).json()
        assert d["summary"]["correct"] == 10 and d["reward"]["xp"] > 0, d.get("reward")
        assert not DB["rf_sessions"].find_one({"id": s["id"]}).get("unpaid")
