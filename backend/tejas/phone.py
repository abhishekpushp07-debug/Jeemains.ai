import hashlib
import hmac
import ipaddress
import os
import logging
import re
from datetime import datetime, timezone, timedelta
import phonenumbers
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from . import exam_profile as EP
from starlette.concurrency import run_in_threadpool
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError
from .db import audit, db, uid, now
from .auth import BLOCKED, GONE, current, end_previous, forget_student, hash_pin, new_session, owner, pin_hash_heavy, verify
from .documents import BaseDocument
from .request_contracts import PhonePayload, PhoneSignupPayload, PinChangePayload, OwnerPinResetPayload
from .rate_limits import increment, wrong_gate, count_wrong
from .exam_site import SITE
from .jl_track import track_server
from .me_prefs import signup_consent

REF = re.compile(r'^[A-Za-z0-9_-]{1,32}$')

router = APIRouter(prefix="/api/auth", tags=["Student phone and PIN access"])


class PhoneProfile(BaseDocument):
    profile_id: str = Field(alias='id')
    phone: str
    name: str = 'Learner'
    role: str = 'student'
    exam: str = Field(default_factory=EP.key)   # the site's home exam (MACHINE JEE Main)
    access_type: str = 'unverified_phone'
    pin_hash: str
    pin_version: int = 1
    created_at: float
    consent_at: float
    last_seen_at: float
    signup_channel: str | None = None
    signup_device: str | None = None
    signup_source: dict | None = None
    signup_ref: str | None = None
    marketing_consent: dict | None = None


def signup_origin(request, source):
    """web = a browser on the website (it sends Sec-Fetch / Origin); app = the JEELIVE app's server; other = anything else."""
    h = request.headers
    ua = (h.get('user-agent') or '').lower()
    web = bool(h.get('sec-fetch-site') or h.get('origin'))
    channel = 'web' if web else 'app' if any(w in ua for w in ('httpx', 'okhttp', 'expo')) else 'other'
    device = ('android' if 'android' in ua else 'ios' if ('iphone' in ua or 'ipad' in ua) else 'desktop') if web else channel
    out = {'signup_channel': channel, 'signup_device': device}
    if source:
        out['signup_source'] = source.model_dump(exclude_none=True) or None
    return out


def normalize_phone(raw):
    try:
        p = phonenumbers.parse(raw, "IN")
        if not phonenumbers.is_valid_number(p):
            raise ValueError()
        return phonenumbers.format_number(p, phonenumbers.PhoneNumberFormat.E164)
    except (phonenumbers.NumberParseException, ValueError):
        raise HTTPException(
            422,
            "Enter a valid mobile number. For international numbers, include + and the country code.",
        )


CLOUDFLARE = [ipaddress.ip_network(n) for n in (
    '173.245.48.0/20', '103.21.244.0/22', '103.22.200.0/22', '103.31.4.0/22', '141.101.64.0/18', '108.162.192.0/18',
    '190.93.240.0/20', '188.114.96.0/20', '197.234.240.0/22', '198.41.128.0/17', '162.158.0.0/15', '104.16.0.0/13',
    '104.24.0.0/14', '172.64.0.0/13', '131.0.72.0/22', '2400:cb00::/32', '2606:4700::/32', '2803:f800::/32',
    '2405:b500::/32', '2405:8100::/32', '2a06:98c0::/29', '2c0f:f248::/32')]
WRONG_PIN_LIMIT, IP_WRONG_PIN_LIMIT, WRONG_PIN_WAIT = 10, 100, 900


def _ip(raw):
    try:
        return ipaddress.ip_address(raw.strip())
    except ValueError:
        return None


def _cloudflare(ip):
    return any(ip in n for n in CLOUDFLARE if n.version == ip.version)


APP_KEY_HEADER, APP_RELAY_HEADER, APP_STUDENT_IP = 'x-jeelive-app-key', 'x-jl-relay', 'x-jeelive-student-ip'
APP_SURFACE, SURFACES = 'x-jl-surface', ('android', 'ios', 'web')


def surface(request):
    """Phase 107 C: the app's X-JL-Surface (android / ios / web), lower-cased; anything else (or nothing) -> None. Never refuses."""
    from .exam_site import SITE
    if not SITE.get('app_keys') or request is None:   # NeetLive only; JeeLive records stay exactly as today
        return None
    v = (request.headers.get(APP_SURFACE) or '').strip().lower()
    return v if v in SURFACES else None


async def record_surface(request, attempt_id, user_id, field):
    v = surface(request)
    if v and attempt_id:
        from .db import attempts
        await attempts.update_one({'id': attempt_id, 'user_id': user_id, field: {'$exists': False}}, {'$set': {field: v}})


