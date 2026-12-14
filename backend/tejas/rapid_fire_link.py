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
             'rapid_fire_link.set_switch': ('owner_only_rapid_fire_card_words', 'control', 'idempotent_set_audited')}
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
    from .phone import app_server
    if not app_server(request)[0]:
        raise HTTPException(403, SERVER_ONLY, headers=NO_STORE)


NOT_AVAILABLE = 'Rapid Fire is not available right now.'


def _back(return_to, **params):
    return return_to + '?' + urlencode(params)


@router.get('/rapid-fire/connect', include_in_schema=False)
async def connect(request: Request, return_to: str = Query(), state: str = Query(), challenge: str = Query(),
                  prompt: str = Query('none', pattern='^(none|login|signup)$')):
    if return_to not in RETURNS or not STATE.fullmatch(state) or not CHALLENGE.fullmatch(challenge):   # every bad value, any length: 400
        raise HTTPException(400, 'This Rapid Fire sign-in link is not valid.')
    try:
        await _limit(request, 'connect', 120)
    except HTTPException:   # too many bounces from one network: back as a guest, never an error page (app's ask, 8 Dec)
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
        raise HTTPException(400, GONE)
    alive = (await _alive([c])).get(c['sid'])
    if not alive:
        raise HTTPException(400, GONE)
    s, p = alive
    link = _token()
    until = s['expires_at'] if s['expires_at'].tzinfo else s['expires_at'].replace(tzinfo=timezone.utc)
    await links.insert_one({'_id': _hash(link), 'sid': c['sid'], 'user_id': c['user_id'], 'created_at': now(), 'ended_at': None,
                            'expires_at': until + timedelta(days=1)})
    return {'link': link, 'student': {'id': p['id'], 'name': p.get('display_name') or p.get('name') or 'Learner', 'mobile': p['phone']}}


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
    return {'links': {i: hashed.get(i) in on for i in asked}}


async def _push(hashes, reason):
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
    return {'one_sign_in': await is_on()}


@router.put('/admin/rapid-fire')
async def set_switch(body: Switch, u=Depends(owner)):
    await flags.update_one({'_id': 'rapid_fire'}, {'$set': {'on': body.on, 'by': u['id'], 'at': now()}}, upsert=True)
    await audit(u['id'], 'Rapid Fire one sign-in switch', 'rapid_fire', 'on' if body.on else 'off')
    return {'on': body.on, 'message': 'Rapid Fire card: naye shabd On (app team ka hissa live hai).' if body.on
            else 'Rapid Fire card: aaj jaise shabd.'}
