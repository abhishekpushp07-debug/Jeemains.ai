"""High Chance "Theek karo" (Phase 5A, point 6): the owner fills a held question's answer and chapter right on his page. The question is cut
from the same original PDF into the same private pictures, joins the subject's list once, and its held row stays, marked fixed. Nothing
is deleted. Rows held before this pocket lack the question's type and options and say so."""
import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from . import high_chance as HC
from .auth import owner
from .book_store import lock_book, original, unlock
from .db import audit, now
from .hc_syllabus import UNITS
from .hc_whole import held, item_of, picture
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/high-chance', tags=['High chance PDFs'])
CONTRACTS = {'hc_fix.fix_held': ('owner_only_high_chance_list_and_settings', 'control', 'revision_checked_update_audited')}
NUM = re.compile(r'^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$')
NO_PLACE = 'Is sawaal ki jagah page par saaf nahi mili, isliye ise yahan se nahi joda ja sakta.'
OLD = 'Yeh row pehle ki hai (sawaal ki poori jaankari nahi rakhi gayi thi). PDF dobara daalne par yeh theek hogi.'


class Fix(Payload):
    answer: str = Field(min_length=1, max_length=20)
    chapter: str = Field(min_length=1, max_length=120)
    expected_revision: int = Field(ge=0, le=10**9)


MODELS = {'hc_fix.fix_held': Fix}


def units(subject):
    return [name for _, name, _ in UNITS.get(subject, ())]   # NEET: the NMC units (hc_syllabus, Phase 29)


def fixable(h):
    return bool(h.get('type') and h.get('boxes'))


def answer_of(kind, a):
    a = a.strip()
    from .exam_profile import mcq_only, key_reason
    if mcq_only() and (kind != 'mcq' or a.upper() not in ('A', 'B', 'C', 'D')):
        raise HTTPException(422, 'NEET UG is MCQ only: four options, answer A, B, C or D.' if kind != 'mcq' else key_reason(a))
    if kind == 'mcq' and a.upper() in ('A', 'B', 'C', 'D'):
        return a.upper()
    if kind != 'mcq' and NUM.fullmatch(a):
        return a
    raise HTTPException(422, 'MCQ ka jawab A, B, C ya D; numerical ka jawab ek number.')


@router.post('/{exam}/held/{hid}/fix')
async def fix_held(exam: str, hid: str, body: Fix, u=Depends(owner)):
    """The owner's answer and official chapter for one held question: cut and added to the list."""
    HC._exam(exam)
    h = await held.find_one({'_id': hid})
    if not h:
        raise HTTPException(404, 'Yeh sawaal "Theek karo" mein nahi hai.')
    if h.get('fixed_at'):
        raise HTTPException(409, 'Yeh sawaal pehle hi list mein jud chuka hai.')
    if not h.get('type'):
        raise HTTPException(409, OLD)
    if not h.get('boxes'):
        raise HTTPException(409, NO_PLACE)
    subject = h['subject']
    if body.chapter not in units(subject):
        raise HTTPException(422, 'Chapter syllabus ki list se chuniye.')
    answer = answer_of(h['type'], body.answer)
    if await HC.items.count_documents({'subject': subject, 'removed': {'$ne': True}}) >= HC.MAX_LIST:
        raise HTTPException(409, f'{HC.SHORT[subject]} ki list bhari hai ({HC.MAX_LIST}).')
    await HC.claim(body.expected_revision, u)   # a page read before this change is stale
    book, token = await lock_book(h['book_id'])
    try:
        if book.removed:
            raise HTTPException(409, 'Is PDF ko hataya ja chuka hai.')
        source = await original(book)
        q = {'page': h['page'], 'number': h['number'], 'type': h['type'], 'options': h.get('options') or [], 'text': h.get('full_text') or h.get('text') or '',
             'answer': answer, 'chapter': body.chapter, **({'label': h['label']} if h.get('label') else {})}
        q_refs = [r for p, b in h['boxes'] if (r := await picture(book, source, p, b))]
        if not q_refs:
            raise HTTPException(409, NO_PLACE)
        s_refs = [r for p, b in h.get('solutions') or [] if (r := await picture(book, source, p, b))]
        last = await HC.items.find_one({'subject': subject}, {'_id': 0, 'position': 1}, sort=[('position', -1)])
        t = now()
        row = item_of(book, subject, int(hid.rsplit(':', 1)[1]), q, q_refs, s_refs, (last or {}).get('position', 0) + 1, t)
        try:
            await HC.items.insert_one(row)
        except DuplicateKeyError:
            pass   # already in the list (the same question cut before): it stays there once
        HC.forget()
        await held.update_one({'_id': hid, 'fixed_at': {'$exists': False}},
                              {'$set': {'fixed_at': t, 'fixed_by': u['id'], 'item_id': row['id'], 'answer_given': answer, 'chapter_given': body.chapter}})
    finally:
        await unlock(book, token)
    await audit(u['id'], 'High chance question fixed', f"book:{h['book_id']}", f"page {h['page']} {h.get('label') or h['number']}: {answer}, {body.chapter}")
    return {'message': f"Page {h['page']} · {h.get('label') or 'Q ' + str(h['number'])} list mein jud gaya ({body.chapter}, jawab {answer}).",
            **(await HC.page())}
