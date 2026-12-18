import os, hashlib, time
from collections import OrderedDict
from datetime import datetime, timezone, timedelta
import bcrypt, jwt
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, EmailStr, field_validator
from . import exam_profile as EP
from starlette.concurrency import run_in_threadpool
from pymongo.errors import DuplicateKeyError, PyMongoError
from pymongo import ReturnDocument
from .db import db, users, sessions, uid, now

router = APIRouter(prefix="/api/auth", tags=["Staff accounts and sessions"])
BLOCKED = "Yeh account band kar diya gaya hai. Madad ke liye NeetLive.ai se sampark kijiye."
GONE = "Yeh account delete ho chuka hai. 30 din ke andar wapas laane ke liye NeetLive.ai se sampark kijiye."


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)
    name: str = Field(default="Reviewer", min_length=1, max_length=80)
    exam: str = Field(default_factory=EP.key)
    consent: bool = False

    @field_validator("password")
    @classmethod
    def password_bytes(cls, value):
        if len(value.encode()) > 72:
            raise ValueError("Use at most 72 UTF-8 bytes for the password.")
        return value


def view(u):
    result = {k: u[k] for k in ["id", "name", "email", "phone", "role", "exam", "access_type", "display_name"] if k in u}
    if u.get('access_type') == 'unverified_phone':
        result['pin_configured'] = u.get('pin_version', 0) > 0
        result['display_name'] = u.get('display_name') or None  # always in a student's answer (the app reads it); null = no name chosen
        result['analytics'] = not u.get('analytics_opt_out')  # Profile > Share usage analytics; the browser applies it at sign-in
        from .exam_site import SITE
        if SITE.get('app_keys'):   # Phase 107 E (NeetLive, additive): 11 / 12 / 'dropper', null until the student tells
            result['class_level'] = u.get('class_level')
    return result


def hashpw(p):
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()


def verify(p, h):
    return bcrypt.checkpw(p.encode(), h.encode())


# A 4-digit PIN gains little from a slow hash (rate limits protect it); a light one keeps exam-day sign-in fast.
PIN_ROUNDS = 8


def hash_pin(p):
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt(PIN_ROUNDS)).decode()


def pin_hash_heavy(h):
    return int(h.split('$')[2]) > PIN_ROUNDS


def token(u, sid, kind, seconds):
    return jwt.encode(
        {
            "sub": u["id"],
            "sid": sid,
            "type": kind,
            "access_type": u.get("access_type", "staff_password"),
            "exp": int(now()) + seconds,
        },
        os.environ["JWT_SECRET"],
        algorithm="HS256",
    )


def cookies(response, u, sid):
    for kind, duration in [("access", 900), ("refresh", 604800)]:
        response.set_cookie(
            kind + "_token",
            token(u, sid, kind, duration),
            max_age=duration,
            httponly=True,
            secure=True,
            samesite="lax",
            path="/",
        )


async def new_session(u, response):
    from .staff_credentials import generation, check_session_generation
    if u.get('blocked_at'):
        raise HTTPException(403, BLOCKED)
    if u.get('deleted_at'):
        raise HTTPException(403, GONE)
    sid = uid()
    record = {
        'id': sid, 'user_id': u['id'],
        'access_type': u.get('access_type', 'staff_password'),
        'expires_at': datetime.now(timezone.utc) + timedelta(days=7),
    }
    if record['access_type'] == 'unverified_phone':
        record['pin_version'] = u.get('pin_version', 0)
    else:
        try:
            record['credential_generation'] = generation(u)
            if u.get('staff_auth_held') is True:
                raise ValueError()
        except ValueError:
            raise HTTPException(401, 'Staff sign-in is unavailable. Use the protected operator recovery channel.')
    await sessions.insert_one(record)
    if record['access_type'] == 'unverified_phone':
        latest = await db.tejas_phone_profiles.find_one({'id': u['id']}, {'_id': 0, 'pin_hash': 0})
        try:
            if not latest:
                raise ValueError()
            check_session_generation(record, latest, 'unverified_phone')
        except ValueError:
            await sessions.delete_one({'id': sid})
            raise HTTPException(401, 'Your PIN changed during sign-in. Sign in with your current PIN.')
        u = {**latest, 'role': 'student', 'access_type': 'unverified_phone'}
    else:
        latest = await users.find_one({'id': u['id']}, {'_id': 0, 'password_hash': 0})
        try:
            if not latest or latest.get('role') not in ('owner', 'reviewer'):
                raise ValueError()
            check_session_generation(record, latest)
        except ValueError:
            await sessions.delete_one({'id': sid})
            raise HTTPException(401, 'Staff credentials changed during sign-in. Enter the current credentials again.')
        u = latest
    cookies(response, u, sid)
    return view(u)


