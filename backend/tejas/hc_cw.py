"""High Chance 900, Phase 3: chapter-wise for students, server only (the screens come in Phase 4). Behind the chapter-wise switch
(Off / only the test account / all). Chapters follow the owner's rule (Phase 2); a question with no chapter is never in chapter-wise.
Weightage mock: each chapter's part by its share of the list (hc_weight), for the whole paper or per subject; "Khud chuno": up to TOP (the home exam's paper: JEE 75, NEET 180, 45 a subject)
questions from the three subjects. Inside a chapter: questions he never had first, then the one he had longest ago, over ALL his
started High Chance mocks (Random keeps its last 200). Saved by high_chance.store: same request key, time rule and daily safety limit."""
import random
from collections import Counter
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field

from . import high_chance as HC
from .auth import current
from .choice import KEY, MINUTES, SHORT, SUBJECTS, TOP, minutes_for, papers, rates
from .choice_shuffle import take
from .db import attempts, db, now
from .hc_chapters import table
from .hc_switch import allowed
from .hc_weight import share
from .request_contracts import Payload

router = APIRouter(prefix='/api/high-chance', tags=['High chance chapter-wise'])
CLOSED = 'Chapter-wise abhi shuru nahi hua.'
CHANGED = 'Chune hue chapters ki ginti abhi badli hai. Nayi ginti dekh kar dobara banao.'
NO_CHAPTER = '{s} ka koi chapter nahi chuna.'
MIXED = 'Weightage mein sawaal khud nahi chunte, aur "Khud chuno" mein ginti ya "Zyada" nahi. Page dobara kholo.'
NAMES = {'random': 'Random', 'pick': 'Subject', 'weightage': 'Weightage', 'chapter_pick': 'Khud chuno'}
memory = db.tejas_hc_memory   # {_id: user id, seen: [[list question, when he last had it]], upto: newest start counted}: ids and times only
SKEW = 120   # seconds read again around the last count: a start written a little late is never missed (a second count changes nothing)
FULL = 86400   # once a day the memory is counted again from nothing, so it can never stay wrong
Subject = Literal['Physics', 'Chemistry', 'Mathematics', 'Botany', 'Zoology']   # checked against the home exam's SUBJECTS
Key = Annotated[str, Field(min_length=1, max_length=120)]


class Ch(Payload):
    subject: Subject
    key: Key


class Counts(Payload):
    Physics: int = Field(default=0, ge=0, le=TOP)
    Chemistry: int = Field(default=0, ge=0, le=TOP)
    Mathematics: int = Field(default=0, ge=0, le=TOP)
    Botany: int = Field(default=0, ge=0, le=TOP)
    Zoology: int = Field(default=0, ge=0, le=TOP)


class Planned(Payload):
    subject: Subject
    key: Key
    n: int = Field(ge=0, le=TOP)


class CwAsk(Payload):
    exam: str = Field(max_length=40)
    mode: Literal['weightage', 'chapter_pick']
    chapters: list[Ch] = Field(min_length=1, max_length=300)
    total: int | None = Field(default=None, ge=1, le=TOP)
    counts: Counts | None = None
    more: list[Ch] = Field(default_factory=list, max_length=300)
    question_ids: list[Annotated[str, Field(max_length=40)]] | None = Field(default=None, max_length=400)


class CwMake(CwAsk):
    request_key: str = Field(min_length=1, max_length=200)
    expected: list[Planned] | None = Field(default=None, max_length=300)


CONTRACTS = {'hc_cw.chapterwise_open': ('signed_in_own_switch_state', 'normal', 'read'),
             'hc_cw.student_chapters': ('signed_in_chapterwise_switch_gated', 'normal', 'read'),
             'hc_cw.review': ('signed_in_chapterwise_switch_gated_own_memory', 'normal', 'read_only_post'),
             'hc_cw.make_chapterwise': ('own_paper_only', 'control', 'request_key_same_paper')}
MODELS = {'hc_cw.review': CwAsk, 'hc_cw.make_chapterwise': CwMake}


def method_of(paper):
    """How a High Chance mock was made; an old one without the new modes reads Random or Subject, as it was."""
    return NAMES.get(paper.get('mode'), 'Random')


async def gate(u, exam):
    if exam != HC.EXAM:
        raise HTTPException(422, HC.NO_EXAM)
    if not await allowed(u):
        raise HTTPException(403, CLOSED)


async def seen_all(user_id):
    """{list question: when he last had it} over ALL the High Chance mocks he started (made and never started does not count). Kept per
    student and brought up to date from the attempts started since the last count (plan Phase 3: as fast at 500 mocks as at 5); the
    same answer as reading every mock again. If his number of started attempts is not what the memory expects (one with an older time
    came in, or one went away, or a start's time moved: their count and their start seconds added up are checked), everything is counted
    again once; and once a day in any case, so it can never stay wrong for long."""
    m = await memory.find_one({'_id': user_id}) or {}
    if m and now() - (m.get('full_at') or 0) > FULL:
        m = {}
    out = await _count(user_id, m)
    return out if out is not None else await _count(user_id, {})


