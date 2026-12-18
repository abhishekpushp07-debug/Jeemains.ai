"""Witcircle inbound relays v1 (Phase 84, Witcircle → NeetLive; contract memory/neetlive/WITCIRCLE_INBOUND_V1.md).
Witcircle hosts Rank (NEET rank and college predictor, Dream, Mission counts) and Rapid Fire; the website shows them through these
relays. Server to server, signed with the feed v1 HMAC (WITCIRCLE_FEED_KEY) to WITCIRCLE_SERVER_URL; a student is only the feed
pseudonym. 3 s timeout; 5 failures in 60 s open a breaker for 30 s. Any failure is a calm 503 "try again", never a sign-out. Replies are
sanitised (no phone, no other student's name, no non-NEET exam row) and shape-checked before the website shows anything.
Never JeeLive's app server, never Tribe: on NeetLive the JeeLive connector's address is blank (app_connect)."""
import asyncio
import hashlib
import json
import os
import re
import secrets
import time
from collections import deque
from datetime import datetime, timedelta, timezone

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse

from . import feed_core as FC
from .auth import current, owner
from .db import audit, db
from .request_contracts import Payload

router = APIRouter(prefix='/api', tags=['Witcircle relays v1'])
URL_ENV = 'WITCIRCLE_SERVER_URL'
EXAM = 'neet-ug'
TIMEOUT = 3.0
FAILS, WINDOW, OPEN_FOR = 5, 60, 30
CALM = 'Abhi jud nahi paaya. Thodi der baad try karein.'
NO_STORE = {'Cache-Control': 'no-store'}
SWITCHES = {'rank': 'witcircle_rank', 'rapid_fire': 'witcircle_rapid_fire'}
RLOG = db.tejas_relay_log
_state = {'fails': deque(), 'open_until': 0.0, 'opened': 0}
_http = {}
_flags = {}
_ready = {}
_OWN = 'owner_only_witcircle_relay_switches'
_STU = 'student_witcircle_relay_pseudonym_only_calm_503'
CONTRACTS = {'witcircle_relay.status': ('public_witcircle_switch_state_no_secrets', 'normal', 'read'),
             'witcircle_relay.rank_meta': ('public_witcircle_rank_meta_relay', 'normal', 'read'),
             'witcircle_relay.rank_predict': ('public_witcircle_rank_predict_relay_no_identity', 'normal', 'read'),
             'witcircle_relay.dream': (_STU, 'normal', 'read'), 'witcircle_relay.mission': (_STU, 'normal', 'read'),
             'witcircle_relay.rapid_fire': (_STU, 'normal', 'read'),
             'witcircle_relay.owner_relays': (_OWN, 'control', 'idempotent_set_audited')}


class Predict(Payload):
    score: int
    category: str = 'General'
    state: str = ''


class Relays(Payload):
    rank: bool | None = None
    rapid_fire: bool | None = None


MODELS = {'witcircle_relay.rank_predict': Predict, 'witcircle_relay.owner_relays': Relays}


def server():
    return os.environ.get(URL_ENV, '').strip().rstrip('/')


def client():
    """One pooled client; tests hand in a transport (the stand-in) through `_http['transport']`."""
    c = _http.get('c')
    if c is None or c.is_closed:
        c = httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT, connect=1.5), transport=_http.get('transport'),
                              limits=httpx.Limits(max_connections=50, max_keepalive_connections=10), headers={'User-Agent': 'neetlive-witcircle-relay/1'})
        _http['c'] = c
    return c


async def switch(name):
    hit = _flags.get(name)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    v = bool((await FC.FLAGS.find_one({'_id': SWITCHES[name]}, {'on': 1}) or {}).get('on'))
    _flags[name] = (time.monotonic() + 3, v)
    return v


def breaker():
    t = time.time()
    while _state['fails'] and _state['fails'][0] < t - WINDOW:
        _state['fails'].popleft()
    return {'state': 'open' if t < _state['open_until'] else 'closed', 'open_until': _state['open_until'] or None,
            'recent_failures': len(_state['fails'])}


async def _fail(door, reason, ms):
    t = time.time()
    _state['fails'].append(t)
    while _state['fails'] and _state['fails'][0] < t - WINDOW:
        _state['fails'].popleft()
    if len(_state['fails']) >= FAILS and t >= _state['open_until']:
        _state['open_until'], _state['opened'] = t + OPEN_FOR, _state['opened'] + 1
        _state['fails'].clear()
    try:
        if not _ready.get('i'):
            await RLOG.create_index('at', expireAfterSeconds=7 * 86400)
            _ready['i'] = True
        await RLOG.insert_one({'at': datetime.now(timezone.utc), 'door': door, 'reason': reason, 'ms': round(ms, 1)})
    except Exception:  # noqa: BLE001  the log never breaks the calm answer
        FC.log.warning('relay log write failed for %s', door)


def calm(off=False):
    return JSONResponse({'off': off, 'retry': not off, 'message': CALM}, status_code=503, headers={'Retry-After': '30' if off else '5', **NO_STORE})


