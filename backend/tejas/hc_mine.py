"""High Chance 900, Phase 5: "Mere High Chance mocks". The student's own High Chance mocks of every way (Random, Subject, Weightage,
Khud chuno; made on the website or in the app, one door makes them all), newest first, in pages. Each carries its number in the order it
was made (read, never written: no old record changes), its way, Start / Resume / Result from his last own attempt (a Mistake retry or a
preview never counts), its last and best score. The page also carries made / taken / best. Behind the chapter-wise switch. Reads only."""
from fastapi import APIRouter, Depends, Query

from . import high_chance as HC
from .auth import current
from .canonical import database_now
from .choice import SUBJECTS, papers
from .db import attempts
from .hc_cw import gate, method_of

router = APIRouter(prefix='/api/high-chance', tags=['High chance my mocks'])
CONTRACTS = {'hc_mine.my_mocks': ('signed_in_chapterwise_switch_gated_own_mocks', 'normal', 'read')}
MODELS = {}
SIZE = 12
MAIN = {'parent_attempt': None, 'mode': {'$nin': ['preview', 'retry']}}
SHOWN = {'_id': 0, 'id': 1, 'title': 1, 'mode': 1, 'count': 1, 'maximum': 1, 'counts': 1, 'created_at': 1, 'rules.minutes': 1, 'chapters.n': 1}


def finished(a, t):
    return a['status'] != 'active' or bool(a.get('deadline')) and a['deadline'] <= t


async def tries_of(uid, ids, t):
    """{mock id: his own attempts summed up}: the last one (by start), whether one finished, the best score and its maximum, how many."""
    out = {}
    for n in range(0, len(ids), 1000):
        async for a in attempts.find({'user_id': uid, 'set_id': {'$in': ids[n:n + 1000]}, **MAIN},
                                     {'_id': 0, 'id': 1, 'set_id': 1, 'status': 1, 'deadline': 1, 'summary.score': 1, 'summary.maximum': 1}
                                     ).sort([('started_at', 1), ('id', 1)]):
            o = out.setdefault(a['set_id'], {'last': None, 'done': False, 'best': None, 'of': None, 'tries': 0})
            s = a.get('summary') or {}
            if s.get('score') is not None and (o['best'] is None or s['score'] > o['best']):
                o['best'], o['of'] = s['score'], s.get('maximum')
            o.update(last=a, tries=o['tries'] + 1, done=o['done'] or finished(a, t))
    return out


def row_of(p, number, o, t):
    a = (o or {}).get('last')
    state = 'start' if not a else 'result' if finished(a, t) else 'resume'
    status = None if not a else 'active' if state == 'resume' else 'expired' if a['status'] == 'active' else 'completed' if a.get('summary') else 'grading'
    return {'number': number, 'paper_id': p['id'], 'title': p['title'], 'kind': method_of(p), 'mode': p.get('mode'), 'questions': p.get('count', 0),
            'maximum': p.get('maximum'), 'minutes': (p.get('rules') or {}).get('minutes'), 'chapters': len(p.get('chapters') or []),
            'subjects': {s: n for s in SUBJECTS if (n := (p.get('counts') or {}).get(s))}, 'created_at': p['created_at'], 'state': state,
            'attempt': {'id': a['id'], 'status': status, 'deadline': a.get('deadline') or 0} if a else None,
            'score': (a.get('summary') or {}).get('score') if a else None, 'best': (o or {}).get('best'), 'tries': (o or {}).get('tries', 0)}


def best_of(order, tries):
    """The mock with his best share of the marks (a later mock wins a tie)."""
    top = None
    for number, pid in enumerate(order, 1):
        o = tries.get(pid)
        if o and o['best'] is not None and o['of']:
            pct = round(o['best'] * 100 / o['of'])
            if top is None or pct >= top['percent']:
                top = {'number': number, 'paper_id': pid, 'score': o['best'], 'maximum': o['of'], 'percent': pct}
    return top


@router.get('/my-mocks')
async def my_mocks(exam: str = Query(HC.EXAM, max_length=40), page: int = Query(1, ge=1, le=10000), per_page: int = Query(SIZE, ge=1, le=50),
                   u=Depends(current)):
    await gate(u, exam)
    t = await database_now()
    order = [p['id'] async for p in papers.find({'user_id': u['id'], 'test_kind': 'high_chance'}, {'_id': 0, 'id': 1}).sort([('created_at', 1), ('id', 1)])]
    total, tries = len(order), await tries_of(u['id'], order, t)
    newest = order[::-1][(page - 1) * per_page:page * per_page]
    docs = {p['id']: p async for p in papers.find({'id': {'$in': newest}, 'user_id': u['id']}, SHOWN)}
    items = [row_of(docs[pid], total - (page - 1) * per_page - k, tries.get(pid), t) for k, pid in enumerate(newest) if pid in docs]
    return {'exam': HC.EXAM, 'items': items, 'page': page, 'per_page': per_page, 'total': total, 'pages': max(1, -(-total // per_page)),
            'counts': {'made': total, 'taken': sum(1 for o in tries.values() if o['done']), 'best': best_of(order, tries)}, 'server_now': t}
