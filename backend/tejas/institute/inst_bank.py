"""Run Your Institute, second stage pocket 2: JeeLive's questions for coaching (behind Super Admin's "JeeLive's questions" switch).
Staff browse JeeLive's published questions by source, subject and chapter or paper, filter them (type, level, not yet given to a batch)
and add them to their own paper. Sources, each through its own feature's rules: chapter tests (Student Choice's live pool), All India
papers only after their day has passed (a scheduled or running paper never shows), High Chance subjects the owner has opened, and Score
200's Bloodline / Wing Fire items of live, crop-passed mocks. A question added to a paper is a copy with a new id and its origin noted:
the coaching can never change its text, pictures or key, and its attempts never touch JeeLive's own numbers. Each coaching can start
up to bank_papers_day papers with JeeLive questions a day (50 by default; Super Admin can change it per coaching)."""
import asyncio
import copy
import logging
import time
import uuid
from collections import OrderedDict

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from pydantic import Field

from .. import levels as LV
from ..db import now, sets, uid
from ..request_contracts import Payload
from . import inst_papers as PA
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}', tags=['Run Your Institute'])
log = logging.getLogger(__name__)
SOURCES = {'chapters': 'Chapter tests', 'aits': 'All India (AITS)', 'high_chance': 'High Chance', 'bloodline': 'Bloodline', 'wingfire': 'Wing Fire'}
SUBJECTS = ('Physics', 'Chemistry', 'Mathematics')
SUBJECT_OF = {'physics': 'Physics', 'chemistry': 'Chemistry', 'mathematics': 'Mathematics', 'maths': 'Mathematics', 'math': 'Mathematics'}
LEVEL_OF = {'easy': 'easy', 'medium': 'medium', 'moderate': 'medium', 'hard': 'hard', 'tough': 'hard', 'extremely_hard': 'extremely_hard',
            'extremely hard': 'extremely_hard', 'extreme': 'extremely_hard'}
LEVEL_NAME = {'easy': 'Easy', 'medium': 'Medium', 'hard': 'Hard', 'extremely_hard': 'Extremely hard'}
PAGE, TTL, ADD_MAX = 24, 60, 100
TOKEN = r'^[0-9a-f]{24}$'
GONE = 'Some of these questions are no longer available. Reload the list.'
_cat, _lock, _docs = {'at': -1e9, 'v': None}, asyncio.Lock(), OrderedDict()
_STAFF = 'institute_staff_jeelive_bank_read'
CONTRACTS = {
    'inst_bank.overview': (_STAFF, 'normal', 'read'),
    'inst_bank.questions': (_STAFF, 'normal', 'read'),
    'inst_bank.picture': (_STAFF, 'normal', 'read'),
    'inst_bank.paper_picture': (_STAFF, 'normal', 'read'),
    'inst_bank.add_to_paper': ('institute_staff_teacher_own_papers', 'control', 'revision_checked'),
}


class AddBank(Payload):
    tokens: list[str] = Field(min_length=1, max_length=ADD_MAX)
    revision: int = Field(ge=1)


MODELS = {'inst_bank.add_to_paper': AddBank}


def token_of(source, a, b):
    return uuid.uuid5(uuid.NAMESPACE_URL, f'jeelive-bank:{source}:{a}:{b}').hex[:24]


def _today():
    return time.strftime('%Y-%m-%d', time.gmtime(now() + 19800))


def _choosable(q):
    return q.get('type') in ('mcq', 'integer') and q.get('disposition', 'standard') != 'dropped' and not q.get('bonus') and q.get('approved') is not False


# ------------------------------------------------------------------ the catalogue (every source, through its own feature's rules)

class _Cat:
    def __init__(self):
        self.units, self.refs = {}, {}

    def add(self, source, unit, title, subject, qtype, number, a, b, level=None, order=0):
        subject = SUBJECT_OF.get(str(subject or '').strip().lower())
        if subject not in SUBJECTS or qtype not in ('mcq', 'integer'):
            return
        u = self.units.setdefault(unit, {'id': unit, 'source': source, 'title': str(title or 'Questions')[:120], 'subjects': {}, 'order': order})
        u['subjects'][subject] = u['subjects'].get(subject, 0) + 1
        t = token_of(source, a, b)
        self.refs[t] = {'t': t, 's': source, 'u': unit, 'subj': subject, 'type': qtype, 'lvl': LEVEL_OF.get(str(level or '').strip().lower()),
                        'n': number or 0, 'a': a, 'b': b, 'o': order}


