"""Witcircle feed v1 doors (Phase 83; contract memory/neetlive/WITCIRCLE_FEED_V1.md).
- GET /api/feed/v1                 the index: exam, version, the named feeds
- GET /api/feed/v1/{feed}          one page of a feed since ?cursor= (0 = from the start), ?limit= up to 500; tombstones {id, gone: true}
- GET /api/media/feed/v1/{sha}.png a feed picture by its content hash: public, cached for a year, immutable (no signature: CDN-friendly)
- GET/PUT /api/admin/witcircle-feed the owner's Super Admin card (switch, key set / not set, last pull, errors). Students 403.
Off = 503 {off: true} with no data while the key is unset or the switch is Off. Bad signature = 401 with no data. A browser session is
never enough: the feed reads only the signature, never a cookie."""
import json
import os
import time
from typing import Literal
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request
from fastapi.responses import JSONResponse, Response
from starlette.concurrency import run_in_threadpool

from . import feed_build as FB
from . import feed_core as FC
from . import witcircle_relay as WR
from . import feed_sandbox as SB
from . import feed_ping as PING
from .auth import owner
from .db import audit
from .request_contracts import Payload

router = APIRouter(tags=['Witcircle feed v1'])
VERSION = 'v1'
LIMIT = 500
NO_STORE = {'Cache-Control': 'no-store'}
_READ = ('witcircle_server_signed_released_content_pseudonymous', 'normal', 'read')
CONTRACTS = {'feed_api.feed_index': _READ, 'feed_api.feed_page': _READ,
             'feed_api.feed_picture': ('public_immutable_released_picture_by_hash', 'normal', 'read'),
             'feed_api.owner_card': ('owner_only_witcircle_feed_card', 'normal', 'read'),
             'feed_api.owner_switch': ('owner_only_witcircle_feed_switch', 'control', 'idempotent_set_audited'),
             'feed_api.owner_keys': ('owner_only_witcircle_feed_key_retire_by_fingerprint', 'control', 'idempotent_set_audited'),
             'feed_api.owner_pings': ('owner_only_witcircle_changed_pings_switch', 'control', 'idempotent_set_audited'),
             'feed_api.witcard_card': ('owner_only_witcard_feed_card', 'normal', 'read'),
             'feed_api.witcard_switch': ('owner_only_witcard_feed_switch', 'control', 'idempotent_set_audited'),
             'feed_api.witcard_keys': ('owner_only_witcard_feed_key_retire_by_fingerprint', 'control', 'idempotent_set_audited')}
RATE = int(os.environ.get('WITCIRCLE_FEED_RATE', '300'))   # Phase 99 H: signed feed requests per key per minute
CARD_RATE = int(os.environ.get('WITCARD_FEED_RATE', str(RATE)))   # Phase 105: Wit Card's own limit per key (its own counters)
_pics, _bodies = {}, {}


class Switch(Payload):
    on: bool


class Retire(Payload):
    retire: Literal['current', 'next']


MODELS = {'feed_api.owner_switch': Switch, 'feed_api.owner_keys': Retire, 'feed_api.owner_pings': Switch,
          'feed_api.witcard_switch': Switch, 'feed_api.witcard_keys': Retire}


def off():
    return JSONResponse({'off': True}, status_code=503, headers={'Retry-After': '3600', **NO_STORE})


