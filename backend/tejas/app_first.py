"""App-first on Android (owner, 2 Dec): one owner switch (Off until the owner turns it On), and a signed-out "glimpse" of Home's first
pages. Each glimpse read is the page's own read made as a signed-out visitor (audience "all" only), then trimmed to names, dates and
counts: no question, answer, student or attempt, and paper ids replaced by stand-ins. Nothing here writes, except the owner's switch."""
import time

from fastapi import APIRouter, Depends, HTTPException, Path, Response

from .auth import owner
from .db import audit, db, now
from .request_contracts import Payload

router = APIRouter(prefix='/api', tags=['App first'])
flags = db.tejas_site_flags
GUEST = {'id': '\x00glimpse', 'role': 'student', 'email': '', 'phone': ''}  # signed out: no restricted audience; an id no attempt can carry
SLUG = Path(pattern=r'^[a-z0-9-]{1,60}$')
_READ = ('public_switch_and_signed_out_glimpse_names_counts_only', 'normal', 'read')
CONTRACTS = {'app_first.state': _READ, 'app_first.set_switch': ('owner_only_app_first_switch', 'control', 'idempotent_set_audited'),
             'app_first.glimpse_pyq': _READ, 'app_first.glimpse_score200': _READ, 'app_first.glimpse_attempt': _READ,
             'app_first.glimpse_choice': _READ, 'app_first.glimpse_exams': _READ, 'app_first.glimpse_exam': _READ}


class Switch(Payload):
    on: bool


MODELS = {'app_first.set_switch': Switch}
_cache = {}


async def is_on():
    return bool((await flags.find_one({'_id': 'app_first'}, {'on': 1}) or {}).get('on'))


async def glimpse(key, make):
    """Only while the switch is On; one shared copy per page for 60 s (signed-out readers all see the same thing)."""
    if not await is_on():
        raise HTTPException(404, 'Not found')
    hit = _cache.get(key)
    if hit and time.monotonic() - hit[0] < 60:
        return hit[1]
    data = await make()
    _cache[key] = (time.monotonic(), data)
    return data


def stand_ins(items):
    """Paper rows keep their names and counts; their ids become g1, g2 … and nothing of any attempt is kept."""
    return [{**r, 'id': f'g{i}', 'attempt': None, 'attempt_count': 0, 'latest_result_id': None} for i, r in enumerate(items, 1)]


@router.get('/app-first')
async def state():
    return {'on': await is_on()}


@router.put('/admin/app-first')
async def set_switch(body: Switch, u=Depends(owner)):
    await flags.update_one({'_id': 'app_first'}, {'$set': {'on': body.on, 'by': u['id'], 'at': now()}}, upsert=True)
    _cache.clear()
    await audit(u['id'], 'App-first switch', 'app_first', 'on' if body.on else 'off')
    return {'on': body.on, 'message': 'Android par App-first On.' if body.on else 'Android par App-first Off. Website sabke liye aaj jaisi.'}


@router.get('/glimpse/pyq/jee-main')
async def glimpse_pyq():
    async def make():
        from .pyq import catalogue
        d = (await catalogue(Response(), GUEST)).model_dump()
        return {**d, 'items': stand_ins(d['items'])}
    return await glimpse('pyq', make)


@router.get('/glimpse/score200/home')
async def glimpse_score200():
    async def make():
        from .t200_student import home
        return await home(GUEST)
    return await glimpse('score200', make)


@router.get('/glimpse/attempt-papers/{slug}')
async def glimpse_attempt(slug: str = SLUG):
    async def make():
        from .attempt_papers import papers
        d = await papers(slug, Response(), GUEST)
        return {**d, 'items': stand_ins(d['items'])}
    return await glimpse('attempt:' + slug, make)


@router.get('/glimpse/choice/home')
async def glimpse_choice():
    async def make():
        from .choice import home
        d = await home(GUEST)
        n = iter(range(1, 10 ** 6))
        subjects = [{**s, 'chapters': [{**c, 'id': f'g{next(n)}', 'attempt': None} for c in s['chapters']]} for s in d['subjects']]
        return {**d, 'made_today': 0, 'subjects': subjects}
    return await glimpse('choice', make)


@router.get('/glimpse/catalog/exams')
async def glimpse_exams():
    async def make():
        from .structure import student_exams
        return await student_exams(GUEST)
    return await glimpse('exams', make)


@router.get('/glimpse/catalog/exams/{slug}')
async def glimpse_exam(slug: str = SLUG):
    async def make():
        from .structure import student_exam
        return await student_exam(slug, GUEST)
    return await glimpse('exam:' + slug, make)
