"""Phase 71: PIN lock escalation (REQ-7101), guest cap (REQ-7102), RF integrity (REQ-7104), 413 body limit (REQ-7105),
legal pages (REQ-7106). Lock/guest tests go to localhost:8001 with unique X-Forwarded-For so real limits are untouched.
Public URL is used for the legal + 413 checks."""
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
CREATED = {"accounts": [], "guests": [], "limit_keys": [], "sessions": []}


def ip(n):
    return f"10.171.{int(TAG[:3]) % 250}.{n}"


def post(path, body, xff, base=LOC, **h):
    return requests.post(base + path, json=body, headers={"X-Forwarded-For": xff, **h}, timeout=30)


@pytest.fixture(scope="session", autouse=True)
def cleanup():
    yield
    for a in CREATED["accounts"]:
        DB["accounts"].delete_one({"_id": a})
        DB["sessions"].delete_many({"account_id": a})
    for g in CREATED["guests"]:
        DB["guests"].delete_one({"guest_id": g})
        for c in ("rf_day_stats", "rf_profiles", "rf_week_stats", "rf_awards"):  # reward rows of the test guests
            DB[c].delete_many({"uid": f"g:{g}"})
            DB[c].delete_many({"_id": {"$regex": f"^g:{g}"}})
    for k in CREATED["limit_keys"]:
        DB["auth_limits"].delete_one({"key": k})
    for s in CREATED["sessions"]:
        DB["rf_sessions"].delete_one({"id": s})


def expire_lock(phone):
    """Move the lock start back past its length (as the E1 self-check did)."""
    d = DB["auth_limits"].find_one({"key": f"pin:{phone}"})
    DB["auth_limits"].update_one({"key": f"pin:{phone}"}, {"$set": {"since": datetime.now(timezone.utc) - timedelta(seconds=d["lock_s"] + 5)}})


