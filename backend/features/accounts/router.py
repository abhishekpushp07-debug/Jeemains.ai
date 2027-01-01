"""Pockets a–k: accounts API. Phone + 4-digit PIN, recovery code (no SMS), opaque bearer sessions.
Errors are {"detail": "..."} with the exact words of the spec; 429 carries Retry-After."""
import asyncio
import logging
import ipaddress
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from bson import ObjectId
from fastapi import APIRouter, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from core.db import get_db
from features.accounts import limits
from features.accounts.merge import merge_guest
from features.accounts.security import (PHONE, PIN, check_secret, clean_phone, hash_secret, mask_phone, new_code, new_token,
                                        norm_code, token_hash, valid_name)

log = logging.getLogger("accounts")
_late: set = set()  # iteration_151: late purge tasks, held so they are not garbage-collected mid-run
# Phase 109: other modules register uid -> their own id mappers (Match player ids) so the account purge never imports them
PURGE_ID_HOOKS: list = []
router = APIRouter(tags=["accounts"])

WRONG = "Wrong mobile number or PIN"
# Revision 2 (REQ-204..208, owner): recovery is simple, like the old app: number + new PIN. The recovery-code path below
# stays in the code, dormant, until OTP arrives. Flip this to True to bring it back.
RECOVERY_CODE_ENABLED = False
WAIT = "Please wait 15 min before trying again — or use Forgot PIN."


# ---------- shapes ----------
class Account(BaseModel):
    name: str
    phone_masked: str
    exam: Optional[Literal["JEE", "NEET"]] = None
    created_at: str
    pin_reset_notice: bool = False  # P118 REQ-11808: this device was signed in before someone reset the PIN by number


class SessionOut(BaseModel):
    token: str
    account: Account


class CreatedOut(SessionOut):
    recovery_code: Optional[str] = None


class CodeOut(BaseModel):
    recovery_code: str


class Done(BaseModel):
    ok: bool = True
    message: str


class CreateIn(BaseModel):
    fav_cards: list[str] = []
    fav_chapters: list[str] = []
    seen: list[str] = []
    story_days: dict[str, int] = {}  # Phase 34h: the guest's Story streak day counts (merged: the longer run)
    name: str
    phone: str
    pin: str
    pin2: str
    exam: Optional[str] = None
    guest_id: Optional[str] = None


class SignInIn(BaseModel):
    fav_cards: list[str] = []
    fav_chapters: list[str] = []
    seen: list[str] = []
    story_days: dict[str, int] = {}  # Phase 34h: the guest's Story streak day counts (merged: the longer run)
    phone: str
    pin: str
    guest_id: Optional[str] = None
    exam: Optional[str] = None


class ForgotIn(BaseModel):
    phone: str
    code: Optional[str] = None
    pin: str
    pin2: str


class ChangeIn(BaseModel):
    current_pin: str = ""  # P118: not needed on a device that was signed in before a PIN reset (pin_reset_notice)
    pin: str
    pin2: str


class PinIn(BaseModel):
    pin: str


class DeleteIn(BaseModel):
    pin: str
    confirm: str


class ExamIn(BaseModel):
    exam: Literal["JEE", "NEET"]


class GuestIn(BaseModel):
    guest_id: str
    exam: Optional[Literal["JEE", "NEET"]] = None


class MergeIn(BaseModel):
    guest_id: str
    exam: Optional[str] = None


# ---------- helpers ----------
def fail(status: int, detail: str, retry: int = 0) -> JSONResponse:
    return JSONResponse(status_code=status, content={"detail": detail}, headers={"Retry-After": str(retry)} if retry else None)


def public(acc: dict) -> dict:
    created = acc["created_at"]
    return Account(name=acc["name"], phone_masked=mask_phone(acc["phone"]), exam=acc.get("exam"),
                   created_at=created.isoformat() if hasattr(created, "isoformat") else str(created)).model_dump()


