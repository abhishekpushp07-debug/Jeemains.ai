"""High chance questions (JEE Main): the owner's ~100 questions a subject on the most repeated concepts (plan.md part 10,
memory/APP_HIGH_CHANCE_HANDOFF_2026-11-29.md). The owner uploads a subject's PDFs through the unified importer (marked high_chance),
adds the ready questions to the subject's list, orders it, takes questions off it, gives each a chapter, tag and score from a tags
sheet, and opens the subject. Doors: GET /api/high-chance/bank, GET /api/high-chance/subjects/{S}/questions, POST /api/high-chance/papers.
A mock lives in tejas_choice_papers (test_kind high_chance) with its questions copied in at once: a question taken off the list stays
in every mock made from it. No rank, no leaderboard, no Dream College meter; its wrong questions go to Misfire like any paper's."""
import base64, copy, hashlib, hmac, io, math, random, re, time, uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile
from pydantic import Field
from pymongo import UpdateOne
from pymongo.errors import BulkWriteError, DuplicateKeyError
from starlette.concurrency import run_in_threadpool

from . import matched_rubric as R
from .auth import current, owner
from .canonical import database_now
from .choice import (rates, CEILING, EXAMS, KEY, MINUTES, SHORT, SUBJECTS, TOP, choosable, ist_day, listed, minutes_for, papers, picture_base, picture_bytes,
                     reserve, typed_words)
from .choice_shuffle import take
from .db import attempts, audit, db, now
from .live_series import IST
from .request_contracts import Payload

router = APIRouter(prefix='/api', tags=['High chance'])
settings = db.tejas_hc_settings
items = db.tejas_hc_items
undo_sheets = db.tejas_hc_sheet_undo   # the last applied tags sheet of each subject, for "Undo"
from .exam_profile import profile as _profile, mcq_only
EXAM, EXAM_KEY = _profile()['slug'], _profile()['key']   # the home exam (JeeLive: jee-main)
PER_SUBJECT = _profile()['hc_per_subject']   # NEET UG: 45 a subject; JeeLive: no per-subject cap
PAGE, MAX_PAGES, MAX_LIST, CUT, DAY, TTL = 50, 8, 2000, 180, 86400, 15
CODE = dict(_profile()['code'])
ITEM = re.compile(r'hc-(phy|chem|maths)-[0-9a-f]{12}')
_NAME = re.compile(r'(\d{1,2})-(\d{10})-([A-Za-z0-9_-]{22})')

NONE_ASKED = 'Kam se kam ek sawaal maango.'
TOO_MANY = f'Ek mock mein {TOP} se zyada sawaal nahi ho sakte.'
TOO_MANY_SUBJECT = f'Ek subject se {PER_SUBJECT} se zyada sawaal nahi ho sakte.'
SHUT = '{s} ke high chance sawaal abhi nahi khule hain.'
FEW = '{s} ke high chance sawaal itne nahi hain. Ginti kam karo.'
GONE = 'Chune hue sawaalon mein se kuch ab is list mein nahi hain. List dobara kholo.'
DAILY = 'Aaj bahut High chance mock ban gaye ({n}). Kal naya mock bana sakte ho.'
BAD_KEY = 'Mock ban nahi paaya. Dobara try karo.'
NO_EXAM = 'Is exam ke liye High chance abhi nahi hai.'
NO_LIST = 'Is subject ke high chance sawaal abhi nahi hain.'
STALE = 'Yeh page kisi aur ne abhi badla. Dobara kholiye.'
SAVED = 'Saved. The website follows within 15 seconds; the app within 2 to 4 minutes.'

_OWN, _APP = 'owner_only_high_chance_list_and_settings', 'signed_in_same_for_every_student_no_options_no_answers'
CONTRACTS = {'high_chance.bank': (_APP, 'normal', 'read'), 'high_chance.subject_questions': (_APP, 'normal', 'read'),
             'high_chance.picture': ('signed_link_listed_question_piece_only', 'batch', 'read'),
             'high_chance.make_paper': ('own_paper_only', 'control', 'request_key_same_paper'),
             'high_chance.owner_page': (_OWN, 'normal', 'read'), 'high_chance.owner_settings': (_OWN, 'control', 'revision_checked_update_audited'),
             'high_chance.add_upload': (_OWN, 'control', 'revision_checked_update_audited'), 'high_chance.order': (_OWN, 'control', 'revision_checked_update_audited'),
             'high_chance.add_test': (_OWN, 'control', 'revision_checked_update_audited'),
             'high_chance.remove': (_OWN, 'control', 'revision_checked_update_audited'), 'high_chance.tags_sheet': (_OWN, 'control', 'revision_checked_all_or_nothing'),
             'high_chance.undo_tags': (_OWN, 'control', 'revision_checked_update_audited')}


class PaperAsk(Payload):
    exam: str = Field(max_length=40)
    request_key: str = Field(min_length=1, max_length=200)
    mode: str = Field(max_length=20)
    counts: dict[Annotated[str, Field(max_length=20)], int | float | str | bool | None] | None = Field(default=None, max_length=6)
    subject: str | None = Field(default=None, max_length=40)
    question_ids: list[Annotated[str, Field(max_length=120)]] | None = Field(default=None, max_length=400)


class OpenSubjects(Payload):   # the home exam's subjects (a missing one stays closed)
    Physics: bool
    Chemistry: bool
    Mathematics: bool = False
    Botany: bool = False
    Zoology: bool = False


class SettingsSave(Payload):
    open: OpenSubjects
    daily_limit: int | None = Field(default=None, ge=-1000, le=1000)  # no longer used: High chance has no daily limit (owner, 30 Nov); an old client's value is ignored
    expected_revision: int = Field(ge=0, le=10**9)


class AddUpload(Payload):
    import_id: str = Field(min_length=6, max_length=80, pattern=r'^[A-Za-z0-9_-]+$')
    expected_revision: int = Field(ge=0, le=10**9)


