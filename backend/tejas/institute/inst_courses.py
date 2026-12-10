"""Run Your Institute, Phase 3 pocket 2: lecture courses (behind the same Super Admin switch "video" as the online classes).
inst_online's recorded lectures, arranged as a course: subject -> chapter -> lectures in teaching order. A student sees how much of each
chapter he has watched and where to continue; a YouTube lecture resumes where he left it and counts as watched once 90% has played.
A teacher puts a chapter's lectures in order, and a pasted YouTube or Vimeo link brings its own title (and says so when the video is private).
Reads inst_online's lectures; writes only a lecture's place in its chapter (pos) and the student's own progress in inst_online's views."""
import time
from collections import OrderedDict
from typing import Literal, Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field
from pymongo import UpdateOne
from pymongo.errors import DuplicateKeyError

from ..db import now
from ..request_contracts import Payload
from . import inst_online as OL
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/online', tags=['Run Your Institute'])
SUBJ = r'^(?:[0-9a-f-]{36}|none)$'
WATCHED_AT = 90    # percent played that counts a YouTube lecture as watched
CONTINUE = 4       # "Continue watching" shows up to this many lectures
INFO_CACHE = 500
OEMBED = {'youtube': 'https://www.youtube.com/oembed', 'vimeo': 'https://vimeo.com/api/oembed.json'}
OTHER = 'Other lectures'
CONTRACTS = {
    'inst_courses.course': (OL._READ, 'normal', 'read'),
    'inst_courses.chapter': (OL._READ, 'normal', 'read'),
    'inst_courses.move': ('institute_lecture_adder_or_manager', 'control', 'idempotent_set_logged'),
    'inst_courses.progress': (OL._MEMBER, 'control', 'idempotent_set_per_student'),
    'inst_courses.video_info': (OL._STAFF, 'normal', 'read'),
}


class Move(Payload):
    dir: Literal['up', 'down']


class Progress(Payload):
    at: int = Field(ge=0, le=86400)
    length: int = Field(ge=1, le=86400)


MODELS = {'inst_courses.move': Move, 'inst_courses.progress': Progress}


def key(chapter):
    return S.text(chapter).lower()


def order(r):
    """A chapter's teaching order: lectures a teacher has placed first (by place), then the rest by when they were added."""
    return (0, r['pos'], r['created_at'], r['id']) if r.get('pos') is not None else (1, 0, r['created_at'], r['id'])


async def _subjects(iid):
    return await T.subjects.find({'institute_id': iid, 'status': 'active'}, {'_id': 0, 'id': 1, 'name': 1}).sort('name_key', 1).to_list(100)


def _subject_of(r, known):
    return r['subject_id'] if r.get('subject_id') in known else 'none'


async def _rows(iid, u, m, known, subject=None, fields=None):
    find = await OL._visible(iid, u, m)
    if subject is not None:
        find = {'$and': [find, {'subject_id': {'$nin': list(known)}} if subject == 'none' else {'subject_id': subject}]}
    return await OL.lectures.find(find, fields or {'_id': 0, 'search': 0}).to_list(OL.LECTURES_MAX)


async def _mine(u, ids):
    if not ids:
        return {}
    return {v['lecture_id']: v async for v in OL.views.find({'user_id': u['id'], 'lecture_id': {'$in': ids}}, {'_id': 0})}


async def _watched(iid, rows):
    """{lecture_id: (students now in its batches, how many of them watched it)}: one enrolment read and one count per lecture group."""
    by_batch = {}
    async for e in PE.enrol.find({'institute_id': iid, 'batch_id': {'$in': list({b for r in rows for b in r['batch_ids']})}, 'status': 'active'},
                                 {'_id': 0, 'batch_id': 1, 'user_id': 1}):
        by_batch.setdefault(e['batch_id'], set()).add(e['user_id'])
    everyone = list(set().union(*by_batch.values())) if by_batch else []
    seen = {}
    async for v in OL.views.find({'lecture_id': {'$in': [r['id'] for r in rows]}, 'user_id': {'$in': everyone}, 'watched_at': {'$ne': None}},
                                 {'_id': 0, 'lecture_id': 1, 'user_id': 1}):
        seen.setdefault(v['lecture_id'], set()).add(v['user_id'])
    out = {}
    for r in rows:
        students = set().union(*(by_batch.get(b, set()) for b in r['batch_ids']))
        out[r['id']] = (len(students), len(seen.get(r['id'], set()) & students))
    return out


