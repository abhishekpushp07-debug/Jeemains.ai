# Iteration 177: LIVE checks for CEO student numbers (ceo_api /signups), app_students encryption, store review logins.
# SAFE: only TEST account A (9000004281) and review logins A/B/C with their CURRENT PINs. Never delete-request B/C.
# Opt-in only (it signs in on LIVE jeelive.ai and uses Forgot PIN tries, at most 5 per number per hour):
#   RUN_LIVE_REVIEW=1 python3 -m pytest tests/test_iter177_ceo_numbers_review_live.py -q -p no:cacheprovider
import base64
import os
import re
import time
import uuid
from datetime import datetime, timedelta, timezone

import pytest
import requests
from dotenv import dotenv_values
from pymongo import MongoClient

pytestmark = pytest.mark.skipif(os.environ.get("RUN_LIVE_REVIEW") != "1", reason="live review-login checks run only with RUN_LIVE_REVIEW=1")

FE = dotenv_values("/app/frontend/.env")
BASE_URL = (FE.get("EXPO_PUBLIC_BACKEND_URL") or FE.get("EXPO_BACKEND_URL")).rstrip("/")
API = BASE_URL + "/api"
TOKEN = os.environ.get("CEO_API_TOKEN") or dotenv_values("/app/backend/.env").get("CEO_API_TOKEN")
BE = dotenv_values("/app/backend/.env")
DB = MongoClient(BE["MONGO_URL"])[BE["DB_NAME"]]

DEMO = ("This is the review demo account. Its PIN cannot be changed and it cannot be deleted. "
        "To test account deletion, use the second login in the review notes.")
NO_RESET = "This is a review demo account, so its PIN cannot be reset. Use the PIN given in the review notes."
A_UID = "b4083660-c430-4dcd-bf99-9a069e2a82c0"
IST = timezone(timedelta(hours=5, minutes=30))


def mask(n):
    return ("*" * (len(n) - 2) + n[-2:]) if isinstance(n, str) and n else n


def ceo(path, token=None, **params):
    h = {"Authorization": f"Bearer {token if token is not None else TOKEN}"}
    return requests.get(f"{API}/ceo/{path}", headers=h, params=params, timeout=30)


def sign_in(phone, pin):
    sid = "t1-" + uuid.uuid4().hex
    t = time.time()
    r = requests.post(f"{API}/jl/auth/phone", headers={"X-JL-Sid": sid}, json={"phone": phone, "pin": pin}, timeout=30)
    return sid, r, time.time() - t


def err_text(r):
    try:
        b = r.json()
    except Exception:
        return r.text
    if isinstance(b.get("error"), dict):
        return b["error"].get("message")
    return b.get("detail")


# ---- BACKEND 1: CEO signups endpoints ----
class TestCeoSignups:
    def test_token_present(self):
        assert TOKEN, "CEO_API_TOKEN not available"

    def test_401_without_and_wrong_token(self):
        for p in ("signups", "signups/daily"):
            assert requests.get(f"{API}/ceo/{p}", timeout=30).status_code == 401
            assert ceo(p, token="wrong-token").status_code == 401

    def test_signups_default_excludes_test(self):
        r = ceo("signups")
        assert r.status_code == 200
        assert "no-store" in r.headers.get("Cache-Control", "")
        rows = r.json().get("items") or []
        print("default keys:", list(r.json().keys()), "rows:", len(rows))
        assert all(not (x.get("name") or "").startswith("TEST") for x in rows)
        assert all(not x.get("is_test") for x in rows)

    def test_signups_include_test_review_accounts(self):
        r = ceo("signups", include_test=1, limit=500)
        assert r.status_code == 200
        body = r.json()
        rows = body.get("items") or body.get("rows") or body.get("days") or []
        by_name = {x.get("name"): x for x in rows}
        for nm in ("TEST Review Demo", "TEST Apple Delete", "TEST Google Delete"):
            x = by_name.get(nm)
            assert x, f"{nm} missing"
            print(nm, {k: (mask(v) if k == "mobile" else v) for k, v in x.items()})
            assert x["is_test"] is True and x["app_created"] is True
            assert x["mobile_state"] == "kept" and x["number_verified"] is False
            assert re.fullmatch(r"\+?\d{8,15}", x["mobile"] or "")

    def test_since_future_and_bad(self):
        r = ceo("signups", since="2999-01-01", include_test=1)
        assert r.status_code == 200 and r.json().get("total") == 0, r.text[:200]
        assert ceo("signups", since="yesterday").status_code == 400

    def test_signups_daily(self):
        r = ceo("signups/daily", include_test=1)
        assert r.status_code == 200 and "no-store" in r.headers.get("Cache-Control", "")
        body = r.json()
        rows = body.get("rows") or body.get("days") or []
        print("daily keys:", list(body.keys()), "sample:", rows[-1:] if rows else rows)
        assert rows
        for k in ("first_seen", "app_created", "by_exam"):
            assert k in rows[-1], k


