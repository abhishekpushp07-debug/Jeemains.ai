"""Matched Phase 3 · NEET UG and BITSAT: each exam has its own pack (tejas/exam_packs/<id>.json: subjects, question types, shifts, sections,
chapter list, level rules) and its own database of cards. JEE Main keeps its cards in tejas_yaad_cards (nothing here writes there); every
other exam's cards live in tejas_exam_cards, one exam per card, so a question of one exam is never compared with another exam's. Its cards
come from that exam's published website tests (no AI, no money); their reading waits ("waiting") until that exam's reader is switched on."""
import asyncio
import hashlib
import json
import re

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pymongo import UpdateOne

from . import exam_pack as EP
from . import yaad_cards as Y
from . import yaad_sync as YS
from .auth import owner
from .db import audit, db, now

router = APIRouter(prefix='/api/admin/matched', tags=['Matched exams'])
JEE = 'jee-main'
cards = db.tejas_exam_cards
SETTINGS = db.tejas_exam_settings
SITE_NAMES = {JEE: ('JEE Main',), 'neet-ug': ('NEET', 'NEET UG', 'NEET-UG'), 'bitsat': ('BITSAT',)}   # how the website's tests name the exam
EXAM = r'^[a-z0-9][a-z0-9-]{1,39}$'
CONTRACTS = {'exam_cards.exams_view': ('owner_only_matched_yaad', 'normal', 'read'),
             'exam_cards.exam_cards_list': ('owner_only_matched_yaad', 'normal', 'read'),
             'exam_cards.exam_build': ('owner_only_matched_yaad', 'control', 'rebuild_cards_never_delete_audited')}
MODELS = {}
PAGE = 25
_lock = asyncio.Lock()


def card_id(exam, q, subject):
    """The same "Y" + 20 hex shape as a JEE card; the exam is part of the identity, so two exams never share a card."""
    raw = json.dumps([exam, Y.yaad_id(q, subject)])
    return 'Y' + hashlib.sha256(raw.encode()).hexdigest()[:20]


def _site_query(exam, archived=False):
    """The exam's published website tests (its mocks and PYQs by kind; its chapter books, whose tests may carry no kind)."""
    return {'exam': {'$in': list(SITE_NAMES.get(exam, ()))}, 'status': 'published', 'archived': True if archived else {'$ne': True},
            '$or': [{'test_kind': {'$in': list(YS.SET_KINDS)}}, {'test_kind': {'$exists': False}, 'chapter_book_id': {'$exists': True}}]}


async def gather(pack):
    """{card id: card fields} of the exam's questions students can see now (the JEE rules: no TEST, no memory paper, no dropped question),
    and the questions left out because the pack has no such subject or question type (each counted once)."""
    got, skipped = {}, {'subject': set(), 'type': set()}
    sections = set(pack.sections.values())
    async for s in db.tejas_sets.find(_site_query(pack.id), {**YS.SET_FIELDS, 'chapter_book_id': 1}):
        title = s.get('display_title') or s.get('title') or ''
        section = YS.SET_KINDS.get(s.get('test_kind')) or 'Chapter-wise'
        if YS.hidden(title) or s.get('attempt_origin') == 'memory' or section not in sections:
            continue
        seen = s.get('published_at') or s.get('start_at') or s.get('created_at')
        for x in s.get('questions') or []:
            if x.get('disposition') == 'dropped':
                continue
            if x.get('subject') not in pack.subjects or x.get('type') not in pack.formats:
                skipped['subject' if x.get('subject') not in pack.subjects else 'type'].add(Y.yaad_id(x, x.get('subject') or ''))
                continue
            cid, loc = card_id(pack.id, x, x['subject']), Y.location(section, s['id'], title, x.get('number'), x['id'], seen)
            content, locs = got.setdefault(cid, (Y.card_of(x, x['subject'], loc), []))
            if not any(v['set_id'] == loc['set_id'] and v['question_id'] == loc['question_id'] for v in locs):
                locs.append(loc)
    return Y.merge(got), {k: len(v) for k, v in skipped.items()}


async def build(exam):
    """"Card banao" for one exam other than JEE Main: its cards brought up to date. A card whose places have all gone keeps (no places),
    nothing is ever deleted, every reading kept. Returns the exam's overview row."""
    pack = EP.load(exam)
    if exam == JEE:
        raise ValueError('JEE Main ke card Matched › Yaad mein bante hain.')
    async with _lock:
        merged, skipped = await gather(pack)
        merged = await YS.joined(merged)   # the owner's "Ek sawaal, do bhasha" joins hold here too
        t = now()
        have = {c['_id'] async for c in cards.find({'exam': exam}, {'_id': 1})}
        ops = []
        for cid, c in merged.items():
            content = {k: c[k] for k in ('subject', 'type', 'text', 'options', 'answer', 'pictures', 'words', 'numbers', 'home')}
            ops.append(UpdateOne({'_id': cid}, {'$set': {'exam': exam, 'pack': pack.version, 'locations': c['locations'], 'sections': c['sections'],
                                                         'visible_from': c['visible_from'], 'order': c['order'], 'chapter': c['chapter'], 'gone': False,
                                                         'updated_at': t},
                                                '$setOnInsert': {**content, 'read': {'state': 'waiting'}, 'created_at': t}}, upsert=True))
        gone = [k for k in have if k not in merged]
        if gone:
            await cards.update_many({'_id': {'$in': gone}, 'exam': exam}, {'$set': {'locations': [], 'sections': [], 'gone': True, 'updated_at': t}})
        for n in range(0, len(ops), 500):
            await cards.bulk_write(ops[n:n + 500], ordered=False)
        await SETTINGS.update_one({'_id': exam}, {'$set': {'synced_at': t, 'cards': len(merged), 'skipped': skipped}}, upsert=True)
    return await row(exam)