def signed(method, path, query, body=b''):
    ts, nonce = str(int(time.time())), secrets.token_urlsafe(18)
    q = FC.query_of(sorted(query.items()))
    text = FC.canonical(ts, nonce, method, path, q) + (f'\n{hashlib.sha256(body).hexdigest()}' if method != 'GET' else '')
    import hmac
    return {'X-Feed-Timestamp': ts, 'X-Feed-Nonce': nonce, 'X-Feed-Signature': hmac.new(FC.key().encode(), text.encode(), hashlib.sha256).hexdigest(),
            **({'X-Feed-Body-SHA256': hashlib.sha256(body).hexdigest(), 'Content-Type': 'application/json'} if method != 'GET' else {})}


SECRET_KEYS = {'phone', 'mobile', 'phone_number', 'pin', 'email', 'session', 'token', 'cookie', 'user_id', 'student_name', 'display_name', 'full_name',
               'first_name', 'last_name', 'students', 'friends', 'leaderboard', 'contacts'}
COLLEGE_KEYS = {'college', 'state', 'quota', 'course', 'closing_rank', 'chance', 'seats', 'type'}
PHONE = re.compile(r'(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)')
FOREIGN = re.compile(r'\b(JEE|IIT|IITs|JoSAA|BITSAT|COMEDK|WBJEE|NIT|NITs|IIIT|Mathematics|Maths)\b', re.I)
NEET = {'neet-ug', 'neet ug', 'neet'}


def clean(v):
    """Drops what must never reach the website: phones, PINs, sessions, other students' names, non-NEET exam rows."""
    if isinstance(v, dict):
        if 'exam' in v and str(v['exam']).strip().lower() not in NEET:
            return None
        out = {}
        for k, x in v.items():
            if k.lower() in SECRET_KEYS or (k.lower() == 'name' and not (COLLEGE_KEYS & set(v))):
                continue
            x = clean(x)
            if x is not None:
                out[k] = x
        return out
    if isinstance(v, list):
        # a row naming another exam goes whole (checked before its fields are cleaned)
        return [y for y in (clean(x) for x in v if not (isinstance(x, (dict, str)) and FOREIGN.search(json.dumps(x, default=str)))) if y is not None]
    if isinstance(v, str):
        return None if PHONE.search(v) or FOREIGN.search(v) else v
    return v


ALLOW = {   # per door, the only fields that may reach the website ('*' = any key, its value checked)
    'rank/meta': {'exam': str, 'year': int, 'max': int, 'categories': [str], 'states': [str]},
    'rank/predict': {'exam': str, 'rank': {'low': int, 'expected': int, 'high': int},
                     'colleges': [{'name': str, 'state': str, 'quota': str, 'course': str, 'closing_rank': int, 'chance': str}]},
    'dream': {'exam': str, 'meter': {'score': int, 'max': int, 'mocks': int}, 'dreams': [{'college': str, 'needed': int}]},
    'mission': {'exam': str, 'counts': {'*': int}},
    'rapid-fire': {'exam': str, 'title': str, 'play_url': str, 'live_players': int}}


def project(v, spec):
    """Keeps only the allowed fields; a number that looks like a phone (≥ 10 digits) never passes."""
    if isinstance(spec, dict):
        if not isinstance(v, dict):
            return None
        out = {}
        for k, x in v.items():
            sub = spec.get(k, spec.get('*'))
            if sub is None or not isinstance(k, str) or len(k) > 40:
                continue
            y = project(x, sub)
            if y is not None:
                out[k] = y
        return out
    if isinstance(spec, list):
        return [y for y in (project(x, spec[0]) for x in v) if y is not None][:200] if isinstance(v, list) else None
    if spec is int:
        return v if isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v) < 10 ** 9 else None
    return v[:300] if isinstance(v, str) else None


def _num(x, lo=None, hi=None):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and (lo is None or x >= lo) and (hi is None or x <= hi)


DEFAULTS = {'rank/predict': {'colleges': []}, 'dream': {'dreams': []}, 'rank/meta': {'categories': [], 'states': []}}
SHAPES = {'rank/meta': lambda d: isinstance(d, dict) and d.get('exam') == EXAM and _num(d.get('max'), 720, 720),
          'rank/predict': lambda d: isinstance(d, dict) and isinstance(d.get('rank'), dict) and _num(d['rank'].get('expected'), 1)
          and isinstance(d.get('colleges'), list),
          'dream': lambda d: isinstance(d, dict) and isinstance(d.get('meter'), dict) and _num(d['meter'].get('score'), 0, 720) and d['meter'].get('max') == 720,
          'mission': lambda d: isinstance(d, dict) and isinstance(d.get('counts'), dict) and all(_num(v, 0) for v in d['counts'].values()),
          'rapid-fire': lambda d: isinstance(d, dict) and isinstance(d.get('play_url'), str) and d['play_url'].startswith('https://')}


