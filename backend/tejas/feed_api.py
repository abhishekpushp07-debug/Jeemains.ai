"""Witcircle feed v1 doors (Phase 83; contract memory/neetlive/WITCIRCLE_FEED_V1.md).
- GET /api/feed/v1                 the index: exam, version, the named feeds
- GET /api/feed/v1/{feed}          one page of a feed since ?cursor= (0 = from the start), ?limit= up to 500; tombstones {id, gone: true}
- GET /api/media/feed/v1/{sha}.png a feed picture by its content hash: public, cached for a year, immutable (no signature: CDN-friendly)
- GET/PUT /api/admin/witcircle-feed the owner's Super Admin card (switch, key set / not set, last pull, errors). Students 403.
Off = 503 {off: true} with no data while the key is unset or the switch is Off. Bad signature = 401 with no data. A browser session is
never enough: the feed reads only the signature, never a cookie."""
import json
import time
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request
from fastapi.responses import JSONResponse, Response
from starlette.concurrency import run_in_threadpool

from . import feed_build as FB
from . import feed_core as FC
from . import witcircle_relay as WR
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
             'feed_api.owner_switch': ('owner_only_witcircle_feed_switch', 'control', 'idempotent_set_audited')}
_pics, _bodies = {}, {}


class Switch(Payload):
    on: bool


MODELS = {'feed_api.owner_switch': Switch}


def off():
    return JSONResponse({'off': True}, status_code=503, headers={'Retry-After': '3600', **NO_STORE})


async def gate(request, door, cursor=None):
    """None when the request may read, else the refusal (logged)."""
    await FC.ensure()
    if not FC.key() or not await FC.is_on():
        await FC.refused('off')
        return off()
    why = await FC.verify(request)
    if why:
        await FC.refused('401:' + why)
        return JSONResponse({'error': 'unauthorized'}, status_code=401, headers=NO_STORE)
    return None


async def refresh(force=False):
    if not force and time.time() - await FC.built_at() < FC.REFRESH_SECONDS:
        return
    if not await FC.lease():
        return   # another server is building; this pull reads the ledger as it is
    done = False
    try:
        built = await FB.build()
        for feed, records in built.items():
            await FC.store(feed, records)
        done = True
    finally:
        await FC.release(done)


@router.get('/api/feed/v1')
async def feed_index(request: Request):
    t0 = time.perf_counter()
    no = await gate(request, 'index')
    if no:
        return no
    await FC.note('index', 'ok', None, len(FB.FEEDS), (time.perf_counter() - t0) * 1000)
    return JSONResponse({'version': VERSION, 'exam': FB.EXAM, 'feeds': list(FB.FEEDS), 'limit': LIMIT, 'pictures': '/api/media/feed/v1/{sha256}.png'}, headers=NO_STORE)


@router.get('/api/feed/v1/{feed}')
async def feed_page(request: Request, feed: str = Path(max_length=40), cursor: int = Query(0, ge=0, le=10**15),
                    limit: int = Query(LIMIT, ge=1, le=LIMIT)):
    t0 = time.perf_counter()
    no = await gate(request, 'feed', cursor)   # refused before the name is even looked at: every door, any name, is 503 while Off
    if no:
        return no
    if feed not in FB.FEEDS:
        await FC.note(feed, '404', cursor)
        return JSONResponse({'error': 'no_such_feed', 'feeds': list(FB.FEEDS)}, status_code=404, headers=NO_STORE)
    try:
        await refresh()
        items, nxt, more, etag = await FC.page(feed, cursor, limit)
    except Exception:  # noqa: BLE001  a feed fault is logged and answered calmly; website students never see it
        FC.log.exception('feed %s failed', feed)
        await FC.note(feed, 'error', cursor, 0, (time.perf_counter() - t0) * 1000)
        return JSONResponse({'error': 'feed_unavailable'}, status_code=503, headers={'Retry-After': '30', **NO_STORE})
    tag = f'"{etag}"'
    if request.headers.get('if-none-match') == tag:
        await FC.note(feed, '304', cursor, 0, (time.perf_counter() - t0) * 1000)
        return Response(status_code=304, headers={'ETag': tag})
    body = _bodies.get(etag)
    if body is None:   # a page's bytes are made once per content (the ETag names it)
        body = await run_in_threadpool(lambda: json.dumps({'version': VERSION, 'exam': FB.EXAM, 'feed': feed, 'cursor_in': str(cursor), 'cursor': str(nxt), 'more': more,
                                                           'count': len(items), 'items': items}, separators=(',', ':'), default=str).encode())
        if len(_bodies) > 256:
            _bodies.clear()
        _bodies[etag] = body
    await FC.note(feed, 'ok', cursor, len(items), (time.perf_counter() - t0) * 1000)
    return Response(body, media_type='application/json', headers={'ETag': tag, **NO_STORE})


@router.get('/api/media/feed/v1/{name}')
async def feed_picture(name: str = Path(pattern=r'^[0-9a-f]{64}\.png$')):
    await FC.ensure()
    if not FC.key() or not await FC.is_on():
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
    return {'on': await FC.is_on(), 'key_set': bool(FC.key()), 'last_pull': last and {'at': last['at'].timestamp(), 'door': last['door']},
            'errors_24h': errors, 'refused_today': refused, 'relays': await WR.owner_view(), 'log': [{**r, 'at': r['at'].timestamp()} for r in rows], 'feeds': list(FB.FEEDS), 'version': VERSION}


@router.put('/api/admin/witcircle-feed')
async def owner_switch(body: Switch, u=Depends(owner)):
    if body.on and not FC.key():
        raise HTTPException(409, 'Pehle shared key (WITCIRCLE_FEED_KEY) set karni hai, tabhi Witcircle feed On ho sakta hai.')
    await FC.FLAGS.update_one({'_id': FC.SWITCH}, {'$set': {'on': body.on, 'by': u['id'], 'at': time.time()}}, upsert=True)
    FC.forget()
    await audit(u['id'], 'Witcircle feed switch', FC.SWITCH, 'on' if body.on else 'off')
    return {'on': body.on, 'key_set': bool(FC.key())}
