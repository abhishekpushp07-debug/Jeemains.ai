"""Score 200 student routes: the open series, their Live original mocks and the student's own weightage papers."""
from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import Field

from . import t200_papers as P
from .auth import current
from .choice import papers
from .db import attempts
from .request_contracts import Payload
from .t200_store import SERIES, col
from .exam_profile import profile as _exam_profile
SCORE = _exam_profile()['score_name']   # 'Score 200' (JeeLive) / 'Score 650' (NEET UG)

router = APIRouter(prefix='/api/score200', tags=[f'{SCORE}'])
SER = Path(pattern=r'^(bloodline|wingfire)$')


class MakePaper(Payload):
    mock: int | None = Field(default=None, ge=1, le=24 if _exam_profile()['paper'] < 100 else 99)
    request_key: str | None = Field(default=None, min_length=8, max_length=80, pattern=r'^[A-Za-z0-9_-]+$')


CONTRACTS = {'t200_student.home': ('any_session_open_series_metadata_only', 'normal', 'read'),
             't200_student.series_page': ('own_student_score200_attempts_and_papers', 'normal', 'read'),
             't200_student.make_weightage': ('own_student_weightage_paper_rate_limited', 'normal', 'request_key_same_paper')}
MODELS = {'t200_student.make_weightage': MakePaper}


async def mine(uid, ids):
    """{paper id: {last attempt}} for this student."""
    out = {}
    async for a in attempts.find({'user_id': uid, 'set_id': {'$in': list(ids)}, 'mode': {'$ne': 'preview'}},
                                 {'_id': 0, 'id': 1, 'set_id': 1, 'status': 1, 'summary': 1, 'started_at': 1, 'submitted_at': 1, 'deadline': 1}).sort('started_at', 1):
        prev = out.get(a['set_id'])
        best = max([x for x in ((prev or {}).get('best'), (a.get('summary') or {}).get('score')) if x is not None], default=None)
        out[a['set_id']] = {'attempt_id': a['id'], 'status': a['status'], 'summary': a.get('summary'), 'best': best, 'tries': (prev or {}).get('tries', 0) + 1,
                            'deadline': a.get('deadline')}
    return out


@router.get('/home')
async def home(u=Depends(current)):
    rows = []
    for s in SERIES:
        b = await P.bank_of(s)
        live = bool(b.get('live'))
        ids = [m['paper_id'] async for m in col('mocks').find({'series': s, 'status': 'live'}, {'paper_id': 1})] if live else []
        done = len(await attempts.distinct('set_id', {'user_id': u['id'], 'set_id': {'$in': ids}, 'status': 'completed', 'mode': {'$ne': 'preview'}})) if ids else 0
        rows.append({'series': s, 'name': P.NAME[s], 'tag': P.TAG[s], 'live': live, 'weightage_on': live and bool(b.get('weightage_on')),
                     'mocks': len(ids), 'done': done})   # done: this student's finished original mocks (the app's "1/24 done")
    p = _exam_profile()
    return {'series': rows, 'name': SCORE, 'target': p['score_target'], 'maximum': p['score_max'], 'subjects': list(p['subjects']),
            'paper': p['paper']}   # NEET UG: Score 650 of 720 (180 × 4); JeeLive: Score 200 of 300


@router.get('/{series}')
async def series_page(series: str = SER, u=Depends(current)):
    b = await P.bank_of(series)
    open_ = bool(b.get('live'))
    live = [m async for m in col('mocks').find({'series': series, 'status': 'live'}, {'mock': 1, 'paper_id': 1}).sort('mock', 1)] if open_ else []
    made = [p async for p in papers.find({'user_id': u['id'], 'test_kind': P.KIND, 'score200.series': series},
                                         {'_id': 0, 'id': 1, 'title': 1, 'created_at': 1, 'score200': 1}).sort('created_at', -1).limit(100)] if open_ else []
    done = await mine(u['id'], [m['paper_id'] for m in live] + [p['id'] for p in made])
    by = {m['mock']: m for m in live}
    groups = {}
    from .t200_read import MOCKS
    for n in range(1, (MOCKS or max(by, default=0)) + 1):   # JeeLive 24; NEET UG: the mocks its bank has
        m = by.get(n)
        groups.setdefault(P.phase_label(n), []).append({'mock': n, 'title': f'Mock {n}', 'open': bool(m), 'paper_id': (m or {}).get('paper_id'),
                                                     'mine': done.get(m['paper_id']) if m else None})
    from .db import now
    return {'series': series, 'name': P.NAME[series], 'tag': P.TAG[series], 'live': open_, 'weightage_on': open_ and bool(b.get('weightage_on')),
            'rules': {'questions': _exam_profile()['paper'], 'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0}, 'server_now': now(),
            'phases': [{'label': k, 'mocks': v} for k, v in groups.items()], 'live_mocks': [m['mock'] for m in live],
            'weightage': [{'paper_id': p['id'], 'title': p['title'], 'created_at': p['created_at'], 'mock': (p.get('score200') or {}).get('mock'),
                           'number': (p.get('score200') or {}).get('number'), 'mine': done.get(p['id'])} for p in made]}


@router.post('/{series}/weightage')
async def make_weightage(body: MakePaper, series: str = SER, u=Depends(current)):
    try:
        return await P.make_for(u, series, body.mock, body.request_key)
    except LookupError as e:
        raise HTTPException(404, str(e)) from None
    except PermissionError as e:
        raise HTTPException(409, str(e)) from None
    except ValueError as e:
        raise HTTPException(422, str(e)) from None
