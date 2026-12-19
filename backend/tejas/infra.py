"""Phase 100 N / O (NeetLive `infra_card`, REQ-580/581): the owner's Infra card. Each scale piece with its env NAMES (never values) and its
state: connected / fallback / not set. With no infrastructure env set every piece reads "not set" and the platform behaves as before.
A piece in fallback also shows as an in-app alert on Live day. Students 403; JeeLive (flag off) 404."""
import os
import time

from fastapi import APIRouter, Depends, HTTPException

from . import queue_adapter, shared_cache
from .auth import owner
from .db import db
from .exam_site import SITE
from .runtime import DB_POOL

router = APIRouter(prefix='/api', tags=['Infra'])
CONTRACTS = {'infra.card': ('owner_only_infra_states_env_names_never_values', 'normal', 'read')}
PIECES = {'cdn': ['MEDIA_CDN_URL'], 'queue': ['QUEUE_URL'], 'mongo': ['MONGO_URL', 'DB_NAME', 'TEJAS_DB_POOL_SIZE'],
          'object_storage': ['SUPABASE_URL', 'SUPABASE_SERVICE_ROLE_KEY', 'SUPABASE_SECRET_KEY', 'SUPABASE_BUCKET', 'STORAGE_ROOT']}


def is_set(name):
    return bool(os.environ.get(name, '').strip())


_cdn = {'at': 0.0, 'ok': None, 'ms': None}


async def cdn_piece():
    """The CDN the workers hand out (media.CDN, read at start). Looked at through its own probe at most every 30 s (1 s timeout).
    Down → "fallback": phones already fall back to the API host for packs and pictures."""
    from . import media
    row = {'piece': 'cdn', 'env': PIECES['cdn'], 'note': 'packs and picture parts are handed out as CDN links; phones fall back to the API host'}
    if not media.CDN:
        return {**row, 'status': 'not set'}
    if time.monotonic() - _cdn['at'] > 30:
        import httpx
        t0 = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=1.0) as c:
                r = await c.get(media.CDN + '/api/media/probe.bin')
            _cdn['ok'] = r.status_code == 200 and r.content.startswith(b'jeelive-media-probe')
        except Exception:  # noqa: BLE001
            _cdn['ok'] = False
        _cdn.update(at=time.monotonic(), ms=round((time.perf_counter() - t0) * 1000, 1))
    return {**row, 'status': 'connected' if _cdn['ok'] else 'fallback', 'ping_ms': _cdn['ms']}


async def pieces():
    await shared_cache.probe(); await queue_adapter.probe()
    out = [shared_cache.state()]
    out.append(await cdn_piece())
    out.append(queue_adapter.state())
    t0 = time.perf_counter()
    try:
        await db.command('ping')
        mongo = 'connected'
    except Exception:  # noqa: BLE001
        mongo = 'fallback'
    out.append({'piece': 'mongo', 'env': PIECES['mongo'], 'status': mongo, 'ping_ms': round((time.perf_counter() - t0) * 1000, 1),
                'pool': DB_POOL, 'note': 'pool per worker (TEJAS_DB_POOL_SIZE, default 32); replicas / sharding are a plan only (INFRA_PLAN.md)'})
    import tejas_storage
    sb = tejas_storage.configured()
    out.append({'piece': 'object_storage', 'env': PIECES['object_storage'], 'status': 'connected' if sb else 'not set',
                'kind': 'supabase' if sb else 'emergent storage (today)', 'note': 'pictures are read once a paper a worker, then served from memory / the CDN'})
    return out


def alerts(rows):
    return [{'level': 'high', 'text': f"{r['piece']}: fallback chal raha hai (today's path); students ko kuch nahi dikhta."} for r in rows if r['status'] == 'fallback']


@router.get('/admin/infra')
async def card(u=Depends(owner)):
    if not SITE.get('infra_card'):
        raise HTTPException(404, 'Not found.')
    rows = await pieces()
    return {'pieces': rows, 'alerts': alerts(rows), 'fallback_is_today': True}