def app_server(request):
    """(True, the student's own address or None) for a request from the app's server that carries its secret (APP_SERVER_KEY, at least
    24 characters, filled by the owner on both sides) in X-JL-Relay (the app side's name) or X-JeeLive-App-Key. The student's address:
    X-JeeLive-Student-IP, else the first X-Forwarded-For entry the app's server wrote. Without the secret, or with a wrong one: (False,
    None), and nothing differs."""
    want = os.environ.get('APP_SERVER_KEY', '')
    got = request.headers.get(APP_RELAY_HEADER) or request.headers.get(APP_KEY_HEADER, '')
    env_ok = len(want) >= 24 and bool(got) and hmac.compare_digest(got.encode(), want.encode())
    if not env_ok:
        from .app_keys import match   # Phase 107 D: a key the owner made in Super Admin › App connection (NeetLive only)
        if not match(got):
            return False, None
    ip = _ip(request.headers.get(APP_STUDENT_IP) or (request.headers.get('x-forwarded-for') or '').split(',')[0])
    return True, ip.compressed if ip and ip.is_global else None


def client_ip(request):
    """The student's own address. The edge sends X-Forwarded-For as '<anything the client typed>, student, Cloudflare, load balancer',
    so the student is the hop just left of the last Cloudflare hop. Anything left of that can be typed by the client and is ignored.
    None when it cannot be told safely: then only the per-number limit applies, never one shared proxy address for everyone.
    The app's server, told by its secret, is never counted as an address: the student's own address it sends is counted instead."""
    trusted, own = app_server(request)
    if trusted:
        return own
    header = request.headers.get('x-forwarded-for')
    if not header:
        peer = _ip(request.client.host) if request.client else None
        return peer.compressed if peer and peer.is_global else None
    hops = [_ip(h) for h in header.split(',')]
    edge = max((i for i, ip in enumerate(hops) if ip and _cloudflare(ip)), default=None)
    while edge is not None and edge > 0 and hops[edge - 1] and _cloudflare(hops[edge - 1]):
        edge -= 1
    student = hops[edge - 1] if edge else None
    return student.compressed if student and student.is_global else None


def _wrong_pin_keys(phone, request):
    keys = [(hashlib.sha256(f'pin-wrong:number:{phone}'.encode()).hexdigest(), WRONG_PIN_LIMIT)]
    ip = client_ip(request)
    if ip:
        keys.append((hashlib.sha256(f'pin-wrong:ip:{ip}'.encode()).hexdigest(), IP_WRONG_PIN_LIMIT))
    return keys


async def wrong_pin_gate(keys):
    """429 while this number (or this address) is in its 15-minute wait. Correct PINs are never counted."""
    await wrong_gate(db.tejas_phone_limits, keys, datetime.fromtimestamp(now(), timezone.utc),
                     lambda minutes: f'Too many incorrect PINs. Try again in {minutes} min, or use Forgot PIN.')


async def count_wrong_pin(keys):
    """One wrong PIN. 10 wrong for a number (100 for one address) within 15 minutes of the first starts a 15-minute wait.
    Returns how many tries this number has left before the wait."""
    return await count_wrong(db.tejas_phone_limits, keys, datetime.fromtimestamp(now(), timezone.utc), WRONG_PIN_WAIT)


