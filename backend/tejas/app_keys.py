"""Super Admin › App connection (Phase 107, NeetLive `app_keys`): the owner makes the key the app's server sends in X-JL-Relay / X-JeeLive-App-Key.
A key is shown once; only its SHA-256 is stored. At most 2 work at a time (rotation), the last one can't be retired, and the env APP_SERVER_KEY
door keeps working as before. JeeLive (no flag): no routes, no stored keys. Workers learn new / retired keys within REFRESH seconds."""
import hashlib, hmac, secrets, time

from fastapi import APIRouter, Depends, HTTPException

from .auth import owner
from .db import audit, db, now, uid
from .exam_site import SITE

router = APIRouter(prefix='/api/admin/app-keys', tags=['App connection'])
keys = db.tejas_app_keys
MAX_ACTIVE, REFRESH = 2, 10
CONTRACTS = {'app_keys.listing': ('owner_only_key_fingerprints_never_a_key', 'normal', 'read'),
             'app_keys.create': ('owner_only_key_shown_once_hash_stored', 'control', 'audited_insert'),
             'app_keys.retire': ('owner_only_retire_never_the_last', 'control', 'audited_set'),
             'app_keys.files_list': ('owner_only_app_team_file_list', 'normal', 'read'),
             'app_keys.files_get': ('owner_only_app_team_file_download', 'normal', 'read')}
_CACHE = {'at': 0.0, 'active': {}}   # sha256 hex -> key id
_USED = {}                           # key id -> last-used stamp, written on the next refresh


def on():
    return bool(SITE.get('app_keys'))


def _digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def _fingerprint(digest):
    return hashlib.sha256(('fp:' + digest).encode()).hexdigest()[:10]


def match(got):
    """Sync, constant-time per key: True when `got` is an active stored key (NeetLive only)."""
    if not on() or not got:
        return False
    d, hit = _digest(got), None
    for h, kid in _CACHE['active'].items():
        if hmac.compare_digest(d, h):
            hit = kid
    if hit:
        _USED[hit] = now()
    return bool(hit)


async def refresh(force=False):
    if not on() or (not force and time.monotonic() - _CACHE['at'] < REFRESH):
        return
    for kid, at in list(_USED.items()):
        _USED.pop(kid, None)
        await keys.update_one({'id': kid}, {'$set': {'last_used_at': at}})
    _CACHE['active'] = {k['hash']: k['id'] async for k in keys.find({'retired_at': None}, {'_id': 0, 'hash': 1, 'id': 1})}
    _CACHE['at'] = time.monotonic()


async def refresh_loop():
    if not on():
        return
    import asyncio, logging
    while True:
        try:
            await refresh(force=True)
        except Exception:   # noqa: BLE001  a missed refresh only delays a new key by one round; never a crash
            logging.getLogger('tejas.app_keys').warning('app key refresh skipped this round')
        await asyncio.sleep(REFRESH)


def _row(k):
    return {'id': k['id'], 'fingerprint': k['fingerprint'], 'created_at': k['created_at'], 'last_used_at': k.get('last_used_at'),
            'retired_at': k.get('retired_at'), 'active': not k.get('retired_at')}


def _gate():
    if not on():
        raise HTTPException(404, 'Not Found')


@router.get('')
async def listing(u=Depends(owner)):
    _gate(); await refresh(force=True)
    rows = [_row(k) async for k in keys.find({}, {'_id': 0}).sort('created_at', -1)]
    return {'keys': rows, 'active': sum(r['active'] for r in rows), 'max_active': MAX_ACTIVE}


@router.post('')
async def create(u=Depends(owner)):
    _gate()
    if await keys.count_documents({'retired_at': None}) >= MAX_ACTIVE:
        raise HTTPException(409, 'Do keys pehle se chal rahi hain. Pehle purani key retire karo, phir nayi banao.')
    raw = secrets.token_urlsafe(32)   # 43 characters
    d = _digest(raw)
    doc = {'id': uid(), 'hash': d, 'fingerprint': _fingerprint(d), 'created_at': now(), 'created_by': u['id'], 'retired_at': None}
    await keys.insert_one(doc)
    await audit(u, 'app_key_created', doc['id'], 'fingerprint ' + doc['fingerprint'])
    await refresh(force=True)
    return {'key': raw, 'shown_once': True, **_row(doc)}


@router.post('/{kid}/retire')
async def retire(kid: str, u=Depends(owner)):
    _gate()
    k = await keys.find_one({'id': kid, 'retired_at': None}, {'_id': 0})
    if not k:
        raise HTTPException(404, 'Yeh key nahi mili ya pehle hi retire ho chuki hai.')
    if await keys.count_documents({'retired_at': None}) <= 1:
        raise HTTPException(409, 'Aakhri chalti key retire nahi ho sakti. Pehle nayi key banao aur app mein lagao.')
    await keys.update_one({'id': kid, 'retired_at': None}, {'$set': {'retired_at': now(), 'retired_by': u['id']}})
    await audit(u, 'app_key_retired', kid, 'fingerprint ' + k['fingerprint'])
    await refresh(force=True)
    return _row(await keys.find_one({'id': kid}, {'_id': 0}))


# Phase 109 D (REQ-712): the files the app team needs, owner-only downloads (Super Admin › App connection). Shipped in the backend assets,
# never mounted or served anywhere else; no key value is in any of them (app_key_iso107 / app_files_iso109 scan).
from fastapi.responses import Response  # noqa: E402
from pathlib import Path  # noqa: E402
import re  # noqa: E402

_ASSETS = Path(__file__).resolve().parent.parent / 'assets'
FILES = {'NEETLIVE_APP_API_V1.md': _ASSETS / 'app_team' / 'NEETLIVE_APP_API_V1.md', 'APP_TEAM_HANDOVER.md': _ASSETS / 'app_team' / 'APP_TEAM_HANDOVER.md',
         'chapter_crosswalk_v1.json': _ASSETS / 'exams' / 'chapter_crosswalk_v1.json', 'app_chapters_v1.json': _ASSETS / 'exams' / 'app_chapters_v1.json'}
files_router = APIRouter(prefix='/api/admin/app-files', tags=['App connection'])


@files_router.get('')
async def files_list(u=Depends(owner)):
    _gate()
    hand = FILES['APP_TEAM_HANDOVER.md'].read_text().split('## Still open', 1)[-1]
    asked = len(re.findall(r'^\d+\. \*\*\(P\d+ Q\d+\)', hand, flags=re.M))   # counted from the file, so the label can't go stale
    return {'files': [{'name': n, 'bytes': f.stat().st_size} for n, f in FILES.items()], 'open_questions': asked}


@files_router.get('/{name}')
async def files_get(name: str, u=Depends(owner)):
    _gate()
    if name not in FILES:
        raise HTTPException(404, 'Not Found')
    kind = 'application/json' if name.endswith('.json') else 'text/markdown; charset=utf-8'
    return Response(FILES[name].read_bytes(), media_type=kind, headers={'Content-Disposition': f'attachment; filename="{name}"', 'Cache-Control': 'no-store'})