_PROXIES = [ipaddress.ip_network(n) for n in (  # hops our own edge adds: Cloudflare (preview/prod edge), Google LB, private/loopback
    "173.245.48.0/20", "103.21.244.0/22", "103.22.200.0/22", "103.31.4.0/22", "141.101.64.0/18", "108.162.192.0/18", "190.93.240.0/20",
    "188.114.96.0/20", "197.234.240.0/22", "198.41.128.0/17", "162.158.0.0/15", "104.16.0.0/13", "104.24.0.0/14", "172.64.0.0/13",
    "131.0.72.0/22", "2400:cb00::/32", "2606:4700::/32", "2803:f800::/32", "2405:b500::/32", "2405:8100::/32", "2a06:98c0::/29",
    "2c0f:f248::/32", "35.191.0.0/16", "130.211.0.0/22", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8", "::1/128", "fc00::/7")]


def _proxy(h: str) -> bool:
    try:
        a = ipaddress.ip_address(h)
    except ValueError:
        return False
    return any(a in n for n in _PROXIES if n.version == a.version)


def _test_real_ip() -> bool:
    from features.colleges.mode import dev_routes
    return dev_routes()


def client_ip(request: Request) -> str:
    """REQ-203 / Phase 71: the real student address. A client can put anything at the LEFT of X-Forwarded-For, so read from the
    right: the Google load balancer appends its own address last, then skip our edge (Cloudflare) and private hops; the first
    other address is the one the edge actually saw. (A single hop - local calls and tests - is taken as is.)"""
    hops = [h.strip() for h in request.headers.get("x-forwarded-for", "").split(",") if h.strip()]
    real = (request.headers.get("x-real-ip") or "").strip()
    # P117 let tests name their network with X-Real-IP on a local call. Root (P124 security check): test-only now - honoured only
    # when NOT production AND the explicit preview test flag DEV_ROUTES=1 is set (colleges.mode.dev_routes). Anywhere else the
    # header is ignored and the address comes from X-Forwarded-For / the socket exactly as before P117.
    if real and len(hops) <= 1 and _test_real_ip():
        return real
    if len(hops) <= 1:
        return hops[0] if hops else (request.client.host if request.client else "unknown")
    rest = hops[:-1]  # the last hop is the load balancer itself
    while len(rest) > 1 and _proxy(rest[-1]):
        rest.pop()
    return rest[-1]


def pin_problem(pin: str, pin2: Optional[str] = None) -> Optional[str]:
    if not PIN.match(pin or ""):
        return "PIN must be 4 digits"
    if pin2 is not None and pin != pin2:
        return "PINs don't match"
    return None


async def start_session(db, acc: dict, request: Request) -> str:
    token, th = new_token()
    now = datetime.now(timezone.utc)
    await db["sessions"].insert_one({"token_hash": th, "account_id": acc["_id"], "created_at": now, "last_seen": now,
                                     "revoked_at": None, "agent": (request.headers.get("user-agent") or "")[:120]})
    return token


async def end_sessions(db, account_id, keep_hash: Optional[str] = None, reason: Optional[str] = None) -> int:
    q = {"account_id": account_id, "revoked_at": None}
    if keep_hash:
        q["token_hash"] = {"$ne": keep_hash}
    res = await db["sessions"].update_many(q, {"$set": {"revoked_at": datetime.now(timezone.utc), **({"revoked_reason": reason} if reason else {})}})
    return res.modified_count


async def current(db, authorization: Optional[str]):
    """(account, session token hash) for a live session, else (None, None)."""
    if not authorization or not authorization.startswith("Bearer "):
        return None, None
    th = token_hash(authorization[7:].strip())
    sess = await db["sessions"].find_one({"token_hash": th, "revoked_at": None})
    if not sess:
        return None, None
    acc = await db["accounts"].find_one({"_id": sess["account_id"], "deleted_at": None})
    return (acc, th) if acc else (None, None)


DELETE_PAUSE_DAYS = 7  # P118 REQ-11808: no account deletion for 7 days after a reset by number


def _before_reset(acc: dict, sess: Optional[dict]) -> bool:
    r = acc.get("pin_reset_at")
    if not r or not sess or sess.get("reset_ack") == r:
        return False
    c = sess.get("created_at")
    if r.tzinfo is None:
        r = r.replace(tzinfo=timezone.utc)
    if c is not None and c.tzinfo is None:
        c = c.replace(tzinfo=timezone.utc)
    return c is not None and c < r


RESET_DONE = "If this number has an account, its new PIN is set. Leaderboard and battle rewards are on hold for 24 h."
NO_SESSION = {"detail": "Session ended"}
PIN_CHANGED = {"detail": "Your PIN was changed, so this phone was signed out. Sign in with the new PIN. If you didn't change it, reset it again now."}


# ---------- routes ----------
@router.post("/account/create", response_model=CreatedOut, status_code=201)
async def create(body: CreateIn, request: Request):
    db = get_db()
    name, phone = (body.name or "").strip(), clean_phone(body.phone)
    if not valid_name(name):
        return fail(400, "Enter your name (2–30 letters)")
    from features.moderation.router import name_is_abusive
    if name_is_abusive(name):  # Phase 144 REQ-14410: the gang-name abuse blocklist
        return fail(400, "Please pick a different name.")
    if not PHONE.match(phone):
        return fail(400, "Enter a valid 10-digit mobile number")
    problem = pin_problem(body.pin, body.pin2)
    if problem:
        return fail(400, problem)
    wait = await limits.reserve(db, "create_ip", client_ip(request))  # P117 REQ-11701: caps number probing through sign-up
    if wait:
        return fail(429, "Too many new accounts from this network today. Please try again tomorrow.", wait)
    if await db["accounts"].find_one({"phone": phone, "deleted_at": None}, {"_id": 1}):
        return fail(409, "This number already has an account. Sign in instead.")
    code = new_code() if RECOVERY_CODE_ENABLED else None
    acc = {"_id": ObjectId(), "phone": phone, "name": name, "pin_hash": hash_secret(body.pin), "code_hash": hash_secret(norm_code(code)) if code else None,
           "exam": body.exam if body.exam in ("JEE", "NEET") else None, "created_at": datetime.now(timezone.utc), "deleted_at": None,
           "is_test": False}
    try:
        await db["accounts"].insert_one(acc)
    except Exception:  # the unique index caught a double tap
        return fail(409, "This number already has an account. Sign in instead.")
    await merge_guest(db, acc, body.guest_id or "", {"exam": body.exam, "fav_cards": body.fav_cards, "fav_chapters": body.fav_chapters, "seen": body.seen, "story_days": body.story_days})
    acc = await db["accounts"].find_one({"_id": acc["_id"]})
    return {"token": await start_session(db, acc, request), "account": public(acc), "recovery_code": code}


@router.post("/account/signin", response_model=SessionOut)
async def sign_in(body: SignInIn, request: Request):
    db = get_db()
    phone, ip = clean_phone(body.phone), client_ip(request)
    if not PHONE.match(phone):
        return fail(400, "Enter a valid 10-digit mobile number")
    if not PIN.match(body.pin or ""):
        return fail(400, "PIN must be 4 digits")
    for kind, subject in (("ip", ip), ("pin", phone)):
        wait = await limits.reserve(db, kind, subject)
        if wait:
            return fail(429, WAIT, wait)
    acc = await db["accounts"].find_one({"phone": phone, "deleted_at": None})
    if not check_secret(body.pin, acc and acc.get("pin_hash")):
        wait = await limits.used_up(db, "pin", phone)
        return fail(429, WAIT, wait) if wait else fail(401, WRONG)
    await limits.clear(db, "pin", phone)
    await limits.give_back(db, "ip", ip)
    await merge_guest(db, acc, body.guest_id or "", {"exam": body.exam, "fav_cards": body.fav_cards, "fav_chapters": body.fav_chapters, "seen": body.seen, "story_days": body.story_days})
    acc = await db["accounts"].find_one({"_id": acc["_id"]})
    return {"token": await start_session(db, acc, request), "account": public(acc)}


@router.post("/account/forgot-pin")
async def forgot_pin(body: ForgotIn, request: Request):
    db = get_db()
    phone, ip = clean_phone(body.phone), client_ip(request)
    if not PHONE.match(phone):
        return fail(400, "Enter a valid 10-digit mobile number")
    problem = pin_problem(body.pin, body.pin2)
    if problem:
        return fail(400, problem)
    if not RECOVERY_CODE_ENABLED:  # REQ-205: number + new PIN, like the old app - hardened (root, Phase 71)
        for kind, subject in (("reset_ip", ip), ("reset", phone)):  # <= 10 resets a network and <= 3 a number per day
            wait = await limits.reserve(db, kind, subject)
            if wait:
                return fail(429, "Too many PIN resets today. Please try again tomorrow.", wait)
        acc = await db["accounts"].find_one({"phone": phone, "deleted_at": None})
        new_hash = hash_secret(body.pin)  # P117 REQ-11701: the same work, the same answer, whether or not the number has an account
        if not acc:
            return {"ok": True, "message": RESET_DONE}
        now = datetime.now(timezone.utc)
        await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"pin_hash": new_hash, "pin_changed_at": now, "pin_reset_at": now,
                                                                        "rewards_hold_until": now + timedelta(hours=24),
                                                                        "delete_blocked_until": now + timedelta(days=DELETE_PAUSE_DAYS)}})
        await limits.clear(db, "pin", phone)
        # P118 REQ-11808 (root): devices already signed in STAY signed in and say "Your PIN was changed", with a PIN change that
        # needs no old PIN, so the real student can take the account back at once. (Before P118 every device was signed out.)
        return {"ok": True, "message": RESET_DONE}
    for kind, subject in (("ip", ip), ("code", phone)):
        wait = await limits.reserve(db, kind, subject)
        if wait:
            return fail(429, "Please wait 15 min before trying again.", wait)
    acc = await db["accounts"].find_one({"phone": phone, "deleted_at": None})
    if not check_secret(norm_code(body.code), acc and acc.get("code_hash")):
        wait = await limits.used_up(db, "code", phone)
        return fail(429, "Please wait 15 min before trying again.", wait) if wait else fail(401, "Wrong mobile number or recovery code")
    code = new_code()
    await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"pin_hash": hash_secret(body.pin), "code_hash": hash_secret(norm_code(code))}})
    await limits.clear(db, "code", phone)
    await limits.clear(db, "pin", phone)
    await limits.give_back(db, "ip", ip)
    await end_sessions(db, acc["_id"])  # every old session ends; this phone gets a fresh one
    return {"token": await start_session(db, acc, request), "account": public(acc), "recovery_code": code}