def _chapters(rows, mine, stats):
    groups = {}
    for r in sorted(rows, key=order):
        groups.setdefault(key(r.get('chapter')), []).append(r)
    out = []
    for k, items in groups.items():
        first, oldest = items[0], min(items, key=lambda r: r['created_at'])
        ch = {'key': k, 'name': S.text(oldest.get('chapter')) or OTHER, 'lectures': len(items), 'thumb': first['video'].get('thumb'),
              'kind': first['video']['kind'], 'since': min(r['created_at'] for r in items), 'latest': max(r['created_at'] for r in items)}
        if stats is None:
            done = [r for r in items if (mine.get(r['id']) or {}).get('watched_at')]
            nxt = next((r for r in items if not (mine.get(r['id']) or {}).get('watched_at')), None)
            ch.update(watched=len(done), started=any(r['id'] in mine for r in items),
                      next={'id': (nxt or first)['id'], 'title': (nxt or first)['title']})
        else:
            students = sum(stats[r['id']][0] for r in items)
            ch['watched_pct'] = round(100 * sum(stats[r['id']][1] for r in items) / students) if students else None
        out.append(ch)
    out.sort(key=lambda c: (c['key'] == '', c['since']))
    return out


@router.get('/course')
async def course(iid: str = S.IID, subject: Optional[str] = Query(None, pattern=SUBJ), u=Depends(S.account)):
    """The course page in one read: subjects (with counts), the chosen subject's chapters, and the student's "Continue watching"."""
    _, m = await OL._on(iid, u)
    student = m['role'] == 'student'
    subs = await _subjects(iid)
    known = {s['id'] for s in subs}
    rows = await _rows(iid, u, m, known, fields={'_id': 0, 'id': 1, 'title': 1, 'subject_id': 1, 'chapter': 1, 'pos': 1, 'created_at': 1,
                                                 'video.kind': 1, 'video.thumb': 1, 'batch_ids': 1})
    mine = await _mine(u, [r['id'] for r in rows]) if student else {}
    count = {}
    for r in rows:
        c = count.setdefault(_subject_of(r, known), [0, 0])
        c[0] += 1
        c[1] += bool((mine.get(r['id']) or {}).get('watched_at'))
    subjects = [{'id': s['id'], 'name': s['name']} for s in subs if s['id'] in count] + ([{'id': 'none', 'name': OTHER}] if 'none' in count else [])
    for s in subjects:
        s['lectures'] = count[s['id']][0]
        if student:
            s['watched'] = count[s['id']][1]
    pick = subject if subject in count else (subjects[0]['id'] if subjects else None)
    chosen = [r for r in rows if _subject_of(r, known) == pick]
    chapters = _chapters(chosen, mine, None if student else await _watched(iid, chosen)) if chosen else []
    later = []
    if student:
        by_id = {r['id']: r for r in rows}
        for v in sorted((v for v in mine.values() if not v.get('watched_at') and (v.get('at') or 0) >= 30), key=lambda v: -v.get('last_at', 0))[:CONTINUE]:
            r = by_id[v['lecture_id']]
            later.append({'id': r['id'], 'title': r['title'], 'thumb': r['video'].get('thumb'), 'kind': r['video']['kind'], 'at': v['at'],
                          'length': v.get('length'), 'chapter': S.text(r.get('chapter')) or OTHER, 'subject': _subject_of(r, known)})
    return {'subjects': subjects, 'subject': pick, 'chapters': chapters, 'continue': later, 'total': len(rows), 'role': m['role']}


