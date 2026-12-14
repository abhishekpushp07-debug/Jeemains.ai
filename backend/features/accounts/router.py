"""Pockets a–k: accounts API. Phone + 4-digit PIN, recovery code (no SMS), opaque bearer sessions.
Errors are {"detail": "..."} with the exact words of the spec; 429 carries Retry-After."""
from datetime import datetime, timezone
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
    current_pin: str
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


def client_ip(request: Request) -> str:
    """REQ-203: trust only the hop our ingress adds. A client can put anything at the left of X-Forwarded-For,
    but the ingress appends the address it saw as the right-most value (X-Real-IP, when set by the ingress, wins)."""
    real = (request.headers.get("x-real-ip") or "").strip()
    if real:
        return real
    hops = [h.strip() for h in request.headers.get("x-forwarded-for", "").split(",") if h.strip()]
    return hops[-1] if hops else (request.client.host if request.client else "unknown")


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


async def end_sessions(db, account_id, keep_hash: Optional[str] = None) -> int:
    q = {"account_id": account_id, "revoked_at": None}
    if keep_hash:
        q["token_hash"] = {"$ne": keep_hash}
    res = await db["sessions"].update_many(q, {"$set": {"revoked_at": datetime.now(timezone.utc)}})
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


NO_SESSION = {"detail": "Session ended"}


# ---------- routes ----------
@router.post("/account/create", response_model=CreatedOut, status_code=201)
async def create(body: CreateIn, request: Request):
    db = get_db()
    name, phone = (body.name or "").strip(), clean_phone(body.phone)
    if not valid_name(name):
        return fail(400, "Enter your name (2–30 letters)")
    if not PHONE.match(phone):
        return fail(400, "Enter a valid 10-digit mobile number")
    problem = pin_problem(body.pin, body.pin2)
    if problem:
        return fail(400, problem)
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
    if not RECOVERY_CODE_ENABLED:  # REQ-205: number + new PIN, like the old app
        acc = await db["accounts"].find_one({"phone": phone, "deleted_at": None})
        if not acc:
            return fail(404, "No account with this number. Create one instead.")
        await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"pin_hash": hash_secret(body.pin)}})
        await limits.clear(db, "pin", phone)
        await end_sessions(db, acc["_id"])
        return {"ok": True, "message": "Your new PIN is set."}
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
        return JSONResponse(status_code=401, content=NO_SESSION)
    await db["sessions"].update_one({"token_hash": th}, {"$set": {"last_seen": datetime.now(timezone.utc)}})
    return public(acc)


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
    bad = await _check_pin(db, acc, body.current_pin, "Current PIN is wrong")
    if bad:
        return bad
    await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"pin_hash": hash_secret(body.pin)}})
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
    bad = await _check_pin(db, acc, body.pin, "Wrong PIN")
    if bad:
        return bad
    await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"deleted_at": datetime.now(timezone.utc)},
                                                          "$unset": {"name": "", "phone": "", "pin_hash": "", "code_hash": ""}})
    await end_sessions(db, acc["_id"])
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


@router.post("/guest", response_model=Done)
async def guest(body: GuestIn):
    """Pocket k: the device's guest identity (made on the phone at first open, registered here)."""
    gid = (body.guest_id or "").strip()
    if not (8 <= len(gid) <= 64):
        return fail(400, "Bad guest id")
    now = datetime.now(timezone.utc)
    await get_db()["guests"].update_one({"guest_id": gid}, {"$setOnInsert": {"created_at": now}, "$set": {"last_seen": now, **({"exam": body.exam} if body.exam else {})}}, upsert=True)
    return {"ok": True, "message": "Guest ready"}


async def ensure_indexes(db) -> None:
    await db["accounts"].create_index("phone", unique=True, partialFilterExpression={"phone": {"$type": "string"}}, name="phone_unique")
    await db["sessions"].create_index("token_hash", unique=True, name="token_unique")
    await db["sessions"].create_index([("account_id", 1), ("revoked_at", 1)], name="account_live")
    await db["auth_limits"].create_index("key", unique=True, name="key_unique")
    await db["guest_merges"].create_index("guest_id", unique=True, name="guest_once")
    await db["guests"].create_index("guest_id", unique=True, name="guest_unique")
