"""The tags door (charan 5): GET /api/question-tags/<set_id>, no sign-in. Each question's tags come from its own card (the Excel), joined
by the address printed on it and the same three locks as its level (subject, MCQ / numerical, printed key). Never a number, never a level
(a level reaches students through the analysis only). 404 = nothing to show: the owner's switch "Tags students ko" is Off (as it starts),
the paper is not a JEE Main All India or chapter-wise paper, its All India day's result is not out yet, or no question has a card.
A source ("AITS Mock 04 · Q 68") is shown only for a mock whose All India day's result is out. Reads only; writes nothing."""
import time

from fastapi import APIRouter, HTTPException, Path

from . import levels as L
from . import matched_cards as C
from . import matched_store as S
from .db import db, now, sets
from .live_series import phase, set_window

router = APIRouter(prefix='/api', tags=['Question tags'])
CONTRACTS = {'question_tags.tags_of': ('public_released_paper_tags_words_only', 'normal', 'read')}
TTL, MAX_QUESTIONS, TEXT, NOTE = 60, 300, 40, 600
SKILL = {'concept_depth': 'Concept', 'reasoning_load': 'Reasoning', 'execution_load': 'Calculation', 'recall_demand': 'Recall', 'interpretation': 'Interpretation'}
NOTES = (('traps', 'Trap'), ('shortcut', 'Shortcut'), ('decisive_step', 'Nirnayak kadam'))
SET = {'_id': 0, 'id': 1, 'exam': 1, 'status': 1, 'archived': 1, 'test_kind': 1, 'chapter_book_id': 1, 'series_id': 1, 'series_date': 1, 'series_window': 1, 'questions.id': 1}
_cache = {}


def out(s):
    """A day's result is out once its window has closed."""
    return bool(s.get('series_date')) and phase(s['series_date'], now(), set_window(s)) in ('ended', 'archive')


def short(v, n=TEXT):
    v = ' '.join(str(v or '').split())
    if not v or v.casefold() in C.CLEAR:
        return ''
    return v if len(v) <= n else (v[:n].rsplit(' ', 1)[0] or v[:n]).rstrip(' ,;:-')


def skill(fields):
    scores = {k: fields.get(k) for k in SKILL if isinstance(fields.get(k), (int, float)) and not isinstance(fields.get(k), bool)}
    return SKILL[max(scores, key=scores.get)] if scores else ''


def tags_for(fields, source):
    t = {'topic': short(fields.get('path1_topic')), 'subtopic': short(fields.get('path1_subtopic')), 'concept': short(fields.get('decisive_concept')),
         'type': short(fields.get('style')), 'skill': skill(fields), 'source': source}
    notes = [{'title': title, 'text': short(fields.get(k), NOTE)} for k, title in NOTES]
    return {k: v for k, v in t.items() if v}, [n for n in notes if n['text']]


async def paper_of(set_id):
    s = await sets.find_one({'id': set_id}, SET)
    if not s or s.get('exam') != L.EXAM_KEY or s.get('status') != 'published' or s.get('archived'):
        return None, None
    if s.get('series_id'):
        return (s, 'aits') if await L.aits_series(s['series_id']) and out(s) else (None, None)
    return (s, 'chapters') if (await L.set_homes({s['id']})).get(s['id']) == 'chapters' else (None, None)


async def released_mocks(paper_qids):
    """The All India papers among these question ids whose result is out: {question id}."""
    ok = set()
    async for s in sets.find({'questions.id': {'$in': list(paper_qids)}, 'series_id': {'$exists': True}}, {'_id': 0, 'series_date': 1, 'series_window': 1, 'questions.id': 1}):
        if out(s):
            ok.update(q['id'] for q in s.get('questions') or [])
    return ok