async def limited(slot):
    """Phase 99 H: over RATE signed requests in this minute for this key → (seconds to wait), counted across every server."""
    t = time.time()
    m = int(t // 60)
    d = await FC.RATES.find_one_and_update({'_id': f'{slot}:{m}'}, {'$inc': {'n': 1}, '$setOnInsert': {'at': datetime.now(timezone.utc)}},
                                          upsert=True, return_document=True)
    return max(1, int(60 - t % 60) + 1) if d['n'] > (CARD_RATE if FC.app_of(slot) == 'witcard' else RATE) else 0


async def gate(request, door, cursor=None):
    """(None, slot) when the request may read, else (refusal, None) (logged). The sandbox key reads only the sandbox."""
    await FC.ensure()
    card = FC.card_set()   # Phase 105: False (every WITCARD_* unset) = exactly the Witcircle-only path below
    if SB.asked(request):
        boxes = ([('sandbox', FC.sandbox_key())] if FC.sandbox_key() else []) + ([('witcard:sandbox', FC.sandbox_key('witcard'))] if card and FC.sandbox_key('witcard') else [])
        why, slot = await FC.verify(request, boxes)
        if why:
            await FC.refused('sandbox:' + why)
            return (off() if not boxes else JSONResponse({'error': 'unauthorized'}, status_code=401, headers=NO_STORE)), None
    else:
        opened = await FC.open_apps()
        if not opened:
            await FC.refused('off')
            return off(), None
        why, slot = await FC.verify(request, (await FC.slots() if 'witcircle' in opened else []) + (await FC.slots('witcard') if 'witcard' in opened else []))
        if why:
            closed = ([] if 'witcircle' in opened else await FC.slots()) + ([] if 'witcard' in opened or not card else await FC.slots('witcard'))
            shut = why == 'bad_signature' and closed and FC.signed_by(request, closed)
            if shut:   # REQ-614: signed right by an app whose switch is Off: that app is off
                await FC.refused('off', FC.app_of(shut))
                return off(), None
            await FC.refused('401:' + why)
            return JSONResponse({'error': 'unauthorized'}, status_code=401, headers=NO_STORE), None
    app = FC.app_of(slot)
    bare = slot[len(FC.APPS[app]['prefix']):]
    wait = await limited(slot)
    if wait:
        await FC.refused('429:' + bare, app)
        return JSONResponse({'error': 'slow_down', 'retry_after': wait}, status_code=429, headers={'Retry-After': str(wait), **NO_STORE}), None
    if bare != 'sandbox':
        await FC.META.update_one({'_id': FC.APPS[app]['prefix'] + 'last_slot'}, {'$set': {'slot': bare, 'at': time.time()}}, upsert=True)
    return None, slot


async def refresh(force=False):
    if not force and time.time() - await FC.built_at() < FC.REFRESH_SECONDS:
        return
    if not await FC.lease():
        return   # another server is building; this pull reads the ledger as it is
    done = False
    try:
        built = await FB.build()
        for feed, records in built.items():
            if await FC.store(feed, records):
                PING.dirty(feed)
        done = True
    finally:
        await FC.release(done)
    if done:
        await PING.maybe()   # Phase 99 J: Off by default → nothing is sent


@router.get('/api/feed/v1')
async def feed_index(request: Request):
    t0 = time.perf_counter()
    no, slot = await gate(request, 'index')
    if no:
        return no
    if slot.endswith('sandbox'):
        return JSONResponse({**SB.index(), 'limit': LIMIT}, headers=NO_STORE)
    await FC.note('index', 'ok', None, len(FB.FEEDS), (time.perf_counter() - t0) * 1000, FC.app_of(slot))
    return JSONResponse({'version': VERSION, 'exam': FB.EXAM, 'feeds': list(FB.FEEDS), 'limit': LIMIT, 'pictures': '/api/media/feed/v1/{sha256}.png'}, headers=NO_STORE)


@router.get('/api/feed/v1/{feed}')
async def feed_page(request: Request, feed: str = Path(max_length=40), cursor: int = Query(0, ge=0, le=10**15),
                    limit: int = Query(LIMIT, ge=1, le=LIMIT)):
    t0 = time.perf_counter()
    no, slot = await gate(request, 'feed', cursor)   # refused before the name is even looked at: every door, any name, is 503 while Off
    if no:
        return no
    if slot.endswith('sandbox'):
        return SB.page(feed, cursor, limit, VERSION)
    app = FC.app_of(slot)
    if feed not in FB.FEEDS:
        await FC.note(feed, '404', cursor, app=app)
        return JSONResponse({'error': 'no_such_feed', 'feeds': list(FB.FEEDS)}, status_code=404, headers=NO_STORE)
    try:
        await refresh()
        items, nxt, more, etag = await FC.page(feed, cursor, limit)
    except Exception:  # noqa: BLE001  a feed fault is logged and answered calmly; website students never see it
        FC.log.exception('feed %s failed', feed)
        await FC.note(feed, 'error', cursor, 0, (time.perf_counter() - t0) * 1000, app)
        return JSONResponse({'error': 'feed_unavailable'}, status_code=503, headers={'Retry-After': '30', **NO_STORE})
    tag = f'"{etag}"'
    if request.headers.get('if-none-match') == tag:
        await FC.note(feed, '304', cursor, 0, (time.perf_counter() - t0) * 1000, app)
        return Response(status_code=304, headers={'ETag': tag})
    body = _bodies.get(etag)
    if body is None:   # a page's bytes are made once per content (the ETag names it)
        from . import app_chapter   # Phase 108 D: app chapter words on records that name a chapter (NeetLive only)
        if app_chapter.on():
            app_chapter.add(items)
        body = await run_in_threadpool(lambda: json.dumps({'version': VERSION, 'exam': FB.EXAM, 'feed': feed, 'cursor_in': str(cursor), 'cursor': str(nxt), 'more': more,
                                                           'count': len(items), 'items': items}, separators=(',', ':'), default=str).encode())
        if len(_bodies) > 256:
            _bodies.clear()
        _bodies[etag] = body
    await FC.note(feed, 'ok', nxt, len(items), (time.perf_counter() - t0) * 1000, app)   # the cursor handed out (the owner card's lag)
    return Response(body, media_type='application/json', headers={'ETag': tag, **NO_STORE})


@router.get('/api/media/feed/v1/{name}')
async def feed_picture(name: str = Path(pattern=r'^[0-9a-f]{64}\.png$')):
    await FC.ensure()
    if not await FC.open_apps():   # REQ-619: open while any app is On with a key
        return off()
    sha = name[:64]
    rec = await FB.PICS.find_one({'_id': sha}, {'path': 1})
    if not rec:
        return JSONResponse({'error': 'not_found'}, status_code=404, headers={'Cache-Control': 'no-store'})
    raw = _pics.get(sha)
    if raw is None:
        raw = await run_in_threadpool(FB.get_bytes, rec['path'])
        if len(_pics) > 256:
            _pics.clear()
        _pics[sha] = raw
    return Response(raw, media_type='image/png', headers={'Cache-Control': 'public, max-age=31536000, immutable', 'ETag': f'"{sha}"',
                                                         'Access-Control-Allow-Origin': '*', 'Cross-Origin-Resource-Policy': 'cross-origin'})


@router.get('/api/admin/witcircle-feed')
async def owner_card(u=Depends(owner)):
    await FC.ensure()
    since = datetime.now(timezone.utc) - timedelta(days=1)
    last = await FC.LOG.find_one({'outcome': {'$in': ['ok', '304']}}, {'_id': 0, 'at': 1, 'door': 1}, sort=[('at', -1)])
    day = datetime.now(timezone.utc).date().isoformat()
    refused = await FC.refusals(day)
    errors = await FC.LOG.count_documents({'at': {'$gte': since}, 'outcome': {'$nin': ['ok', '304']}}) + sum(v for k, v in refused.items() if k.startswith('401'))
    rows = await FC.LOG.find({}, {'_id': 0}).sort('at', -1).limit(20).to_list(20)
    t = time.time()
    heads, cursors = {}, {}
    for f in FB.FEEDS:
        h = await FC.ITEMS.find_one({'feed': f}, {'seq': 1}, sort=[('seq', -1)])
        heads[f] = h['seq'] if h else 0
        r = await FC.LOG.find_one({'door': f, 'outcome': {'$in': ['ok', '304']}}, {'cursor': 1, 'at': 1}, sort=[('at', -1)])
        cursors[f] = {'head': heads[f], 'last_cursor': int(r['cursor']) if r and r.get('cursor') and r['cursor'].isdigit() else None,
                      'behind': max(0, heads[f] - int(r['cursor'])) if r and r.get('cursor') and r['cursor'].isdigit() else heads[f]}
    lag = round(t - last['at'].timestamp()) if last else None
    gone = await FC.retired()
    keys = {s: {'set': bool(os.environ.get(e, '').strip()), 'fingerprint': FC.fingerprint(os.environ.get(e, '').strip()),
                'retired': FC.fingerprint(os.environ.get(e, '').strip()) in gone} for s, e in (('current', FC.KEY_ENV), ('next', FC.NEXT_ENV))}
    on = await FC.is_on()
    health = 'off' if not (on and await FC.slots()) else ('waiting_for_first_pull' if not last else ('ok' if errors == 0 and lag < 3600 else 'check'))
    used = await FC.META.find_one({'_id': 'last_slot'}, {'_id': 0}) or {}
    return {'health': health, 'lag_seconds': lag, 'cursors': cursors, 'keys': keys, 'last_key_used': used.get('slot'),
            'sandbox_set': bool(FC.sandbox_key()), 'pings': await PING.view(), 'rate_per_minute': RATE,
            'on': on, 'key_set': bool(FC.key()), 'last_pull': last and {'at': last['at'].timestamp(), 'door': last['door']},
            'errors_24h': errors, 'refused_today': refused, 'relays': await WR.owner_view(), 'log': [{**r, 'at': r['at'].timestamp()} for r in rows], 'feeds': list(FB.FEEDS), 'version': VERSION}


@router.put('/api/admin/witcircle-feed/keys')
async def owner_keys(body: Retire, u=Depends(owner)):
    """Phase 99 F: retire one of the two accepted keys (by its slot; only its fingerprint is kept). The last accepted key cannot go."""
    k = os.environ.get(FC.KEY_ENV if body.retire == 'current' else FC.NEXT_ENV, '').strip()
    live = await FC.slots()
    if not k or all(x != k for _, x in live):
        raise HTTPException(409, 'Yeh key set nahi hai ya pehle hi retire ho chuki hai.')
    if len(live) < 2:
        raise HTTPException(409, 'Yeh aakhri chalti key hai. Pehle nayi key (WITCIRCLE_FEED_KEY_NEXT) set karo, phir purani retire karo.')
    fp = FC.fingerprint(k)
    await FC.FLAGS.update_one({'_id': FC.RETIRED}, {'$addToSet': {'fps': fp}}, upsert=True)
    FC.forget()
    await audit(u['id'], 'Witcircle feed key retired', body.retire, 'fingerprint ' + fp)
    return {'retired': body.retire, 'fingerprint': fp}


@router.put('/api/admin/witcircle-feed/pings')
async def owner_pings(body: Switch, u=Depends(owner)):
    if body.on and not (WR.server() and FC.key()):
        raise HTTPException(409, 'Pehle WITCIRCLE_SERVER_URL aur WITCIRCLE_FEED_KEY set karni hai, tabhi "changed" pings On ho sakte hain.')
    await FC.FLAGS.update_one({'_id': PING.SWITCH}, {'$set': {'on': body.on, 'by': u['id'], 'at': time.time()}}, upsert=True)
    PING.forget()
    await audit(u['id'], 'Witcircle changed pings switch', PING.SWITCH, 'on' if body.on else 'off')
    return await PING.view()


@router.put('/api/admin/witcircle-feed')
async def owner_switch(body: Switch, u=Depends(owner)):
    if body.on and not FC.key():
        raise HTTPException(409, 'Pehle shared key (WITCIRCLE_FEED_KEY) set karni hai, tabhi Witcircle feed On ho sakta hai.')
    await FC.FLAGS.update_one({'_id': FC.SWITCH}, {'$set': {'on': body.on, 'by': u['id'], 'at': time.time()}}, upsert=True)
    FC.forget()
    await audit(u['id'], 'Witcircle feed switch', FC.SWITCH, 'on' if body.on else 'off')
    return {'on': body.on, 'key_set': bool(FC.key())}


# ---------- Phase 105: Wit Card, the second partner app (pull-only; no relays, no pings). Witcircle's doors above are untouched. ----------
CLASH = 'Wit Card ki key Witcircle se alag honi chahiye'


@router.get('/api/admin/witcard-feed')
async def witcard_card(u=Depends(owner)):
    await FC.ensure()
    a = FC.APPS['witcard']
    on = await FC.is_on('witcard')
    live = await FC.slots('witcard')
    since = datetime.now(timezone.utc) - timedelta(days=1)
    day = datetime.now(timezone.utc).date().isoformat()
    refused = await FC.refusals(day, 'witcard')
    last = rows = None
    errors, heads, cursors = 0, {}, {}
    if FC.card_set():
        await FC.ensure_card()
        last = await FC.CARD_LOG.find_one({'outcome': {'$in': ['ok', '304']}}, {'_id': 0, 'at': 1, 'door': 1}, sort=[('at', -1)])
        errors = await FC.CARD_LOG.count_documents({'at': {'$gte': since}, 'outcome': {'$nin': ['ok', '304']}})
        rows = await FC.CARD_LOG.find({}, {'_id': 0}).sort('at', -1).limit(20).to_list(20)
    errors += sum(v for k, v in refused.items() if k.startswith('401'))
    for f in FB.FEEDS:
        h = await FC.ITEMS.find_one({'feed': f}, {'seq': 1}, sort=[('seq', -1)])
        heads[f] = h['seq'] if h else 0
        r = FC.card_set() and await FC.CARD_LOG.find_one({'door': f, 'outcome': {'$in': ['ok', '304']}}, {'cursor': 1}, sort=[('at', -1)])
        c = int(r['cursor']) if r and r.get('cursor') and r['cursor'].isdigit() else None
        cursors[f] = {'head': heads[f], 'last_cursor': c, 'behind': max(0, heads[f] - c) if c is not None else heads[f]}
    lag = round(time.time() - last['at'].timestamp()) if last else None
    gone = await FC.retired('witcard')
    keys = {}
    for s, e in (('current', a['key']), ('next', a['next'])):
        k = FC.env(e)
        keys[s] = {'set': bool(k), 'fingerprint': FC.fingerprint(k), 'retired': FC.fingerprint(k) in gone, 'clash': FC.clash(k)}
    clash = any(v['clash'] for v in keys.values()) or FC.clash(FC.env(a['sandbox']))
    health = 'off' if not (on and live) else ('waiting_for_first_pull' if not last else ('ok' if errors == 0 and lag < 3600 else 'check'))
    used = await FC.META.find_one({'_id': a['prefix'] + 'last_slot'}, {'_id': 0}) or {}
    return {'app': 'witcard', 'health': health, 'lag_seconds': lag, 'cursors': cursors, 'keys': keys, 'last_key_used': used.get('slot'),
            'clash': clash, 'clash_message': CLASH if clash else None, 'sandbox_set': bool(FC.sandbox_key('witcard')), 'rate_per_minute': CARD_RATE,
            'on': on, 'key_set': bool(FC.env(a['key'])), 'last_pull': last and {'at': last['at'].timestamp(), 'door': last['door']},
            'errors_24h': errors, 'refused_today': refused, 'log': [{**r, 'at': r['at'].timestamp()} for r in rows or []],
            'feeds': list(FB.FEEDS), 'version': VERSION, 'pull_only': True}


@router.put('/api/admin/witcard-feed/keys')
async def witcard_keys(body: Retire, u=Depends(owner)):
    a = FC.APPS['witcard']
    k = FC.env(a['key'] if body.retire == 'current' else a['next'])
    live = await FC.slots('witcard')
    if not k or all(x != k for _, x in live):
        raise HTTPException(409, 'Yeh key set nahi hai ya pehle hi retire ho chuki hai.')
    if len(live) < 2:
        raise HTTPException(409, 'Yeh aakhri chalti key hai. Pehle nayi key (WITCARD_FEED_KEY_NEXT) set karo, phir purani retire karo.')
    fp = FC.fingerprint(k)
    await FC.FLAGS.update_one({'_id': a['retired']}, {'$addToSet': {'fps': fp}}, upsert=True)
    FC.forget()
    await audit(u['id'], 'Wit Card feed key retired', body.retire, 'fingerprint ' + fp)
    return {'retired': body.retire, 'fingerprint': fp}


@router.put('/api/admin/witcard-feed')
async def witcard_switch(body: Switch, u=Depends(owner)):
    a = FC.APPS['witcard']
    if body.on and not FC.env(a['key']):
        raise HTTPException(409, 'Pehle Wit Card ki key (WITCARD_FEED_KEY) set karni hai, tabhi Wit Card feed On ho sakta hai.')
    await FC.FLAGS.update_one({'_id': a['switch']}, {'$set': {'on': body.on, 'by': u['id'], 'at': time.time()}}, upsert=True)
    FC.forget()
    await audit(u['id'], 'Wit Card feed switch', a['switch'], 'on' if body.on else 'off')
    return {'on': body.on, 'key_set': bool(FC.env(a['key']))}
