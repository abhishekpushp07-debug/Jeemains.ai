"""Level aur Tags (JEE Main), Super Admin: the owner's switches for where a question's level comes from, and the card's level for the analysis.
With a home's switch On, a question of that home shows the level of its own card (Easy, Medium, Hard, Extremely hard), joined by the address
printed on it ('AITS Mock 04 / Q68') and three locks (subject, MCQ / numerical, printed key). A question with no card joined shows Medium;
only the owner sees why. Where the paper's question and the chapter-wise question at one address differ, the card is joined to neither.
Reads the join's records and Matched's cards; writes only its own settings. A paper, an attempt, a score or a rank is never touched."""
import hashlib
import time
from collections import Counter
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from . import matched_rubric as R
from . import matched_store as S
from . import question_link as L
from . import syllabus as SY
from .auth import owner
from .db import audit, db, now, sets
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/levels', tags=['Level aur Tags'])
settings = db.tejas_level_settings
from .exam_profile import slug as _home_slug, key as _home_key
EXAM, EXAM_KEY = _home_slug(), _home_key()   # the home exam (JeeLive: jee-main = matched_rubric.EXAM; NeetLive: neet-ug)
HOMES = ('aits', 'chapters')
NAME = {'aits': 'AITS (All India)', 'chapters': 'Chapter-wise', 'tags': 'Tags students ko', 'high_chance': 'High chance', 'shift': '2027 Jan Attempt'}
TTL, KEEP, PAGE = 30, 20, 50   # seconds a server remembers the switches / the owner's counts; rows of the owner's list
REC = {'qids': 1, 'seen': 1, 'state': 1, 'series': 1, 'mock': 1, 'q': 1, 'type': 1, 'answer': 1, 'subject': 1, 'address': 1, 'places.side': 1, 'places.qid': 1, 'version': 1}
NEW = 'new:'   # a changed question's own card, from the 150-row sheet; never the card of the question it replaced
CARD = {'brief.subject': 1, 'brief.format': 1, 'brief.printed_answer': 1, 'brief.difficulty': 1, 'brief.level': 1, 'difficulty.imported_b': 1}
SAY = {'no_address': 'Is sawaal par "Source: AITS Mock NN / Qxx" wala pata nahi mila: PDF par chhapa nahi, ya yeh upload Jod mein nahi.',
       'differs': 'Is pate par chhapi copies aapas mein nahi miltin (AITS paper aur chapter-wise ka sawaal alag). Card kisi par nahi chadhta. Jod ki "Aap dekhiye" list dekhiye.',
       'no_card': 'Is pate ka card Excel mein nahi hai.', 'pending': 'Card par koi score nahi: 6 score mein se koi khaali hai aur Source B ka score bhi nahi.',
       'no_new_card': 'Yeh badla hua (naya) sawaal hai. Iska level aur tag 150 wali nayi sheet se aata hai, aur us sheet mein is pate ki row abhi nahi lagi.'}
SHORT = {'no_address': 'Pata nahi mila', 'differs': 'Paper aur chapter-wise ka sawaal alag', 'no_card': 'Card nahi', 'pending': 'Score adhoora', 'no_new_card': 'Nayi sheet mein row nahi',
         'subject': 'Subject alag', 'format': 'MCQ / numerical alag', 'answer': 'Printed key alag'}
_cache, _series = {}, {}


class SwitchChange(Payload):
    home: Literal['aits', 'chapters', 'tags', 'high_chance', 'shift']
    on: bool
    expected_revision: int = Field(ge=0, le=10**9)


_OWN = 'owner_only_level_switches_own_settings_only'
CONTRACTS = {'levels.status': (_OWN, 'normal', 'read'), 'levels.medium': (_OWN, 'normal', 'read'), 'levels.switch': (_OWN, 'control', 'revision_checked_update_audited')}
MODELS = {'levels.switch': SwitchChange}


def forget():
    _cache.clear()