async def identity(p):
    coll = (
        db.tejas_phone_profiles if p.get("access_type") == "unverified_phone" else users
    )
    u = await coll.find_one({"id": p["sub"]}, {"_id": 0, "password_hash": 0, "pin_hash": 0})
    if not u or (coll is not users and (u.get("blocked_at") or u.get("deleted_at"))):
        raise ValueError()  # a blocked student is signed out everywhere, even if a session record survived
    if p.get("access_type") == "unverified_phone":
        u["role"] = "student"
        u["access_type"] = "unverified_phone"
    return u


# Student session checks are reused for at most STUDENT_SESSION_SECONDS per process; JWT signature and expiry
# are still verified on every request. Staff sessions are never cached. Logout/PIN changes clear this process at once.
STUDENT_SESSION_SECONDS = 20   # Phase 101: 10 → 20 s (polls come every 15 s); revocation still reaches every worker within 30 s (REQ-537)
ACTIVE_EVERY = 600  # last_active_at is written at most once per 10 minutes per student
_STUDENT_MAX = 20000
_students = OrderedDict()


def forget_student(user_id=None, token=None):
    if token:
        _students.pop(hashlib.sha256(token.encode()).digest(), None)
    if user_id:
        for key in [k for k, v in _students.items() if v[1] == user_id]:
            _students.pop(key, None)


def remember_student(key, u):
    stamp = time.monotonic()
    _students[key] = (stamp + STUDENT_SESSION_SECONDS, u['id'], dict(u))
    _students.move_to_end(key)
    while _students and (len(_students) > _STUDENT_MAX or next(iter(_students.values()))[0] <= stamp):
        _students.popitem(last=False)


async def current(request: Request):
    try:
        raw = request.cookies.get("access_token")
        p = jwt.decode(
            raw,
            os.environ["JWT_SECRET"],
            algorithms=["HS256"],
        )
        if p["type"] != "access":
            raise ValueError()
        key = hashlib.sha256(raw.encode()).digest() if p.get("access_type") == "unverified_phone" else None
        hit = _students.get(key) if key else None
        if hit and hit[0] > time.monotonic():
            return dict(hit[2])
        record = await sessions.find_one(
            {
                "id": p["sid"],
                "user_id": p["sub"],
                "expires_at": {"$gt": datetime.now(timezone.utc)},
                "revoked_at": None,
            }
        )
        if not record:
            raise ValueError()
        u = await identity(p)
        if u.get('password_login_off') and p.get('access_type') != 'unverified_phone':
            raise ValueError()   # Phase 106: a turned-off owner's surviving session is refused too
        from .staff_credentials import check_session_generation
        check_session_generation(record, u, p.get('access_type'))
        if key:
            stamp = time.time()
            if stamp - (u.get('last_active_at') or 0) > ACTIVE_EVERY:
                try:
                    await db.tejas_phone_profiles.update_one({'id': u['id']}, {'$set': {'last_active_at': stamp}})
                    u['last_active_at'] = stamp
                except PyMongoError:
                    pass  # "last active" is only for the CEO dashboard; it never blocks a student
            remember_student(key, u)
        return u
    except (jwt.PyJWTError, ValueError, KeyError, TypeError, AttributeError):
        raise HTTPException(
            401, "Sign in again with your current credentials. Saved work is retained."
        )


async def maybe_current(request: Request):
    """The signed-in user, or None for a visitor."""
    try:
        return await current(request)
    except HTTPException:
        return None


async def staff(u=Depends(current)):
    if u.get("access_type") == "unverified_phone" or u["role"] not in [
        "owner",
        "reviewer",
    ]:
        raise HTTPException(403, "Use authorized staff login to enter Content Studio.")
    return u


async def owner(u=Depends(staff)):
    if u["role"] != "owner":
        raise HTTPException(
            403, "Only the owner can publish or manage reviewer access."
        )
    return u


@router.post("/register")
async def register():
    raise HTTPException(
        410,
        "Students register at /api/auth/phone/signup and sign in with a mobile number and PIN. Staff accounts are issued by the owner.",
    )


STAFF_WRONG_LIMIT, STAFF_IP_WRONG_LIMIT, STAFF_WAIT = 10, 100, 900


