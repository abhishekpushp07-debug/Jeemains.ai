"""JEE Main attempt papers (2027 Jan): the real papers of one attempt, memory-based or NTA, in their own JEE Main mock type.
Students reach them only through their Home card. Per date + shift one paper is shown: the NTA paper once one is Live, else the
newest memory-based one; a hidden paper keeps every attempt and result. Only the owner's identity edits are written here."""
import time
from datetime import date as Date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from .auth import current, owner
from .canonical import database_now
from .db import audit, db, now, sets
from .exam_site import SITE

router = APIRouter(prefix='/api', tags=['Attempt papers'])
ATTEMPTS = {'jee-main:jan-2027': {'exam': 'jee-main', 'slug': 'jan-2027', 'name': '2027 Jan Attempt', 'year': 2027,
                                  'description': 'Real JEE Main 2027 January papers, shift by shift.'},
            'neet-ug:neet-2027': {'exam': 'neet-ug', 'slug': 'neet-2027', 'name': 'NEET 2027 paper', 'year': 2027, 'one_paper': True,
                                  'description': 'The real NEET UG 2027 paper.'}}
BY_SLUG = {a['slug']: sid for sid, a in ATTEMPTS.items()}
ORIGIN = {'memory': 'Memory-based', 'nta': 'NTA'}
drafts = db.tejas_attempt_drafts
STATE = {'_id': 0, 'id': 1, 'catalog_section_id': 1, 'pyq_date': 1, 'pyq_shift': 1, 'attempt_origin': 1, 'status': 1, 'owner_unlive': 1,
         'archived': 1, 'start_at': 1, 'end_at': 1, 'live_enabled': 1, 'test_kind': 1, 'audience': 1, 'expires': 1, 'import_id': 1,
         'chapter_book_id': 1, 'series_id': 1, 'series_import': 1, 'series_date': 1, 'created_at': 1, 'title': 1, 'display_title': 1}
NOTES = {'nta': 'NTA aa gaya · students se chhupa', 'same': 'Isi pehchaan ka naya paper Live hai · students se chhupa'}


class Payload(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)


class PaperInput(Payload):
    date: str = Field(pattern=r'^\d{4}-\d{2}-\d{2}$')
    shift: Literal[1, 2]
    origin: Literal['memory', 'nta']


def paper_name(p):
    d = Date.fromisoformat(p['date'])
    return f"{d.day} {d.strftime('%b')} {d.year} · " + (f"Shift {p['shift']} · " if SITE['shifts'] else '') + ORIGIN[p['origin']]


def checked(section_id, p):
    if not p:
        raise HTTPException(422, 'Paper ki tareekh, shift aur kism (Memory-based / NTA) chuniye.' if SITE['shifts'] else 'Paper ki tareekh aur kism (Memory-based / NTA) chuniye.')
    try:
        d = Date.fromisoformat(p['date'])
    except ValueError:
        raise HTTPException(422, 'Yeh tareekh sahi nahi hai.') from None
    year = ATTEMPTS[section_id]['year']
    if d.year != year:
        raise HTTPException(422, f'Is jagah sirf {year} ki tareekh ke paper aate hain.')
    if p.get('shift') not in (1, 2) or p.get('origin') not in ORIGIN:
        raise HTTPException(422, 'Shift 1 ya 2, aur kism Memory-based ya NTA chuniye.')
    return {'date': p['date'], 'shift': p['shift'], 'origin': p['origin']}


async def holder_alive(h):
    return bool(await sets.find_one({'id': h, 'archived': {'$ne': True}}, {'_id': 1}) or
                await db.tejas_books.find_one({'payload.destination.one_paper_lock': h, 'removed': False, 'archived': {'$ne': True}}, {'_id': 1}))