async def state():
    """{'aits': bool, 'chapters': bool, 'mark': ''}. The mark is '' while both are Off; else it changes with a switch, a card, the join or the level rule."""
    hit = _cache.get('state')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    cfg = await settings.find_one({'_id': EXAM}) or {}
    out = {**{h: bool(cfg.get(h)) for h in HOMES}, 'tags': bool(cfg.get('tags')), 'high_chance': bool(cfg.get('high_chance')), 'shift': bool(cfg.get('shift')), 'mark': ''}
    if any(out[h] for h in HOMES) or out['high_chance'] or out['shift']:
        cards = await S.col('settings').find_one({'_id': 'cards'}, {'gen': 1}) or {}
        op = await db.tejas_operations.find_one({'_id': 'question-link:' + EXAM}, {'run': 1}) or {}
        hc = await db.tejas_hc_settings.find_one({'_id': EXAM}, {'revision': 1}) or {}   # the High chance tags sheet / list
        gen = (cfg['shift_gen'],) if cfg.get('shift_gen') else ()   # a 2027 Jan Attempt level sheet
        out['mark'] = hashlib.sha1(repr((R.LEVELS_RULE, cfg.get('revision', 0), cards.get('gen', 0), op.get('run', ''), hc.get('revision', 0)) + gen).encode()).hexdigest()[:16]
    _cache['state'] = (time.monotonic() + TTL, out)
    return out


async def aits_series(series_id):
    if series_id not in _series:
        if len(_series) > 200:
            _series.clear()
        _series[series_id] = ((await db.tejas_series.find_one({'_id': series_id}, {'exam_slug': 1})) or {}).get('exam_slug') == EXAM
    return _series[series_id]


async def homes_of(a):
    """The switches that can speak for this attempt's questions: a question's level follows its home, not the paper it sits in."""
    if a.get('series_id'):
        return ('aits',) if await aits_series(a['series_id']) else ()
    if a.get('exam') != EXAM_KEY:
        return ()
    kind = a.get('test_kind')
    if kind is None and a.get('set_id'):   # an attempt from before attempts carried their kind: its test says what it is
        kind = 'chapter' if (await set_homes({a['set_id']})).get(a['set_id']) == 'chapters' else ''
    if kind == 'pyq' and a.get('set_id'):   # a 2027 Jan Attempt paper started before its kind was 'shift'
        from .shift_papers import is_shift
        return ('shift',) if await is_shift(a['set_id']) else ()
    return {'chapter': ('chapters',), 'choice': ('chapters',), 'misfire': HOMES, 'high_chance': ('high_chance',), 'shift': ('shift',)}.get(kind, ())


async def mark_for(a):
    """'' for an attempt no switch speaks for (then its analysis is what it always was); else the mark its saved analysis is kept under."""
    st = await state()
    if not st['mark']:
        return ''
    return st['mark'] if any(st[h] for h in await homes_of(a)) else ''


def card_key(rec):
    if rec and L.letters(rec.get('series') or '') == 'aitsmock' and R.in_scope(rec.get('mock'), rec.get('q')):
        return (NEW if rec.get('version') == 'new' else '') + R.card_key(rec['mock'], rec['q'])
    return None


async def cards_of(keys, fields=CARD, words=False):
    """{card key: card}: Matched's cards, and a changed question's card from the 150-row sheet (with its tag words when asked)."""
    keys = [k for k in set(keys) if k]
    old, new = [k for k in keys if not k.startswith(NEW)], [k[len(NEW):] for k in keys if k.startswith(NEW)]
    out = {c['_id']: c async for c in S.col('cards').find({'_id': {'$in': old}}, fields)} if old else {}
    if new:
        out.update({NEW + c['_id']: c async for c in S.col('new_cards').find({'_id': {'$in': new}}, {**fields, **({'fields': 1} if words else {})})})
    return out


def verdict(rec, card):
    """(level, '', '') when the card is joined to this record; else (None, reason, the owner's words). MCQ / numerical and the printed key must be
    the same on both sides, and so must the subject: a lock opens only when both sides say the same thing."""
    if not rec or rec.get('state') == 'gone':   # gone: every printed copy left the website, so nothing is here to hold the card against
        return None, 'no_address', SAY['no_address']
    if rec.get('state') == 'review':
        return None, 'differs', SAY['differs']
    b = (card or {}).get('brief') or {}
    if not b:
        code = 'no_new_card' if rec.get('version') == 'new' else 'no_card'
        return None, code, SAY[code]
    level = b.get('level') or R.level(b.get('difficulty')) or R.level((card.get('difficulty') or {}).get('imported_b'))   # a card from before the four levels has no 'level' yet
    if not level:
        return None, 'pending', SAY['pending']
    fmt, kind = b.get('format'), 'mcq' if rec.get('type') == 'mcq' else 'numerical' if rec.get('type') else ''
    if not b.get('subject') or L.letters(rec.get('subject') or '') != L.letters(b['subject']):
        return None, 'subject', f"Subject alag: card {b.get('subject') or 'khaali'}, sawaal {rec.get('subject') or 'khaali'}."
    if not fmt or kind != fmt:
        return None, 'format', f"MCQ / numerical alag: card {fmt or 'khaali'}, sawaal {kind or 'khaali'}."
    key = R.answer(fmt, rec.get('answer'))
    if not key or key != b.get('printed_answer'):
        return None, 'answer', f"Printed key alag: card {b.get('printed_answer') or 'khaali'}, sawaal {key or 'khaali'}."
    return level, '', ''