class AddTest(Payload):
    set_id: str = Field(min_length=3, max_length=120, pattern=r'^[A-Za-z0-9_:.-]+$')
    expected_revision: int = Field(ge=0, le=10**9)


class ListOrder(Payload):
    ids: list[Annotated[str, Field(max_length=40)]] = Field(max_length=MAX_LIST)
    expected_revision: int = Field(ge=0, le=10**9)


class ItemRemove(Payload):
    removed: bool
    expected_revision: int = Field(ge=0, le=10**9)


class UndoAsk(Payload):
    expected_revision: int = Field(ge=0, le=10**9)

MODELS = {'high_chance.make_paper': PaperAsk, 'high_chance.undo_tags': UndoAsk, 'high_chance.owner_settings': SettingsSave, 'high_chance.add_upload': AddUpload, 'high_chance.add_test': AddTest,
          'high_chance.order': ListOrder, 'high_chance.remove': ItemRemove}

_cache, _views = {}, {}


def forget():
    _cache.clear(); _views.clear()


def shown_of(q):
    """(words, pictures) the list shows, or None. A typed PDF question (words and options read apart) shows its words."""
    if not choosable(q):
        return None
    if q.get('render_mode') == 'typed' and not q.get('c_refs'):
        words = typed_words(q.get('text'), cut_options=False)
        return (words, []) if words else None
    return listed(q)


async def state():
    """The owner's switches and each subject's count, the same for every student; kept for a few seconds."""
    hit = _cache.get('state')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    cfg = await settings.find_one({'_id': EXAM}) or {}
    counts = {r['_id']: r['n'] async for r in items.aggregate([{'$match': {'removed': {'$ne': True}}}, {'$group': {'_id': '$subject', 'n': {'$sum': 1}}}])}
    out = {'open': {s: (cfg.get('open') or {}).get(s) is True for s in SUBJECTS}, 'count': {s: min(MAX_LIST, counts.get(s, 0)) for s in SUBJECTS},
           'revision': cfg.get('revision', 0)}
    _cache['state'] = (time.monotonic() + TTL, out)
    return out


async def subject_view(subject):
    """The subject's list in the owner's order, as door 2 shows it (built once per revision)."""
    st = await state()
    key = (subject, st['revision'])
    hit = _views.get(key)
    if hit is not None:
        return hit
    rows = []
    async for it in items.find({'subject': subject, 'removed': {'$ne': True}}, {'_id': 0, 'id': 1, 'chapter': 1, 'question': 1}).sort([('position', 1), ('id', 1)]).limit(MAX_LIST):
        q = it['question']
        shown = shown_of(q) if q.get('type') == 'mcq' or not mcq_only() else None   # NEET: MCQ only
        if shown:
            rows.append({'id': it['id'], 'number': len(rows) + 1, 'type': q['type'], 'chapter': (it.get('chapter') or SHORT[subject])[:120],
                         'text': (shown[0] or '')[:3000], 'stems': shown[1]})
    view = {'items': rows, 'by_id': {r['id']: r for r in rows}}
    if len(_views) > 12:
        _views.clear()
    _views[key] = view
    return view


def item_id(subject, import_id, qid):
    return f"hc-{CODE[subject]}-{uuid.uuid5(uuid.NAMESPACE_URL, f'{import_id}:{qid}').hex[:12]}"