@router.get('/course/chapter')
async def chapter(iid: str = S.IID, subject: str = Query(..., pattern=SUBJ), chapter: str = Query('', max_length=80), u=Depends(S.account)):
    """One chapter's lectures in teaching order (the player's playlist): the student's own progress, or the staff's watch counts."""
    _, m = await OL._on(iid, u)
    subs = await _subjects(iid)
    known = {s['id'] for s in subs}
    if subject not in known:
        subject = 'none'   # a removed subject's lectures live under "Other lectures", so its playlist is that whole chapter
    rows = sorted((r for r in await _rows(iid, u, m, known, subject) if key(r.get('chapter')) == key(chapter)), key=order)
    if not rows:
        raise HTTPException(404, 'This chapter has no lectures for you.')
    names = await OL._names(iid, rows)
    items = [OL._lecture(r, names) for r in rows]
    if m['role'] == 'student':
        mine = await _mine(u, [r['id'] for r in rows])
        for i in items:
            v = mine.get(i['id']) or {}
            i['mine'] = {'opened_at': v.get('first_at'), 'watched_at': v.get('watched_at'), 'at': v.get('at'), 'length': v.get('length')}
    else:
        st = await _watched(iid, rows)
        for i, r in zip(items, rows):
            i['stats'] = {'students': st[r['id']][0], 'watched': st[r['id']][1]}
            i['can_edit'] = m['role'] in S.MANAGE or r['by'] == u['id']
    name = next((s['name'] for s in subs if s['id'] == subject), OTHER)
    return {'subject': {'id': subject, 'name': name}, 'chapter': {'key': key(chapter), 'name': S.text(min(rows, key=lambda r: r['created_at']).get('chapter')) or OTHER},
            'items': items, 'role': m['role']}


@router.post('/lectures/{lid}/move')
async def move(body: Move, iid: str = S.IID, lid: str = OL.LID, u=Depends(S.account)):
    """Up or down past the next lecture this person sees in the chapter (other batches' lectures keep their places around it)."""
    _, m = await OL._on(iid, u, S.STAFF)
    r = await OL._lecture_doc(iid, lid, u, m)
    OL._editor(r, u, m)
    fields = {'_id': 0, 'id': 1, 'chapter': 1, 'pos': 1, 'created_at': 1, 'batch_ids': 1, 'by': 1}
    group = await _group(iid, r, fields)
    taught = await OL.W._taught(iid, u) if m['role'] == 'teacher' else set()
    seen = [x['id'] for x in group if OL._may_see(x, u, m, taught)]
    i = seen.index(lid)
    j = i - 1 if body.dir == 'up' else i + 1
    if not 0 <= j < len(seen):
        raise HTTPException(409, f"This lecture is already {'first' if body.dir == 'up' else 'last'} in its chapter.")
    ids = [x['id'] for x in group if x['id'] != lid]
    at = ids.index(seen[j])
    ids.insert(at if body.dir == 'up' else at + 1, lid)
    was = {x['id']: x.get('pos') for x in group}
    await _place(iid, ids, was)
    await S.log(iid, u, 'lecture moved', f"{r['title']} {body.dir}")
    return {'message': 'Order saved.', 'place': j + 1}


async def _group(iid, r, fields):
    """The lecture's chapter in teaching order, for every batch: same subject ("Other lectures" as course() groups it) and chapter."""
    known = [s['id'] for s in await _subjects(iid)]
    same = {'subject_id': r['subject_id']} if r.get('subject_id') in known else {'subject_id': {'$nin': known}}
    rows = await OL.lectures.find({'institute_id': iid, 'status': 'active', **same}, fields).to_list(OL.LECTURES_MAX)
    return sorted((x for x in rows if key(x.get('chapter')) == key(r.get('chapter'))), key=order)


