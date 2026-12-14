"""Phase 2 · "Ek hi hal": where a question has its own solution (written in the upload, or its picture), students see only that one; the
AI's solution is kept, never deleted, only not shown. Behind the owner's switch "Sirf mera hal dikhao" (Off at first: then everything is
exactly as before). Places it covers: the result page's saved AI solutions and the result PDF, the Solution button during a paper, and the
PYQ Google pages (there the AI's steps go and the paper's own solution picture stays). Before he turns it On, audit() lists where both show
today: counts and 5 examples per place. Writing new AI solutions is already paused site-wide, and the owner's manual solving skips a
question with its own solution."""
import time

from fastapi import APIRouter, Depends

from .auth import owner
from .db import audit as log_audit
from .db import db, now
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin', tags=['One solution'])
FLAGS = db.tejas_site_flags
KEY = 'one_solution'
CONTRACTS = {'one_solution.owner_view': ('owner_only_one_solution', 'normal', 'read'),
             'one_solution.owner_switch': ('owner_only_one_solution', 'control', 'idempotent_set_audited')}
_cache = {}


class Switch(Payload):
    on: bool


MODELS = {'one_solution.owner_switch': Switch}


def own(q):
    """The question's own solution: a written one, its solution picture or that picture's text (manual_solutions.preserved's rule; in an
    answer-key-only book those pictures are key crops)."""
    if q.get('solution_kind') == 'answer_key_only':
        return False
    return bool((q.get('solution') or '').strip()) or bool(q.get('s_refs')) or bool((q.get('solution_accessible_text') or '').strip())


async def on():
    hit = _cache.get('on')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    value = bool(((await FLAGS.find_one({'_id': KEY}, {'on': 1})) or {}).get('on'))
    _cache['on'] = (time.monotonic() + 5, value)
    return value


async def hides(q):
    """True when this question's AI solution must not be shown now."""
    return own(q) and await on()


def _own_match(prefix='questions.'):
    return {'$or': [{f'{prefix}s_refs.0': {'$exists': True}}, {f'{prefix}solution': {'$regex': r'\S'}}, {f'{prefix}solution_accessible_text': {'$regex': r'\S'}}],
            f'{prefix}solution_kind': {'$ne': 'answer_key_only'}}


async def audit():
    """Where a student sees both solutions today: per place the count and 5 examples (paper, question)."""
    base = [{'$match': {'exam': 'JEE Main', 'status': 'published', 'archived': {'$ne': True}}}, {'$unwind': '$questions'},
            {'$match': {'questions.ai_solution.solution': {'$exists': True}, **_own_match()}}]
    res = {'n': 0, 'examples': []}
    async for r in db.tejas_sets.aggregate(base + [{'$facet': {'n': [{'$count': 'n'}], 'ex': [{'$limit': 5}, {'$project': {
            '_id': 0, 'title': 1, 'number': '$questions.number'}}]}}]):
        res = {'n': (r['n'] or [{'n': 0}])[0]['n'], 'examples': [{'paper': x.get('title') or '', 'number': x.get('number')} for x in r['ex']]}
    pyq = {'n': 0, 'examples': []}
    own_pyq = {}
    async for r in db.tejas_sets.aggregate([{'$match': {'exam': 'JEE Main', 'test_kind': 'pyq', 'status': 'published', 'archived': {'$ne': True}}},
                                            {'$unwind': '$questions'}, {'$match': _own_match()},
                                            {'$project': {'_id': 0, 'id': 1, 'title': 1, 'qid': '$questions.id', 'number': '$questions.number'}}]):
        own_pyq[(r['id'], r['qid'])] = r
    if own_pyq:
        async for x in db.tejas_matched_reals.find({'paper': {'$in': list({k[0] for k in own_pyq})}, 'read.solution.steps.0': {'$exists': True}},
                                                  {'paper': 1, 'qid': 1}):
            r = own_pyq.get((x.get('paper'), x.get('qid')))
            if r:
                pyq['n'] += 1
                if len(pyq['examples']) < 5:
                    pyq['examples'].append({'paper': r.get('title') or '', 'number': r.get('number')})
    return [{'key': 'results', 'name': 'Result page, result PDF aur paper ka Solution button', 'both': res['n'], 'examples': res['examples']},
            {'key': 'pyq_pages', 'name': 'PYQ Google pages', 'both': pyq['n'], 'examples': pyq['examples']}]


@router.get('/one-solution')
async def owner_view(u=Depends(owner)):
    d = await FLAGS.find_one({'_id': KEY}) or {}
    return {'on': bool(d.get('on')), 'at': d.get('at'), 'places': await audit(),
            'note': 'Naya AI hal likhna abhi poori site par band hai; aapka manual solve apne hal wale sawaal ko chhod deta hai.'}


@router.put('/one-solution')
async def owner_switch(body: Switch, u=Depends(owner)):
    """"Sirf mera hal dikhao": On = only the question's own solution where it has one (the AI's is kept); Off = as before."""
    await FLAGS.update_one({'_id': KEY}, {'$set': {'on': body.on, 'at': now(), 'by': u['id']}}, upsert=True)
    _cache.clear()
    from . import seo_pyq
    seo_pyq._cache.clear()
    await log_audit(u['id'], 'One solution switch', KEY, 'on' if body.on else 'off')
    return {'on': body.on, 'message': 'On: jahan apna hal hai, wahan sirf wahi dikhega. AI ka hal delete nahi hua.' if body.on else 'Off: sab pehle jaisa.'}
