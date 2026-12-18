"""Phase 93 (REQ-483–487, 490, 494): the student pack. One immutable, public-safe body per paper revision.
The questions exactly as GET /attempts/{id} has always shown them (attempts.delivered + the asset revision stamp).
- Its id is the sha256 of its canonical bytes, so the body for every student of one revision is byte-identical with the same ETag.
  A changed question, picture, key or publish state gives new bytes, a new id, and the old pack is never named by a new start.
- It is checked against an allow-list before it is kept: an answer key, solution, correct flag or owner-only field fails the build.
- Kept once in MongoDB (tejas_student_packs, immutable) and in a per-process LRU, with one build per id at a time (single flight).
- Served by GET /api/packs/{id}: no cookies needed, strong ETag, 304 on a match, `public, max-age=31536000, immutable`.
  It is CDN-ready, and the id is unguessable: it is only learnt by starting the paper.
- A start / read returns it by reference ({pack: {id, url, count}}) only when the site's `split_pack` is on AND the client asks (header X-NL-Pack: 1).
  Otherwise every response is exactly as before (JeeLive, the app, old clients)."""
import asyncio, hashlib, json, zlib
from collections import OrderedDict
from fastapi import APIRouter, HTTPException, Request, Response
from .db import db, now
from .live_counters import HITS

router = APIRouter(prefix='/api', tags=['Student packs'])
CONTRACTS = {'student_pack.serve': ('public_capability_immutable_student_pack', 'live', 'read')}
packs = db.tejas_student_packs
HEADER = 'x-nl-pack'
# what a delivered question may carry (attempts.delivered + public_question + stamp); anything else fails the build
ALLOWED = {'id', 'number', 'subject', 'section', 'type', 'text', 'options', 'topic', 'render_mode', 'solution_kind', 'accessible_text', 'bonus',
           'typed_options', 'source_option_labels', 'asset_count', 'asset_labels', 'pieces', 'asset_revision',
           'app_chapter', 'app_chapters'}   # Phase 108 D (NeetLive flag app_chapters): additive, declared   # = tejas_core.public_question − q_refs + delivered()'s own
FORBIDDEN = {'answer', 'answers', 'answer_key', 'key', 'correct', 'correct_option', 'correct_options', 'is_correct', 'solution', 'solutions', 'explanation',
             'c_refs', 'q_refs', 's_refs', 'source', 'source_page', 'owner_note', 'notes', 'review', 'reviewer', 'created_by', 'uploaded_by', 'phone', 'email',
             'user_id', 'session', 'token', 'pin', 'normalized_answer', 'accepted', 'tolerance', 'grading'}
_lru, _bytes, _flight = OrderedDict(), [0], {}
MAX_BYTES = 64 * 1024 * 1024
STATS = {'built': 0, 'reused': 0, 'coalesced': 0, 'served_cache': 0, 'served_db': 0, 'not_modified': 0, 'db_down': 0}


def check(rows):
    """REQ-484: the allow-list. Raises on any forbidden key anywhere, or an unknown key at question level."""
    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in FORBIDDEN:
                    raise ValueError(f'student pack would carry {path}.{k}')
                walk(v, f'{path}.{k}')
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f'{path}[{i}]')
    for i, q in enumerate(rows):
        extra = set(q) - ALLOWED
        if extra:
            raise ValueError(f'student pack question {i} has fields outside the allow-list: {sorted(extra)}')
        walk(q, f'q{i}')