async def _place(iid, ids, was):
    ops = [UpdateOne({'id': x, 'institute_id': iid, 'status': 'active'}, {'$set': {'pos': n}}) for n, x in enumerate(ids) if was.get(x) != n]
    if ops:
        await OL.lectures.bulk_write(ops, ordered=False)


async def _to_end(iid, r):
    """A lecture that changed chapter or subject goes to the end of its new chapter."""
    group = await _group(iid, r, {'_id': 0, 'id': 1, 'chapter': 1, 'pos': 1, 'created_at': 1})
    await _place(iid, [x['id'] for x in group if x['id'] != r['id']] + [r['id']], {x['id']: x.get('pos') for x in group})


OL.MOVED.append(_to_end)


@router.post('/lectures/{lid}/progress')
async def progress(body: Progress, iid: str = S.IID, lid: str = OL.LID, u=Depends(S.account)):
    """Where the student's YouTube player is (sent about once a minute, on pause and at the end); 90% played marks it watched."""
    await OL._student_lecture(iid, lid, u)
    t, at = now(), min(body.at, body.length)
    pct = round(100 * at / body.length)
    find = {'lecture_id': lid, 'user_id': u['id']}
    change = {'$setOnInsert': {'institute_id': iid, 'first_at': t, 'opens': 0}, '$set': {'last_at': t, 'at': at, 'length': body.length}, '$max': {'best_pct': pct}}
    try:
        await OL.views.update_one(find, change, upsert=True)
    except DuplicateKeyError:   # the first two pings at the same moment: the other one made the row
        await OL.views.update_one(find, {k: v for k, v in change.items() if k != '$setOnInsert'})
    if pct >= WATCHED_AT:
        await OL.views.update_one({**find, 'watched_at': None}, {'$set': {'watched_at': t, 'watched_by': 'player'}})
    v = await OL.views.find_one(find, {'_id': 0, 'watched_at': 1})
    return {'at': at, 'watched_at': (v or {}).get('watched_at')}


_info = OrderedDict()


async def fetch_oembed(kind, url):
    """(status, json or None) from the service's public oEmbed (no key, no account). Tests replace this function."""
    async with httpx.AsyncClient(timeout=httpx.Timeout(4.0, connect=3.0), headers={'User-Agent': 'jeelive-institute/1.0'}) as c:
        r = await c.get(OEMBED[kind], params={'url': url, 'format': 'json'})
    return r.status_code, (r.json() if r.status_code == 200 else None)


@router.get('/video-info')
async def video_info(iid: str = S.IID, url: str = Query(..., min_length=6, max_length=500), u=Depends(S.account)):
    """A pasted recording link, checked: its service, and for YouTube and Vimeo its title (or that students cannot play it)."""
    await OL._on(iid, u, S.STAFF)
    v = OL.recording(url)
    out = {'kind': v['kind'], 'label': v['label'], 'url': v['url'], 'thumb': v.get('thumb'), 'title': None, 'blocked': False}
    if v['kind'] not in OEMBED:
        return out
    hit = _info.get(v['url'])
    if hit is not None:
        _info.move_to_end(v['url'])
    if hit is None or hit[0] < time.time():
        try:
            code, data = await fetch_oembed(v['kind'], v['url'])
        except (httpx.HTTPError, ValueError):
            code, data = 0, None
        hit = (time.time() + (3600 if code in (200, 401, 403, 404) else 60), code, data)
        _info[v['url']] = hit
        while len(_info) > INFO_CACHE:
            _info.popitem(last=False)
    _, code, data = hit
    if code == 200 and isinstance(data, dict):
        out['title'] = S.text(str(data.get('title') or ''))[:120] or None
        out['author'] = S.text(str(data.get('author_name') or ''))[:80] or None
    elif code in (401, 403, 404):
        out['blocked'] = True   # private, deleted, or not allowed to play on other sites: students would see an error
    return out