async def build(s, with_tags=True):
    """Tags and notes (while the owner's switch is On), and the JEE Main question each one matched (published Matched shifts)."""
    from .matched_publish import pointers
    ptr = await pointers()
    ids = [q['id'] for q in (s.get('questions') or [])[:MAX_QUESTIONS] if q.get('id')]
    recs = {}
    async for r in db.tejas_question_records.find({'exam_slug': L.EXAM, '$or': [{'qids': {'$in': ids}}, {'seen': {'$in': ids}}]}, {**L.REC, 'address': 1}):
        for q in r.get('seen') or []:
            recs.setdefault(q, r)
        for q in r.get('qids') or []:
            recs[q] = r
    cards = await L.cards_of((L.card_key(recs.get(q)) for q in ids), {**L.CARD, 'sources': 1, 'overrides': 1, 'updated_at': 1}, words=True)
    vals = await S._values([S._src(c, r) for c in cards.values() for r in 'AB'])
    paper_qids = {p['qid'] for r in recs.values() for p in r.get('places') or [] if p.get('side') == 'paper' and p.get('qid')}
    shown = await released_mocks(paper_qids) if paper_qids else set()
    items, stamp = [], 0
    for q in ids:
        r = recs.get(q)
        card = cards.get(L.card_key(r))
        matched = ptr.get(L.card_key(r)) if r else None
        if not with_tags or not card or not L.verdict(r, card)[0]:   # the same three locks as the level
            if matched:
                items.append({'question_id': q, 'tags': {}, 'matched': matched})
            continue
        # a changed question's card (the 150-row sheet) carries its own resolved words
        fields = card['fields'] if 'fields' in card else C.resolve(vals.get(S._src(card, 'A')), vals.get(S._src(card, 'B')), card.get('overrides'))[0]
        mine = {p['qid'] for p in r.get('places') or [] if p.get('side') == 'paper' and p.get('qid')}
        source = f"AITS Mock {int(r['mock']):02d} · Q {int(r['q'])}" if mine & shown and r.get('mock') and r.get('q') else ''
        tags, notes = tags_for(fields, source)
        if tags or notes or matched:
            items.append({'question_id': q, 'tags': tags, **({'notes': notes} if notes else {}), **({'matched': matched} if matched else {})})
            stamp = max(stamp, int(card.get('updated_at') or 0))
    return {'updated_at': max(stamp, await shifts_stamp()) if any('matched' in i for i in items) else stamp, 'questions': items} if items else None


async def shifts_stamp():
    d = await S.col('shifts').find_one({}, {'updated_at': 1}, sort=[('updated_at', -1)])
    return int((d or {}).get('updated_at') or 0)


async def matched_paper(set_id):
    """A Matched paper or mock: under each question of ours, the JEE Main question it matched (only shifts still published)."""
    from .choice import papers
    p = await papers.find_one({'id': set_id, 'test_kind': 'matched', 'open': True}, {'_id': 0, 'questions.id': 1, 'questions.matched': 1})
    if not p:
        return None
    live = {d['_id'] async for d in S.col('shifts').find({'published': True}, {'_id': 1})}
    items = [{'question_id': q['id'], 'tags': {}, 'matched': m} for q in p.get('questions') or []
             if (m := [x for x in q.get('matched') or [] if x.get('shift') in live and x.get('n')][:2])]
    return {'updated_at': await shifts_stamp(), 'questions': items} if items else None


def forget():
    _cache.clear()


@router.get('/question-tags/{set_id}')
async def tags_of(set_id: str = Path(pattern=r'^[A-Za-z0-9_-]{3,80}$')):
    st = await L.state()
    key = (set_id, bool(st.get('tags')))   # the switch is part of the answer: a cached "Off" never outlives it
    hit = _cache.get(key)
    if not hit or hit[0] < time.monotonic():
        s, _ = await paper_of(set_id)
        hit = (time.monotonic() + TTL, await build(s, key[1]) if s else await matched_paper(set_id))
        if len(_cache) > 500:
            _cache.clear()
        _cache[key] = hit
    if not hit[1]:
        raise HTTPException(404, 'Is paper ke tags abhi nahi hain.')
    return hit[1]