async def one_paper(section_id, holder=None):
    """Phase 37: a one-paper section (NEET 2027) takes exactly one paper; a second is refused with its reason (replace the first instead).
    Phase 38 S2: also a database lock — one row a section (unique _id) names the paper holding it; a stale holder (archived, deleted, never
    saved) is taken over by one caller only (compare-and-set), so two papers sent at the same moment never both get in."""
    if not ATTEMPTS.get(section_id, {}).get('one_paper'):
        return
    await taken_by_paper(section_id)
    if holder:
        from pymongo.errors import DuplicateKeyError
        try:
            await db.tejas_one_paper.insert_one({'_id': section_id, 'holder': holder, 'at': time.time()})
            return
        except DuplicateKeyError:
            row = await db.tejas_one_paper.find_one({'_id': section_id}) or {}
            if row.get('holder') != holder and time.time() - row.get('at', 0) > 120 and not await holder_alive(row.get('holder')):   # a holder still being saved (2 min) counts as alive
                if await db.tejas_one_paper.find_one_and_update({'_id': section_id, 'holder': row.get('holder')}, {'$set': {'holder': holder, 'at': time.time()}}):
                    return
            if row.get('holder') == holder:
                return
        raise HTTPException(409, f"{ATTEMPTS[section_id]['name']} mein ek hi paper aata hai. Abhi doosra paper isi waqt daala gaya: Refresh karke dekhiye.")


async def taken_by_paper(section_id):
    s = await sets.find_one({'catalog_section_id': section_id, 'archived': {'$ne': True}}, {'_id': 0, 'title': 1, 'display_title': 1})
    b = None if s else await db.tejas_books.find_one({'payload.destination.section_id': section_id, 'removed': False, 'archived': {'$ne': True}}, {'payload.title': 1})
    if s or b:
        name = (s.get('display_title') or s['title']) if s else b['payload'].get('title', 'paper')
        raise HTTPException(409, f"{ATTEMPTS[section_id]['name']} mein ek hi paper aata hai. \"{name}\" pehle se hai: use badalna ho to usi ki jagah naya daaliye (Replace), ya pehle use Library mein bhejiye.")


def set_fields(p):
    return {'pyq_date': p['date'], 'pyq_shift': p['shift'], 'attempt_origin': p['origin'], 'display_title': paper_name(p)}


def of_set(s):
    if s.get('pyq_date') and s.get('pyq_shift') in (1, 2) and s.get('attempt_origin') in ORIGIN:
        return {'date': s['pyq_date'], 'shift': s['pyq_shift'], 'origin': s['attempt_origin']}
    return None


async def paper_for_book(book_id, dest):
    """A PDF's identity: the owner's later edit on its row, else what was chosen at upload."""
    row = await drafts.find_one({'_id': book_id}, {'_id': 0, 'date': 1, 'shift': 1, 'origin': 1})
    return row or dest.get('attempt')


def written_fields(section, body):
    p = checked(section['id'], {'date': body.exam_date, 'shift': body.shift, 'origin': body.origin})
    return {'test_kind': 'pyq', 'master_pyq': True, 'full_length': True, 'pyq_year': ATTEMPTS[section['id']]['year'], **set_fields(p), 'title': paper_name(p)}


async def seed(exams=None):
    from pymongo.errors import DuplicateKeyError

    from .structure import sections
    for sid, a in ATTEMPTS.items():
        if exams is not None and a['exam'] not in exams:
            continue   # an exam this site does not seed gets no attempt section
        if await sections.find_one({'_id': sid}, {'_id': 1}):
            continue
        last = await sections.find_one({'exam_slug': a['exam']}, {'_id': 0, 'order': 1}, sort=[('order', -1)])
        try:
            await sections.insert_one({'_id': sid, 'id': sid, 'exam_slug': a['exam'], 'slug': a['slug'], 'kind': 'attempt', 'name': a['name'],
                                       'description': a['description'], 'layout': 'list', 'builtin': True, 'hidden': False,
                                       'order': (last or {}).get('order', 0) + 1, 'created_at': now(),
                                       'defaults': {'minutes': 180, 'correct': 4, 'wrong': -1}, 'attempt': {'year': a['year']}})
        except DuplicateKeyError:
            print(f'attempt_papers: section {sid} not created, its slug {a["slug"]} is already used in {a["exam"]}')