def body_of(rows):
    return json.dumps({'questions': rows}, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def _keep(pid, body):
    _lru[pid] = body; _lru.move_to_end(pid); _bytes[0] += len(body)
    while _bytes[0] > MAX_BYTES and len(_lru) > 1:
        _, old = _lru.popitem(last=False); _bytes[0] -= len(old)


async def put(rows):
    """The pack id for these delivered questions; builds and keeps it once (single flight per id)."""
    from . import app_chapter
    if app_chapter.on():   # Phase 108 D: the pack carries the same app chapter words as the start / read it stands for
        import copy
        rows = copy.deepcopy(rows); app_chapter.add(rows)
    check(rows)
    body = body_of(rows)
    pid = hashlib.sha256(body).hexdigest()
    if pid in _lru:
        STATS['reused'] += 1; _lru.move_to_end(pid)
        return pid, len(rows)
    if pid in _flight:
        STATS['coalesced'] += 1
        await _flight[pid]
        return pid, len(rows)
    fut = asyncio.get_running_loop().create_future(); _flight[pid] = fut
    try:
        try:
            await packs.update_one({'_id': pid}, {'$setOnInsert': {'body': zlib.compress(body, 6), 'count': len(rows), 'bytes': len(body), 'created_at': now()}}, upsert=True)
        except Exception:  # noqa: BLE001  REQ-492: the DB copy is a back-up of this process's own; the start never fails on it
            STATS['db_down'] += 1
        _keep(pid, body); STATS['built'] += 1
        fut.set_result(True)
    except BaseException as e:
        fut.set_exception(e); raise
    finally:
        _flight.pop(pid, None)
    return pid, len(rows)


_starts = {}


def start_allowed(uid):
    """N: at most SITE['start_limit'] start requests a minute per student, in each app process (None / unset: no limit, as before).
    Returns 0 when allowed, else the seconds to wait."""
    from .exam_site import SITE
    limit = SITE.get('start_limit')
    if not limit:
        return 0
    t = now(); q = [x for x in _starts.get(uid, ()) if x > t - 60]
    if len(q) >= limit:
        _starts[uid] = q
        return max(1, int(q[0] + 60 - t) + 1)
    q.append(t); _starts[uid] = q
    if len(_starts) > 200000:   # keep the table small: drop students idle for a minute
        for k in [k for k, v in _starts.items() if not v or v[-1] < t - 60]:
            _starts.pop(k, None)
    return 0


def wanted(request):
    from .exam_site import SITE
    return bool(SITE.get('split_pack')) and request is not None and request.headers.get(HEADER) == '1'


async def by_reference(view, request):
    """C: the personal view without the shared questions, which go by reference. Unchanged unless wanted()."""
    if not wanted(request) or view.get('status') != 'active' or not isinstance(view.get('questions'), list):
        return view
    pid, n = await put(view['questions'])
    out = {k: v for k, v in view.items() if k != 'questions'}
    out['pack'] = {'id': pid, 'url': f'/packs/{pid}', 'count': n}
    from .media import CDN
    if CDN:   # REQ-488: MEDIA_CDN_URL set -> the same immutable body from the CDN first; unset -> exactly as above (the API)
        out['pack']['cdn'] = f'{CDN}/api/packs/{pid}'
    return out


@router.get('/packs/{pid}')
async def serve(pid: str, request: Request):
    if len(pid) != 64 or any(c not in '0123456789abcdef' for c in pid):
        raise HTTPException(404, 'Not found.')
    etag = f'"{pid}"'
    head = {'ETag': etag, 'Cache-Control': 'public, max-age=31536000, immutable', 'Vary': 'Accept-Encoding'}
    if request.headers.get('if-none-match') in (etag, f'W/{etag}'):
        STATS['not_modified'] += 1
        return Response(status_code=304, headers=head)
    body = _lru.get(pid)
    if body is None:
        d = await packs.find_one({'_id': pid}, {'body': 1})
        if not d:
            raise HTTPException(404, 'Not found.')
        body = zlib.decompress(d['body']); _keep(pid, body); STATS['served_db'] += 1; HITS['pack_miss'] += 1
    else:
        STATS['served_cache'] += 1; HITS['pack_hit'] += 1
    return Response(content=body, media_type='application/json', headers=head)


WARM_AHEAD = 30 * 60


async def prewarm_once(t=None):
    """I (REQ-491): papers that open in the next 30 minutes get their paper pack and pictures built now, so the opening minute reads nothing cold.
    Returns the set ids warmed. A failed warm-up only means the first student builds them, as before."""
    from .canonical import database_now
    from .media import warm_set
    t = await database_now() if t is None else t
    done = []
    async for s in db.tejas_sets.find({'status': 'published', 'start_at': {'$gt': t, '$lte': t + WARM_AHEAD}}, {'_id': 0}).limit(50):
        try:
            await warm_set(s); done.append(s['id'])
        except Exception:  # noqa: BLE001
            STATS['warm_failed'] = STATS.get('warm_failed', 0) + 1
    STATS['prewarmed'] = STATS.get('prewarmed', 0) + len(done)
    return done


async def prewarm_loop():
    """Every 5 minutes, only where the site splits packs (NeetLive); elsewhere it never runs."""
    from .exam_site import SITE
    if not SITE.get('split_pack'):
        return
    while True:
        try:
            await prewarm_once()
        except Exception:  # noqa: BLE001  the loop never dies on a bad minute
            pass
        await asyncio.sleep(300)
