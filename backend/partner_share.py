"""Shared students with the partner app (plan.md section 4): one phone + PIN works in both apps. Both directions are
switched off until the two sides pass the shared test cases (the owner's "Partner app" page, partner_panel.py).

In (the partner app asks JEELIVE): POST /api/partner/v1/students/verify, server to server with the partner's own
sharing key (Authorization: Bearer), a fresh X-Request-Id and a timestamp (a request id is taken once, a timestamp more
than 2 minutes off is refused, so a copied request cannot be played again). The PIN is checked by the jeelive.ai
website itself: this server signs in with a throwaway session and ends it at once. The answer is only "valid" yes or no,
plus the name, exam and class on a yes.

Out (JEELIVE asks the partner app): a sign-in here with a number the website does not know. The website answers an
unknown number and a wrong PIN alike (it never tells who has an account), so this server first asks the website, with
the relay key, whether the number has an account (GET app-relay/phone-status: the website team's step, see the book).
Only for a number with no account is the partner asked; on its yes the website's usual sign-up makes the account with
the same phone and PIN (sign-up channel "partner": X-JL-Channel), the name is set, and the student is in. A mistyped
PIN of a JEELIVE student never leaves this server.

Wrong PINs count on both sides: a verify that fails also counts toward JEELIVE's own sign-in limit (login_guard), and
5 wrong in 15 minutes for one number pause verifying it. The PIN is never stored, logged or shown; the log here keeps
counts only (no number). After the first sign-in the two accounts are independent (PIN, deletion, Rapid Fire)."""
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import time
import uuid
from datetime import datetime, timedelta, timezone

import httpx
from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

import account_deletion
import login_guard
from jl_transport import UpstreamError, canonical_request
from social import phone_hash

logger = logging.getLogger("jeelive")
API = os.environ["JEELIVE_API"].rstrip("/")
CONTRACT = "jeelive.partner.students.v1"
PHONE_RE = re.compile(r"^[6-9]\d{9}$")
PIN_RE = re.compile(r"^\d{4}$")
NAME_RE = re.compile(r"^[A-Za-z0-9 ]{2,20}$")  # what the website keeps as a display name
SKEW = 120  # seconds a request's timestamp may differ from this server's clock
LIMIT, WINDOW = 5, timedelta(minutes=15)
BUSY_WAIT = 10  # seconds: earlier checks of the same number are still out
PARTNER_TIMEOUT = 6
NO_STORE = {"Cache-Control": "no-store"}
JSON_HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}


def _now():
    return datetime.now(timezone.utc)


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def phone_of(value) -> str:
    digits = re.sub(r"\D", "", value) if isinstance(value, str) else ""
    digits = digits[2:] if len(digits) == 12 and digits.startswith("91") else digits
    return digits if PHONE_RE.match(digits) else ""


async def settings(db) -> dict:
    return await db.partner_settings.find_one({"_id": "share"}) or {"_id": "share", "inbound_on": False, "outbound_on": False}


async def note(db, direction: str, result: str):
    """Counts only (no number, no PIN): what the owner's page shows."""
    day = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
    await db.partner_share_days.update_one({"_id": f"{day}:{direction}"}, {"$inc": {result: 1}, "$set": {"day": day, "direction": direction}}, upsert=True)


def profile(user: dict) -> dict:
    name = user.get("display_name") or user.get("name") or ""
    level = user.get("class_level") if user.get("class_level") is not None else user.get("class")
    return {"name": name if isinstance(name, str) else "", "exam": user.get("exam") if isinstance(user.get("exam"), str) else None,
            "class": str(level) if level is not None else None}


class Verify(BaseModel):
    model_config = ConfigDict(extra="forbid")
    phone: str = Field(max_length=20)
    pin: str = Field(max_length=8)
    timestamp: int


def _left(oldest, now) -> int:
    return max(1, int((oldest.replace(tzinfo=timezone.utc) + WINDOW - now).total_seconds()) + 1)


async def paused_for(db, ph: str, lh: str, slot) -> int:
    """Seconds left of a wait for this number: 5 wrong verifies here, or JEELIVE's own sign-in limit reached; or a short
    wait while earlier checks of the same number are still out and could make it 5 (they go first, in order).
    `ph`: the number under JEELIVE's keyed phone hash; `lh`: as the sign-in guard keeps it; `slot`: this check's place."""
    now = _now()
    live = {"phone": ph, "at": {"$gte": now - WINDOW}, "cleared": {"$ne": True}}
    # One count, not two: a check that settles between two separate reads would be missed by both.
    # Every earlier place still in the count (wrong or still out) plus any later one already found wrong.
    ahead = await db.partner_share_fails.count_documents({**live, "$or": [{"_id": {"$lt": slot}}, {"pending": {"$ne": True}}]})
    if ahead >= LIMIT:
        wrong = await db.partner_share_fails.find({**live, "pending": {"$ne": True}}, {"_id": 0, "at": 1}).sort("at", 1).to_list(LIMIT)
        return _left(wrong[0]["at"], now) if len(wrong) >= LIMIT else BUSY_WAIT
    rows = await db.login_fails.find({"phone": lh, "at": {"$gte": now - WINDOW}}, {"_id": 0, "at": 1}).sort("at", 1).to_list(login_guard.PHONE_LIMIT)
    return _left(rows[0]["at"], now) if len(rows) >= login_guard.PHONE_LIMIT else 0


