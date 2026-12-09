"""Run Your Institute, pocket 8a: papers. A teacher writes questions by hand (or pastes a whole typed paper, read by JeeLive's own
Master parser, no AI): single-correct MCQ and whole-number answers, optional pictures, the key and an optional solution, in the exact
question shape JeeLive's player already plays. A paper is private to its institute (its own collection: never a JeeLive set, catalogue,
bank, Matched or search) and is only a draft: releasing it to a batch (inst_work.py) freezes a copy, so later edits never change a test
that was given. Teachers change their own papers; owner and managers change every paper. Pictures are kept in JeeLive's storage with a
JeeLive file record (kind rendered_png), so the player shows them exactly as it shows Master's written questions."""
import hashlib
import io
import math
from typing import Literal, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Path, Response, UploadFile
from pydantic import Field
from starlette.concurrency import run_in_threadpool

import tejas_storage as store

from .. import written as W
from ..db import SafeIndexes, db, files, now, uid
from ..request_contracts import Payload
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/papers', tags=['Run Your Institute'])
papers = db.tejas_inst_papers
ID = r'^[0-9a-f-]{36}$'
QID = Path(pattern=ID)  # FastAPI binds a Path object to one name; use only for `qid`
MAX_Q = 200
MINUTES = {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2, 'Maths': 3.2}   # a question's suggested time; other subjects 2.4
LOCKED = "JeeLive's questions cannot be changed here. If one is wrong, report it to JeeLive from the paper."
PHOTO_MAX = 6 * 1024 * 1024
_STAFF = 'institute_staff_teacher_own_papers'
CONTRACTS = {
    'inst_papers.list_papers': (_STAFF, 'normal', 'read'),
    'inst_papers.new_paper': (_STAFF, 'control', 'new_record'),
    'inst_papers.read_paper': (_STAFF, 'normal', 'read'),
    'inst_papers.change_paper': (_STAFF, 'control', 'revision_checked'),
    'inst_papers.save_question': (_STAFF, 'control', 'revision_checked'),
    'inst_papers.remove_question': (_STAFF, 'control', 'revision_checked'),
    'inst_papers.move_question': (_STAFF, 'control', 'revision_checked'),
    'inst_papers.paste': (_STAFF, 'control', 'revision_checked'),
    'inst_papers.upload_photo': (_STAFF, 'control', 'new_record'),
    'inst_papers.read_photo': (_STAFF, 'normal', 'read'),
    'inst_papers.remove_paper': (_STAFF, 'control', 'soft_remove'),
}


class NewPaper(Payload):
    title: str = Field(min_length=2, max_length=120)
    subject: str = Field(default='', max_length=40)


class PaperChange(Payload):
    title: Optional[str] = Field(default=None, min_length=2, max_length=120)
    subject: Optional[str] = Field(default=None, max_length=40)
    revision: int = Field(ge=1)


class Option(Payload):
    text: str = Field(default='', max_length=4000)
    image: str = Field(default='', max_length=40)


class Question(Payload):
    id: str = Field(default='', max_length=40)
    subject: str = Field(min_length=1, max_length=40)
    chapter: str = Field(default='', max_length=120)
    text: str = Field(default='', max_length=20000)
    image: str = Field(default='', max_length=40)
    type: Literal['mcq', 'integer']
    options: list[Option] = Field(default_factory=list, max_length=4)
    answer: str = Field(min_length=1, max_length=24)
    solution: str = Field(default='', max_length=20000)
    solution_image: str = Field(default='', max_length=40)
    revision: int = Field(ge=1)


class Move(Payload):
    to: int = Field(ge=1, le=MAX_Q)
    revision: int = Field(ge=1)


class Paste(Payload):
    text: str = Field(min_length=10, max_length=200000)
    subject: str = Field(default='', max_length=40)
    revision: int = Field(ge=1)


class Revision(Payload):
    revision: int = Field(ge=1)


MODELS = {'inst_papers.new_paper': NewPaper, 'inst_papers.change_paper': PaperChange, 'inst_papers.save_question': Question,
          'inst_papers.remove_question': Revision, 'inst_papers.move_question': Move, 'inst_papers.paste': Paste, 'inst_papers.remove_paper': Revision}
LIMITS = {'inst_papers.save_question': 192 * 1024, 'inst_papers.paste': 512 * 1024}


def _counts(qs):
    return {'questions': len(qs), 'to_fix': sum(1 for q in qs if q.get('flag')), 'subjects': sorted({q['subject'] for q in qs if q.get('subject')})}