# ---------- REQ-7101 PIN lock escalation ----------
class TestPinLock:
    # P124 (root): the number used to be picked from the shared 60000002xx pool at collection time, so in the full run
    # test_p117_t1_public (which runs earlier and draws from the same pool) could take it first -> 409 / wrong-PIN cascade.
    # Now: this class's own wide range (6071xxxxxx, phones.free_phone), picked when the class first runs. Production limits unchanged.
    _phone = None

    @property
    def phone(self):
        if TestPinLock._phone is None:
            import sys
            sys.path.insert(0, os.path.dirname(__file__))
            from phones import free_phone  # as in test_phase109
            TestPinLock._phone = next(p for p in iter(lambda: free_phone("6071"), None) if not DB["auth_limits"].find_one({"key": f"pin:{p}"}))
        return TestPinLock._phone

    def test_01_create(self):
        r = post("/account/create", {"name": "Phase Tester", "phone": self.phone, "pin": "4826", "pin2": "4826", "exam": "JEE"}, ip(1))
        assert r.status_code == 201, r.text
        acc = DB["accounts"].find_one({"phone": self.phone, "deleted_at": None})
        DB["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"is_test": True}})
        CREATED["accounts"].append(acc["_id"])
        CREATED["limit_keys"] += [f"pin:{self.phone}"] + [f"ip:{ip(i)}" for i in range(1, 60)]

    def test_02_correct_pin_clears_count(self):
        for i in range(3):
            assert post("/account/signin", {"phone": self.phone, "pin": "1111"}, ip(10 + i)).status_code == 401
        assert post("/account/signin", {"phone": self.phone, "pin": "4826"}, ip(13)).status_code == 200
        assert DB["auth_limits"].find_one({"key": f"pin:{self.phone}"})["count"] == 0
        for i in range(4):  # 4 more wrong are still 401 (count was cleared)
            assert post("/account/signin", {"phone": self.phone, "pin": "1111"}, ip(14 + i)).status_code == 401

    def test_03_fifth_wrong_locks_15m(self):
        r = post("/account/signin", {"phone": self.phone, "pin": "1111"}, ip(18))
        assert r.status_code == 429, r.text
        ra = int(r.headers.get("Retry-After", 0))
        assert 890 <= ra <= 900, ra
        # correct PIN during lock is refused too
        r2 = post("/account/signin", {"phone": self.phone, "pin": "4826"}, ip(19))
        assert r2.status_code == 429

    def test_04_repeat_locks_double(self):
        seen = []
        for k in range(4):  # 2nd..5th lock: 30, 60, 120, 240 min
            expire_lock(self.phone)
            codes = [post("/account/signin", {"phone": self.phone, "pin": "1111"}, ip(20 + k * 5 + i)) for i in range(5)]
            assert [c.status_code for c in codes] == [401, 401, 401, 401, 429], [c.status_code for c in codes]
            seen.append(int(codes[-1].headers["Retry-After"]))
        print("escalated locks", seen)
        assert [round(s / 60) for s in seen] == [30, 60, 120, 240]

    def test_05_cap_24h(self):
        DB["auth_limits"].update_one({"key": f"pin:{self.phone}"}, {"$set": {"strikes": 12}})
        expire_lock(self.phone)
        codes = [post("/account/signin", {"phone": self.phone, "pin": "1111"}, ip(45 + i)) for i in range(5)]
        assert codes[-1].status_code == 429
        assert int(codes[-1].headers["Retry-After"]) == 86400

    def test_06_after_expiry_correct_pin_signs_in(self):
        expire_lock(self.phone)
        r = post("/account/signin", {"phone": self.phone, "pin": "4826"}, ip(51))
        assert r.status_code == 200 and r.json()["token"]
        d = DB["auth_limits"].find_one({"key": f"pin:{self.phone}"})
        assert d["count"] == 0 and "lock_s" not in d


# ---------- REQ-7102 guest cap ----------
class TestGuestCap:
    gip = f"10.172.{int(TAG[:3]) % 250}.{int(TAG[3:]) % 250}"

    def test_cap_and_reuse(self):
        CREATED["limit_keys"].append(f"guest_ip:{self.gip}")
        ids = [f"TEST_p71g_{TAG}_{i}_{uuid.uuid4().hex[:6]}" for i in range(7)]
        CREATED["guests"] += ids
        rs = [post("/guest", {"guest_id": g}, self.gip) for g in ids]
        # root (20 Dec): no 429 for a student - past the cap the guest is kept but marked over_cap (never paid offline)
        assert [r.status_code for r in rs] == [200] * 7, [r.status_code for r in rs]
        assert [r.json().get("limited") for r in rs] == [False] * 5 + [True] * 2, [r.json() for r in rs]
        assert all(not r.json().get("guest_id") and not r.json().get("reused") for r in rs), [r.json() for r in rs]  # never another's id
        assert DB["guests"].find_one({"guest_id": ids[5]})["over_cap"] is True
        assert DB["guests"].find_one({"guest_id": ids[0]})["over_cap"] is False
        # an already registered id is never counted / never swapped, and stays paid
        again = post("/guest", {"guest_id": ids[0]}, self.gip).json()
        assert again.get("ok") and not again.get("reused") and not again.get("guest_id") and not again.get("limited"), again
        assert DB["auth_limits"].find_one({"key": f"guest_ip:{self.gip}"})["count"] == 5
        # the over-cap guest's offline round is never paid (same as a made-up id)
        part = requests.get(f"{LOC}/rf/bank/part", params={"exam": "JEE", "subject": "Physics"}, timeout=30).json()
        cards = part["cards"][:10]
        body = {"request_id": f"p71oc{TAG}x", "exam": "JEE", "card_ids": [c["id"] for c in cards],
                "results": [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 2500} for c in cards]}
        r = post("/rf/sessions/offline", body, self.gip, **{"X-Guest-Id": ids[6]})
        assert r.status_code == 200, r.text
        CREATED["sessions"].append(r.json()["id"])
        assert DB["rf_sessions"].find_one({"id": r.json()["id"]}).get("unpaid") == "unregistered_guest"


# ---------- REQ-7104 RF integrity ----------
def _guest(n):
    g = f"TEST_p71rf_{TAG}_{n}_{uuid.uuid4().hex[:6]}"
    CREATED["guests"].append(g)
    post("/guest", {"guest_id": g}, ip(200 + n))
    return g


def _start(g, n):
    r = post("/rf/sessions", {"exam": "JEE", "count": 30, "picks": [{"subject": "Physics"}], "request_id": f"p71t{TAG}{n}x"}, ip(200 + n), **{"X-Guest-Id": g})
    assert r.status_code == 200, r.text
    s = r.json()
    CREATED["sessions"].append(s["id"])
    return s


def _complete(g, n, s, res):
    r = post(f"/rf/sessions/{s['id']}/complete", {"results": res}, ip(200 + n), **{"X-Guest-Id": g})
    assert r.status_code == 200, r.text
    return r.json()