async def relay(door, service, method='GET', query=None, body=None):
    """Witcircle's answer to one door, sanitised and shape-checked, or a calm 503 (off / try again)."""
    if not server() or not FC.key() or not await switch(service):
        return calm(off=True)
    t0 = time.perf_counter()
    if breaker()['state'] == 'open':
        return calm()
    query, raw = dict(query or {}), json.dumps(body, separators=(',', ':')).encode() if body is not None else b''
    path = f'/inbound/v1/{EXAM}/{door}'
    from urllib.parse import urlsplit
    signed_path = urlsplit(server()).path.rstrip('/') + path   # an address with a path prefix signs the full request path
    try:
        r = await asyncio.wait_for(client().request(method, server() + path, params=query, content=raw if method != 'GET' else None,
                                                    headers=signed(method, signed_path, query, raw)), TIMEOUT)
    except (httpx.HTTPError, asyncio.TimeoutError):
        await _fail(door, 'timeout', (time.perf_counter() - t0) * 1000)
        return calm()
    if r.status_code != 200:
        await _fail(door, f'http_{r.status_code}', (time.perf_counter() - t0) * 1000)
        return calm()
    try:
        data = project(clean(r.json()), ALLOW[door])
        if isinstance(data, dict):   # Phase 99 L: a missing optional list is an empty list, calmly
            data = {**DEFAULTS.get(door, {}), **data}
        if not SHAPES[door](data):
            raise ValueError('shape')
    except (ValueError, TypeError, KeyError):
        await _fail(door, 'malformed', (time.perf_counter() - t0) * 1000)
        return calm()
    _state['fails'].clear()
    return JSONResponse({**data, 'off': False}, headers=NO_STORE)


@router.get('/witcircle/status')
async def status():
    """Which Witcircle entries the website shows (navigation). Never the address or the key."""
    return {'rank': await switch('rank'), 'rapid_fire': await switch('rapid_fire')}


PER_MIN = 30
_hits = {}


def limited(request):
    """The public rank doors: at most 30 a minute per address, so nobody can push Witcircle (and trip everyone's breaker) through NeetLive."""
    if request is None:
        return False
    ip = (request.headers.get('x-forwarded-for') or (request.client.host if request.client else '')).split(',')[0].strip()
    t = time.time()
    q = _hits.setdefault(ip, deque())
    while q and q[0] < t - 60:
        q.popleft()
    if len(q) >= PER_MIN:
        return True
    q.append(t)
    if len(_hits) > 20000:
        _hits.clear()
    return False


def slow_down():
    return JSONResponse({'off': False, 'retry': True, 'message': CALM}, status_code=429, headers={'Retry-After': '60', **NO_STORE})


@router.get('/witcircle/rank/meta')
async def rank_meta(request: Request = None):
    if limited(request):
        return slow_down()
    return await relay('rank/meta', 'rank')


@router.post('/witcircle/rank/predict')
async def rank_predict(body: Predict, request: Request):
    if limited(request):
        return slow_down()
    if not 0 <= body.score <= 720:
        raise HTTPException(422, 'Score 0 se 720 ke beech hona chahiye.')
    return await relay('rank/predict', 'rank', 'POST', body={'score': body.score, 'category': body.category[:40], 'state': body.state[:40]})


@router.get('/witcircle/dream')
async def dream(u=Depends(current)):
    await FC.ensure()
    return await relay('dream', 'rank', query={'student': FC.pseudonym(u['id'])})


@router.get('/witcircle/mission')
async def mission(u=Depends(current)):
    await FC.ensure()
    return await relay('mission', 'rank', query={'student': FC.pseudonym(u['id'])})


@router.get('/witcircle/rapid-fire')
async def rapid_fire(u=Depends(current)):
    await FC.ensure()
    return await relay('rapid-fire', 'rapid_fire', query={'student': FC.pseudonym(u['id'])})


async def owner_view():
    since = datetime.now(timezone.utc) - timedelta(days=1)
    return {'rank': await switch('rank'), 'rapid_fire': await switch('rapid_fire'), 'server_set': bool(server()), 'key_set': bool(FC.key()),
            'relay_errors_24h': await RLOG.count_documents({'at': {'$gte': since}}), 'breaker': breaker()}


@router.put('/admin/witcircle-relays')
async def owner_relays(body: Relays, u=Depends(owner)):
    want = {k: v for k, v in (('rank', body.rank), ('rapid_fire', body.rapid_fire)) if v is not None}
    from .exam_site import SITE
    from . import rank_neet
    real_rank = bool(SITE.get('rank_neet') and rank_neet.base())   # Phase 109: the real Rank API needs only WITCIRCLE_APP_API (no key)
    if any(v and not (server() and FC.key()) and not (k == 'rank' and real_rank) for k, v in want.items()):
        raise HTTPException(409, 'Pehle Witcircle ka server address (WITCIRCLE_SERVER_URL) aur shared key (WITCIRCLE_FEED_KEY) set karne hain.')
    for k, v in want.items():
        await FC.FLAGS.update_one({'_id': SWITCHES[k]}, {'$set': {'on': v, 'by': u['id'], 'at': time.time()}}, upsert=True)
        await audit(u['id'], 'Witcircle relay switch', SWITCHES[k], 'on' if v else 'off')
    _flags.clear()
    return await owner_view()