# Which papers students see

def pick(ps):
    nta = [p for p in ps if p.get('attempt_origin') == 'nta']
    return max(nta or ps, key=lambda p: (p.get('start_at') or 0, p.get('created_at') or 0, p['id'])), bool(nta)


async def resolve(t):
    """(shown: {set id: section id}, hidden: {set id: 'nta' | 'same'}) among the papers Live right now."""
    from .structure import sections, test_state
    open_ids = [s['_id'] async for s in sections.find({'_id': {'$in': list(ATTEMPTS)}, 'hidden': {'$ne': True}}, {'_id': 1})]
    groups = {}
    async for s in sets.find({'catalog_section_id': {'$in': list(ATTEMPTS)}, 'status': 'published', 'archived': {'$ne': True},
                              'is_deleted': {'$ne': True}, 'qa_only': {'$ne': True}}, STATE).limit(3000):
        if test_state(s, t) == 'live':
            groups.setdefault((s['catalog_section_id'], s.get('pyq_date'), s.get('pyq_shift')), []).append(s)
    shown, hidden = {}, {}
    for (sid, *_), ps in groups.items():
        top, has_nta = pick(ps)
        if sid in open_ids:
            shown[top['id']] = sid
        for p in ps:
            if p['id'] != top['id']:
                hidden[p['id']] = 'nta' if has_nta and p.get('attempt_origin') == 'memory' else 'same'
    return shown, hidden


async def attempt_state(user_id, ids, stamp):
    rows = await db.tejas_attempts.aggregate([
        {'$match': {'user_id': user_id, 'set_id': {'$in': ids}, 'mode': {'$nin': ['preview', 'retry']}}},
        {'$sort': {'started_at': -1, 'id': -1}},
        {'$facet': {
            'latest': [{'$group': {'_id': '$set_id', 'count': {'$sum': 1}, 'attempt': {'$first': {
                'id': '$id', 'status': '$status', 'started_at': '$started_at', 'deadline': '$deadline', 'score': '$summary.score'}}}}],
            'results': [{'$match': {'status': 'completed'}}, {'$group': {'_id': '$set_id', 'id': {'$first': '$id'}}}],
        }},
    ]).to_list(1)
    rows = rows[0] if rows else {'latest': [], 'results': []}
    latest, results = {r['_id']: r for r in rows['latest']}, {r['_id']: r['id'] for r in rows['results']}
    for sid, r in latest.items():
        a = r['attempt']
        if a['status'] == 'active' and a.get('deadline') and a['deadline'] <= stamp:
            a['status'] = 'completed'
            results[sid] = a['id']
    return latest, results


def section_of(slug):
    sid = BY_SLUG.get(slug)
    if not sid:
        raise HTTPException(404, 'This section is not available.')
    return sid


@router.get('/attempt-papers/{slug}/status')
async def status(slug: str, response: Response):
    from .structure import visibility
    sid = section_of(slug)
    count = sum(1 for s in (await visibility())['attempt_shown'].values() if s == sid)
    response.headers['Cache-Control'] = 'public, max-age=15'
    return {'live': count > 0, 'count': count}