@router.get("/me", response_model=Account, responses={401: {"description": "No live session"}})
async def me(authorization: Optional[str] = Header(None)):
    db = get_db()
    acc, th = await current(db, authorization)
    if not acc:
        if authorization and authorization.startswith("Bearer "):  # a device signed out by a PIN reset is told why (root, Phase 71)
            old = await db["sessions"].find_one({"token_hash": token_hash(authorization[7:].strip())}, {"revoked_reason": 1})
            if (old or {}).get("revoked_reason") == "pin_reset":
                return JSONResponse(status_code=401, content=PIN_CHANGED)
        return JSONResponse(status_code=401, content=NO_SESSION)
    sess = await db["sessions"].find_one_and_update({"token_hash": th}, {"$set": {"last_seen": datetime.now(timezone.utc)}})
    return {**public(acc), "pin_reset_notice": _before_reset(acc, sess)}


async def _check_pin(db, acc: dict, pin: str, wrong_text: str):
    wait = await limits.reserve(db, "pin", acc["phone"])
    if wait:
        return fail(429, WAIT, wait)
    if not check_secret(pin or "", acc.get("pin_hash")):
        wait = await limits.used_up(db, "pin", acc["phone"])
        return fail(429, WAIT, wait) if wait else fail(401, wrong_text)
    await limits.clear(db, "pin", acc["phone"])
    return None