# ---- BACKEND 2: TEST account A sign-in + rf/access speed, app_students row encrypted ----
class TestNumbersRow:
    def test_signin_access_and_row(self):
        sid, r, dt = sign_in("9000004281", "4281")
        print("auth/phone", r.status_code, f"{dt:.2f}s")
        assert r.status_code == 200 and dt < 2
        t = time.time()
        a = requests.post(f"{API}/rf/access", headers={"X-JL-Sid": sid}, json={}, timeout=30)
        dt2 = time.time() - t
        print("rf/access", a.status_code, f"{dt2:.2f}s")
        assert a.status_code == 200 and dt2 < 2 and a.json().get("token")
        uid = a.json()["user_id"]
        time.sleep(2)
        rows = ceo("signups", include_test=1, limit=500).json()
        rows = rows.get("items") or []
        mine = [x for x in rows if x.get("uid") == uid]
        assert mine and mine[0]["name"] == "TEST Misfire QA", mine
        doc = DB.app_students.find_one({"uid": uid}, {"_id": 0})
        assert doc and doc.get("phone_kid") and doc.get("phone_mac")
        assert "9000004281" not in str(doc) and not re.fullmatch(r"\+?\d+", doc["phone"])
        assert len(base64.b64decode(doc["phone"])) > 12 + 16
        print("app_students keys:", sorted(doc.keys()))


# ---- BACKEND 3: store review logins refusals (one try each) ----
class TestReviewRefusals:
    def test_review_flow(self):
        sid, r, dt = sign_in("9000004291", "5205")
        print("A sign-in", r.status_code, f"{dt:.2f}s")
        assert r.status_code == 200
        # Change PIN (same PIN) through proxy
        p = requests.post(f"{API}/jl/auth/pin", headers={"X-JL-Sid": sid},
                          json={"phone": "9000004291", "new_pin": "5205", "confirm_pin": "5205"}, timeout=30)
        print("A change pin", p.status_code, p.json().get("error"))
        fails = []
        if not (p.status_code == 403 and p.json()["error"]["code"] == "review_account" and p.json()["error"]["message"] == DEMO):
            fails.append(("change_pin", p.status_code, p.text[:200]))
        # Forgot PIN, one try each, own current PIN
        results = {}
        for ph, pin, want in (("9000004291", "5205", DEMO), ("9000004292", "3121", NO_RESET), ("9000004293", "7419", NO_RESET)):
            f = requests.post(f"{API}/account/forgot-pin", json={"phone": ph, "new_pin": pin, "confirm_pin": pin}, timeout=30)
            results[mask(ph)] = (f.status_code, err_text(f))
            print("forgot", mask(ph), f.status_code, err_text(f))
            if not (f.status_code == 403 and err_text(f) == want):
                fails.append(("forgot", mask(ph), f.status_code, err_text(f)))
        # Delete for A
        a = requests.post(f"{API}/rf/access", headers={"X-JL-Sid": sid}, json={}, timeout=30)
        assert a.status_code == 200
        tok = a.json()["token"]
        d = requests.post(f"{API}/account/delete-request", headers={"Authorization": f"Bearer {tok}", "X-JL-Sid": sid},
                          json={"phone": "9000004291", "pin": "5205", "confirm": "DELETE"}, timeout=30)
        print("A delete", d.status_code, err_text(d))
        if not (d.status_code == 403 and err_text(d) == DEMO):
            fails.append(("delete", d.status_code, err_text(d)))
        _, r2, _ = sign_in("9000004291", "5205")
        n = DB.account_deletions.count_documents({"uid": A_UID})
        print("A sign-in after", r2.status_code, "account_deletions for A:", n)
        assert r2.status_code == 200 and n == 0
        assert not fails, fails