@router.get('/attempt-papers/{slug}')
async def papers(slug: str, response: Response, u=Depends(current)):
    from .catalog import available
    from .structure import section_doc, visibility
    response.headers['Cache-Control'] = 'private, no-store'
    sid = section_of(slug)
    sec = await section_doc(sid)
    ids = [i for i, s in (await visibility())['attempt_shown'].items() if s == sid]
    exam = (await db.tejas_catalog_exams.find_one({'_id': ATTEMPTS[sid]['exam']}, {'key': 1}) or {}).get('key', 'JEE Main')
    query = {**available(u, exam), 'id': {'$in': ids}, 'catalog_section_id': sid}
    rows = await sets.find(query, {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'pyq_date': 1, 'pyq_shift': 1, 'attempt_origin': 1,
                                   'rules.minutes': 1, 'rules.correct': 1, 'rules.wrong': 1, 'count': {'$size': '$questions'}}
                           ).sort([('pyq_date', -1), ('pyq_shift', 1), ('id', 1)]).limit(500).to_list(500) if ids else []
    stamp = await database_now()
    latest, results = await attempt_state(u['id'], [r['id'] for r in rows], stamp) if rows else ({}, {})
    items = [{'id': r['id'], 'title': r.get('display_title') or r['title'], 'date': r.get('pyq_date') or '', **({'shift': r.get('pyq_shift') or 0} if SITE['shifts'] else {}),
              'origin': r.get('attempt_origin') or 'memory', 'count': r['count'], 'minutes': r['rules']['minutes'], 'correct': r['rules']['correct'],
              'wrong': r['rules']['wrong'], 'attempt': (latest.get(r['id']) or {}).get('attempt'), 'attempt_count': (latest.get(r['id']) or {}).get('count', 0),
              'latest_result_id': results.get(r['id'])} for r in rows]
    return {'section': {'name': sec['name'], 'description': sec.get('description', '')}, 'items': items, 'total': len(items), 'server_now': stamp}


# Owner: identity on each row, one Live paper per date + shift + kind

async def admin_rows(sid, items):
    """Master's list of this type: every row says its paper name, kind and whether students see it."""
    from .structure import visibility
    hidden = (await visibility(force=True))['attempt_hidden_why']
    books = {i['book_id'] for i in items if i['kind'] == 'book_mock'}
    dest = {b['_id']: (b.get('payload') or {}).get('destination') or {} for b in await db.tejas_books.find(
        {'_id': {'$in': list(books)}}, {'payload.destination': 1}).to_list(len(books))} if books else {}
    edits = {d['_id']: d for d in await drafts.find({'_id': {'$in': list(books)}}).to_list(len(books))} if books else {}
    ids = [i['id'] for i in items if i['kind'] == 'set']
    found = {s['id']: of_set(s) for s in await sets.find({'id': {'$in': ids}}, STATE).to_list(len(ids))} if ids else {}
    from .shift_papers import lines
    sheet = await lines(ids) if ids else {}
    for i in items:
        p = found.get(i['id']) if i['kind'] == 'set' else (edits.get(i.get('book_id')) or dest.get(i.get('book_id'), {}).get('attempt')) if i['kind'] == 'book_mock' else None
        if p:
            p = {k: p[k] for k in ('date', 'shift', 'origin')}
            i['paper'] = {**p, 'name': paper_name(p)}
            if i['kind'] == 'book_mock':
                i['title'] = paper_name(p)
            else:
                i['level_sheet'] = sheet.get(i['id'])
        if i['id'] in hidden:
            i['paper_note'] = NOTES[hidden[i['id']]]
    return items


async def taken(sid, p, t, skip):
    """The other paper of this date + shift + kind that is Live, Scheduled or on its way to Live, if any."""
    from .structure import test_state
    async for s in sets.find({'catalog_section_id': sid, 'pyq_date': p['date'], 'pyq_shift': p['shift'], 'attempt_origin': p['origin'],
                              'status': 'published', 'archived': {'$ne': True}, 'id': {'$nin': list(skip)}}, STATE):
        if test_state(s, t) in ('live', 'scheduled'):
            return s.get('display_title') or s['title']
    async for b in db.tejas_books.find({'payload.destination.section_id': sid, 'removed': False, 'archived': {'$ne': True}}, {'payload.destination': 1}):
        if await paper_for_book(b['_id'], b['payload']['destination']) != p:
            continue
        if await db.tejas_book_mocks.find_one({'book_id': b['_id'], 'publish_requested': True, 'set_id': None, 'archived': {'$ne': True},
                                               '_id': {'$nin': list(skip)}}, {'_id': 1}):
            return paper_name(p)
    return None


def clash_line(name):
    return f'"{name}" pehle se Live ya Scheduled hai. Ek tareekh, shift aur kism ka ek hi paper Live rehta hai: pehle use Off kijiye.'