@router.post("/account/change-pin", response_model=Done)
async def change_pin(body: ChangeIn, authorization: Optional[str] = Header(None)):
    db = get_db()
    acc, th = await current(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content=NO_SESSION)
    problem = pin_problem(body.pin, body.pin2)
    if problem:
        return fail(400, problem)
    sess = await db["sessions"].find_one({"token_hash": th})
    if not _before_reset(acc, sess):  # a device signed in before a reset by number may set a new PIN without the old one
        bad = await _check_pin(db, acc, body.current_pin, "Current PIN is wrong")
        if bad:
            return bad
    await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"pin_hash": hash_secret(body.pin)}})
    if acc.get("pin_reset_at"):
        await db["sessions"].update_one({"token_hash": th}, {"$set": {"reset_ack": acc["pin_reset_at"]}})
    await end_sessions(db, acc["_id"], keep_hash=th)
    return {"ok": True, "message": "PIN changed"}


@router.post("/account/recovery-code", response_model=CodeOut)
async def renew_code(body: PinIn, authorization: Optional[str] = Header(None)):
    db = get_db()
    if not RECOVERY_CODE_ENABLED:
        return fail(404, "Not available")
    acc, _ = await current(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content=NO_SESSION)
    bad = await _check_pin(db, acc, body.pin, "Wrong PIN")
    if bad:
        return bad
    code = new_code()
    await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"code_hash": hash_secret(norm_code(code))}})
    return {"recovery_code": code}


@router.post("/account/signout", response_model=Done)
async def sign_out(authorization: Optional[str] = Header(None)):
    db = get_db()
    _, th = await current(db, authorization)
    if th:
        await db["sessions"].update_one({"token_hash": th}, {"$set": {"revoked_at": datetime.now(timezone.utc)}})
    return {"ok": True, "message": "Signed out"}


