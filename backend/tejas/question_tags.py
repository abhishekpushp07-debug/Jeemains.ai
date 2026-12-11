"""The tags door (charan 5): GET /api/question-tags/<set_id>, no sign-in. Each question's tags come from its own card (the Excel), joined
by the address printed on it and the same three locks as its level (subject, MCQ / numerical, printed key). Never a number, never a level
(a level reaches students through the analysis only). 404 = nothing to show: the owner's switch "Tags students ko" is Off (as it starts),
the paper is not a JEE Main All India, chapter-wise or student-made paper, its All India day's result is not out yet, or no question has a card.
A paper a student made (Student Choice, Misfire Mock, High chance) answers under its own id with the tags its questions have today, joined
by what each was copied from; a High chance question's own tag comes from its tags sheet. A Score 200 paper (original or weightage) answers
with its bank's tags (Bloodline DNA Excel, Wing Fire source text, as applied at "Lagao"). Up to 2 highlight cards a paper, from the published
Matched shifts its questions matched. A source ("AITS Mock 04 · Q 68") is shown only for a mock whose All India day's result is out.
Reads only; writes nothing."""
import re
import time

from fastapi import APIRouter, HTTPException, Path, Query

from . import levels as L
from .exam_profile import key as exam_key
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
MADE = ['choice', 'misfire', 'high_chance']
MADE_FIELDS = {'_id': 0, 'exam': 1, 'questions.id': 1, 'questions.source_question_id': 1, 'questions.source_hc_id': 1,
               'items.token': 1, 'items.question_id': 1, 'items.hc_id': 1}
MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')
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


async def card_items(pairs, with_tags=True):
    """([items], newest card shown) for [(the question's id in this paper, the id its card is joined by)]: tags and notes (while the owner's
    switch is On), and the JEE Main question each one matched (published Matched shifts)."""
    if not pairs:
        return [], 0
    from .matched_publish import pointers
    ptr = await pointers()
    look = list({src for _, src in pairs})
    recs = {}
    async for r in db.tejas_question_records.find({'exam_slug': L.EXAM, '$or': [{'qids': {'$in': look}}, {'seen': {'$in': look}}]}, {**L.REC, 'address': 1}):
        for q in r.get('seen') or []:
            recs.setdefault(q, r)
        for q in r.get('qids') or []:
            recs[q] = r
    cards = await L.cards_of((L.card_key(recs.get(src)) for _, src in pairs), {**L.CARD, 'sources': 1, 'overrides': 1, 'updated_at': 1}, words=True)
    vals = await S._values([S._src(c, r) for c in cards.values() for r in 'AB'])
    paper_qids = {p['qid'] for r in recs.values() for p in r.get('places') or [] if p.get('side') == 'paper' and p.get('qid')}
    shown = await released_mocks(paper_qids) if paper_qids else set()
    items, stamp = [], 0
    for q, src in pairs:
        r = recs.get(src)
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
    return items, stamp


async def hc_items(pairs, with_tags=True):
    """([items], when the owner last saved High chance) for [(the question's id in this paper, its list question)]: the tag of the subject's
    tags sheet, as `concept` (High chance is the most repeated concepts). Only while the owner's switch is On."""
    if not with_tags or not pairs:
        return [], 0
    from . import high_chance as HC
    tag = {d['id']: short(d.get('tag')) async for d in HC.items.find({'id': {'$in': list({h for _, h in pairs})}}, {'_id': 0, 'id': 1, 'tag': 1})}
    out = [{'question_id': q, 'tags': {'concept': tag[h]}} for q, h in pairs if tag.get(h)]
    if not out:
        return [], 0
    return out, int((await HC.settings.find_one({'_id': HC.EXAM}, {'updated_at': 1}) or {}).get('updated_at') or 0)


async def made_paper(set_id, with_tags=True):
    """([items], stamp) for a JEE Main paper a student made, in its own order; None for any other id. Tags live on the question: a paper
    made last week shows what its questions have today. A Student Choice paper not started yet is read from what it will copy."""
    from .choice import papers
    p = await papers.find_one({'id': set_id, '$or': [{'test_kind': {'$in': MADE}}, {'test_kind': {'$exists': False}}]}, MADE_FIELDS)
    if not p or p.get('exam') != L.EXAM_KEY:
        return None
    rows = p.get('questions') or [{'id': i.get('token'), 'source_question_id': i.get('question_id'), 'source_hc_id': i.get('hc_id')} for i in p.get('items') or []]
    rows = [q for q in rows[:MAX_QUESTIONS] if q.get('id')]
    a, sa = await card_items([(q['id'], q['source_question_id']) for q in rows if q.get('source_question_id') and not q.get('source_hc_id')], with_tags)
    b, sb = await hc_items([(q['id'], q['source_hc_id']) for q in rows if q.get('source_hc_id')], with_tags)
    at = {q['id']: n for n, q in enumerate(rows)}
    return sorted(a + b, key=lambda i: at[i['question_id']]), max(sa, sb)


def shift_words(sid):
    """'2027-01-25-s1' -> ('2027', '25 Jan · Shift 1')."""
    m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})-s(\d)', sid or '')
    return (m[1], f'{int(m[3])} {MONTHS[int(m[2]) - 1]} · Shift {m[4]}') if m and 1 <= int(m[2]) <= 12 else ('', sid or '')   # JEE shift ids only (YYYY-MM-DD-Sn)