class TestRapidIntegrity:
    def test_honest_round_scores(self):
        g = _guest(1)
        s = _start(g, 1)
        time.sleep(6)
        cards = s["cards"][:10]
        res = [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 2500} for c in cards[:7]]
        res += [{"card_id": c["id"], "outcome": "incorrect", "choice": (c["answer"] + 1) % 4, "ms": 3000} for c in cards[7:]]
        d = _complete(g, 1, s, res)
        assert d["summary"]["correct"] == 7 and d["summary"]["incorrect"] == 3, d["summary"]
        assert (d.get("reward") or {}).get("xp", 0) > 0, d.get("reward")
        assert not DB["rf_sessions"].find_one({"id": s["id"]}).get("flagged")
        print("honest reward", d.get("reward"))

    def test_too_fast_flags(self):
        g = _guest(2)
        s = _start(g, 2)
        time.sleep(6)
        cards = s["cards"][:10]
        res = [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 2500} for c in cards[:9]]
        res.append({"card_id": cards[9]["id"], "outcome": "correct", "choice": cards[9]["answer"], "ms": 300})
        d = _complete(g, 2, s, res)
        assert d["summary"]["correct"] == 9
        assert DB["rf_sessions"].find_one({"id": s["id"]}).get("flagged") is True
        assert (d.get("reward") or {}).get("xp", 0) == 0, d.get("reward")

    def test_wall_clock_flags(self):
        g = _guest(3)
        s = _start(g, 3)
        res = [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 2500} for c in s["cards"][:30]]
        d = _complete(g, 3, s, res)
        assert d["summary"]["correct"] == 0, d["summary"]
        assert (d.get("reward") or {}).get("xp", 0) == 0

    def test_forged_id_flags(self):
        g = _guest(4)
        s = _start(g, 4)
        time.sleep(3)
        res = [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 2500} for c in s["cards"][:3]]
        res.append({"card_id": "forged-card-x", "outcome": "correct", "choice": 1, "ms": 2500})
        d = _complete(g, 4, s, res)
        assert DB["rf_sessions"].find_one({"id": s["id"]}).get("flagged") is True
        assert (d.get("reward") or {}).get("xp", 0) == 0

    def test_offline_forged_perfect_round(self):
        """Offline path skips the wall-clock check; answers are public in /rf/bank/part -> instant perfect round."""
        g = _guest(5)
        part = requests.get(f"{LOC}/rf/bank/part", params={"exam": "JEE", "subject": "Physics"}, timeout=30).json()
        cards = part["cards"][:30]
        body = {"request_id": f"p71off{TAG}x", "exam": "JEE", "card_ids": [c["id"] for c in cards],
                "results": [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 600} for c in cards]}
        r = post("/rf/sessions/offline", body, ip(205), **{"X-Guest-Id": g})
        assert r.status_code == 200, r.text
        d = r.json()
        CREATED["sessions"].append(d["id"])
        print("offline forged:", d["summary"]["correct"], d.get("reward"))
        # iteration_80 (accepted design): offline rounds pay at most 3/day and never diamonds
        assert not any(((d.get("reward") or {}).get("diamonds") or {}).values()), d.get("reward")


# ---------- REQ-7105 body size ----------
class TestBodyLimit:
    def test_413_public(self):
        r = requests.post(f"{PUB}/guest", data=b'{"guest_id":"' + b"a" * (1024 * 1024 + 10) + b'"}',
                          headers={"Content-Type": "application/json"}, timeout=60)
        assert r.status_code == 413, r.status_code

    def test_under_limit_ok(self):
        r = requests.post(f"{LOC}/guest", data=b'{"guest_id":"x"}' + b" " * 2000, headers={"Content-Type": "application/json", "X-Forwarded-For": ip(240)}, timeout=30)
        assert r.status_code in (200, 400), r.status_code

    def test_chunked_body_no_length(self):
        def gen():
            yield b'{"guest_id":"'
            for _ in range(130):
                yield b"a" * 10000
            yield b'"}'
        r = requests.post(f"{LOC}/guest", data=gen(), headers={"Content-Type": "application/json", "X-Forwarded-For": ip(241)}, timeout=60)
        print("chunked 1.3MB ->", r.status_code)
        assert r.status_code in (413, 400, 422), r.status_code


# ---------- REQ-7106 legal ----------
class TestLegal:
    @pytest.mark.parametrize("doc", ["terms", "privacy", "delete-account"])
    def test_json(self, doc):
        r = requests.get(f"{PUB}/legal/{doc}", timeout=30)
        assert r.status_code == 200
        d = r.json()
        assert d["doc"] == doc and d["sections"] and d["title"] and not d.get("draft")  # P116 triage: P109 made the texts final (no "Draft" banner)
        assert d["url"] == f"/api/legal/{doc}.html"

    @pytest.mark.parametrize("doc", ["terms", "privacy", "delete-account"])
    def test_html(self, doc):
        r = requests.get(f"{PUB}/legal/{doc}.html", timeout=30)
        assert r.status_code == 200 and "text/html" in r.headers["content-type"]
        assert "Draft" not in r.text and "Updated " in r.text and "<h2>" in r.text  # P116 triage: final since P109

    def test_unknown_404(self):
        assert requests.get(f"{PUB}/legal/nope", timeout=30).status_code == 404
        assert requests.get(f"{PUB}/legal/nope.html", timeout=30).status_code == 404