async def _counts(col, match):
    out = {'cards': 0, 'sections': {}, 'subjects': {}, 'reading': {}}
    async for r in col.aggregate([{'$match': match}, {'$group': {'_id': {'s': '$subject', 'r': '$read.state'}, 'n': {'$sum': 1}}}]):
        out['cards'] += r['n']
        out['subjects'][r['_id'].get('s') or '—'] = out['subjects'].get(r['_id'].get('s') or '—', 0) + r['n']
        out['reading'][r['_id'].get('r') or 'unread'] = out['reading'].get(r['_id'].get('r') or 'unread', 0) + r['n']
    async for r in col.aggregate([{'$match': match}, {'$unwind': '$sections'}, {'$group': {'_id': '$sections', 'n': {'$sum': 1}}}]):
        out['sections'][r['_id']] = r['n']
    return out


async def row(exam):
    """One exam: its pack (what it holds) and its database (cards per section and subject, the website's tests it reads). No AI."""
    pack = EP.load(exam)
    jee = exam == JEE
    families = (pack.chapters or {}).get('families')
    chapters = None if families is None else {s: [f['family'] for f in families if f.get('subject') == s] for s in pack.subjects}
    st = await (db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'synced_at': 1}) if jee else SETTINGS.find_one({'_id': exam})) or {}
    base = await _counts(db.tejas_yaad_cards if jee else cards, {'gone': {'$ne': True}} if jee else {'exam': exam, 'gone': {'$ne': True}})
    tests = {'live': await db.tejas_sets.count_documents(_site_query(exam)),
             'library': await db.tejas_sets.count_documents(_site_query(exam, archived=True))}
    return {'id': pack.id, 'name': pack.name, 'version': pack.version, 'subjects': list(pack.subjects), 'formats': list(pack.formats), 'shifts': list(pack.shifts),
            'sections': list(pack.sections.values()), 'chapters': chapters, 'chapter_note': (pack.chapters or {}).get('note') or
            ('Owner ki chapter list (Matched › Settings) se.' if jee else ''), 'levels': [{'upto': b[0], 'id': b[1], 'name': b[2]} for b in pack.bands],
            'tags': len(pack.tag_fields), 'scores': len(pack.inputs) + len(pack.others), 'database': base, 'tests': tests,
            'synced_at': st.get('synced_at'), 'skipped': st.get('skipped') if isinstance(st.get('skipped'), dict) else {}, 'own_store': not jee,
            'reader': 'on' if jee else 'waiting'}


@router.get('/exams')
async def exams_view(u=Depends(owner)):
    return {'exams': [await row(e) for e in EP.ids()],
            'note': 'Har exam ka apna pack aur apna database. Ek exam ka sawaal kabhi doosre exam se nahi milta.'}


@router.get('/exams/{exam}/cards')
async def exam_cards_list(exam: str = Path(pattern=EXAM), q: str = Query(default='', max_length=80), page: int = Query(default=1, ge=1, le=2000),
                          u=Depends(owner)):
    """One exam's own cards (not JEE Main: its cards are in Matched › Yaad), newest place first; q: a word of the text or a card id."""
    if exam not in EP.ids() or exam == JEE:
        raise HTTPException(404, 'Is exam ke apne card nahi.')
    f = {'exam': exam}
    if q.strip():
        word = q.strip()
        f['$or'] = [{'_id': word}, {'text': {'$regex': re.escape(word), '$options': 'i'}}]
    total = await cards.count_documents(f)
    rows = [{'id': c['_id'], 'subject': c.get('subject'), 'text': ' '.join(str(c.get('text') or '').split())[:160], 'places': len(c.get('locations') or []),
             'sections': c.get('sections') or [], 'gone': bool(c.get('gone'))}
            async for c in cards.find(f, {'subject': 1, 'text': 1, 'locations': 1, 'sections': 1, 'gone': 1}).sort([('gone', 1), ('order', 1), ('_id', 1)])
            .skip((page - 1) * PAGE).limit(PAGE)]
    return {'total': total, 'page': page, 'pages': max(1, -(-total // PAGE)), 'rows': rows}


@router.post('/exams/{exam}/cards')
async def exam_build(exam: str = Path(pattern=EXAM), u=Depends(owner)):
    if exam not in EP.ids():
        raise HTTPException(404, 'Ye exam pack nahi mila.')
    try:
        got = await build(exam)
    except ValueError as e:
        raise HTTPException(409, str(e)) from None
    await audit(u['id'], 'Matched exam cards built', exam, f"{got['database']['cards']} cards, skipped {got['skipped']}")
    return {'exam': got, 'message': f"{got['name']}: {got['database']['cards']} card taiyaar · bina AI, bina paisa."}