def highlight(year, n, place, ids):
    one = n == 1
    return {'title': f"{exam_key()}{' ' + year if year else ''} mein {'aaya' if one else 'aaye'}",
            'text': f"Is test {'ka' if one else 'ke'} {n} {place} mein {'aaya' if one else 'aaye'}"[:120], 'question_ids': ids}


def cards_for(items):
    """Up to 2 highlight cards from the JEE Main questions this paper's questions matched (published shifts only): the shift with the most
    first (the newest on a tie); a third shift and more share the second card. Words students read, made here."""
    by = {}
    for it in items:
        for p in it.get('matched') or []:
            got = by.setdefault(p['shift'], [])
            if it['question_id'] not in got:
                got.append(it['question_id'])
    order = sorted(by, key=lambda s: (len(by[s]), s), reverse=True)
    out = []
    for s in order[:2] if len(order) <= 2 else order[:1]:
        year, name = shift_words(s)
        out.append(highlight(year, len(by[s]), f"sawaal {name}", by[s]))
    if len(order) > 2:
        rest = list(dict.fromkeys(q for s in order[1:] for q in by[s] if q not in out[0]['question_ids']))
        shifts = [s for s in order[1:] if set(by[s]) & set(rest)]
        years = {shift_words(s)[0] for s in shifts}
        where = shift_words(shifts[0])[1] if len(shifts) == 1 else f"{len(shifts)} aur shift"
        if rest:
            out.append(highlight(years.pop() if len(years) == 1 else '', len(rest), f"aur sawaal {where}", rest))
    return out


async def answer(items, stamp):
    """The door's answer, or None when nothing is to show. updated_at moves with any card, tags sheet or shift it shows."""
    if not items:
        return None
    if any('matched' in i for i in items):
        stamp = max(stamp, await shifts_stamp())
    cards = cards_for(items)
    return {'updated_at': stamp, 'questions': items, **({'cards': cards} if cards else {})}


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
    return await answer(items, 0)


async def score200_paper(set_id, with_tags=True):
    """([items], when the bank was last applied) for a Score 200 paper; None for any other id. topic / subtopic / concept = the item's
    primary chapter / topic / subtopic, type = its question style, skill = the largest of F01-F05, source = the bank's name."""
    from .choice import papers
    p = await papers.find_one({'id': set_id, 'test_kind': 'score200'}, {'_id': 0, 'items.token': 1, 'items.qid': 1, 'score200.series': 1})
    if not p:
        return None
    series = (p.get('score200') or {}).get('series') or ''
    rows = [i for i in (p.get('items') or [])[:MAX_QUESTIONS] if i.get('token') and i.get('qid')]
    if not with_tags or not rows:
        return [], 0
    from .t200_read import NAME
    got = {d['qid']: d async for d in db.tejas_t200_items.find({'_id': {'$in': [f"{series}:{i['qid']}" for i in rows]}},
                                                                {'_id': 0, 'qid': 1, 'primary': 1, 'style': 1, 'skill': 1})}
    items = []
    for i in rows:
        d = got.get(i['qid']) or {}
        pr = d.get('primary') or {}
        t = {'topic': short(pr.get('chapter')), 'subtopic': short(pr.get('topic')), 'concept': short(pr.get('subtopic')),
             'type': short(d.get('style')), 'skill': short(d.get('skill')), 'source': NAME.get(series, '') if d else ''}
        if any(t.values()):
            items.append({'question_id': i['token'], 'tags': {k: v for k, v in t.items() if v}})
    bank = await db.tejas_t200_banks.find_one({'_id': series}, {'_id': 0, 'applied_at': 1, 'tags_filled_at': 1}) or {}
    return items, int(max(bank.get('applied_at') or 0, bank.get('tags_filled_at') or 0))   # type / skill filled later also moves it


def forget():
    _cache.clear()


@router.get('/question-tags/{set_id}')
async def tags_of(set_id: str = Path(pattern=r'^[A-Za-z0-9_-]{3,80}$'), soft: bool = Query(False)):
    st = await L.state()
    key = (set_id, bool(st.get('tags')))   # the switch is part of the answer: a cached "Off" never outlives it
    hit = _cache.get(key)
    if not hit or hit[0] < time.monotonic():
        s, _ = await paper_of(set_id)
        made = None if s else await made_paper(set_id, key[1])
        if s:
            found = await answer(*await card_items([(q['id'], q['id']) for q in (s.get('questions') or [])[:MAX_QUESTIONS] if q.get('id')], key[1]))
        else:
            s2 = None if made is not None else await score200_paper(set_id, key[1])
            found = await answer(*made) if made is not None else await answer(*s2) if s2 is not None else await matched_paper(set_id)
        hit = (time.monotonic() + TTL, found)
        if len(_cache) > 500:
            _cache.clear()
        _cache[key] = hit
    if not hit[1]:
        if soft:   # Phase 46 T5: the student screens ask softly — "no tags" is an answer, not an error (the 404 contract stays for everyone else)
            return {'questions': [], 'cards': [], 'none': True}
        raise HTTPException(404, 'Is paper ke tags abhi nahi hain.')
    return hit[1]