def token_of(hc_id):
    """The question's id in every mock made from the list (a UUID, like every question id)."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f'jeelive-high-chance-question:{hc_id}'))


async def levels_of(ids):
    """{list question: its level from the tags sheet} (taken-off ones too: a mock keeps the level of what it was copied from)."""
    ids = [i for i in dict.fromkeys(ids) if i]
    return {d['id']: d.get('level') async for d in items.find({'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'level': 1})} if ids else {}


# ------------------------------------------------------------------ door 1 and door 2

@router.get('/high-chance/bank')
async def bank(exam: str = Query(EXAM, max_length=40), u=Depends(current)):
    if exam != EXAM:
        raise HTTPException(404, NO_EXAM)
    st = await state()
    return {'subjects': {s: {'open': st['open'][s] and st['count'][s] > 0, 'count': st['count'][s]} for s in SUBJECTS},
            'max_questions': TOP, 'minutes_per_question': await rates()}


def _sig(hc_id, index, exp):
    from .media import _KEY
    raw = hmac.new(_KEY, f'high-chance-v1.{hc_id}.{index}.{exp}'.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(raw[:16]).decode().rstrip('=')


def links(row, exp):
    base, out = picture_base(), []
    for i, st in enumerate(row['stems']):
        link = {'url': f"{base}/api/media/high-chance/{row['id']}/{i}-{exp}-{_sig(row['id'], i, exp)}"}
        if isinstance(st.get('w'), (int, float)) and isinstance(st.get('h'), (int, float)) and st['w'] > 0 and st['h'] > 0:
            link.update(w=st['w'], h=st['h'])
        out.append(link)
    return out


@router.get('/high-chance/subjects/{subject}/questions')
async def subject_questions(subject: str, page: int = Query(1, ge=1, le=1000), u=Depends(current)):
    """A subject's questions without options, answers or solutions. A closed subject has no list (the owner still sees it)."""
    if subject not in SUBJECTS:
        raise HTTPException(404, NO_LIST)
    st = await state()
    if not st['open'][subject] and u.get('role') != 'owner':
        raise HTTPException(404, NO_LIST)
    rows = (await subject_view(subject))['items'][:MAX_PAGES * PAGE]
    pages = math.ceil(len(rows) / PAGE)
    if not rows or page > pages:
        raise HTTPException(404, NO_LIST)
    exp = (int(time.time() // DAY) + 2) * DAY
    return {'subject': subject, 'pages': pages, 'total': len(rows),
            'items': [{'id': r['id'], 'number': r['number'], 'type': r['type'], 'chapter': r['chapter'], 'text': r['text'], 'stem': links(r, exp)}
                      for r in rows[(page - 1) * PAGE:page * PAGE]]}


@router.get('/media/high-chance/{hc_id}/{name}')
async def picture(hc_id: str, name: str):
    """A listed question's own piece, public and cookie-free while its signed link lives (24 to 48 hours)."""
    m, t = _NAME.fullmatch(name), time.time()
    if not m or not ITEM.fullmatch(hc_id):
        raise HTTPException(404, 'Picture not found.')
    index, exp, sig = int(m[1]), int(m[2]), m[3]
    if not hmac.compare_digest(sig, _sig(hc_id, index, exp)) or not t < exp <= t + 3 * DAY:
        raise HTTPException(404, 'This picture link is not valid. Reload the list to get fresh links.')
    it = await items.find_one({'id': hc_id, 'removed': {'$ne': True}}, {'_id': 0, 'question': 1})
    shown = shown_of(it['question']) if it else None
    if not shown or index >= len(shown[1]):
        raise HTTPException(404, 'Picture not found.')
    from tejas_storage import StorageError
    from .canonical import CanonicalIntegrityError
    try:
        got = await picture_bytes(shown[1][index]['ref'])
    except StorageError:
        raise HTTPException(503, 'Is sawaal ki picture abhi load nahi hui. Dobara try karo.') from None
    except (ValueError, KeyError, CanonicalIntegrityError):
        raise HTTPException(404, 'Picture not found.') from None
    if not got:
        raise HTTPException(404, 'Picture not found.')
    age = max(60, min(DAY, int(exp - t)))
    kind = 'image/webp' if got[:4] == b'RIFF' else 'image/png'
    return Response(got, media_type=kind, headers={'Cache-Control': f'public, max-age={age}, s-maxage={age}, immutable',
                                                   'Access-Control-Allow-Origin': '*', 'Cross-Origin-Resource-Policy': 'cross-origin'})


# ------------------------------------------------------------------ door 3: make the mock

def asked_counts(raw):
    """One whole number a home-exam subject, from 0, summing 1 to TOP (JEE 75; NEET 180, at most 45 a subject), or the plain sentence of what is wrong."""
    if not isinstance(raw, dict) or set(raw) != set(SUBJECTS) or any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in raw.values()) or not sum(raw.values()):
        raise HTTPException(422, NONE_ASKED)
    if sum(raw.values()) > TOP:
        raise HTTPException(422, TOO_MANY)
    if PER_SUBJECT and max(raw.values()) > PER_SUBJECT:
        raise HTTPException(422, TOO_MANY_SUBJECT)
    return {s: raw[s] for s in SUBJECTS}


def cap_counts(raw):
    """What a request may hold at most: each subject up to PER_SUBJECT (when the exam has one), the paper up to TOP."""
    out, left = {}, TOP
    for s in SUBJECTS:
        out[s] = min(int(raw.get(s, 0)), PER_SUBJECT or TOP, left); left -= out[s]
    return out


async def seen_by(user_id):
    """{list question: when he last had it} over the High chance mocks he started (a mock made and never started does not count)."""
    mine = [p async for p in papers.find({'user_id': user_id, 'test_kind': 'high_chance'}, {'_id': 0, 'id': 1, 'items.hc_id': 1}).sort('created_at', -1).limit(200)]
    if not mine:
        return {}
    started = {r['_id']: r['at'] async for r in attempts.aggregate([
        {'$match': {'user_id': user_id, 'set_id': {'$in': [p['id'] for p in mine]}}}, {'$group': {'_id': '$set_id', 'at': {'$max': '$started_at'}}}])}
    out = {}
    for p in mine:
        at = started.get(p['id'])
        for i in (p.get('items') or []) if at is not None else []:
            out[i['hc_id']] = max(out.get(i['hc_id'], 0), at)
    return out


def copied(d, n):
    c = copy.deepcopy(d['question'])
    for k in ('ai_solution', 'scoring', 'bonus'):
        c.pop(k, None)
    c.update(id=token_of(d['id']), number=n, subject=d['subject'], section=d['subject'], topic=d.get('chapter') or SHORT[d['subject']],
             disposition='standard', source_hc_id=d['id'], source_number=d.get('source_number'), **({'hc_tag': d['tag']} if d.get('tag') else {}))
    return c


@router.post('/high-chance/papers')
async def make_paper(data: PaperAsk, u=Depends(current)):
    if data.exam not in EXAMS:
        raise HTTPException(422, NO_EXAM)
    if not KEY.fullmatch(data.request_key):
        raise HTTPException(422, BAD_KEY)
    pid = paper_id(u, data.request_key)
    if await papers.find_one({'id': pid, 'user_id': u['id']}, {'_id': 0, 'id': 1}):
        return {'set_id': pid}
    st, rng = await state(), random.SystemRandom()
    if data.mode == 'random':
        counts = asked_counts(data.counts)
        for s in SUBJECTS:
            if counts[s] and not st['open'][s]:
                raise HTTPException(422, SHUT.format(s=SHORT[s]))
        seen, chosen = await seen_by(u['id']), []
        for s in SUBJECTS:
            if counts[s]:
                ids = [r['id'] for r in (await subject_view(s))['items']]
                if counts[s] > len(ids):
                    raise HTTPException(422, FEW.format(s=SHORT[s]))
                chosen += take(ids, counts[s], seen, rng)
    elif data.mode == 'pick':
        ids = data.question_ids or []
        if data.subject not in SUBJECTS or not ids:
            raise HTTPException(422, GONE)
        if len(ids) > TOP:
            raise HTTPException(422, TOO_MANY)
        if PER_SUBJECT and len(ids) > PER_SUBJECT:
            raise HTTPException(422, TOO_MANY_SUBJECT)
        if not st['open'][data.subject]:
            raise HTTPException(422, SHUT.format(s=SHORT[data.subject]))
        have = (await subject_view(data.subject))['by_id']
        if len(set(ids)) != len(ids) or any(i not in have for i in ids):
            raise HTTPException(422, GONE)
        chosen = list(ids)
    else:
        raise HTTPException(422, NONE_ASKED)
    return await store(u, data.exam, data.request_key, data.mode, chosen)


def paper_id(u, request_key):
    """The mock's id: one request key, one mock, whichever way it was asked."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"jeelive-high-chance:{u['id']}:{request_key}"))


async def store(u, exam, request_key, mode, chosen, extra=None, label=None):
    """Saves the mock of these list questions (door 3 and chapter-wise): same time rule, same daily safety limit, same copy."""
    pid = paper_id(u, request_key)
    docs = {d['id']: d async for d in items.find({'id': {'$in': chosen}, 'removed': {'$ne': True}}, {'_id': 0})}
    if len(docs) != len(chosen):
        raise HTTPException(422, GONE)
    if mcq_only() and any(d['question']['type'] != 'mcq' for d in docs.values()):
        raise HTTPException(422, 'NEET UG is MCQ only: a numerical question cannot be in this mock.')
    rows = sorted(docs.values(), key=lambda d: (SUBJECTS.index(d['subject']), 0 if d['question']['type'] == 'mcq' else 1, d.get('position', 0), d['id']))
    counts = {s: sum(d['subject'] == s for d in rows) for s in SUBJECTS}
    t = await database_now()
    if not await reserve(u['id'], ist_day(t), request_key, CEILING, scope=':hc'):
        raise HTTPException(429, DAILY.format(n=CEILING))
    from .content import valid_rules
    count, d0, one = len(rows), datetime.fromtimestamp(t, IST), [s for s in SUBJECTS if counts[s]]
    word = f'{label} · ' if label else ''
    title = f"High chance · {SHORT[one[0]]} · {word}{count} Q · {d0.day} {d0:%b}" if len(one) == 1 else f'High chance · {word}{count} Q · {d0.day} {d0:%b}'
    doc = {'_id': pid, 'id': pid, 'user_id': u['id'], 'exam': EXAMS[exam], 'exam_slug': exam, 'mode': mode, 'request_key': request_key,
           'title': title, 'rules': valid_rules({'minutes': min(CUT, minutes_for(counts, await rates())), 'correct': 4, 'wrong': -1, 'skipped': 0}),
           'count': count, 'maximum': count * 4, 'counts': counts, 'types': {k: sum(d['question']['type'] == k for d in rows) for k in ('mcq', 'integer')},
           'items': [{'token': token_of(d['id']), 'hc_id': d['id'], 'subject': d['subject'], 'type': d['question']['type']} for d in rows],
           'questions': [copied(d, n) for n, d in enumerate(rows, 1)], 'rights_report': True, 'test_kind': 'high_chance',
           'version': 1, 'revision': 1, 'day': ist_day(t), 'created_at': t, **(extra or {})}
    try:
        await papers.insert_one(doc)
    except DuplicateKeyError:
        pass
    except Exception:
        # the mock was not saved: today's slot goes back, so a retry with the same key is counted once
        await db.tejas_choice_days.update_one({'_id': f"{u['id']}:{doc['day']}:hc", 'keys': request_key}, {'$inc': {'count': -1}, '$pull': {'keys': request_key}})
        raise
    return {'set_id': pid}


# ------------------------------------------------------------------ Super Admin › High chance

def _exam(exam):
    if exam != EXAM:
        raise HTTPException(404, NO_EXAM)


def _subject(subject):
    if subject not in SUBJECTS:
        raise HTTPException(404, f"Subject {', '.join(SUBJECTS[:-1])} ya {SUBJECTS[-1]} hi ho sakta hai.")


async def claim(expected, u, change=None):
    """One write of the owner's page, checked against the revision he read; the doors' lists are built again."""
    cur = await settings.find_one({'_id': EXAM}, {'revision': 1})
    if (cur or {}).get('revision', 0) != expected:
        raise HTTPException(409, STALE)
    who = (u.get('name') or u.get('email') or 'Owner')[:80]
    try:
        done = await settings.update_one({'_id': EXAM, 'revision': expected} if cur and 'revision' in cur else {'_id': EXAM, 'revision': {'$exists': False}},
                                         {'$set': {**(change or {}), 'updated_at': now(), 'updated_by': u['id'], 'updated_by_name': who}, '$inc': {'revision': 1}},
                                         upsert=not cur)
    except DuplicateKeyError:
        raise HTTPException(409, STALE) from None
    if not (done.modified_count or done.upserted_id):
        raise HTTPException(409, STALE)
    forget()


async def uploads_of(subject):
    out = []
    async for r in db.tejas_imports.find({'high_chance': subject, 'hc_removed': {'$exists': False}}, {'_id': 0, 'id': 1, 'title': 1, 'status': 1, 'message': 1, 'issues': 1, 'questions.id': 1,
                                                                    'created_at': 1, 'lease_until': 1}).sort('created_at', -1).limit(20):
        status = 'interrupted' if r['status'] == 'organising' and r.get('lease_until', 0) < now() else r['status']
        out.append({'id': r['id'], 'title': r.get('title', ''), 'status': status, 'message': (r.get('message') or '')[:300], 'issues': len(r.get('issues') or []),
                    'count': len(r.get('questions') or []), 'added': await items.count_documents({'import_id': r['id']}), 'created_at': r.get('created_at')})
    return out


OWN = {'exam': EXAM_KEY, 'is_deleted': {'$ne': True}, 'status': {'$nin': ['withdrawn', 'deleted']}, 'archived': {'$ne': True}}


async def gone_books(subject):
    """This subject's High Chance PDFs taken off: a test one of them made at the last moment never lists or joins."""
    return await db.tejas_books.distinct('_id', {'payload.destination.high_chance': subject, 'removed': True})


async def machine_tests_of(subject):
    """Private tests the main upload machine made from this subject's own High Chance PDFs. No other test (AITS, mocks) is offered here."""
    rows = db.tejas_sets.aggregate([{'$match': {**OWN, 'high_chance_upload': subject, 'book_import_id': {'$nin': await gone_books(subject)}}}, {'$sort': {'created_at': -1}}, {'$limit': 60},
                              {'$project': {'_id': 0, 'id': 1, 'title': 1, 'book_series_title': 1, 'status': 1, 'created_at': 1, 'count': {'$size': {'$filter': {
                                  'input': '$questions', 'cond': {'$eq': ['$$this.subject', subject]}}}}}}])
    return [{**r, 'title': (r.get('title') or '')[:120], 'book_series_title': (r.get('book_series_title') or '')[:120],
             'added': await items.count_documents({'import_id': r['id'], 'subject': subject})} async for r in rows]


async def machine_books_of(subject):
    """This subject's own PDFs in the main upload machine: how far each has got, and which of its tests wait for a fix."""
    out = []
    async for b in db.tejas_books.find({'payload.destination.high_chance': subject, 'removed': False, 'archived': {'$ne': True}},
                                       {'state': 1, 'revision': 1, 'created_at': 1, 'payload.title': 1, 'payload.message': 1, 'payload.read_pages': 1,
                                        'payload.pages': 1, 'payload.chapters': 1, 'payload.hc_whole': 1, 'payload.hc_read': 1, 'payload.hc_result': 1,
                                        'payload.hc_reader': 1, 'payload.hc_card': 1}).sort('created_at', -1).limit(20):
        ms = await db.tejas_book_mocks.find({'book_id': b['_id'], 'archived': {'$ne': True}},
                                            {'label': 1, 'chapter.title': 1, 'state': 1, 'issues': 1, 'generation': 1, 'published_generation': 1}).sort('order', 1).to_list(1000)
        p = b.get('payload') or {}
        held = [{'id': m['_id'], 'name': ((m.get('chapter') or {}).get('title') or m.get('label') or '')[:120], 'issues': len(m.get('issues') or [])}
                for m in ms if m.get('state') == 'held']
        out.append({'id': b['_id'], 'title': (p.get('title') or '')[:120], 'state': b.get('state'), 'revision': b.get('revision', 0),
                    'message': (p.get('message') or '')[:300], 'read_pages': p.get('read_pages') or 0, 'pages': p.get('pages') or 0,
                    'chapters': bool(p.get('chapters')), 'tests': len(ms), 'made': sum(m.get('state') in ('published', 'scheduled') for m in ms),
                    'ready': sum(m.get('state') == 'ready' and not m.get('issues') and m.get('published_generation') != m.get('generation') for m in ms),
                    'held': len(held), 'fix': held[:20], **(await whole_of(b['_id'], p) if p.get('hc_whole') else {})})
    return out


async def whole_of(id, p):
    """A "poori" PDF read by AI (Phase 5A): pages read, what it gave, and its first questions to fix with their reason."""
    r = p.get('hc_result') or {}
    from .hc_fix import fixable
    fix = [{'id': h['_id'], 'subject': h['subject'], 'page': h['page'], 'number': h['number'], 'why': h['why'], 'text': h.get('text', '')[:160],
            'type': h.get('type'), 'chapter': h.get('chapter') or '', 'fixable': fixable(h), **({'label': h['label']} if h.get('label') else {})}
           async for h in db.tejas_hc_held.find({'book_id': id, 'fixed_at': {'$exists': False}}, {'_id': 1, 'subject': 1, 'page': 1, 'number': 1, 'why': 1, 'text': 1,
                                                                                                'type': 1, 'chapter': 1, 'boxes': 1, 'label': 1})
           .sort([('page', 1), ('number', 1)]).limit(50)]
    open_n = await db.tejas_hc_held.count_documents({'book_id': id, 'fixed_at': {'$exists': False}})
    return {'whole': True, 'read_pages': p.get('hc_read') or 0, 'added': r.get('added', 0), 'found': r.get('questions', 0), 'held': open_n,
            'unread': r.get('unread_pages', 0), 'whole_fix': fix, 'reader': p.get('hc_reader') or 'ai', 'card': p.get('hc_card')}


async def owner_items(subject):
    rows, n = [], 0
    async for it in items.find({'subject': subject}, {'_id': 0, 'question.ai_solution': 0}).sort([('removed', 1), ('position', 1), ('id', 1)]).limit(MAX_LIST + 500):
        q, active = it['question'], not it.get('removed')
        n += active
        shown = shown_of(q)
        rows.append({'id': it['id'], 'number': n if active else None, 'removed': not active, 'with_pdf': bool(it.get('removed_with')), 'chapter': it.get('chapter') or '', 'tag': it.get('tag') or '',
                     'score': it.get('score'), 'level': it.get('level'), 'type': q.get('type'), 'answer': str(q.get('answer') or '')[:40],
                     'text': ((shown or ('',))[0] or '')[:220], 'pictures': len(shown[1]) if shown else 0,
                     'source': f"{it.get('import_title') or 'Upload'} · Q{it.get('source_number')}"})
    return rows


async def stats():
    today = ist_day(await database_now())
    base = {'exam_slug': EXAM, 'test_kind': 'high_chance'}
    makers = await papers.aggregate([{'$match': base}, {'$group': {'_id': '$user_id'}}, {'$count': 'n'}]).to_list(1)
    return {'today': await papers.count_documents({**base, 'day': today}), 'total': await papers.count_documents(base), 'makers': (makers or [{}])[0].get('n', 0)}


async def page():
    from .hc_pdf import removed_of
    from .hc_fix import units
    from .hc_switch import ai_pages_view, state_of
    from .levels import state as level_state
    cfg = await settings.find_one({'_id': EXAM}) or {}
    st, lv = await state(), await level_state()
    return {'exam': EXAM_KEY, 'revision': cfg.get('revision', 0), 'chapterwise': state_of(cfg), 'ai_pages': await ai_pages_view(),
            'units': {s: units(s) for s in SUBJECTS},
            'updated_at': cfg.get('updated_at'), 'updated_by': cfg.get('updated_by_name') or '', 'levels_on': bool(lv.get('high_chance')),
            'max_questions': TOP, 'minutes_per_question': await rates(), 'stats': await stats(),
            'tags_undo': {d['_id']: {'rows': len(d['rows']), 'file': d.get('file', ''), 'at': d['at']} async for d in undo_sheets.find({}, {'rows.id': 1, 'file': 1, 'at': 1})},
            'subjects': [{'name': s, 'short': SHORT[s], 'open': st['open'][s], 'count': st['count'][s], 'uploads': await uploads_of(s), 'books': await machine_books_of(s), 'tests': await machine_tests_of(s), 'items': await owner_items(s), 'removed_pdfs': await removed_of(s)}
                         for s in SUBJECTS]}


@router.get('/admin/high-chance/{exam}')
async def owner_page(exam: str, u=Depends(owner)):
    _exam(exam)
    forget()
    return await page()


@router.put('/admin/high-chance/{exam}/settings')
async def owner_settings(exam: str, body: SettingsSave, u=Depends(owner)):
    """Each subject's "open" switch (Off as it starts). No daily limit (owner, 30 Nov)."""
    _exam(exam)
    forget()
    if not set(SUBJECTS) <= body.open.model_fields_set:
        raise HTTPException(422, 'Har subject ka switch bhejiye.')   # the home exam's subjects are all required (others default closed)
    st, opened = await state(), {s: v for s, v in body.open.model_dump().items() if s in SUBJECTS}
    for s in SUBJECTS:
        if opened[s] and not st['count'][s]:
            raise HTTPException(409, f'{SHORT[s]} ki list khaali hai. Pehle sawaal jodiye, phir kholiye.')
    await claim(body.expected_revision, u, {'open': opened})
    await audit(u['id'], 'High chance settings saved', 'high-chance:' + EXAM,
                ', '.join(f'{s}={"open" if opened[s] else "closed"}' for s in SUBJECTS))
    return {'message': SAVED, **(await page())}


@router.post('/admin/high-chance/{exam}/{subject}/add')
async def add_upload(exam: str, subject: str, body: AddUpload, u=Depends(owner)):
    """A ready upload's questions join the end of the subject's list, once each (pressing again adds nothing twice)."""
    _exam(exam); _subject(subject)
    r = await db.tejas_imports.find_one({'id': body.import_id, 'high_chance': subject}, {'_id': 0})
    if not r:
        raise HTTPException(404, 'Yeh upload is subject ki nahi hai.')
    if r.get('hc_removed'):
        raise HTTPException(409, 'Yeh upload hataaya gaya hai. "Hataaye hue" mein "Wapas lao" dabaiye.')
    if r['status'] != 'ready' or r.get('issues'):
        raise HTTPException(409, 'Yeh upload abhi taiyaar nahi hai. Galtiyan theek karke PDF dobara upload kijiye.')
    return await _join(subject, r['id'], r.get('title'), r.get('questions') or [], body.expected_revision, u, 'upload')


@router.post('/admin/high-chance/{exam}/{subject}/add-test')
async def add_test(exam: str, subject: str, body: AddTest, u=Depends(owner)):
    """A private test made from this subject's own High Chance PDF: its questions of this subject join the list, once each."""
    _exam(exam); _subject(subject)
    t = await db.tejas_sets.find_one({**OWN, 'high_chance_upload': subject, 'id': body.set_id, 'book_import_id': {'$nin': await gone_books(subject)}}, {'_id': 0, 'id': 1, 'title': 1, 'questions': 1, 'chapter_title': 1})
    if not t:
        raise HTTPException(404, f'Yeh test {SHORT[subject]} ke High Chance upload ka nahi hai.')
    mine = [q for q in t.get('questions') or [] if q.get('subject') == subject]
    if not mine:
        raise HTTPException(409, f'Is test mein {SHORT[subject]} ke sawaal nahi hain.')
    return await _join(subject, t['id'], t.get('title'), mine, body.expected_revision, u, 'machine test', t.get('chapter_title'))


async def _join(subject, src, title, questions, expected, u, what, chapter=''):
    have = await items.count_documents({'subject': subject, 'removed': {'$ne': True}})
    last = await items.find_one({'subject': subject}, {'_id': 0, 'position': 1}, sort=[('position', -1)])
    pos, new, skipped, t = (last or {}).get('position', 0), [], 0, now()
    known = {d['_id'] async for d in items.find({'import_id': src}, {'_id': 1})}
    for q in questions:
        iid = item_id(subject, src, q['id'])
        if iid in known:
            continue
        if not shown_of(q):
            skipped += 1
            continue
        pos += 1
        new.append({'_id': iid, 'id': iid, 'subject': subject, 'import_id': src, 'import_title': (title or '')[:120], 'source_number': q.get('number'),
                    'position': pos, 'removed': False, 'chapter': str(q.get('topic') or chapter or '')[:120], 'tag': '', 'score': None, 'level': None,
                    'question': {**q, 'subject': subject, 'section': subject}, 'added_at': t, 'added_by': u['id']})
    if have + len(new) > MAX_LIST:
        raise HTTPException(422, f'Ek subject ki list mein {MAX_LIST} se zyada sawaal nahi ho sakte.')
    await claim(expected, u)
    if new:
        try:
            await items.insert_many(new, ordered=False)
        except BulkWriteError:
            pass  # a second press at the same moment: each question is still there once
    await audit(u['id'], f'High chance list: {what} added', f'high-chance:{subject}', f'{src}: {len(new)} added, {skipped} without words or picture')
    note = f' {skipped} sawaal nahi jude: unke shabd ya picture nahi mili.' if skipped else ''
    return {'message': f'{len(new)} sawaal {SHORT[subject]} ki list mein jude.{note}', **(await page())}


@router.put('/admin/high-chance/{exam}/{subject}/order')
async def order(exam: str, subject: str, body: ListOrder, u=Depends(owner)):
    """The list's order (the order students see), all of it at once."""
    _exam(exam); _subject(subject)
    active = [d['id'] async for d in items.find({'subject': subject, 'removed': {'$ne': True}}, {'_id': 0, 'id': 1})]
    if len(set(body.ids)) != len(body.ids) or sorted(active) != sorted(body.ids):
        raise HTTPException(409, 'List abhi badli hai. Dobara kholiye.')
    await claim(body.expected_revision, u)
    if body.ids:
        await items.bulk_write([UpdateOne({'_id': i}, {'$set': {'position': n}}) for n, i in enumerate(body.ids, 1)], ordered=False)
    await audit(u['id'], 'High chance list: order', f'high-chance:{subject}', f'{len(body.ids)} questions')
    return await page()


@router.post('/admin/high-chance/{exam}/items/{hc_id}/remove')
async def remove(exam: str, hc_id: str, body: ItemRemove, u=Depends(owner)):
    """Off the list (or back at its end). A mock already made keeps it; a new one never gets it."""
    _exam(exam)
    it = await items.find_one({'_id': hc_id}, {'_id': 0, 'subject': 1, 'removed': 1, 'removed_with': 1}) if ITEM.fullmatch(hc_id) else None
    if not it:
        raise HTTPException(404, 'Yeh sawaal list mein nahi hai.')
    if it.get('removed_with') and not body.removed:
        raise HTTPException(409, 'Yeh sawaal apni PDF ke saath hata hai. "Hataaye hue" mein us PDF par "Wapas lao" dabaiye.')
    if bool(it.get('removed')) == body.removed:
        return await page()
    change = {'removed': body.removed, 'removed_at' if body.removed else 'restored_at': now()}
    if not body.removed:
        if await items.count_documents({'subject': it['subject'], 'removed': {'$ne': True}}) >= MAX_LIST:
            raise HTTPException(422, f'Ek subject ki list mein {MAX_LIST} se zyada sawaal nahi ho sakte.')
        last = await items.find_one({'subject': it['subject'], 'removed': {'$ne': True}}, {'_id': 0, 'position': 1}, sort=[('position', -1)])
        change['position'] = (last or {}).get('position', 0) + 1
    await claim(body.expected_revision, u)
    await items.update_one({'_id': hc_id}, {'$set': change})
    await audit(u['id'], 'High chance list: ' + ('taken off' if body.removed else 'put back'), hc_id, 'A mock already made keeps its questions.')
    return await page()


HEADS = {'id': 'id', 'question id': 'id', 'question_id': 'id', 'number': 'number', 'q': 'number', 'q no': 'number', 'question no': 'number', 'no': 'number',
         'chapter': 'chapter', 'chapter name': 'chapter', 'chapter_name': 'chapter', 'tag': 'tag', 'score': 'score', 'difficulty': 'score'}


def read_sheet(raw):
    from openpyxl import load_workbook
    wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    try:
        rows = []
        for n, row in enumerate(wb.worksheets[0].iter_rows(values_only=True), 1):
            if n > MAX_LIST + 1:
                raise ValueError(f'Sheet mein {MAX_LIST} se zyada rows hain.')
            rows.append(list(row[:12]))
        return rows
    finally:
        wb.close()


def whole(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, str) and re.fullmatch(r'\s*\d{1,5}\s*', v):
        v = int(v)
    return v if isinstance(v, int) and not isinstance(v, bool) else None


def sheet_rows(rows, by_id, by_number):
    """[(item id, chapter, tag, score)] for every filled row, or the owner's list of what is wrong (then nothing is applied)."""
    if not rows:
        raise ValueError('Sheet khaali hai.')
    head = {}
    for i, h in enumerate(rows[0]):
        key = HEADS.get(re.sub(r'\s+', ' ', str(h or '')).strip().lower())
        if key and key not in head:
            head[key] = i
    if not ({'id', 'number'} & set(head)) or not {'chapter', 'score'} <= set(head):
        raise ValueError('Pehli row mein yeh columns chahiye: "number" (ya "id"), "chapter", "tag", "score".')
    out, bad, done = [], [], set()
    cell = lambda row, k: row[head[k]] if k in head and head[k] < len(row) else None  # noqa: E731
    for n, row in enumerate(rows[1:], 2):
        if all(v is None or str(v).strip() == '' for v in row):
            continue
        ident, number = str(cell(row, 'id') or '').strip(), whole(cell(row, 'number'))
        hc = by_id.get(ident) if ident else by_number.get(number)
        chapter, tag, raw = str(cell(row, 'chapter') or '').strip(), str(cell(row, 'tag') or '').strip(), cell(row, 'score')
        score = R.score(raw)
        if not hc:
            bad.append(f'row {n}: yeh sawaal list mein nahi mila')
        elif hc in done:
            bad.append(f'row {n}: yeh sawaal sheet mein do baar hai')
        elif not chapter or len(chapter) > 120:
            bad.append(f'row {n}: chapter ka naam chahiye (120 akshar tak)')
        elif len(tag) > 120:
            bad.append(f'row {n}: tag 120 akshar tak')
        elif score is None and raw is not None and str(raw).strip() != '':
            bad.append(f'row {n}: score 0 se 100 ke beech poora ank')
        else:
            done.add(hc)
            out.append((hc, chapter, tag, score))
    if bad:
        raise ValueError('Sheet nahi lagi, kuch nahi badla. ' + '; '.join(bad[:8]) + (f' (aur {len(bad) - 8})' if len(bad) > 8 else '') + '.')
    if not out:
        raise ValueError('Sheet mein koi bhari row nahi hai.')
    return out


@router.post('/admin/high-chance/{exam}/{subject}/tags')
async def tags_sheet(exam: str, subject: str, revision: int = Query(..., ge=0, le=10**9), dry: bool = Query(False), file: UploadFile = File(...), u=Depends(owner)):
    """The subject's tags sheet (number or id, chapter, tag, score 0-100 -> its level). All rows or none; a row left out keeps what it had.
    dry=true reads and checks it and says what would change, writing nothing (the owner then presses "Lagao")."""
    _exam(exam); _subject(subject)
    from .hc_sheet import prepare, remember, said, settle
    raw = await file.read(5 * 1024 * 1024 + 1)
    if len(raw) > 5 * 1024 * 1024 or not (file.filename or '').lower().endswith('.xlsx') or not raw.startswith(b'PK'):
        raise HTTPException(422, '5 MB tak ki .xlsx sheet chuniye.')
    active = [d['id'] async for d in items.find({'subject': subject, 'removed': {'$ne': True}}, {'_id': 0, 'id': 1}).sort([('position', 1), ('id', 1)])]
    try:
        got = await run_in_threadpool(read_sheet, raw)
    except ValueError as exc:
        raise HTTPException(422, str(exc)[:900]) from None
    except Exception:  # noqa: BLE001  a damaged workbook
        raise HTTPException(422, 'Yeh .xlsx sheet khul nahi payi. Excel mein dobara save karke bhejiye.') from None
    got, notes = await prepare(subject, got, active)   # rows of questions since taken off, and empty rows, left out; moved numbers warned
    try:
        rows = sheet_rows(got, {i: i for i in active}, {n: i for n, i in enumerate(active, 1)})
    except ValueError as exc:
        raise HTTPException(422, (str(exc) + said(notes))[:900]) from None
    rows, have = await settle(rows)   # a chapter sent back as the download showed it keeps what is stored
    if dry:
        changed = sum((have[hc].get('chapter'), have[hc].get('tag') or '', have[hc].get('score')) != (chapter, tag, score) for hc, chapter, tag, score in rows)
        levels = {k: sum((R.level(r[3]) or 'none') == k for r in rows) for k in ('easy', 'medium', 'hard', 'extremely_hard', 'none')}
        return {'dry_run': True, 'rows': len(rows), 'changed': changed, 'levels': levels, 'warning': notes['warning'], 'left_out': {'gone': notes['gone'], 'empty': notes['empty']},
                'message': f'Dry run theek: {len(rows)} rows sahi hain, {changed} sawaal badlenge. Abhi kuch nahi badla; lagane ke liye "Lagao" dabaiye.' + said(notes)}
    await claim(revision, u)
    before = [{'id': hc, **{k: have[hc].get(k) for k in ('chapter', 'tag', 'score')}} for hc, *_ in rows]   # for "Undo" (the last sheet of the subject)
    await undo_sheets.replace_one({'_id': subject}, {'_id': subject, 'rows': before, 'file': (file.filename or '')[:120], 'at': now(), 'by': u['id']}, upsert=True)
    await items.bulk_write([UpdateOne({'_id': hc}, {'$set': {'chapter': chapter, 'tag': tag, 'score': score, 'level': R.level(score)}}) for hc, chapter, tag, score in rows],
                           ordered=False)
    await remember(subject, active, u)
    await audit(u['id'], 'High chance tags sheet', f'high-chance:{subject}', f'{len(rows)} rows ({file.filename})'[:300])
    return {'message': f'{len(rows)} sawaal ke chapter, tag aur score lag gaye.' + said(notes), **(await page())}




@router.post('/admin/high-chance/{exam}/{subject}/tags/undo')
async def undo_tags(exam: str, subject: str, body: UndoAsk, u=Depends(owner)):
    """Undo the subject's last applied tags sheet: each of its questions gets back the chapter, tag and score it had before (once)."""
    _exam(exam); _subject(subject)
    last = await undo_sheets.find_one({'_id': subject})
    if not last:
        raise HTTPException(409, 'Is subject ki koi lagi hui sheet wapas lene ko nahi hai.')
    await claim(body.expected_revision, u)
    await items.bulk_write([UpdateOne({'_id': r['id']}, {'$set': {'chapter': r.get('chapter'), 'tag': r.get('tag'), 'score': r.get('score'), 'level': R.level(r.get('score'))}})
                            for r in last['rows']], ordered=False)
    await undo_sheets.delete_one({'_id': subject, 'at': last['at']})
    await audit(u['id'], 'High chance tags sheet undone', f'high-chance:{subject}', f"{len(last['rows'])} rows ({last.get('file', '')})"[:300])
    return {'message': f"Pichhli sheet wapas: {len(last['rows'])} sawaal pehle jaise.", **(await page())}


async def level_row(cfg):
    """The row of Level aur Tags: how many questions of the lists have a level from the tags sheet."""
    n = {r['_id']: r['n'] async for r in items.aggregate([{'$match': {'removed': {'$ne': True}}}, {'$group': {'_id': {'$ne': ['$level', None]}, 'n': {'$sum': 1}}}])}
    card, medium = n.get(True, 0), n.get(False, 0)
    return {'key': 'high_chance', 'name': 'High chance', 'source': 'Apni tags sheet ke score se', 'switch': True, 'on': bool(cfg.get('high_chance')),
            'at': cfg.get('high_chance_at'), 'by': cfg.get('high_chance_by_name') or '', 'questions': card + medium, 'card': card, 'medium': medium,
            'reasons': [{'code': 'no_score', 'say': 'Score nahi diya', 'n': medium}] if medium else []}


async def unscored():
    """The owner's list for Level aur Tags: list questions that show "Medium" because the tags sheet gave them no score."""
    out, number = [], {}
    async for it in items.find({'removed': {'$ne': True}}, {'_id': 0, 'id': 1, 'subject': 1, 'level': 1, 'chapter': 1}).sort([('subject', 1), ('position', 1), ('id', 1)]):
        number[it['subject']] = number.get(it['subject'], 0) + 1
        if not it.get('level'):
            out.append({'address': it['id'], 'where': f"High chance · {SHORT[it['subject']]} · Q{number[it['subject']]}{' · ' + it['chapter'] if it.get('chapter') else ''}"[:160],
                        'subject': it['subject'], 'code': 'no_score', 'say': 'Is sawaal ka score tags sheet mein nahi hai.'})
    return out