async def _chapters(c):
    from ..choice import pool
    p = await pool()
    for q in p['questions'].values():
        ch = p['chapters'][q['set_id']]
        c.add('chapters', 'ch:' + q['set_id'], ch['title'], q['subject'], q['type'], q['number'], q['set_id'], q['question_id'], order=ch['order'])


async def _aits(c):
    today = _today()
    find = {'series_id': {'$exists': True}, 'status': 'published', 'test_kind': 'mock', 'exam': 'JEE Main', 'series_date': {'$lt': today}}
    fields = {'_id': 0, 'id': 1, 'title': 1, 'series_date': 1, **{f'questions.{k}': 1 for k in ('id', 'number', 'type', 'subject', 'disposition', 'bonus', 'approved')}}
    order = 0
    async for s in sets.find(find, fields).sort('series_date', 1).limit(400):
        order += 1
        title = f"{s.get('title') or 'Paper'} · {s['series_date']}"
        for q in s.get('questions') or []:
            if _choosable(q) and q.get('id'):
                c.add('aits', 'ai:' + s['id'], title, q.get('subject'), q['type'], q.get('number'), s['id'], q['id'], order=order)


async def _set_levels(c):
    st = await LV.state()
    want = [r for r in c.refs.values() if (r['s'] == 'chapters' and st['chapters']) or (r['s'] == 'aits' and st['aits'])]
    if not want:
        return
    found = await LV.lookup([r['b'] for r in want])
    for r in want:
        level = (found.get(r['b']) or (None,))[0]
        r['lvl'] = LEVEL_OF.get(str(level or '').lower())


async def _high_chance(c):
    from ..high_chance import items, state
    st, show_level = await state(), (await LV.state())['high_chance']
    for subject in SUBJECTS:
        if not st['open'].get(subject):
            continue
        fields = {'_id': 0, 'id': 1, 'chapter': 1, 'level': 1, 'position': 1, **{f'question.{k}': 1 for k in ('type', 'disposition', 'bonus', 'approved')}}
        async for it in items.find({'subject': subject, 'removed': {'$ne': True}}, fields).sort([('position', 1), ('id', 1)]).limit(500):
            if _choosable(it.get('question') or {}):
                chapter = it.get('chapter') or 'Mixed'
                c.add('high_chance', f'hc:{subject}:{chapter}', chapter, subject, it['question']['type'], it.get('position'), it['id'], '',
                      level=it.get('level') if show_level else None)


async def _score200(c):
    from ..t200_papers import live_refs, pool
    for series in ('bloodline', 'wingfire'):
        live = set(await live_refs(series))
        for it in await pool(series):
            if it.get('mock') in live:
                chapter = it.get('alloc') or (it.get('primary') or {}).get('chapter') or 'Mixed'
                c.add(series, f'{series}:{it.get("subject")}:{chapter}', chapter, it.get('subject'), 'mcq' if it.get('format') == 'mcq' else 'integer',
                      it.get('pos'), series, it['qid'], level=it.get('level'))


async def catalog():
    if _cat['v'] is not None and time.monotonic() - _cat['at'] < TTL:
        return _cat['v']
    async with _lock:
        if _cat['v'] is None or time.monotonic() - _cat['at'] >= TTL:
            c = _Cat()
            for name, step in (('chapters', _chapters), ('aits', _aits), ('levels', _set_levels), ('high_chance', _high_chance), ('score200', _score200)):
                try:
                    await step(c)
                except Exception:  # noqa: BLE001  one source failing never hides the others
                    log.exception('JeeLive bank for institutes: %s skipped', name)
            _cat.update(v=c, at=time.monotonic())
    return _cat['v']


def forget():
    _cat.update(v=None, at=-1e9); _docs.clear()


async def source_question(r):
    """The full JeeLive question behind a catalogue entry (kept briefly), or None when it is gone."""
    hit = _docs.get(r['t'])
    if hit and hit[0] > time.monotonic():
        return hit[1]
    q = None
    if r['s'] in ('chapters', 'aits'):
        s = await sets.find_one({'id': r['a'], 'status': 'published'}, {'_id': 0, 'questions': {'$elemMatch': {'id': r['b']}}})
        q = ((s or {}).get('questions') or [None])[0]
    elif r['s'] == 'high_chance':
        from ..high_chance import copied, items
        it = await items.find_one({'id': r['a'], 'removed': {'$ne': True}}, {'_id': 0})
        q = copied(it, 0) if it else None
    else:
        from ..t200_papers import items_of, question
        found = await items_of(r['a'], [r['b']])
        q = question(found[0], 0) if found else None
    _docs[r['t']] = (time.monotonic() + TTL, q)
    while len(_docs) > 800:
        _docs.popitem(last=False)
    return q