def _summary(p, names, me):
    return {'id': p['id'], 'title': p['title'], 'subject': p.get('subject', ''), 'revision': p['revision'], 'updated_at': p['updated_at'],
            'by': {'id': p['by'], 'name': names.get(p['by'], 'Staff')}, 'mine': p['by'] == me, 'released': p.get('released', 0), **_counts(p['questions'])}


def _jeelive_view(q):
    from ..choice import listed
    j, shown = q['jeelive'], listed(q) or ('', [])
    return {'source': j['source'], 'unit': j.get('unit', ''), 'level': j.get('level'), 'number': j.get('number'), 'pictures': len(shown[1]), 'words': shown[0]}


def _question_view(q):
    if q.get('jeelive'):
        return {**{k: q.get(k) for k in ('id', 'number', 'subject', 'chapter', 'type', 'answer')}, 'text': '', 'solution': '', 'flag': '',
                'options': {}, 'input': None, 'images': [], 'pdf': False, 'pictures': [], 'solution_pictures': [], 'cut': 0,
                'labels': list(q.get('options') or {}), 'jeelive': _jeelive_view(q)}
    return {**{k: q.get(k) for k in ('id', 'number', 'subject', 'chapter', 'type', 'text', 'options', 'answer', 'solution', 'flag')},
            'input': q.get('input'), 'images': [r['file_id'] for k in ('q_refs', 's_refs') for r in q.get(k, [])],
            'pdf': bool(q.get('pdf')), 'pictures': [r['file_id'] for r in q.get('q_refs', [])], 'solution_pictures': [r['file_id'] for r in q.get('s_refs', [])],
            'labels': list(q.get('options') or {}) or list(q.get('pdf_labels') or []), 'cut': len(q.get('c_refs', []))}


def plan(qs):
    """The paper at a glance for the builder: questions per subject (own and JeeLive's) and the suggested time."""
    by = {}
    for q in qs:
        b = by.setdefault(q.get('subject') or 'Other', {'subject': q.get('subject') or 'Other', 'count': 0, 'mcq': 0, 'integer': 0, 'jeelive': 0})
        b['count'] += 1; b['integer' if q.get('type') == 'integer' else 'mcq'] += 1; b['jeelive'] += bool(q.get('jeelive'))
    return {'subjects': list(by.values()), 'minutes': math.ceil(round(sum(MINUTES.get(s, 2.4) * b['count'] for s, b in by.items()), 6)), 'per_question': MINUTES}


def problems(p):
    """Why this paper cannot be given to a batch yet (empty when it can)."""
    qs = p['questions']
    if not qs:
        return ['Add at least one question.']
    flagged = [q for q in qs if q.get('flag')]
    return [f"{len(flagged)} question{'s' if len(flagged) != 1 else ''} to fix: " + ', '.join(f"Q{q['number']}" for q in flagged[:10])] if flagged else []


