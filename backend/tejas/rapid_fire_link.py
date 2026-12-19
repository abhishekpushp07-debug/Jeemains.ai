"""Rapid Fire with no sign-in wall, Phase 1: the website's half (owner's plan, 7 Dec 2026). Rapid Fire lives on the app's own address,
so it cannot see the jeelive.ai sign-in; these doors let it follow that sign-in without a screen and without anything personal in a link.
- GET  /api/rapid-fire/connect   a top-level visit sent by Rapid Fire: back to its one registered return address with a one-time code
  (a student is signed in in this browser) or guest=1 (nobody, or a staff login). prompt=login / signup first opens the normal sign-in
  or sign-up for a visitor, then comes back here (frontend /rapid-fire/continue).
- POST /api/rapid-fire/exchange  Rapid Fire's server swaps the code (+ its PKCE verifier) once for a link id and the student.
- POST /api/rapid-fire/check     Rapid Fire's server asks which link ids are still signed in on the website: the truth.
  Both answer only Rapid Fire's server (its APP_SERVER_KEY in X-JL-Relay, as every app-server door); the push carries it too.
- ended(): a website sign-in ended (sign-out, another sign-in in that browser, PIN change, Forgot PIN, owner PIN reset, block, delete):
  its links end at once and Rapid Fire's server hears of it (POST {JEELIVE_APP_API}/rf/website-signout, a hint it confirms with check).
A link lives exactly as long as the website session it came from; nothing here changes how a website sign-in works or lasts.
Codes and link ids are kept only as SHA-256. The owner's switch changes only the Rapid Fire card's words (docs/app_reply_rf_v2)."""
import asyncio
import base64
import hashlib
import logging
import os
import re
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
import jwt
from cryptography.exceptions import InvalidTag
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.routing import APIRoute
from pydantic import Field

from .auth import owner
from .db import audit, db, now
from .rate_limits import increment
from .request_contracts import Payload

DOORS = {'/api/rapid-fire/connect', '/api/rapid-fire/exchange', '/api/rapid-fire/check'}


class _DoorRoute(APIRoute):
    """NeetLive Phase 7: with no Rapid Fire return address or no app server, the three doors answer "not available"
    before reading anything (no body check, no request)."""
    def get_route_handler(self):
        handler = super().get_route_handler()
        if self.path not in DOORS:
            return handler

        async def gated(request):
            if _neet():   # Phase 113: NeetLive's own doors; the server doors read nothing before the Rapid Fire key is checked
                if self.path != '/api/rapid-fire/connect':
                    refused = await _rf_gate(request, self.path.rsplit('/', 1)[-1])
                    if refused:
                        return refused
                return await handler(request)
            if not RETURNS or not APP_API:
                return JSONResponse({'detail': NOT_AVAILABLE}, status_code=503, headers={'Retry-After': '3600', **NO_STORE})
            return await handler(request)
        return gated


router = APIRouter(prefix='/api', tags=['Rapid Fire sign-in'], route_class=_DoorRoute)
flags, codes, links = db.tejas_site_flags, db.tejas_rf_codes, db.tejas_rf_links
APP_API = os.environ['JEELIVE_APP_API'].rstrip('/')
if __import__('tejas.exam_profile', fromlist=['profile']).profile().get('witcircle'):   # NeetLive (Phase 84): never JeeLive's Rapid Fire server
    APP_API = ''