async def _count(user_id, m):
    out, upto = {h: at for h, at in m.get('seen') or []}, m.get('upto')
    done = {tuple(x) for x in m.get('recent') or []}   # starts already counted inside the re-read window
    started, read, new, plus = {}, [], 0, 0
    async for a in attempts.find({'user_id': user_id, 'started_at': {'$gte': upto - SKEW} if upto is not None else {'$gt': 0}},
                                 {'_id': 0, 'set_id': 1, 'started_at': 1}):
        read.append((a.get('set_id'), a['started_at']))
        if read[-1] in done:
            continue
        new, plus = new + 1, plus + int(a['started_at'])
        if a.get('set_id') and isinstance(a['started_at'], (int, float)):
            started[a['set_id']] = max(started.get(a['set_id'], 0), a['started_at'])
    total, whole = m.get('n', 0) + new, m.get('s', 0) + plus
    if m:   # his started attempts as the memory expects: how many, and their start seconds added up
        g = await attempts.aggregate([{'$match': {'user_id': user_id, 'started_at': {'$gt': 0}}},
                                      {'$group': {'_id': None, 'n': {'$sum': 1}, 's': {'$sum': {'$trunc': '$started_at'}}}}]).to_list(1)
        if (g[0]['n'], int(g[0]['s'])) != (total, whole) if g else (total, whole) != (0, 0):
            return None
    if not new:
        return out
    ids = list(started)
    for n in range(0, len(ids), 1000):
        async for p in papers.find({'user_id': user_id, 'test_kind': 'high_chance', 'id': {'$in': ids[n:n + 1000]}}, {'_id': 0, 'id': 1, 'items.hc_id': 1}):
            at = started[p['id']]
            for i in p.get('items') or []:
                if i.get('hc_id'):
                    out[i['hc_id']] = max(out.get(i['hc_id'], 0), at)
    top = max([upto or 0] + [at for _, at in read if isinstance(at, (int, float))])
    await memory.update_one({'_id': user_id}, {'$set': {'seen': [[h, at] for h, at in out.items()], 'upto': top, 'n': total, 's': whole, 'at': now(),
                                                        **({} if m else {'full_at': now()}),
                                                        'recent': [[s, at] for s, at in read if isinstance(at, (int, float)) and at >= top - SKEW]}}, upsert=True)
    return out


async def lists(subjects):
    """{subject: ({chapter key: [list question ids in list order]}, {chapter key: name})} for open subjects only."""
    st, out = await HC.state(), {}
    for s in subjects:
        if s not in SUBJECTS:
            raise HTTPException(422, HC.GONE)   # a subject of another exam
        if not st['open'][s]:
            raise HTTPException(422, HC.SHUT.format(s=SHORT[s]))
        t, pool = await table(s), {}
        for i, k, _ in t['items']:
            if k:
                pool.setdefault(k, []).append(i)
        out[s] = (pool, {c['key']: c['name'] for c in t['chapters']})
    return out, st['revision']


def weightage(b, ticked, have):
    """{(subject, key): n} for a weightage ask: the whole paper in one share, or each subject's count among its own chapters."""
    more = {(c.subject, c.key) for c in b.more} & set(ticked)
    if (b.total is None) == (b.counts is None):
        raise HTTPException(422, HC.NONE_ASKED)
    asked = {'all': b.total} if b.total is not None else {s: n for s, n in b.counts.model_dump().items() if n}
    if not asked or not sum(asked.values()):
        raise HTTPException(422, HC.NONE_ASKED)
    if sum(asked.values()) > TOP:
        raise HTTPException(422, HC.TOO_MANY)
    if HC.PER_SUBJECT and b.counts is not None and max(asked.values()) > HC.PER_SUBJECT:
        raise HTTPException(422, HC.TOO_MANY_SUBJECT)
    give = {}
    for s, n in asked.items():
        group = [t for t in ticked if s == 'all' or t[0] == s]
        if not group:
            raise HTTPException(422, NO_CHAPTER.format(s=SHORT[s]))
        try:
            give.update(share([(t, have[t]) for t in group], n, more))
        except ValueError as e:
            # after a review he saw (expected sent), a share that no longer fits means the list changed: 409 and fresh counts
            raise HTTPException(409, CHANGED) if getattr(b, 'expected', None) is not None else HTTPException(422, str(e)) from None
    return give, more