def _stems(q):
    from ..choice import listed
    shown = listed(q) if q else None
    return shown or ('', [])


async def _given(iid):
    """{token: {batch ids}} of every JeeLive question this coaching has given (work not taken back)."""
    from .inst_work import releases
    out = {}
    async for r in releases.find({'institute_id': iid, 'status': 'active', 'questions.jeelive.t': {'$exists': True}},
                                 {'_id': 0, 'batch_ids': 1, 'questions.jeelive.t': 1}):
        for q in r.get('questions') or []:
            t = (q.get('jeelive') or {}).get('t')
            if t:
                out.setdefault(t, set()).update(r.get('batch_ids') or [])
    return out


async def _batches(iid):
    from .inst_setup import batches
    return {b['id']: b['name'] async for b in batches.find({'institute_id': iid, 'status': 'active'}, {'_id': 0, 'id': 1, 'name': 1})}


# ------------------------------------------------------------------ doors

@router.get('/bank')
async def overview(iid: str = S.IID, u=Depends(S.account)):
    await S.need_part('bank')
    inst, _ = await S.need(iid, u, S.STAFF)
    c = await catalog()
    out = []
    for source, name in SOURCES.items():
        units = sorted((x for x in c.units.values() if x['source'] == source), key=lambda x: (x['order'], x['title']))
        refs = [r for r in c.refs.values() if r['s'] == source]
        out.append({'id': source, 'name': name, 'count': len(refs), 'levels': any(r['lvl'] for r in refs),
                    'subjects': {s: sum(r['subj'] == s for r in refs) for s in SUBJECTS},
                    'units': [{'id': x['id'], 'title': x['title'], 'subjects': x['subjects']} for x in units]})
    cap = S.effective_limits(inst, await S.settings())['bank_papers_day']
    used = ((inst.get('usage') or {}).get('bank_papers') or {}).get(_today(), 0)
    names = await _batches(iid)
    return {'sources': out, 'levels': LEVEL_NAME, 'batches': [{'id': k, 'name': v} for k, v in names.items()],
            'today': {'papers': used, 'cap': cap}}