async def settle(db, ph: str, slot, outcome: str):
    """The place a verify took in the count: kept for a wrong PIN; a right PIN clears the number's count; else it never counted.
    Kept and marked, nothing is deleted."""
    now = _now()
    if outcome == "wrong":
        await db.partner_share_fails.update_one({"_id": slot}, {"$set": {"pending": False}})
    elif outcome == "right":
        await db.partner_share_fails.update_many({"phone": ph, "cleared": {"$ne": True}}, {"$set": {"cleared": True, "cleared_at": now}})
    else:
        await db.partner_share_fails.update_one({"_id": slot}, {"$set": {"pending": False, "cleared": True, "cleared_at": now, "void": True}})


def make_router(db, client):
    router = APIRouter(prefix="/partner/v1/students")

    @router.post("/verify")
    async def verify(data: Verify, request: Request, x_request_id: str = Header("", max_length=128)):
        s = await settings(db)
        if not s.get("inbound_on"):
            raise HTTPException(503, "Student sharing is switched off.", headers=NO_STORE)
        token = request.headers.get("authorization", "").removeprefix("Bearer ").strip()
        h = _hash(token) if 20 <= len(token) <= 200 else ""
        prev_ok = s.get("prev_inbound_key_sha256") and s.get("prev_until", 0) > time.time() and hmac.compare_digest(h, s["prev_inbound_key_sha256"])
        if not h or not (hmac.compare_digest(h, s.get("inbound_key_sha256") or "") or prev_ok):
            raise HTTPException(401, "Wrong or missing sharing key.", headers=NO_STORE)
        if not re.fullmatch(r"[A-Za-z0-9-]{8,128}", x_request_id or ""):
            raise HTTPException(400, "X-Request-Id is needed (a new one for every request).", headers=NO_STORE)
        if abs(time.time() - data.timestamp) > SKEW:
            raise HTTPException(400, "The timestamp is more than 2 minutes off.", headers=NO_STORE)
        try:  # each request id once: a copied request is not checked again
            await db.partner_share_nonces.insert_one({"_id": x_request_id, "at": _now()})
        except DuplicateKeyError:
            raise HTTPException(409, "This X-Request-Id was used already.", headers=NO_STORE)
        phone = phone_of(data.phone)
        if not phone or not PIN_RE.match(data.pin):
            await note(db, "in", "wrong")
            return JSONResponse({"contract_version": CONTRACT, "valid": False}, headers=NO_STORE)
        ph, lh = await phone_hash(db, phone), login_guard._hash(phone)
        # A place in the count is taken before the website is asked, so requests at the same moment cannot pass 5 together.
        slot = (await db.partner_share_fails.insert_one({"phone": ph, "at": _now(), "pending": True})).inserted_id
        outcome = "void"
        try:
            wait = await paused_for(db, ph, lh, slot)
            if wait:
                await note(db, "in", "paused")
                return JSONResponse({"contract_version": CONTRACT, "valid": False, "error": "too_many_tries", "retry_after_seconds": wait},
                                    status_code=429, headers={**NO_STORE, "Retry-After": str(wait)})
            try:
                r = await canonical_request(client(), "POST", f"{API}/auth/phone", path="auth/phone", params=None,
                                            body=json.dumps({"phone": phone, "pin": data.pin}).encode(), headers=dict(JSON_HEADERS))
            except UpstreamError:
                await note(db, "in", "error")
                raise HTTPException(503, "JEELIVE could not check right now. Please try again.", headers={**NO_STORE, "Retry-After": "10"})
            cookie = account_deletion.new_cookies(r.headers)
            try:
                if r.status_code in login_guard.WRONG:
                    outcome = "wrong"
                    await db.login_fails.insert_one({"phone": lh, "ip": "", "at": _now()})  # counts toward JEELIVE's own limit too
                    await note(db, "in", "wrong")
                    return JSONResponse({"contract_version": CONTRACT, "valid": False}, headers=NO_STORE)
                if r.status_code == 429:
                    await note(db, "in", "paused")
                    wait = r.headers.get("retry-after") or "900"
                    return JSONResponse({"contract_version": CONTRACT, "valid": False, "error": "too_many_tries", "retry_after_seconds": int(wait) if wait.isdigit() else 900},
                                        status_code=429, headers={**NO_STORE, "Retry-After": wait})
                if not r.is_success:
                    await note(db, "in", "error")
                    raise HTTPException(503, "JEELIVE could not check right now. Please try again.", headers={**NO_STORE, "Retry-After": "10"})
                uid = account_deletion.signed_in_uid(r)
                if not uid or await account_deletion.pending(db, uid):  # an account being deleted is not shared
                    await note(db, "in", "wrong")
                    return JSONResponse({"contract_version": CONTRACT, "valid": False}, headers=NO_STORE)
                outcome = "right"
                await note(db, "in", "valid")
                return JSONResponse({"contract_version": CONTRACT, "valid": True, "student": profile(account_deletion._unwrap(r.json()))}, headers=NO_STORE)
            finally:
                await account_deletion.end_session(client(), cookie)  # the throwaway session never stays open
        finally:
            await settle(db, ph, slot, outcome)

    return router