@router.post("/login")
async def login(data: Credentials, request: Request, response: Response):
    """10 wrong passwords for one email (100 from one address) start a 15-minute wait. A correct password is never counted."""
    from .rate_limits import wrong_gate, count_wrong
    from .phone import client_ip
    email = str(data.email).lower()
    keys = [(hashlib.sha256(f"staff-wrong:email:{email}".encode()).hexdigest(), STAFF_WRONG_LIMIT)]
    ip = client_ip(request)
    if ip:
        keys.append((hashlib.sha256(f"staff-wrong:ip:{ip}".encode()).hexdigest(), STAFF_IP_WRONG_LIMIT))
    t = datetime.fromtimestamp(now(), timezone.utc)
    await wrong_gate(db.tejas_login_limits, keys, t, lambda minutes: f"Bahut baar galat password dala gaya. {minutes} minute baad dobara koshish kijiye.")
    u = await users.find_one({"email": email})
    if (
        not u
        or u.get("role") not in ["owner", "reviewer"]
        or not await run_in_threadpool(verify, data.password, u["password_hash"])
        or u.get("password_login_off")   # Phase 106: a turned-off owner gets the same wrong-login answer
    ):
        left = await count_wrong(db.tejas_login_limits, keys, t, STAFF_WAIT)
        await staff_login_audit('staff_login_failed', u, email, request, 'locked' if not left else f'{left} left')
        if not left:
            raise HTTPException(429, f"{STAFF_WRONG_LIMIT} baar galat password dala gaya. {STAFF_WAIT // 60} minute baad dobara koshish kijiye.",
                                headers={"Retry-After": str(STAFF_WAIT)})
        raise HTTPException(
            401,
            f"Staff email ya password galat hai. {left} koshish baaki, phir {STAFF_WAIT // 60} minute ki rok. Students mobile number aur PIN se sign in karte hain.",
        )
    await db.tejas_login_limits.delete_one({"_id": keys[0][0]})
    result = await new_session(u, response)
    await end_previous(request)
    await staff_login_audit('staff_login_succeeded', u, email, request, '')
    return result


async def staff_login_audit(action, u, email, request, detail):
    """Phase 97 F (NeetLive staff_login_audit): every staff sign-in try leaves an audit row: who (or a hash of the typed email), the
    address hash, the outcome. Never the password or the typed email itself."""
    from .exam_site import SITE
    if not SITE.get('staff_login_audit'):
        return
    from .db import audit
    from .phone import client_ip
    ip = client_ip(request)
    who = u['id'] if u else 'email:' + hashlib.sha256(email.encode()).hexdigest()[:16]
    await audit(who, action, 'staff-login', (detail + ('; ip:' + hashlib.sha256(ip.encode()).hexdigest()[:12] if ip else '')).strip('; '))


async def end_previous(request, reason='another_sign_in'):
    """A browser's new sign-in replaces the one it had (a shared or school computer): that earlier website session is switched off, so
    nothing, Rapid Fire included, carries on as the previous person. Browsers only (they send Origin / Sec-Fetch-Site): an app or a
    server calling sign-in keeps every session it has. The person's other devices are untouched."""
    if not (request.headers.get('origin') or request.headers.get('sec-fetch-site')):
        return
    from .rapid_fire_link import ended
    done = set()
    for name in ('access_token', 'refresh_token'):
        try:
            p = jwt.decode(request.cookies.get(name) or '', os.environ['JWT_SECRET'], algorithms=['HS256'], options={'verify_exp': False})
        except jwt.PyJWTError:
            continue
        sid = p.get('sid')
        if not sid or sid in done:
            continue
        done.add(sid)
        try:
            await sessions.update_one({'id': sid, 'revoked_at': None}, {'$set': {'revoked_at': now()}})
        except PyMongoError:
            continue  # the new sign-in stands; the old session still runs out by itself
        forget_student(user_id=p.get('sub'))
        await ended(sid=sid, reason=reason)


@router.get("/session")
async def session(request: Request, response: Response):
    if not request.cookies.get("access_token") and not request.cookies.get(
        "refresh_token"
    ):
        return {"user": None}
    try:
        return {"user": view(await current(request))}
    except HTTPException as exc:
        if exc.status_code != 401:
            raise
    try:
        return {"user": await refresh(request, response)}
    except HTTPException as exc:
        if exc.status_code != 401:
            raise
        return {"user": None}


@router.get("/me")
async def me(u=Depends(current)):
    return view(u)