async def _paper(iid, rid):
    p = await papers.find_one({'id': rid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not p:
        raise HTTPException(404, 'This paper is not in your institute.')
    return p


def _may_change(u, m, p):
    if m['role'] not in S.MANAGE and p['by'] != u['id']:
        raise HTTPException(403, 'A teacher changes only the papers he made. Ask a manager for the rest.')


async def _save(p, questions, expect, extra=None):
    for i, q in enumerate(questions, 1):
        q['number'] = q['solution_number'] = i
    done = await papers.update_one({'id': p['id'], 'revision': expect, 'status': 'active'},
                                   {'$set': {'questions': questions, 'updated_at': now(), **(extra or {})}, '$inc': {'revision': 1}})
    if not done.modified_count:
        raise HTTPException(409, 'This paper changed a moment ago (maybe on another screen). Reload and try again.')
    return expect + 1


async def _own_photos(iid, pid, ids):
    ids = {x for x in ids if x}
    if ids and await files.count_documents({'id': {'$in': list(ids)}, 'set_id': pid, 'institute_id': iid}) != len(ids):
        raise HTTPException(422, 'A picture belongs to another paper. Add it again here.')


async def _built(body, number, qid):
    W.check_input(body, '')
    flag = '' if await W.math_ok(body.text, body.solution, *(o.text for o in body.options)) else 'The maths between $ signs could not be read.'
    return W.build(body, number, qid, flag)


@router.get('')
async def list_papers(iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.STAFF)
    rows = await papers.find({'institute_id': iid, 'status': 'active'}, {'_id': 0}).sort('updated_at', -1).to_list(500)
    names = await S.names({p['by'] for p in rows}, iid)
    return {'items': [_summary(p, names, u['id']) for p in rows]}


@router.post('')
async def new_paper(body: NewPaper, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.STAFF)
    if await papers.count_documents({'institute_id': iid, 'status': 'active'}) >= 2000:
        raise HTTPException(409, 'Your institute has 2000 papers. Remove old ones first.')
    p = {'id': uid(), 'institute_id': iid, 'title': S.text(body.title), 'subject': S.text(body.subject), 'questions': [], 'revision': 1,
         'status': 'active', 'by': u['id'], 'created_at': now(), 'updated_at': now(), 'released': 0}
    await papers.insert_one(dict(p))
    return {'item': _summary(p, {u['id']: 'You'}, u['id']), 'message': f'Paper "{p["title"]}" made. Add its questions.'}


@router.get('/{rid}')
async def read_paper(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    p = await _paper(iid, rid)
    names = await S.names({p['by']}, iid)
    return {**_summary(p, names, u['id']), 'questions': [_question_view(q) for q in p['questions']], 'problems': problems(p),
            'plan': plan(p['questions']) if (await S.settings())['parts']['bank'] else None,
            'can_change': m['role'] in S.MANAGE or p['by'] == u['id']}


@router.patch('/{rid}')
async def change_paper(body: PaperChange, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    p = await _paper(iid, rid)
    _may_change(u, m, p)
    sets = {k: S.text(v) for k, v in (('title', body.title), ('subject', body.subject)) if v is not None}
    if body.title is not None and len(sets['title']) < 2:
        raise HTTPException(422, 'Give the paper a name.')
    rev = await _save(p, p['questions'], body.revision, sets)
    return {'revision': rev, 'message': 'Saved.'}


@router.post('/{rid}/questions')
async def save_question(body: Question, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    p = await _paper(iid, rid)
    _may_change(u, m, p)
    await _own_photos(iid, rid, [body.image, body.solution_image, *(o.image for o in body.options)])
    qs = list(p['questions'])
    w = W.QuestionInput.model_construct(id='', subject=S.text(body.subject), chapter=S.text(body.chapter), text=body.text, image=body.image,
                                        type=body.type, options=[W.OptionInput.model_construct(text=o.text, image=o.image) for o in body.options],
                                        answer=body.answer, solution=body.solution, solution_image=body.solution_image)
    if body.id:
        at = next((i for i, q in enumerate(qs) if q['id'] == body.id), None)
        if at is None:
            raise HTTPException(404, 'This question is no longer in the paper. Reload.')
        if qs[at].get('jeelive'):
            raise HTTPException(422, LOCKED)
        qs[at] = await _built(w, at + 1, body.id)
        note = f'Question {at + 1} saved.'
    else:
        if len(qs) >= MAX_Q:
            raise HTTPException(409, f'A paper holds up to {MAX_Q} questions. Make a second paper.')
        qs.append(await _built(w, len(qs) + 1, uid()))
        note = f'Question {len(qs)} added.'
    rev = await _save(p, qs, body.revision)
    return {'revision': rev, 'message': note}


@router.post('/{rid}/questions/{qid}/remove')
async def remove_question(body: Revision, iid: str = S.IID, rid: str = S.RID, qid: str = QID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    p = await _paper(iid, rid)
    _may_change(u, m, p)
    qs = [q for q in p['questions'] if q['id'] != qid]
    if len(qs) == len(p['questions']):
        raise HTTPException(404, 'This question is no longer in the paper. Reload.')
    return {'revision': await _save(p, qs, body.revision), 'message': 'Question removed.'}


@router.post('/{rid}/questions/{qid}/move')
async def move_question(body: Move, iid: str = S.IID, rid: str = S.RID, qid: str = QID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    p = await _paper(iid, rid)
    _may_change(u, m, p)
    qs = list(p['questions'])
    at = next((i for i, q in enumerate(qs) if q['id'] == qid), None)
    if at is None:
        raise HTTPException(404, 'This question is no longer in the paper. Reload.')
    q = qs.pop(at)
    qs.insert(min(body.to, len(qs) + 1) - 1, q)
    return {'revision': await _save(p, qs, body.revision), 'message': f'Moved to number {min(body.to, len(qs))}.'}


@router.post('/{rid}/paste')
async def paste(body: Paste, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    p = await _paper(iid, rid)
    _may_change(u, m, p)
    parsed = W.parse_paper(body.text, S.text(body.subject) or p.get('subject') or '')
    if not parsed:
        raise HTTPException(422, 'No numbered questions were found. Number each question like "1." or "Q1." and try again.')
    qs = list(p['questions'])
    if len(parsed) + len(qs) > MAX_Q:
        raise HTTPException(422, f'A paper holds up to {MAX_Q} questions; this would make {len(parsed) + len(qs)}.')
    for x in parsed:
        if not x['flag'] and not x['subject']:
            x['flag'] = 'Choose the subject.'
        if x['type'] == 'mcq' and len(x['options']) > 4 and not x['flag']:
            x['flag'] = 'Keep four options.'
        if not x['flag'] and not await W.math_ok(x['text'], x['solution'], *(o['text'] for o in x['options'])):
            x['flag'] = 'The maths between $ signs could not be read.'
        w = W.QuestionInput.model_construct(id='', subject=x['subject'] or 'General', chapter='', text=x['text'], image='', type=x['type'],
                                            options=[W.OptionInput.model_construct(**o) for o in x['options']], answer=x['answer'],
                                            solution=x['solution'], solution_image='')
        qs.append(W.build(w, len(qs) + 1, uid(), x['flag']))
    rev = await _save(p, qs, body.revision)
    flags = sum(1 for x in parsed if x['flag'])
    return {'revision': rev, 'added': len(parsed), 'flags': flags,
            'message': f"{len(parsed)} questions added." + (f' {flags} marked to fix.' if flags else ' All of them look complete.')}


def _to_png(data):
    from PIL import Image
    img = Image.open(io.BytesIO(data))
    if img.format not in ('PNG', 'JPEG', 'MPO', 'WEBP'):
        raise ValueError('format')
    img.load()
    if img.width * img.height > 40_000_000:
        raise ValueError('too large')
    img = img.convert('RGBA' if img.mode in ('RGBA', 'LA', 'P') else 'RGB')
    out = io.BytesIO()
    img.save(out, 'PNG', optimize=True)
    return out.getvalue(), img.width, img.height


@router.post('/{rid}/photos')
async def upload_photo(iid: str = S.IID, rid: str = S.RID, file: UploadFile = File(...), u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    p = await _paper(iid, rid)
    _may_change(u, m, p)
    raw = await file.read(PHOTO_MAX + 1)
    if len(raw) > PHOTO_MAX:
        raise HTTPException(413, 'Choose a picture under 6 MB.')
    try:
        png, w, h = await run_in_threadpool(_to_png, raw)
    except Exception:  # noqa: BLE001
        raise HTTPException(422, 'Choose a PNG, JPG or WebP picture.') from None
    from ..png_small import shrink_many
    png = (await run_in_threadpool(shrink_many, [png]))[0]
    fid = uid()
    try:
        path = await run_in_threadpool(store.put_object, f'institutes/{iid}/papers/{rid}/{fid}.png', png, 'image/png')
    except Exception:  # noqa: BLE001
        raise HTTPException(503, 'The picture could not be stored just now. Try again in a minute.', headers={'Retry-After': '30'}) from None
    await files.insert_one({'id': fid, 'set_id': rid, 'institute_id': iid, 'path': path, 'kind': 'rendered_png', 'sha256': hashlib.sha256(png).hexdigest(),
                            'width': w, 'height': h, 'filename': (file.filename or 'picture')[:120], 'created_at': now(), 'created_by': u['id']})
    return {'id': fid, 'width': w, 'height': h}


@router.get('/{rid}/photos/{fid}')
async def read_photo(iid: str = S.IID, rid: str = S.RID, fid: str = Path(pattern=ID), u=Depends(S.account)):
    await S.need(iid, u, S.STAFF)
    f = await files.find_one({'id': fid, 'set_id': rid, 'institute_id': iid}, {'_id': 0, 'path': 1})
    if not f:
        raise HTTPException(404, 'Picture not found.')
    return Response(await run_in_threadpool(store.get_object, f['path']), media_type='image/png', headers={'Cache-Control': 'private, max-age=3600'})


@router.post('/{rid}/remove')
async def remove_paper(body: Revision, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    p = await _paper(iid, rid)
    _may_change(u, m, p)
    done = await papers.update_one({'id': rid, 'revision': body.revision, 'status': 'active'}, {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
    if not done.modified_count:
        raise HTTPException(409, 'This paper changed a moment ago. Reload and try again.')
    return {'message': f'"{p["title"]}" removed. Tests already given from it stay as they were.'}


async def indexes():
    i = SafeIndexes(papers)
    await i.create_index('id', unique=True)
    await i.create_index([('institute_id', 1), ('status', 1), ('updated_at', -1)])