RETURNS = frozenset(u.strip() for u in os.environ['RAPID_FIRE_RETURN_URLS'].split(',') if u.strip())
CODE_SECONDS, PUSH_WAITS = 60, (0, 2, 10)
TOKEN = r'^[A-Za-z0-9_-]{43}$'                 # one-time codes and link ids: 32 random bytes, base64url
STATE = re.compile(r'^[A-Za-z0-9_-]{16,128}$')
CHALLENGE = re.compile(r'^[A-Za-z0-9_-]{43}$')  # PKCE S256
NO_STORE = {'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer'}
GONE = 'This Rapid Fire sign-in code is not valid any more. Ask the website again.'
SERVER_ONLY = "Only Rapid Fire's server can ask this."
_READ = ('public_rapid_fire_sign_in_no_personal_data', 'normal', 'read')
CONTRACTS = {'rapid_fire_link.connect': _READ, 'rapid_fire_link.state': _READ,
             'rapid_fire_link.exchange': ('rapid_fire_server_one_time_code_pkce', 'normal', 'single_use_code'),
             'rapid_fire_link.check': ('rapid_fire_server_link_status', 'normal', 'read_ends_dead_links'),
             'rapid_fire_link.set_switch': ('owner_only_rapid_fire_card_words', 'control', 'idempotent_set_audited'),
             'rapid_fire_link.rf_keys_list': ('owner_only_rapid_fire_key_fingerprints_never_a_key', 'normal', 'read'),
             'rapid_fire_link.rf_key_create': ('owner_only_rapid_fire_key_shown_once_encrypted', 'control', 'audited_insert'),
             'rapid_fire_link.rf_key_retire': ('owner_only_rapid_fire_key_retire_never_the_last', 'control', 'audited_set')}
_pushes = set()


class Exchange(Payload):
    code: str = Field(pattern=TOKEN)
    verifier: str = Field(pattern=r'^[A-Za-z0-9._~-]{43,128}$')
    return_to: str = Field(max_length=300)


class Check(Payload):
    links: list[str] = Field(min_length=1, max_length=500)


class Switch(Payload):
    on: bool


MODELS = {'rapid_fire_link.exchange': Exchange, 'rapid_fire_link.check': Check, 'rapid_fire_link.set_switch': Switch}


def _hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


def _token():
    return secrets.token_urlsafe(32)


def _challenge(verifier):
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()


