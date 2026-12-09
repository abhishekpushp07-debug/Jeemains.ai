"""Run Your Institute, second stage pocket 3: the mixed paper builder (behind the "JeeLive's questions" switch, like the bank it draws from).
A teacher mixes his own questions, JeeLive questions he picks one by one (pocket 2), and JeeLive questions drawn at random: by subject
("10 Physics, 10 Chemistry") or by chapter weightage ("3 from Kinematics, 2 from Laws of Motion"), with the bank's filters (type, level,
not yet given to a batch). Drawn questions go through the same copy, daily limit and duplicate check as picked ones. "Arrange by subject"
groups the paper in the teacher's subject order (Physics, Chemistry, Maths by default), keeping each subject's own order."""
import random
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from ..request_contracts import Payload
from . import inst_bank as B
from . import inst_papers as PA
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/papers/{rid}', tags=['Run Your Institute'])
CONTRACTS = {
    'inst_build.draw': ('institute_staff_teacher_own_papers', 'control', 'revision_checked'),
    'inst_build.arrange': ('institute_staff_teacher_own_papers', 'control', 'revision_checked'),
}
SHORT = {'Physics': 'Physics', 'Chemistry': 'Chemistry', 'Mathematics': 'Maths'}
_rnd = random.SystemRandom()


class Rule(Payload):
    subject: Optional[Literal['Physics', 'Chemistry', 'Mathematics']] = None
    unit: Optional[str] = Field(default=None, min_length=1, max_length=200)
    count: int = Field(ge=1, le=100)


class Draw(Payload):
    source: Literal['chapters', 'aits', 'high_chance', 'bloodline', 'wingfire']
    rules: list[Rule] = Field(min_length=1, max_length=30)
    type: Literal['', 'mcq', 'integer'] = ''
    level: Literal['', 'easy', 'medium', 'hard', 'extremely_hard'] = ''
    batch: Optional[str] = Field(default=None, pattern=PA.ID)
    revision: int = Field(ge=1)


class Arrange(Payload):
    order: list[str] = Field(min_length=1, max_length=12)
    revision: int = Field(ge=1)


MODELS = {'inst_build.draw': Draw, 'inst_build.arrange': Arrange}


async def _editable(iid, rid, u):
    await S.need_part('bank')
    inst, m = await S.need(iid, u, S.STAFF)
    p = await PA._paper(iid, rid)
    PA._may_change(u, m, p)
    return inst, p


@router.post('/bank/draw')
async def draw(body: Draw, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    inst, p = await _editable(iid, rid, u)
    if sum(r.count for r in body.rules) > B.ADD_MAX:
        raise HTTPException(422, f'Draw up to {B.ADD_MAX} questions at a time.')
    c = await B.catalog()
    if any(r.unit and (c.units.get(r.unit) or {}).get('source') != body.source for r in body.rules):
        raise HTTPException(409, B.GONE)
    have = {(q.get('jeelive') or {}).get('t') for q in p['questions']}
    given = await B._given(iid) if body.batch else {}
    pool = [r for r in c.refs.values() if r['s'] == body.source and r['t'] not in have and (not body.type or r['type'] == body.type)
            and (not body.level or r['lvl'] == body.level) and body.batch not in given.get(r['t'], ())]
    picked, taken, short = [], set(), []
    for rule in body.rules:
        cands = [r for r in pool if r['t'] not in taken and (not rule.subject or r['subj'] == rule.subject) and (not rule.unit or r['u'] == rule.unit)]
        take = _rnd.sample(cands, min(rule.count, len(cands)))
        taken.update(r['t'] for r in take); picked += take
        if len(take) < rule.count:
            name = c.units[rule.unit]['title'] if rule.unit else SHORT.get(rule.subject, 'Any subject')
            short.append(f'{name}: {len(take)} of {rule.count}')
    if not picked:
        raise HTTPException(409, 'No questions are left that match. Try another source or fewer filters.')
    picked.sort(key=lambda r: (B.SUBJECTS.index(r['subj']), r['o'], r['n']))
    rev = await B.add_refs(iid, inst, u, p, picked, body.revision)
    note = f'{len(picked)} question{"s" if len(picked) != 1 else ""} drawn from JeeLive.'
    return {'revision': rev, 'added': len(picked), 'short': short, 'message': note + (' Not enough left for ' + '; '.join(short) + '.' if short else '')}


@router.post('/arrange')
async def arrange(body: Arrange, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, p = await _editable(iid, rid, u)
    rank = {S.text(s): i for i, s in enumerate(body.order)}
    qs = sorted(p['questions'], key=lambda q: rank.get(q.get('subject') or '', len(rank)))
    if [q['id'] for q in qs] == [q['id'] for q in p['questions']]:
        return {'revision': p['revision'], 'message': 'The paper is already in this order.'}
    rev = await PA._save(p, qs, body.revision)
    return {'revision': rev, 'message': 'Arranged by subject.'}