async def limit_pin(phone, request, action):
    stamp = now()
    window = int(stamp // 900)
    checks = []
    ip = client_ip(request)
    if ip:   # Phase 97 (NeetLive signup_ip_limit): a live morning's sign-ups from one school / hostel Wi-Fi are not capped at 60
        checks.append((f'pin:ip:{ip}', SITE.get('signup_ip_limit') or 60 if action == 'signup' else 60))
    checks.append((f'{action}:number:{phone}', 5))
    account_key = hashlib.sha256(f'{action}:number:{phone}:{window}'.encode()).hexdigest()
    for identity, maximum in checks:
        key = hashlib.sha256(f'{identity}:{window}'.encode()).hexdigest()
        count = await increment(db.tejas_phone_limits, key, datetime.now(timezone.utc) + timedelta(minutes=30))
        if count > maximum:
            raise HTTPException(429, 'Too many attempts. Please wait before trying again.',
                                headers={'Retry-After': str(max(1, int((window + 1) * 900 - stamp) + 1))})
    return account_key


@router.post('/phone')
async def access(data: PhonePayload, request: Request, response: Response):
    phone = normalize_phone(data.phone)
    keys = _wrong_pin_keys(phone, request)
    address_wait = False
    if SITE.get('auth_soft_address') and len(keys) > 1:
        # Phase 97 (NeetLive): the number's wait stays strict; the address's wait is soft, so on shared school / hostel Wi-Fi a
        # correct PIN still signs in while a flood of wrong PINs from that address keeps getting the same 429.
        await wrong_pin_gate(keys[:1])
        try:
            await wrong_pin_gate(keys[1:])
        except HTTPException as e:
            if e.status_code != 429:
                raise
            address_wait = True
    else:
        await wrong_pin_gate(keys)
    u = await db.tejas_phone_profiles.find_one({'phone': phone}, {'_id': 0})
    if not u or not u.get('pin_hash') or not await run_in_threadpool(verify, data.pin, u['pin_hash']):
        left = await count_wrong_pin(keys)
        if address_wait:
            await wrong_pin_gate(keys[1:])   # the address is still in its wait: the same 429 and words as before
        if not left:
            raise HTTPException(429, f'Too many incorrect PINs. Try again in {WRONG_PIN_WAIT // 60} min, or use Forgot PIN.',
                                headers={'Retry-After': str(WRONG_PIN_WAIT)})
        raise HTTPException(401, f'Mobile number or PIN is incorrect. {left} {"try" if left == 1 else "tries"} left before a '
                                 f'{WRONG_PIN_WAIT // 60}-minute wait. Forgot your PIN? Use Forgot PIN to set a new one.')
    change = {'last_seen_at': now()}
    if pin_hash_heavy(u['pin_hash']):
        change['pin_hash'] = await run_in_threadpool(hash_pin, data.pin)
    await db.tejas_phone_profiles.update_one({'id': u['id'], 'pin_hash': u['pin_hash']}, {'$set': change})
    result = await new_session({**u, 'role': 'student', 'access_type': 'unverified_phone'}, response)
    await end_previous(request)
    await db.tejas_phone_limits.delete_one({'_id': keys[0][0]})
    track_server('login_succeeded', u['id'], {'method': 'phone'})
    return result


@router.post('/phone/signup')
async def signup(data: PhoneSignupPayload, request: Request, response: Response):
    phone = normalize_phone(data.phone)
    await limit_pin(phone, request, 'signup')
    old = await db.tejas_phone_profiles.find_one({'phone': phone}, {'_id': 0, 'deleted_at': 1})
    if old and old.get('deleted_at'):
        raise HTTPException(409, 'Is number ka purana account delete ho raha hai. 30 din poore hone ke baad isi number se naya account ban sakega.')
    if old:
        raise HTTPException(409, 'This number already has an account. Sign in, or use Forgot PIN to set a new PIN.')
    stamp = now()
    pid = uid()
    ref = data.ref if data.ref and REF.fullmatch(data.ref) else None
    profile = PhoneProfile.from_mongo({'_id': pid, 'id': pid, 'phone': phone,
        'pin_hash': await run_in_threadpool(hash_pin, data.pin), 'created_at': stamp,
        'consent_at': stamp, 'last_seen_at': stamp, **signup_origin(request, data.source),
        **({'signup_ref': ref} if ref else {}),
        **({'marketing_consent': signup_consent(data.marketing_consent)} if data.marketing_consent else {})})
    try:
        await db.tejas_phone_profiles.insert_one(profile.to_mongo())
    except DuplicateKeyError:
        raise HTTPException(409, 'This number already has a profile. Sign in instead.')
    if surface(request):   # Phase 107 C: additive, X-JL-Surface only (NeetLive)
        await db.tejas_phone_profiles.update_one({'id': pid}, {'$set': {'surface': surface(request)}})
    track_server('account_created', pid, {'method': 'phone', 'exam': EP.slug().split('-')[0], 'ref': ref}, key=pid)
    result = await new_session(profile.model_dump(by_alias=True, exclude={'id', 'pin_hash'}), response)
    await end_previous(request)
    return result


async def replace_pin(u, phone, new_pin, response, action, extra=None):
    """New PIN, a fresh session here, every other session of this student signed out. Saved work stays."""
    version = u.get('pin_version', 0)
    hashed = await run_in_threadpool(hash_pin, new_pin)
    updated = await db.tejas_phone_profiles.find_one_and_update(
        {'id': u['id'], 'phone': phone, '$expr': {'$eq': [{'$ifNull': ['$pin_version', 0]}, version]}},
        {'$set': {'pin_hash': hashed, **(extra or {})}, '$inc': {'pin_version': 1}},
        return_document=ReturnDocument.AFTER, projection={'_id': 0, 'pin_hash': 0})
    if not updated:
        raise HTTPException(409, 'This PIN was changed a moment ago. Try again.')
    forget_student(user_id=u['id'])
    await audit(u['id'], action, u['id'])
    result = await new_session({**updated, 'role': 'student', 'access_type': 'unverified_phone'}, response)
    try:
        await db.tejas_sessions.delete_many({'user_id': u['id'], 'access_type': 'unverified_phone', '$or': [
            {'pin_version': {'$lt': updated['pin_version']}}, {'pin_version': {'$exists': False}}]})
    except PyMongoError:
        logging.getLogger(__name__).warning('Stale PIN sessions remain fenced; physical cleanup deferred to expiry.')
    from .rapid_fire_link import ended
    await ended(user_id=u['id'], reason='pin_changed')
    return result


async def live_paper_guard(user_id, what):
    """No PIN change while this student's live ranked paper (series day or live exam) is running."""
    from .canonical import database_now
    t = await database_now()
    if await db.tejas_attempts.find_one({'user_id': user_id, 'status': 'active', 'competition_end': {'$gt': t},
                                         '$or': [{'deadline': 0}, {'deadline': {'$gt': t}}]}, {'_id': 1}):
        raise HTTPException(409, f'A live ranked paper is running on this number. {what} works again after that paper ends.')


@router.post('/pin')
async def change_pin(data: PinChangePayload, request: Request, response: Response, u=Depends(current)):
    phone = normalize_phone(data.phone)
    if u.get('access_type') != 'unverified_phone' or phone != u.get('phone'):
        raise HTTPException(403, 'You can change only your own student PIN.')
    await limit_pin(phone, request, 'change')
    await live_paper_guard(u['id'], 'PIN change')
    return await replace_pin(u, phone, data.new_pin, response, 'student_pin_changed')


@router.post('/pin/reset')
async def reset_pin(data: PinChangePayload, request: Request, response: Response):
    """Forgot PIN: number + new PIN, no OTP and no old PIN (owner's choice). Signs the student in like sign-in does."""
    phone = normalize_phone(data.phone)
    await limit_pin(phone, request, 'reset')
    u = await db.tejas_phone_profiles.find_one({'phone': phone}, {'_id': 0, 'id': 1, 'pin_version': 1, 'blocked_at': 1, 'deleted_at': 1})
    if not u:
        raise HTTPException(404, 'No account with this number. Create one instead.')
    if u.get('blocked_at'):
        raise HTTPException(403, BLOCKED)
    if u.get('deleted_at'):
        raise HTTPException(403, GONE)
    await live_paper_guard(u['id'], 'Forgot PIN')
    result = await replace_pin(u, phone, data.new_pin, response, 'student_pin_reset_forgot',
                               {'pin_reset_at': now(), 'pin_reset_via': 'forgot_pin'})
    await end_previous(request)
    return result


class OwnerPinResetReceipt(BaseModel):
    ok: bool = True
    student_id: str
    pin_version: int
    old_sessions_revoked: bool = True


@router.post('/owner/student-pin-reset', response_model=OwnerPinResetReceipt)
async def owner_reset_pin(data: OwnerPinResetPayload, response: Response, u=Depends(owner)):
    response.headers['Cache-Control'] = 'private, no-store'
    phone = normalize_phone(data.phone)
    stamp = now()
    window = int(stamp // 900)
    for scope, identity, maximum in [('actor', u['id'], 10), ('target', phone, 5)]:
        key = hashlib.sha256(f'owner-pin-reset:{scope}:{identity}:{window}'.encode()).hexdigest()
        count = await increment(db.tejas_phone_limits, key, datetime.now(timezone.utc) + timedelta(minutes=30))
        if count > maximum:
            raise HTTPException(429, 'Too many PIN resets. Please wait before trying again.',
                                headers={'Retry-After': str(max(1, int((window + 1) * 900 - stamp) + 1))})
    hashed = await run_in_threadpool(hash_pin, data.new_pin)
    updated = await db.tejas_phone_profiles.find_one_and_update(
        {'phone': phone, 'role': {'$in': ['student', None]}, 'access_type': {'$in': ['unverified_phone', None]},
         '$expr': {'$eq': [{'$ifNull': ['$pin_version', 0]}, data.expected_pin_version]}},
        {'$set': {'pin_hash': hashed, 'pin_reset_by': u['id'], 'pin_reset_at': stamp}, '$inc': {'pin_version': 1}},
        return_document=ReturnDocument.AFTER, projection={'_id': 0, 'id': 1, 'pin_version': 1})
    if not updated:
        raise HTTPException(409, 'Student changed or is not resettable. Refresh the student list before trying again.')
    forget_student(user_id=updated['id'])
    try:
        await audit(u['id'], 'owner_student_pin_reset', updated['id'], f"pin_version={updated['pin_version']}")
    except PyMongoError:
        logging.getLogger(__name__).warning('PIN reset audit retained on profile; central audit delivery failed.')
    try:
        await db.tejas_sessions.delete_many({'user_id': updated['id'], 'access_type': 'unverified_phone', '$or': [
            {'pin_version': {'$lt': updated['pin_version']}}, {'pin_version': {'$exists': False}}]})
    except PyMongoError:
        logging.getLogger(__name__).warning('Reset student sessions remain version-fenced; physical cleanup deferred to expiry.')
    from .rapid_fire_link import ended
    await ended(user_id=updated['id'], reason='pin_changed')
    return OwnerPinResetReceipt(student_id=updated['id'], pin_version=updated['pin_version'])