async def phone_has_account(client, phone: str):
    """True / False from the website's relay check; None when it cannot say (then nobody is asked)."""
    try:
        r = await canonical_request(client, "GET", f"{API}/app-relay/phone-status", path="app-relay/phone-status", params={"phone": phone},
                                    body=None, headers={"Accept": "application/json"})
    except UpstreamError:
        return None
    if r.status_code != 200:
        return None
    try:
        known = account_deletion._unwrap(r.json()).get("known")
    except (ValueError, AttributeError):
        return None
    return known if isinstance(known, bool) else None


async def ask_partner(s: dict, phone: str, pin: str):
    """The partner's yes (with the student's name, exam and class) or None."""
    try:
        async with httpx.AsyncClient(timeout=PARTNER_TIMEOUT, follow_redirects=False) as c:
            r = await c.post(s["outbound_url"], json={"phone": phone, "pin": pin, "timestamp": int(time.time())},
                             headers={"Authorization": f"Bearer {s['outbound_key']}", "X-Request-Id": str(uuid.uuid4()),
                                      "User-Agent": "JEELIVE-Partner-Students/1"})
    except httpx.HTTPError:
        return None
    if r.status_code != 200:
        return None
    try:
        body = r.json()
    except ValueError:
        return None
    if not isinstance(body, dict) or body.get("valid") is not True:
        return None
    student = body.get("student") if isinstance(body.get("student"), dict) else {}
    return student


async def join(db, client, body: bytes, headers: dict):
    """After the website said 401 to a sign-in: a partner app student new to JEELIVE gets the account made and is signed
    in (the sign-up's answer is returned in place of the 401). None: nothing to do, the 401 stands."""
    s = await settings(db)
    from partner_feed import webhook_ok
    if not s.get("outbound_on") or not s.get("outbound_key") or not webhook_ok(s.get("outbound_url", "")):
        return None
    try:
        given = json.loads(body or b"{}")
    except ValueError:
        return None
    phone, pin = phone_of(given.get("phone")), given.get("pin")
    if not phone or not isinstance(pin, str) or not PIN_RE.match(pin):
        return None
    if await phone_has_account(client, phone) is not False:  # a JEELIVE account (a wrong PIN) or no answer: never asked
        return None
    student = await ask_partner(s, phone, pin)
    if student is None:
        await note(db, "out", "no")
        return None
    try:
        r = await canonical_request(client, "POST", f"{API}/auth/phone/signup", path="auth/phone/signup", params=None,
                                    body=json.dumps({"phone": phone, "pin": pin, "confirm_pin": pin}).encode(),
                                    headers={**headers, "X-JL-Channel": "partner"})
    except UpstreamError:
        await note(db, "out", "error")
        return None
    if not r.is_success:
        await note(db, "out", "error")
        return None
    name = (student.get("name") or "").strip() if isinstance(student.get("name"), str) else ""
    if NAME_RE.match(name):  # best effort: the website keeps the name the partner app had (2 to 20 letters, digits, spaces)
        cookie = "; ".join(p for p in (headers.get("Cookie", ""), account_deletion.new_cookies(r.headers)) if p)
        try:
            await canonical_request(client, "PUT", f"{API}/profile/display-name", path="profile/display-name", params=None,
                                    body=json.dumps({"name": name}).encode(), headers={**JSON_HEADERS, "Cookie": cookie})
        except UpstreamError:
            pass
    await note(db, "out", "joined")
    return r


def new_key() -> str:
    return "jls_" + secrets.token_urlsafe(32)


async def ensure_indexes(db):
    # No expiry index: these rows are kept (only counts by hashed number, never a PIN); a request id is unique by _id.
    await db.partner_share_fails.create_index([("phone", 1), ("at", -1)])