async def lookup(ids):
    """{question id: (level or None, reason, 'paper' | 'chapter' | None)}: each question against the card of the record it sits on."""
    ids = [i for i in dict.fromkeys(ids) if i]
    if not ids:
        return {}
    live, old = {}, {}
    async for r in db.tejas_question_records.find({'exam_slug': EXAM, '$or': [{'qids': {'$in': ids}}, {'seen': {'$in': ids}}]}, REC):
        for q in r.get('qids') or []:
            live[q] = r
        for q in r.get('seen') or []:
            old.setdefault(q, r)
    recs = {q: live.get(q) or old.get(q) for q in ids}   # a record it sat on before is asked only when it sits on none now
    cards = await cards_of(card_key(r) for r in recs.values())
    out = {}
    for q, r in recs.items():
        level, code, _ = verdict(r, cards.get(card_key(r)))
        out[q] = (level, code, next((p.get('side') for p in r.get('places') or [] if p.get('qid') == q), None) if q in live else None)
    return out


async def set_homes(ids):
    """{test id: 'aits' | 'chapters'} for the tests a Misfire Mock's questions were first seen in; any other test (a PYQ paper) is not in it."""
    out = {}
    async for s in sets.find({'id': {'$in': list(ids)}}, {'_id': 0, 'id': 1, 'exam': 1, 'test_kind': 1, 'chapter_book_id': 1, 'series_id': 1}):
        if s.get('series_id'):
            if await aits_series(s['series_id']):
                out[s['id']] = 'aits'
        elif s.get('exam') == EXAM_KEY and s.get('test_kind') not in ('choice', 'misfire', 'pyq') and (s.get('chapter_book_id') or s.get('test_kind') == 'chapter'):
            out[s['id']] = 'chapters'
    return out


async def for_questions(a, questions):
    """{question id: (level, 'card' | 'default')} for the questions whose home's switch is On. A question that is not in it keeps today's level."""
    st, kind = await state(), a.get('test_kind')
    homes = await homes_of(a)
    if not any(st[h] for h in homes):
        return {}
    if 'shift' in homes:   # a 2027 Jan Attempt paper: its own level sheet; without one, the students' results as today
        from .shift_papers import levels_of
        found = await levels_of(a.get('set_id'))
        if found is None:
            return {}
        return {q['id']: (found.get(q['id']) or 'medium', 'card' if found.get(q['id']) else 'default') for q in questions}
    if kind == 'high_chance':   # its own tags sheet's score; a question with none shows Medium
        from .high_chance import levels_of
        found = await levels_of([q.get('source_hc_id') for q in questions])
        return {q['id']: (found.get(q.get('source_hc_id')) or 'medium', 'card' if found.get(q.get('source_hc_id')) else 'default') for q in questions}
    if kind in ('choice', 'misfire') and not a.get('series_id'):   # a made paper: every question is a copy; its level is the level of what it was copied from
        src = {q['id']: (q['source_question_id'], q.get('source_set_id'), homes[0] if kind == 'choice' else None) for q in questions if q.get('source_question_id')}
    else:
        src = {q['id']: (q['id'], None, homes[0]) for q in questions}
    found = await lookup([s[0] for s in src.values()])
    other = await set_homes({s[1] for s in src.values() if s[2] is None and s[1] and found[s[0]][2] is None}) if kind == 'misfire' else {}
    out = {}
    for qid, (source, test, home) in src.items():
        level, _, side = found[source]
        home = home or {'paper': 'aits', 'chapter': 'chapters'}.get(side) or other.get(test)
        if home and st[home]:
            out[qid] = (level or 'medium', 'card' if level else 'default')
    return out


# ---------- the owner's page ----------