async def _limit(request, action, per_minute):
    from .phone import client_ip
    minute = int(now() // 60)
    key = _hash(f'rapid-fire:{action}:{client_ip(request) or "-"}:{minute}')
    if await increment(db.tejas_login_limits, key, datetime.now(timezone.utc) + timedelta(minutes=2)) > per_minute:
        raise HTTPException(429, 'Too many Rapid Fire sign-in requests. Wait a minute.', headers={'Retry-After': '60'})


async def _who(request, jar):
    """(user, sid) signed in in this browser, or (None, None). The same answer as /api/auth/session (it may renew the website's own
    cookies into jar, exactly as that door does); the sid is read from the browser's own website cookie."""
    from .auth import session
    u = (await session(request, jar))['user']
    if not u:
        return None, None
    for name in ('access_token', 'refresh_token'):
        try:
            p = jwt.decode(request.cookies.get(name) or '', os.environ['JWT_SECRET'], algorithms=['HS256'], options={'verify_exp': False})
        except jwt.PyJWTError:
            continue
        if p.get('sub') == u['id'] and p.get('sid'):
            return u, p['sid']
    return None, None


def _server_only(request):
    if _neet():   # Phase 113: NeetLive's door gate has already checked the Rapid Fire key (app keys never open these doors)
        return
    from .phone import app_server
    if not app_server(request)[0]:
        raise HTTPException(403, SERVER_ONLY, headers=NO_STORE)


NOT_AVAILABLE = 'Rapid Fire is not available right now.'


def _back(return_to, **params):
    return return_to + '?' + urlencode(params)


@router.get('/rapid-fire/connect', include_in_schema=False)
async def connect(request: Request, return_to: str = Query(), state: str = Query(), challenge: str = Query(),
                  prompt: str = Query('none', pattern='^(none|login|signup)$')):
    if return_to not in (_neet_returns() if _neet() else RETURNS) or not STATE.fullmatch(state) or not CHALLENGE.fullmatch(challenge):   # every bad value, any length: 400
        raise HTTPException(400, 'This Rapid Fire sign-in link is not valid.')
    try:
        await _limit(request, 'connect', 120)
    except HTTPException:   # too many bounces from one network: back as a guest, never an error page (app's ask, 8 Dec)
        return RedirectResponse(_back(return_to, guest='1', state=state), 302, headers=NO_STORE)
    if _neet() and not await _rf_keys():   # Phase 113 REQ-772: no Rapid Fire key yet, so no code nobody could use
        return RedirectResponse(_back(return_to, guest='1', state=state), 302, headers=NO_STORE)
    jar = Response()
    u, sid = await _who(request, jar)
    if u and u.get('access_type') == 'unverified_phone':
        code = _token()
        await codes.insert_one({'_id': _hash(code), 'sid': sid, 'user_id': u['id'], 'challenge': challenge, 'return_to': return_to,
                                'used_at': None, 'expires_at': datetime.now(timezone.utc) + timedelta(seconds=CODE_SECONDS)})
        target = _back(return_to, code=code, state=state)
    elif prompt != 'none' and not u:
        here = '/rapid-fire/continue?' + urlencode({'return_to': return_to, 'state': state, 'challenge': challenge})
        target = ('/signup' if prompt == 'signup' else '/login') + '?' + urlencode({'next': here})
    else:  # nobody, or a staff login (staff play Rapid Fire as guests)
        target = _back(return_to, guest='1', state=state)
    r = RedirectResponse(target, 302, headers=NO_STORE)
    r.raw_headers.extend(h for h in jar.raw_headers if h[0] == b'set-cookie')
    return r


async def _alive(rows):
    """{sid: (session, profile)} for the rows (codes or links) whose website session is still signed in: not signed out, not run out,
    not switched off, its PIN not changed since, the student not blocked or deleted. The same test /api/auth/me makes."""
    sids = list({r['sid'] for r in rows})
    if not sids:
        return {}
    sess = {s['id']: s async for s in db.tejas_sessions.find(
        {'id': {'$in': sids}, 'access_type': 'unverified_phone', 'revoked_at': None, 'expires_at': {'$gt': datetime.now(timezone.utc)}},
        {'_id': 0, 'id': 1, 'user_id': 1, 'pin_version': 1, 'expires_at': 1})}
    people = {p['id']: p async for p in db.tejas_phone_profiles.find(
        {'id': {'$in': list({s['user_id'] for s in sess.values()})}},
        {'_id': 0, 'id': 1, 'phone': 1, 'name': 1, 'display_name': 1, 'pin_version': 1, 'blocked_at': 1, 'deleted_at': 1})}
    out = {}
    for r in rows:
        s = sess.get(r['sid'])
        p = people.get(s['user_id']) if s else None
        if (s and p and s['user_id'] == r['user_id'] and not p.get('blocked_at') and not p.get('deleted_at')
                and type(s.get('pin_version', 0)) is int and s.get('pin_version', 0) == p.get('pin_version', 0)):
            out[r['sid']] = (s, p)
    return out


@router.post('/rapid-fire/exchange')
async def exchange(body: Exchange, request: Request, response: Response):
    response.headers.update(NO_STORE)
    _server_only(request)
    await _limit(request, 'exchange', 3000)
    c = await codes.find_one_and_update({'_id': _hash(body.code), 'used_at': None, 'expires_at': {'$gt': datetime.now(timezone.utc)}},
                                        {'$set': {'used_at': now()}})   # used once; the record expires by itself (TTL)
    if not c or c['return_to'] != body.return_to or not secrets.compare_digest(_challenge(body.verifier), c['challenge']):
        await _meter('exchange', 'refused: code not valid')
        raise HTTPException(400, GONE)
    alive = (await _alive([c])).get(c['sid'])
    if not alive:
        await _meter('exchange', 'refused: code not valid')
        raise HTTPException(400, GONE)
    s, p = alive
    link = _token()
    until = s['expires_at'] if s['expires_at'].tzinfo else s['expires_at'].replace(tzinfo=timezone.utc)
    await links.insert_one({'_id': _hash(link), 'sid': c['sid'], 'user_id': c['user_id'], 'created_at': now(), 'ended_at': None,
                            'expires_at': until + timedelta(days=1)})
    name = p.get('display_name') or p.get('name') or 'Learner'
    if _neet():   # Phase 113 REQ-762/763: the stable id and the first name only, never the phone
        await _meter('exchange', 'ok')
        return {'student': {'id': p['id'], 'name': (name.split() or ['Learner'])[0]}, 'link': link}
    return {'link': link, 'student': {'id': p['id'], 'name': name, 'mobile': p['phone']}}


@router.post('/rapid-fire/check')
async def check(body: Check, request: Request, response: Response):
    response.headers.update(NO_STORE)
    _server_only(request)
    await _limit(request, 'check', 3000)
    asked = list(dict.fromkeys(body.links))
    hashed = {i: _hash(i) for i in asked if re.fullmatch(TOKEN, i)}
    rows = {r['_id']: r for r in await links.find({'_id': {'$in': list(hashed.values())}}, {'_id': 1, 'sid': 1, 'user_id': 1, 'ended_at': 1}).to_list(500)}
    open_rows = [r for r in rows.values() if not r.get('ended_at')]
    alive = await _alive(open_rows)
    dead = [r['_id'] for r in open_rows if r['sid'] not in alive]
    if dead:
        await links.update_many({'_id': {'$in': dead}, 'ended_at': None}, {'$set': {'ended_at': now(), 'ended_reason': 'ended'}})
    on = {h for h, r in rows.items() if not r.get('ended_at') and r['sid'] in alive}
    await _meter('check', f'ok: {len(asked)} links')
    return {'links': {i: hashed.get(i) in on for i in asked}}


async def _push(hashes, reason):
    if _neet():
        return await _neet_push(hashes)
    if not APP_API:  # no app server configured: nothing to tell, no request
        return
    for wait in PUSH_WAITS:
        await asyncio.sleep(wait)
        try:
            from .phone import APP_RELAY_HEADER
            key = {APP_RELAY_HEADER: os.environ['APP_SERVER_KEY']} if len(os.environ.get('APP_SERVER_KEY', '')) >= 24 else {}
            async with httpx.AsyncClient(timeout=5.0, headers={'User-Agent': 'jeelive-website-rapid-fire/1.0', **key}) as c:
                r = await c.post(APP_API + '/rf/website-signout', json={'links_sha256': hashes, 'reason': reason})
            if r.status_code < 500 and r.status_code != 429:
                return
        except httpx.HTTPError:
            pass
    logging.getLogger(__name__).info('Rapid Fire was not told of %d ended links (%s); its check will say so.', len(hashes), reason)


async def ended(*, sid=None, user_id=None, reason):
    """A website sign-in ended: its Rapid Fire links end now and Rapid Fire's server hears of it. Never raises: the sign-out, PIN
    change, block or delete that called it always carries on."""
    try:
        q = {'ended_at': None, **({'sid': sid} if sid else {'user_id': user_id})}
        hashes = [r['_id'] for r in await links.find(q, {'_id': 1}).to_list(1000)]
        if not hashes:
            return
        await links.update_many({'_id': {'$in': hashes}, 'ended_at': None}, {'$set': {'ended_at': now(), 'ended_reason': reason}})
        task = asyncio.get_running_loop().create_task(_push(hashes, reason))
        _pushes.add(task)
        task.add_done_callback(_pushes.discard)
    except Exception:  # noqa: BLE001
        logging.getLogger(__name__).warning('Rapid Fire links of an ended sign-in were not closed here; their check closes them.', exc_info=True)


async def is_on():
    return bool((await flags.find_one({'_id': 'rapid_fire'}, {'on': 1}) or {}).get('on'))


@router.get('/rapid-fire/state')
async def state():
    if _neet():   # Phase 113 REQ-754: the app's health answer; one_sign_in stays as an additive field
        return {'ok': True, 'one_sign_in': await is_on()}
    return {'one_sign_in': await is_on()}


@router.put('/admin/rapid-fire')
async def set_switch(body: Switch, u=Depends(owner)):
    await flags.update_one({'_id': 'rapid_fire'}, {'$set': {'on': body.on, 'by': u['id'], 'at': now()}}, upsert=True)
    await audit(u['id'], 'Rapid Fire one sign-in switch', 'rapid_fire', 'on' if body.on else 'off')
    return {'on': body.on, 'message': 'Rapid Fire card: naye shabd On (app team ka hissa live hai).' if body.on
            else 'Rapid Fire card: aaj jaise shabd.'}


# Phase 113 (NeetLive only): the app team's NEET contract. Its own Rapid Fire key (not APP_SERVER_KEY, not a Phase 107 app key) opens
# exchange / check and goes on the sign-out push, so it is stored encrypted (AES-GCM, key derived from JWT_SECRET), plus its SHA-256 to match.
rf_keys = db.tejas_rf_keys
RF_HEADER, RF_MAX = 'x-jl-relay', 2
RF_LOCK = asyncio.Lock()   # one key change at a time in this process; the count re-check after each write covers other processes


def _neet():
    from .exam_profile import profile
    return bool(profile().get('witcircle'))


def _neet_returns():
    from .exam_site import SITE
    env = frozenset(u.strip() for u in os.environ.get('RAPID_FIRE_RETURN_URLS', '').split(',') if u.strip())
    return env or frozenset(filter(None, [SITE.get('rapid_fire_return')]))


def _aes():
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    k = HKDF(algorithm=hashes.SHA256(), length=32, salt=b'neetlive-rf-key', info=b'rapid-fire-key-at-rest-v1').derive(os.environ['JWT_SECRET'].encode())
    return AESGCM(k)


def _seal(raw):
    nonce = secrets.token_bytes(12)
    return base64.b64encode(nonce + _aes().encrypt(nonce, raw.encode(), b'rf-key')).decode()


def _open(sealed):
    b = base64.b64decode(sealed)
    return _aes().decrypt(b[:12], b[12:], b'rf-key').decode()


async def _rf_keys():
    return [k async for k in rf_keys.find({'retired_at': None}, {'_id': 0}).sort('created_at', -1)]


async def _meter(kind, result):
    if _neet():
        await flags.update_one({'_id': 'rapid_fire_meter'}, {'$set': {kind: {'at': now(), 'result': result}}}, upsert=True)


async def _rf_gate(request, kind):
    """None when the request carries an active Rapid Fire key; else the wrapped 503 (no key made yet) or 403 (no / wrong key)."""
    from .contracts import error_response
    active = await _rf_keys()
    if not active:
        r = error_response(NOT_AVAILABLE, 503, 'http_503')
        r.headers.update({'Retry-After': '3600', **NO_STORE})
        return r
    got = request.headers.get(RF_HEADER, '')
    d = _hash(got) if got else ''
    if not any(secrets.compare_digest(d, k['hash']) for k in active):
        await _meter(kind, 'refused: wrong or missing key')
        r = error_response(SERVER_ONLY, 403, 'http_403')
        r.headers.update(NO_STORE)
        return r
    return None


async def rf_pregate(scope):
    """The body-limits middleware asks this before reading a body: on NeetLive, the 503 / 403 refusal (or None to go on)."""
    if not _neet():
        return None
    return await _rf_gate(Request(scope), scope['path'].rsplit('/', 1)[-1])


async def _neet_push(hashes):
    from .exam_site import SITE
    url = os.environ.get('RAPID_FIRE_SIGNOUT_URL', '').strip() or SITE.get('rapid_fire_signout') or ''
    keys = [k for k in await _rf_keys() if k.get('sealed')]
    if not url or not keys:   # no key made yet: links are ended here, the app's check says false
        return
    result = 'not delivered'
    for wait in PUSH_WAITS:
        await asyncio.sleep(wait)
        for k in keys:   # newest first; while rotating, the app may still hold the older key
            try:
                async with httpx.AsyncClient(timeout=5.0, headers={'User-Agent': 'neetlive-website-rapid-fire/1.0', 'X-JL-Relay': _open(k['sealed'])}) as c:
                    r = await c.post(url, json={'links_sha256': hashes, 'reason': 'signed_out'})
            except InvalidTag:   # JWT_SECRET changed since the key was made: the owner makes a new key
                result = 'not delivered: key unreadable (make a new key)'
                continue
            except (httpx.HTTPError, ValueError):
                result = 'not delivered: no answer'
                continue
            result = f'answer {r.status_code}'
            if r.status_code in (401, 403):
                continue
            if r.status_code < 500 and r.status_code != 429:
                await _meter('push', f'delivered ({r.status_code}): {len(hashes)} links')
                return
            break
    await _meter('push', f'{result} after {len(PUSH_WAITS)} tries: {len(hashes)} links (check says false)')
    logging.getLogger(__name__).info('Rapid Fire was not told of %d ended links; its check will say so.', len(hashes))


def _rf_row(k):
    return {'id': k['id'], 'fingerprint': k['fingerprint'], 'created_at': k['created_at'], 'retired_at': k.get('retired_at'),
            'active': not k.get('retired_at')}


def _rf_only():
    if not _neet():
        raise HTTPException(404, 'Not Found')


@router.get('/admin/rapid-fire-keys')
async def rf_keys_list(u=Depends(owner)):
    _rf_only()
    rows = [_rf_row(k) async for k in rf_keys.find({}, {'_id': 0, 'sealed': 0, 'hash': 0}).sort('created_at', -1)]
    meter = await flags.find_one({'_id': 'rapid_fire_meter'}, {'_id': 0}) or {}
    return {'keys': rows, 'active': sum(r['active'] for r in rows), 'max_active': RF_MAX,
            'meter': {k: meter.get(k) for k in ('exchange', 'check', 'push')}}


@router.post('/admin/rapid-fire-keys')
async def rf_key_create(u=Depends(owner)):
    _rf_only()
    async with RF_LOCK:
        return await _rf_create(u)


async def _rf_create(u):
    full = HTTPException(409, 'Do Rapid Fire keys pehle se chal rahi hain. Pehle purani retire karo, phir nayi banao.')
    if await rf_keys.count_documents({'retired_at': None}) >= RF_MAX:
        raise full
    raw = secrets.token_urlsafe(32)   # 43 characters
    d = _hash(raw)
    doc = {'id': secrets.token_hex(8), 'hash': d, 'sealed': _seal(raw), 'fingerprint': _hash('fp:' + d)[:10], 'created_at': now(),
           'created_by': u['id'], 'retired_at': None}
    await rf_keys.insert_one(dict(doc))
    if await rf_keys.count_documents({'retired_at': None}) > RF_MAX:   # two creates at once: the later one steps back
        await rf_keys.delete_one({'id': doc['id']})
        raise full
    await audit(u['id'], 'rapid_fire_key_created', doc['id'], 'fingerprint ' + doc['fingerprint'])
    return {'key': raw, 'shown_once': True, **_rf_row(doc)}


@router.post('/admin/rapid-fire-keys/{kid}/retire')
async def rf_key_retire(kid: str, u=Depends(owner)):
    _rf_only()
    async with RF_LOCK:
        return await _rf_retire(kid, u)


async def _rf_retire(kid, u):
    k = await rf_keys.find_one({'id': kid, 'retired_at': None}, {'_id': 0, 'sealed': 0})
    if not k:
        raise HTTPException(404, 'Yeh key nahi mili ya pehle hi retire ho chuki hai.')
    last = HTTPException(409, 'Aakhri chalti Rapid Fire key retire nahi ho sakti. Pehle nayi key banao aur app mein lagao.')
    if await rf_keys.count_documents({'retired_at': None}) <= 1:
        raise last
    at = now()
    await rf_keys.update_one({'id': kid, 'retired_at': None}, {'$set': {'retired_at': at, 'retired_by': u['id']}})
    if not await rf_keys.count_documents({'retired_at': None}):   # two retires at once: this one steps back, one key stays active
        await rf_keys.update_one({'id': kid, 'retired_at': at}, {'$set': {'retired_at': None}, '$unset': {'retired_by': 1}})
        raise last
    await audit(u['id'], 'rapid_fire_key_retired', kid, 'fingerprint ' + k['fingerprint'])
    return _rf_row(await rf_keys.find_one({'id': kid}, {'_id': 0, 'sealed': 0, 'hash': 0}))