async def clashes(items, t):
    """Before Live / Schedule: {item id: why not}. Two rows of the same paper in one press count too."""
    out, claimed = {}, {}
    for i in items:
        sid, p = None, None
        if i.kind == 'set':
            s = await sets.find_one({'id': i.id, 'catalog_section_id': {'$in': list(ATTEMPTS)}}, STATE)
            sid, p = (s['catalog_section_id'], of_set(s)) if s else (None, None)
        else:
            m = await db.tejas_book_mocks.find_one({'_id': i.id}, {'book_id': 1})
            b = await db.tejas_books.find_one({'_id': m['book_id']}, {'payload.destination': 1}) if m else None
            d = ((b or {}).get('payload') or {}).get('destination') or {}
            if d.get('section_id') in ATTEMPTS:
                sid, p = d['section_id'], await paper_for_book(m['book_id'], d)
        if not sid:
            continue
        if not p:
            out[i.id] = 'Pehle is paper ki pehchaan (tareekh, shift, kism) bhariye.'
            continue
        key = (sid, p['date'], p['shift'], p['origin'])
        name = claimed.get(key) or await taken(sid, p, t, {x.id for x in items})
        if name:
            out[i.id] = clash_line(name)
        else:
            claimed[key] = paper_name(p)
    return out


class PaperEdit(PaperInput):
    kind: Literal['set', 'book_mock']
    id: str = Field(min_length=1, max_length=100)


@router.post('/admin/attempt-papers/identity')
async def change_identity(body: PaperEdit, u=Depends(owner)):
    from .structure import test_state, visibility
    t = await database_now()
    if body.kind == 'set':
        s = await sets.find_one({'id': body.id, 'catalog_section_id': {'$in': list(ATTEMPTS)}, 'archived': {'$ne': True}}, STATE)
        if not s:
            raise HTTPException(404, 'Yeh paper is jagah nahi mila. Reload kijiye.')
        p = checked(s['catalog_section_id'], body.model_dump())
        if test_state(s, t) in ('live', 'scheduled'):
            name = await taken(s['catalog_section_id'], p, t, {body.id})
            if name:
                raise HTTPException(409, clash_line(name))
        await sets.update_one({'id': body.id}, {'$set': set_fields(p)})
    else:
        m = await db.tejas_book_mocks.find_one({'_id': body.id, 'archived': {'$ne': True}}, {'book_id': 1, 'set_id': 1, 'publish_requested': 1})
        b = await db.tejas_books.find_one({'_id': m['book_id']}, {'payload.destination': 1}) if m else None
        d = ((b or {}).get('payload') or {}).get('destination') or {}
        if d.get('section_id') not in ATTEMPTS:
            raise HTTPException(404, 'Yeh paper is jagah nahi mila. Reload kijiye.')
        if m.get('set_id'):
            raise HTTPException(409, 'Yeh paper ban chuka hai. Reload karke uski nayi row se badliye.')
        p = checked(d['section_id'], body.model_dump())
        if m.get('publish_requested'):
            name = await taken(d['section_id'], p, t, {body.id})
            if name:
                raise HTTPException(409, clash_line(name))
        await drafts.update_one({'_id': m['book_id']}, {'$set': {**p, 'updated_at': now(), 'by': u['id']}}, upsert=True)
    await audit(u['id'], 'Attempt paper identity changed', body.id, paper_name(p))
    await visibility(force=True)
    return {'paper': {**p, 'name': paper_name(p)}, 'message': f'Pehchaan save ho gayi: {paper_name(p)}.'}


CONTRACTS = {'attempt_papers.status': ('public_attempt_card_live_flag_only', 'normal', 'read'),
             'attempt_papers.papers': ('current_profile_attempt_paper_metadata_own_attempts_only', 'normal', 'read'),
             'attempt_papers.change_identity': ('owner_only_attempt_paper_identity', 'control', 'replace_fields_audited')}
MODELS = {'attempt_papers.change_identity': PaperEdit}