async def overview():
    """Every question of each home against its card, once; kept for a few seconds. AITS: the papers the join knows. Chapter-wise: the Live tests."""
    hit = _cache.get('overview')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    recs = [r async for r in db.tejas_question_records.find({'exam_slug': EXAM}, {**REC, 'has_paper': 1, 'has_chapter': 1, 'paper_label': 1})]
    by_q = {}
    for r in recs:
        for q in r.get('seen') or []:
            by_q.setdefault(q, r)
    for r in recs:
        for q in r.get('qids') or []:
            by_q[q] = r
    cards = {c['_id']: c async for c in S.col('cards').find({}, CARD)}
    cards.update({NEW + c['_id']: c async for c in S.col('new_cards').find({}, CARD)})
    judge = lambda r: verdict(r, cards.get(card_key(r)))   # noqa: E731
    homes = {h: {'questions': 0, 'card': 0, 'medium': 0, 'reasons': Counter(), 'items': []} for h in HOMES}

    def put(home, r, where, subject):
        level, code, say = judge(r)
        g = homes[home]
        g['questions'] += 1
        if level:
            g['card'] += 1
            return
        g['medium'] += 1
        g['reasons'][code] += 1
        g['items'].append({'address': (r or {}).get('address') or '', 'where': where[:160], 'subject': subject, 'code': code, 'say': say})
    for r in sorted((r for r in recs if r.get('has_paper')), key=lambda r: (r.get('mock') or 0, r.get('q') or 0)):
        put('aits', r, f"{r.get('paper_label') or 'Mock ' + str(r.get('mock'))} · Q{r.get('q')}", r.get('subject') or '')
    live = {'exam': EXAM_KEY, 'status': 'published', 'archived': {'$ne': True}, 'live_enabled': {'$ne': False}, 'test_kind': {'$nin': ['choice', 'misfire', 'pyq']},
            '$or': [{'chapter_book_id': {'$exists': True, '$nin': [None, '']}}, {'test_kind': 'chapter'}]}
    fields = {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'chapter_subject': 1, 'chapter_number': 1, 'questions.id': 1, 'questions.number': 1}
    tests = sorted([s async for s in sets.find(live, fields).limit(3000)], key=lambda s: (s.get('chapter_subject') or '', s.get('chapter_number') or 0, s['id']))
    for s in tests:
        for q in s.get('questions') or []:
            put('chapters', by_q.get(q.get('id')), f"{s.get('display_title') or s.get('title') or ''} · Q{q.get('number')}", s.get('chapter_subject') or '')
    chapter = [r for r in recs if r.get('has_chapter')]
    out = {'homes': homes, 'tests': len(tests), 'jod': {'chapter': len(chapter), 'card': sum(1 for r in chapter if judge(r)[0])}}
    _cache['overview'] = (time.monotonic() + KEEP, out)
    return out


async def view():
    from . import high_chance as HC
    from . import matched_intake as I
    from . import question_records as QR
    from . import shift_papers as SP
    await S.relevel()   # once for a level rule: the A-B flags below are then the four-level ones
    cfg = await settings.find_one({'_id': EXAM}) or {}
    ov, jod, aits, lv = await overview(), await QR.view(EXAM), await I.aits_line(), await S.level_counts()
    series = await db.tejas_series.find_one({'exam_slug': EXAM}, {'section_id': 1}) or {}
    files = {i['role']: {'filename': i.get('filename') or '', 'at': i.get('applied_at')}
             async for i in S.col('imports').find({'current': True, 'role': {'$in': ['A', 'B']}}, {'role': 1, 'filename': 1, 'applied_at': 1})}

    def home(key, source):
        g = ov['homes'][key]
        return {'key': key, 'name': NAME[key], 'source': source, 'switch': True, 'on': bool(cfg.get(key)), 'at': cfg.get(key + '_at'), 'by': cfg.get(key + '_by_name') or '',
                'questions': g['questions'], 'card': g['card'], 'medium': g['medium'], 'reasons': [{'code': c, 'say': SHORT[c], 'n': n} for c, n in g['reasons'].most_common()]}
    return {'exam': {'slug': EXAM, 'name': EXAM_KEY}, 'revision': cfg.get('revision', 0),
            'log': [{k: p.get(k) for k in ('home', 'on', 'at', 'by_name')} for p in reversed(cfg.get('log') or [])][:10],
            'strip': {'excel': {'cards': sum(lv['all'].values()), 'a': files.get('A'), 'b': files.get('B')},
                      'jod': {'made': bool(jod['ran_at']), 'ran_at': jod['ran_at'], 'fresh': jod['fresh'], 'running': jod['running'], 'review': jod['counts']['review'],
                              'section': series.get('section_id') or ''},
                      'names': {'on': jod['show_chapters'], 'named': jod['named']}},
            'levels': {k: lv[k] for k in ('order', 'names', 'ranges', 'all', 'gap')},
            'tags': {'on': bool(cfg.get('tags')), 'at': cfg.get('tags_at'), 'by': cfg.get('tags_by_name') or ''},
            'homes': [{**home('aits', 'Card se (Excel)'), 'mocks_site': aits['mocks_site'], 'mocks_total': aits['mocks_total']},
                      {**home('chapters', 'AITS ke card se, Jod ke raaste'), 'tests': ov['tests'], 'jod': ov['jod']},
                      await HC.level_row(cfg),
                      {'key': 'choice', 'name': 'Student Choice, Misfire Mock', 'source': 'Apne sawaal ke ghar se', 'switch': False,
                       'line': 'Level Chapter-wise ke switch ke saath chalta hai. Misfire Mock mein AITS ka sawaal AITS ke switch ke saath, aur PYQ ka sawaal students ke result se.'},
                      *([await SP.level_row(cfg)] if EXAM == 'jee-main' else []),   # the 2027 Jan Attempt shift papers are JEE Main only
                      {'key': 'pyq', 'name': 'PYQ Papers, BITSAT' if EXAM == 'jee-main' else 'PYQ Papers', 'source': 'Students ke result se', 'switch': False,
                       'line': 'Easy / Moderate / Tough, aaj jaisa. Yahan koi switch nahi.'}],
            'syllabus': {'version': SY.pack()['version'], 'chapters': SY.listing()}}