@router.get('/bank/questions')
async def questions(source: str = Query(..., pattern='^(chapters|aits|high_chance|bloodline|wingfire)$'), unit: str = Query('', max_length=200),
                    subject: str = Query('', pattern='^(|Physics|Chemistry|Mathematics)$'), type: str = Query('', pattern='^(|mcq|integer)$'),
                    level: str = Query('', pattern='^(|easy|medium|hard|extremely_hard)$'), batch: str = Query('', pattern=r'^(|[0-9a-f-]{36})$'),
                    fresh: bool = False, page: int = Query(1, ge=1, le=1000), iid: str = S.IID, u=Depends(S.account)):
    await S.need_part('bank')
    await S.need(iid, u, S.STAFF)
    c = await catalog()
    rows = [r for r in c.refs.values() if r['s'] == source and (not unit or r['u'] == unit) and (not subject or r['subj'] == subject)
            and (not type or r['type'] == type) and (not level or r['lvl'] == level)]
    given, names = await _given(iid), await _batches(iid)
    if fresh and batch:
        rows = [r for r in rows if batch not in given.get(r['t'], ())]
    rows.sort(key=lambda r: (r['o'], SUBJECTS.index(r['subj']), r['n']))
    chunk = rows[(page - 1) * PAGE:page * PAGE]
    docs = await asyncio.gather(*(source_question(r) for r in chunk))
    items = []
    for r, q in zip(chunk, docs):
        if not q:
            continue
        words, stems = _stems(q)
        items.append({'token': r['t'], 'subject': r['subj'], 'type': r['type'], 'level': r['lvl'], 'number': r['n'], 'unit': c.units[r['u']]['title'],
                      'text': (words or '')[:600], 'pictures': len(stems), 'given_to': sorted(names[b] for b in given.get(r['t'], ()) if b in names),
                      'has_solution': bool(q.get('s_refs') or q.get('ai_solution') or str(q.get('solution') or '').strip() or q.get('solution_kind') in ('supplied_worked', 'original'))})
    return {'items': items, 'total': len(rows), 'page': page, 'pages': max(1, -(-len(rows) // PAGE))}


async def _picture(ref):
    from ..choice import picture_bytes
    raw = await picture_bytes(ref)
    if not raw:
        raise HTTPException(404, 'This picture is not available.')
    kind = 'image/webp' if raw[:4] == b'RIFF' else 'image/png'
    return Response(raw, media_type=kind, headers={'Cache-Control': 'private, max-age=3600'})


@router.get('/bank/pictures/{token}/{index}')
async def picture(token: str = Path(pattern=TOKEN), index: int = Path(ge=0, le=8), iid: str = S.IID, u=Depends(S.account)):
    await S.need_part('bank')
    await S.need(iid, u, S.STAFF)
    r = (await catalog()).refs.get(token)
    stems = _stems(await source_question(r))[1] if r else []
    if index >= len(stems):
        raise HTTPException(404, 'This picture is not available.')
    return await _picture(stems[index]['ref'])


@router.get('/papers/{rid}/questions/{qid}/jeelive/{index}')
async def paper_picture(iid: str = S.IID, rid: str = S.RID, qid: str = Path(pattern=PA.ID), index: int = Path(ge=0, le=8), u=Depends(S.account)):
    """A JeeLive question's picture as the paper keeps it (its own copy), for the staff editing the paper."""
    await S.need(iid, u, S.STAFF)
    p = await PA._paper(iid, rid)
    q = next((x for x in p['questions'] if x['id'] == qid and x.get('jeelive')), None)
    stems = _stems(q)[1] if q else []
    if index >= len(stems):
        raise HTTPException(404, 'This picture is not available.')
    return await _picture(stems[index]['ref'])


def _copy(q, r, unit_title):
    c = copy.deepcopy(q)
    for k in ('scoring', 'bonus', 'source_hc_id', 'hc_tag', 'source_evidence', 'printed_source', 'review_note', 'pairing_evidence', 'flag', 'input', 'pdf'):
        c.pop(k, None)
    c.update(id=uid(), subject=r['subj'], section=r['subj'], disposition='standard', approved=True, issues=[],
             jeelive={'t': r['t'], 'source': r['s'], 'unit': unit_title, 'set_id': r['a'], 'question_id': r['b'], 'level': r['lvl'], 'number': r['n'], 'at': now()})
    return c


@router.post('/papers/{rid}/bank')
async def add_to_paper(body: AddBank, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need_part('bank')
    inst, m = await S.need(iid, u, S.STAFF)
    p = await PA._paper(iid, rid)
    PA._may_change(u, m, p)
    c = await catalog()
    chosen = [c.refs.get(t) for t in dict.fromkeys(body.tokens)]
    if not all(chosen):
        raise HTTPException(409, GONE)
    have = {(q.get('jeelive') or {}).get('t') for q in p['questions']}
    new = [r for r in chosen if r['t'] not in have]
    if not new:
        return {'revision': p['revision'], 'added': 0, 'message': 'These questions are already in the paper.'}
    rev = await add_refs(iid, inst, u, p, new, body.revision)
    skipped = len(chosen) - len(new)
    return {'revision': rev, 'added': len(new),
            'message': f'{len(new)} question{"s" if len(new) != 1 else ""} added from JeeLive.' + (f' {skipped} already in the paper.' if skipped else '')}


async def add_refs(iid, inst, u, p, new, revision):
    """Copy these catalogue entries into the paper (none already in it), counting the paper once a day against the coaching's limit."""
    c = await catalog()
    if len(p['questions']) + len(new) > PA.MAX_Q:
        raise HTTPException(422, f'A paper holds up to {PA.MAX_Q} questions; this would make {len(p["questions"]) + len(new)}.')
    docs = await asyncio.gather(*(source_question(r) for r in new))
    if not all(docs):
        raise HTTPException(409, GONE)
    day, counted = _today(), False
    if p.get('bank_day') != day:   # the first JeeLive questions in this paper today: one of the coaching's papers for the day
        cap = S.effective_limits(inst, await S.settings())['bank_papers_day']
        key = f'usage.bank_papers.{day}'
        done = cap > 0 and (await S.institutes.update_one({'id': iid, '$or': [{key: {'$lt': cap}}, {key: {'$exists': False}}]}, {'$inc': {key: 1}})).modified_count
        if not done:
            raise HTTPException(429, f"Your institute has started {cap} papers with JeeLive's questions today, the most for a day. Add more tomorrow, or ask JeeLive to raise the limit.")
        counted = True
    built = [_copy(q, r, c.units[r['u']]['title']) for q, r in zip(docs, new)]
    try:
        rev = await PA._save(p, p['questions'] + built, revision, {'bank_day': day})
    except HTTPException:
        if counted:
            await S.institutes.update_one({'id': iid, f'usage.bank_papers.{day}': {'$gt': 0}}, {'$inc': {f'usage.bank_papers.{day}': -1}})
        raise
    await S.log(iid, u, "JeeLive's questions added", f'{p["title"]}: {len(built)}')
    return rev