@router.post("/refresh")
async def refresh(request: Request, response: Response):
    try:
        p = jwt.decode(
            request.cookies.get("refresh_token"),
            os.environ["JWT_SECRET"],
            algorithms=["HS256"],
        )
        if p["type"] != "refresh":
            raise ValueError()
        record = await sessions.find_one(
            {
                "id": p["sid"],
                "user_id": p["sub"],
                "expires_at": {"$gt": datetime.now(timezone.utc)},
                "revoked_at": None,
            }
        )
        if not record:
            raise ValueError()
        u = await identity(p)
        if u.get('password_login_off') and p.get('access_type') != 'unverified_phone':
            raise ValueError()   # Phase 106: a turned-off owner's surviving session is refused too
        from .staff_credentials import check_session_generation
        check_session_generation(record, u, p.get('access_type'))
        cookies(response, u, p["sid"])
        return view(u)
    except (jwt.PyJWTError, ValueError, KeyError, TypeError):
        raise HTTPException(401, "Your session has ended. Enter again to continue.")


@router.post("/logout")
async def logout(request: Request, response: Response):
    for name in ["access_token", "refresh_token"]:
        try:
            p = jwt.decode(
                request.cookies.get(name),
                os.environ["JWT_SECRET"],
                algorithms=["HS256"],
            )
        except (jwt.PyJWTError, ValueError, TypeError):
            p = None
        if p and p.get("sid"):
            await sessions.delete_one({"id": p["sid"]})
            forget_student(user_id=p.get("sub"))
            from .rapid_fire_link import ended
            await ended(sid=p["sid"], reason='signed_out')
        response.delete_cookie(
            name, path="/", secure=True, httponly=True, samesite="lax"
        )
    return {"ok": True}


@router.patch("/preferences")
async def preferences(data: dict, u=Depends(current)):
    from .structure import form_exams
    exam = data.get("exam")
    if exam not in form_exams():
        raise HTTPException(400, "Choose a supported exam.")
    coll = (
        db.tejas_phone_profiles if u.get("access_type") == "unverified_phone" else users
    )
    await coll.update_one({"id": u["id"]}, {"$set": {"exam": exam}})
    return {"exam": exam}


async def seed_owner():
    email = os.environ["ADMIN_EMAIL"].lower()
    if not await users.find_one({"email": email}):
        try:
            await users.insert_one(
                {
                    "id": uid(),
                    "email": email,
                    "name": "Tejas Owner",
                    "role": "owner",
                    "exam": EP.key(),
                    "access_type": "staff_password",
                    "password_hash": await run_in_threadpool(
                        hashpw, os.environ["ADMIN_PASSWORD"]
                    ),
                    "created_at": now(),
                }
            )
        except DuplicateKeyError:
            pass
    from .exam_site import SITE
    if SITE.get('owner_sync'):
        await sync_owner(email, os.environ["ADMIN_PASSWORD"])


OWNER_OFF = 'not_admin_email'
_log = __import__('logging').getLogger('tejas.owner_sync')


async def _end_staff_sessions(user_id):
    return (await sessions.delete_many({'user_id': user_id})).deleted_count


async def sync_owner(email, password):
    """Phase 106 (NeetLive owner_sync): password sign-in follows ADMIN_EMAIL / ADMIN_PASSWORD. Every write is conditional on what was
    read, so workers starting together do it once; nothing is deleted except the affected owners' sessions. Logs carry counts only."""
    u = await users.find_one({'email': email})
    if not u:
        return
    if u.get('role') != 'owner':
        _log.warning('owner sync skipped: the ADMIN_EMAIL account is not an owner; nothing changed')
        return
    old = u.get('password_hash') or ''
    same = bool(old) and await run_in_threadpool(verify, password, old)
    if not same or u.get('password_login_off'):
        upd = {'$unset': {'password_login_off': '', 'password_login_off_at': ''}, '$inc': {'credential_generation': 1}}
        if not same:
            upd['$set'] = {'password_hash': await run_in_threadpool(hashpw, password)}
        r = await users.update_one({'id': u['id'], 'password_hash': old, 'password_login_off': u.get('password_login_off')}, upd)
        if r.modified_count:
            _log.warning('owner sync: the ADMIN_EMAIL owner was %s; %d sessions ended',
                         'updated to the saved password' if not same else 'turned back on', await _end_staff_sessions(u['id']))
    turned = ended = 0
    async for o in users.find({'role': 'owner', 'email': {'$ne': email}, 'access_type': {'$in': [None, 'staff_password']},
                               'password_login_off': {'$exists': False}}, {'_id': 0, 'id': 1}):
        r = await users.update_one({'id': o['id'], 'role': 'owner', 'password_login_off': {'$exists': False}},
                                   {'$set': {'password_login_off': OWNER_OFF, 'password_login_off_at': now()}, '$inc': {'credential_generation': 1}})
        if r.modified_count:
            turned += 1
            ended += await _end_staff_sessions(o['id'])
    if turned:
        _log.warning('owner sync: %d other owner accounts turned off for password sign-in; %d sessions ended', turned, ended)
