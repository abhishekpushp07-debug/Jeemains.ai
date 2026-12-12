"""Witcircle feed v1 (Phase 83, NeetLive → Witcircle): the signature, the owner's switch, the log and the change ledger.
Pull-based: Witcircle's server asks; NeetLive never pushes. Off (503 {off: true}) while WITCIRCLE_FEED_KEY is unset or the owner's switch
is Off (the default). Every request is signed: HMAC-SHA256 over "ts\\nnonce\\nMETHOD\\npath\\nquery" with the shared key; 5 minutes, one use."""
import hashlib
import hmac
import json
import logging
import os
import re
import time
from datetime import datetime, timezone

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from .db import db

log = logging.getLogger('tejas.feed')
KEY_ENV = 'WITCIRCLE_FEED_KEY'
SWITCH = 'witcircle_feed'
SKEW = 300
NONCE = re.compile(r'^[A-Za-z0-9_-]{16,64}$')
FLAGS, NONCES, LOG, ITEMS, META = db.tejas_site_flags, db.tejas_feed_nonces, db.tejas_feed_log, db.tejas_feed_items, db.tejas_feed_meta
REFRESH_SECONDS = 30   # a pull rebuilds the ledger at most this often (one server at a time)
_ready = {}


def key():
    return os.environ.get(KEY_ENV, '').strip()


async def ensure():
    if _ready.get('done'):
        return
    await NONCES.create_index('at', expireAfterSeconds=SKEW * 2)
    await LOG.create_index('at', expireAfterSeconds=30 * 86400)
    await ITEMS.create_index([('feed', 1), ('seq', 1)])
    _ready['done'] = True


_on = {}


async def is_on():
    hit = _on.get('v')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    v = bool((await FLAGS.find_one({'_id': SWITCH}, {'on': 1}) or {}).get('on'))
    _on['v'] = (time.monotonic() + 3, v)
    return v


def forget():
    _on.clear()


def canonical(ts, nonce, method, path, query):
    return f'{ts}\n{nonce}\n{method.upper()}\n{path}\n{query}'


def sign(secret, ts, nonce, method, path, query=''):
    return hmac.new(secret.encode(), canonical(ts, nonce, method, path, query).encode(), hashlib.sha256).hexdigest()


def query_of(params):
    from urllib.parse import urlencode
    return urlencode(sorted(params))


async def verify(request):
    """None when the request is signed right, else the reason (never echoing a value)."""
    h = request.headers
    ts, nonce, sig = h.get('x-feed-timestamp', ''), h.get('x-feed-nonce', ''), h.get('x-feed-signature', '')
    if not (ts and nonce and sig):
        return 'unsigned'
    if not ts.isdigit() or abs(time.time() - int(ts)) > SKEW:
        return 'stale'
    if not NONCE.fullmatch(nonce):
        return 'bad_nonce'
    want = sign(key(), ts, nonce, request.method, request.url.path, query_of(request.query_params.multi_items()))
    if not hmac.compare_digest(want, sig.lower()):
        return 'bad_signature'
    try:
        await NONCES.insert_one({'_id': nonce, 'at': datetime.now(timezone.utc)})
    except DuplicateKeyError:
        return 'replayed'
    return None


def pseudonym(user_id):
    """A student is only ever this: stable while the shared key stays the same, never a phone, PIN, name or session."""
    return 'p_' + hmac.new(key().encode(), f'neetlive-student:{user_id}'.encode(), hashlib.sha256).hexdigest()[:32]


async def refused(outcome):
    """A refusal (off / 401) is only counted per day and reason, never a row: an anonymous probe cannot flood the log or the owner card."""
    day = datetime.now(timezone.utc).date().isoformat()
    await META.update_one({'_id': 'refused:' + day}, {'$inc': {outcome.replace('.', '_'): 1}, '$setOnInsert': {'at': datetime.now(timezone.utc)}}, upsert=True)


async def refusals(day):
    d = await META.find_one({'_id': 'refused:' + day}, {'_id': 0, 'at': 0}) or {}
    return {k: v for k, v in d.items() if isinstance(v, int)}