def _exam(slug):
    if slug != EXAM:
        raise HTTPException(404, f'Level aur Tags abhi sirf {EXAM_KEY} ke liye hai.')


@router.get('/{slug}')
async def status(slug: str, u=Depends(owner)):
    _exam(slug)
    return await view()


@router.get('/{slug}/medium')
async def medium(slug: str, home: Literal['aits', 'chapters', 'high_chance', 'shift'] = Query(...), reason: str = Query('', max_length=20), page: int = Query(1, ge=1, le=2000), u=Depends(owner)):
    """The owner's list: the questions that show "Medium" because no card is joined to them, each with its reason. Students never see this."""
    _exam(slug)
    from . import high_chance as HC
    from . import shift_papers as SP
    rows = await HC.unscored() if home == 'high_chance' else await SP.unrowed() if home == 'shift' else (await overview())['homes'][home]['items']
    items = [x for x in rows if not reason or x['code'] == reason]
    return {'items': items[(page - 1) * PAGE:page * PAGE], 'total': len(items), 'page': page, 'page_size': PAGE}


@router.put('/{slug}/switch')
async def switch(slug: str, body: SwitchChange, u=Depends(owner)):
    """One home's level switch (Off as it starts). Only the name of a level changes for students; a press that changes nothing writes nothing."""
    _exam(slug)
    stale = HTTPException(409, 'Yeh page kisi aur ne abhi badla. Dobara kholiye.')
    cur = await settings.find_one({'_id': EXAM}) or {}
    if cur.get('revision', 0) != body.expected_revision:
        raise stale
    if bool(cur.get(body.home)) != body.on:
        who, t = (u.get('name') or u.get('email') or 'Owner')[:80], now()
        change = {body.home: body.on, body.home + '_at': t, body.home + '_by': u['id'], body.home + '_by_name': who}
        press = {'$each': [{'home': body.home, 'on': body.on, 'at': t, 'by': u['id'], 'by_name': who}], '$slice': -30}
        try:
            done = await settings.update_one({'_id': EXAM, 'revision': body.expected_revision if cur else {'$exists': False}}, {'$set': change, '$inc': {'revision': 1}, '$push': {'log': press}}, upsert=not cur)
        except DuplicateKeyError:
            raise stale from None
        if not (done.modified_count or done.upserted_id):
            raise stale
        forget()
        if body.home == 'shift':
            from .shift_papers import forget as list_forget
            list_forget()
        await audit(u['id'], f"Level switch: {NAME[body.home]} {'ON' if body.on else 'OFF'}", 'levels:' + EXAM,
                    'Only whether students see each question\'s card tags changes.' if body.home == 'tags' else
                    'Only the level a High chance question shows in the analysis changes (from its tags sheet).' if body.home == 'high_chance' else
                    'Only the level a 2027 Jan Attempt question shows in the analysis and on the app list changes (from its paper\'s level sheet).' if body.home == 'shift' else
                    'Only the level a question shows in the analysis changes. No score, rank, paper or attempt is changed.')
    return await view()