async def plan(u, b):
    """What the mock would hold, chapter by chapter, with nothing written: (view, pools, seen, picked ids or None)."""
    if (b.question_ids is not None) if b.mode == 'weightage' else (b.total is not None or b.counts is not None or bool(b.more)):
        raise HTTPException(422, MIXED)
    ticked = list(dict.fromkeys((c.subject, c.key) for c in b.chapters))
    L, revision = await lists(sorted({s for s, _ in ticked}, key=SUBJECTS.index))
    if any(k not in L[s][0] for s, k in ticked):
        raise HTTPException(409, CHANGED)
    have = {t: len(L[t[0]][0][t[1]]) for t in ticked}
    seen, picked, more = await seen_all(u['id']), None, set()
    if b.mode == 'weightage':
        give, more = weightage(b, ticked, have)
    else:
        picked = b.question_ids or []
        if not picked:
            raise HTTPException(422, HC.NONE_ASKED)
        if len(picked) > TOP:
            raise HTTPException(422, HC.TOO_MANY)
        where = {i: (s, k) for s, (pool, _) in L.items() for k, got in pool.items() for i in got}
        if len(set(picked)) != len(picked) or any(where.get(i) not in have for i in picked):
            raise HTTPException(409, HC.GONE)
        give = Counter(where[i] for i in picked)
    rows = []
    for t in ticked:
        s, k = t
        n, got = give.get(t, 0), L[s][0][k]
        new = min(n, sum(i not in seen for i in got)) if picked is None else sum(where[i] == t and i not in seen for i in picked)
        rows.append({'subject': s, 'key': k, 'name': L[s][1].get(k, k), 'have': have[t], 'n': n, 'more': t in more, 'new': new, 'again': n - new})
    counts = {s: sum(r['n'] for r in rows if r['subject'] == s) for s in SUBJECTS}
    count = sum(counts.values())
    view = {'mode': b.mode, 'rows': rows, 'count': count, 'counts': counts, 'maximum': count * 4,
            'minutes': min(HC.CUT, minutes_for(counts, await rates())), 'revision': revision}
    return view, L, seen, picked


@router.get('/chapterwise/open')
async def chapterwise_open(exam: str = Query(HC.EXAM, max_length=40), u=Depends(current)):
    """Whether chapter-wise is open for this student. Always 200, so a page where it is closed makes no failed call."""
    if exam != HC.EXAM:
        raise HTTPException(422, HC.NO_EXAM)
    return {'open': await allowed(u)}


@router.get('/chapters')
async def student_chapters(exam: str = Query(HC.EXAM, max_length=40), u=Depends(current)):
    """Each open subject's chapters with MCQ / numerical counts and their question ids in list order (questions without a chapter are not in chapter-wise)."""
    await gate(u, exam)
    st, out = await HC.state(), []
    for s in SUBJECTS:
        if st['open'][s]:
            t, ids = await table(s), {}
            for i, k, _ in t['items']:
                if k:
                    ids.setdefault(k, []).append(i)
            out.append({'name': s, 'short': SHORT[s], 'without_chapter': t['none']['total'],
                        'chapters': [{**{k: c[k] for k in ('key', 'name', 'mcq', 'numerical', 'total')}, 'ids': ids.get(c['key'], [])} for c in t['chapters']]})
    from . import syllabus as SY
    return {'exam': HC.EXAM, 'revision': st['revision'], 'max_questions': TOP, 'minutes_per_question': await rates(), 'subjects': out, 'syllabus': SY.listing()}


@router.post('/chapterwise/review')
async def review(b: CwAsk, u=Depends(current)):
    """The review box: per chapter how many, how many new and again, total marks and minutes. Makes no paper."""
    await gate(u, b.exam)
    return (await plan(u, b))[0]


@router.post('/chapterwise/papers')
async def make_chapterwise(b: CwMake, u=Depends(current)):
    """The mock after "Haan, mock banao". If the counts changed since the review he saw, 409 and he sees the new review."""
    await gate(u, b.exam)
    if not KEY.fullmatch(b.request_key):
        raise HTTPException(422, HC.BAD_KEY)
    pid = HC.paper_id(u, b.request_key)
    if await papers.find_one({'id': pid, 'user_id': u['id']}, {'_id': 0, 'id': 1}):
        return {'set_id': pid}
    view, L, seen, picked = await plan(u, b)
    shown = sorted((r['subject'], r['key'], r['n']) for r in view['rows'] if r['n'])
    if b.expected is not None and sorted((p.subject, p.key, p.n) for p in b.expected if p.n) != shown:
        raise HTTPException(409, CHANGED)
    rng = random.SystemRandom()
    chosen = list(picked) if picked is not None else [i for r in view['rows'] if r['n'] for i in take(L[r['subject']][0][r['key']], r['n'], seen, rng)]
    extra = {'chapters': [{k: r[k] for k in ('subject', 'key', 'name', 'n')} for r in view['rows'] if r['n']],
             'more': [{'subject': r['subject'], 'key': r['key']} for r in view['rows'] if r['more']],
             'asked': {'total': b.total} if b.total is not None else {'counts': b.counts.model_dump()} if b.counts else {'questions': len(chosen)}}
    return await HC.store(u, b.exam, b.request_key, b.mode, chosen, extra=extra, label='Chapter-wise')