async def note(door, outcome, cursor=None, count=0, ms=0.0):
    """One line per request: time, door, cursor, record count, outcome. Never the key, a signature or a nonce."""
    try:
        await LOG.insert_one({'at': datetime.now(timezone.utc), 'door': door[:60],
                              'cursor': None if cursor is None else str(cursor)[:20], 'count': int(count), 'outcome': outcome[:40], 'ms': round(ms, 1)})
    except Exception:  # noqa: BLE001  the log never breaks a pull
        log.warning('feed log write failed for %s', door[:60])


def digest(doc):
    return hashlib.sha256(json.dumps(doc, sort_keys=True, separators=(',', ':'), default=str).encode()).hexdigest()


async def _take(n):
    d = await META.find_one_and_update({'_id': 'seq'}, {'$inc': {'n': n}}, upsert=True, return_document=ReturnDocument.AFTER)
    return d['n'] - n


async def store(feed, records):
    """records {id: doc}: a changed or new record gets the next sequence numbers; one that left gets a tombstone. Returns changes."""
    have = {d['id']: (d.get('hash'), d.get('gone')) async for d in ITEMS.find({'feed': feed}, {'id': 1, 'hash': 1, 'gone': 1})}
    hashes = {i: digest(r) for i, r in records.items()}
    changed = [i for i in records if have.get(i) != (hashes[i], False)]
    left = [i for i, (_, gone) in have.items() if i not in records and not gone]
    if not changed and not left:
        return 0
    seq = await _take(len(changed) + len(left))
    t = time.time()
    for i in changed:
        seq += 1
        await ITEMS.update_one({'_id': f'{feed}:{i}'}, {'$set': {'feed': feed, 'id': i, 'hash': hashes[i], 'gone': False, 'seq': seq, 'doc': records[i], 'at': t}}, upsert=True)
    for i in left:
        seq += 1
        await ITEMS.update_one({'_id': f'{feed}:{i}'}, {'$set': {'gone': True, 'seq': seq, 'doc': None, 'hash': None, 'at': t}})
    await META.update_one({'_id': 'stamp'}, {'$inc': {'n': 1}}, upsert=True)   # pages cached before this write are stale now
    return len(changed) + len(left)


async def lease(seconds=120):
    t = time.time()
    try:
        return bool(await META.find_one_and_update({'_id': 'refresh', 'until': {'$lt': t}}, {'$set': {'until': t + seconds}}, upsert=True, return_document=ReturnDocument.AFTER))
    except DuplicateKeyError:
        return False


async def release(done):
    await META.update_one({'_id': 'refresh'}, {'$set': {'until': 0, **({'built_at': time.time()} if done else {})}})


async def built_at():
    return float((await META.find_one({'_id': 'refresh'}, {'built_at': 1}) or {}).get('built_at') or 0)


_pages = {}


async def page(feed, cursor, limit):
    top = (await META.find_one({'_id': 'stamp'}, {'n': 1}) or {}).get('n', 0)   # bumped only after a store's rows are all written
    hit = _pages.get((feed, cursor, limit))
    if hit and hit[0] == top:   # nothing changed anywhere since: the same page again, no rebuild
        return hit[1]
    out = await _page(feed, cursor, limit)
    if len(_pages) > 512:
        _pages.clear()
    _pages[(feed, cursor, limit)] = (top, out)
    return out


async def _page(feed, cursor, limit):
    rows = await ITEMS.find({'feed': feed, 'seq': {'$gt': cursor}}, {'_id': 0, 'id': 1, 'seq': 1, 'gone': 1, 'doc': 1}).sort('seq', 1).limit(limit + 1).to_list(limit + 1)
    more, rows = len(rows) > limit, rows[:limit]
    items = [{'id': r['id'], 'gone': True} if r.get('gone') else {**r['doc'], 'id': r['id']} for r in rows]
    nxt = rows[-1]['seq'] if rows else cursor
    return items, nxt, more, hashlib.sha256(f"{feed}|{cursor}|{','.join(str(r['seq']) for r in rows)}".encode()).hexdigest()[:32]