@router.post("/account/delete", response_model=Done)
async def delete_account(body: DeleteIn, authorization: Optional[str] = Header(None)):
    """The student's own deletion: name, number, PIN and code hashes are erased; the record keeps only that it existed."""
    db = get_db()
    acc, _ = await current(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content=NO_SESSION)
    if (body.confirm or "").strip() != "DELETE":
        return fail(400, 'Type "DELETE" to confirm')
    until = acc.get("delete_blocked_until")
    if until and (until if until.tzinfo else until.replace(tzinfo=timezone.utc)) > datetime.now(timezone.utc):
        # P118 REQ-11808: after a PIN reset by number, deletion waits 7 days, so whoever reset it can't erase the student
        return fail(403, f"Your PIN was reset recently. To keep your account safe, deleting it is paused until {until.strftime('%d %b %Y')}.")
    bad = await _check_pin(db, acc, body.pin, "Wrong PIN")
    if bad:
        return bad
    await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"deleted_at": datetime.now(timezone.utc)},
                                                          "$unset": {"name": "", "phone": "", "pin_hash": "", "code_hash": ""}})
    await end_sessions(db, acc["_id"])
    from features.accounts.purge import purge_personal  # Phase 109 (REQ-10906): the rest of their personal data
    try:
        removed = await purge_personal(db, acc["_id"])
        log.info("account purge %s", removed)
    except Exception:  # the account itself is already erased; a purge hiccup must not undo that
        log.exception("account purge failed")
    from features.accounts.purge import late_purge
    _late.add(t := asyncio.create_task(late_purge(acc["_id"])))  # iteration_151: catch writes already in flight
    t.add_done_callback(_late.discard)
    return {"ok": True, "message": "Your account is deleted"}


@router.put("/me/exam", response_model=Account)
async def save_exam(body: ExamIn, authorization: Optional[str] = Header(None)):
    db = get_db()
    acc, _ = await current(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content=NO_SESSION)
    await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"exam": body.exam}})
    acc["exam"] = body.exam
    return public(acc)


@router.post("/account/merge")
async def merge(body: MergeIn, authorization: Optional[str] = Header(None)):
    db = get_db()
    acc, _ = await current(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content=NO_SESSION)
    return await merge_guest(db, acc, body.guest_id, {"exam": body.exam})


class GuestOut(Done):
    guest_id: Optional[str] = None  # Phase 71 (REQ-7102): set when the device must reuse this guest instead of its new id
    reused: bool = False
    limited: bool = False  # root (20 Dec): over the network's new-guest cap - the guest works, offline Rapid Fire never pays it


@router.post("/guest", response_model=GuestOut)
async def guest(body: GuestIn, request: Request):
    """Pocket k: the device's guest identity (made on the phone at first open, registered here).
    Phase 71 (REQ-7102): at most 5 NEW guest ids per IP per 24 h; past that the IP's latest guest is handed back (reused)."""
    gid = (body.guest_id or "").strip()
    if not (8 <= len(gid) <= 64):
        return fail(400, "Bad guest id")
    db, now, ip = get_db(), datetime.now(timezone.utc), client_ip(request)
    known = await db["guests"].find_one({"guest_id": gid}, {"_id": 1, "over_cap": 1})
    over = bool(known and known.get("over_cap"))
    if not known or over:  # a new guest, or one still over the cap, takes (or retries) one of the network's 5 a day
        over = bool(await limits.reserve(db, "guest_ip", ip))
    # root (20 Dec): never a 429 on a student's first open (carrier / college IPs are shared by thousands). Past 5 new guests a
    # network a day (REQ-7102) the guest is kept but marked over_cap: it browses and practises, offline Rapid Fire never pays it
    # (rapid.offline_unpaid), exactly as an unregistered id before. A later open retries the cap; never another person's guest.
    await db["guests"].update_one({"guest_id": gid}, {"$setOnInsert": {"created_at": now, "ip": ip},
                                                      "$set": {"last_seen": now, "over_cap": over, **({"exam": body.exam} if body.exam else {})}}, upsert=True)
    return {"ok": True, "message": "Guest ready", "limited": over}


async def ensure_indexes(db) -> None:
    await db["accounts"].create_index("phone", unique=True, partialFilterExpression={"phone": {"$type": "string"}}, name="phone_unique")
    await db["sessions"].create_index("token_hash", unique=True, name="token_unique")
    await db["sessions"].create_index([("account_id", 1), ("revoked_at", 1)], name="account_live")
    await db["auth_limits"].create_index("key", unique=True, name="key_unique")
    await db["guest_merges"].create_index("guest_id", unique=True, name="guest_once")
    await db["guests"].create_index("guest_id", unique=True, name="guest_unique")
    await db["guests"].create_index([("ip", 1), ("created_at", -1)], name="guest_ip_recent")
