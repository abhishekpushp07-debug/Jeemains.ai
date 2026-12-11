"""Phase 37: import an answer key into a Draft written paper (PYQ or mock). Each row is a question number and a key A–D; any other row is
refused with its reason. A row that agrees with the paper's own (printed) key changes nothing; a question with no key takes the row; a row that
differs is listed in the mismatch report and nothing changes until the owner picks which key wins, question by question. Never auto-picked."""
import re
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .auth import owner
from .db import now, audit, sets
from .written import written_doc, guard_series, save_questions

router = APIRouter(prefix='/api/admin/master', tags=['Written mocks'])
ROW = re.compile(r'^\s*(?:Q\.?\s*)?(\d{1,3})\s*[.):,\-\s]\s*\(?\s*([^\s()]+?)\s*\)?\s*$', re.I)


class Payload(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)


class KeyInput(Payload):
    text: str = Field(min_length=3, max_length=40000)


class Choice(Payload):
    number: int = Field(ge=1, le=600)
    use: Literal['printed', 'imported']


class DecideInput(Payload):
    choices: list[Choice] = Field(min_length=1, max_length=600)


def read_rows(text, count):
    rows, rejected, seen = {}, [], set()
    for i, line in enumerate(text.replace('\r', '').split('\n'), 1):
        if not line.strip():
            continue
        m = ROW.match(line)
        if not m:
            rejected.append({'row': i, 'text': line.strip()[:60], 'reason': 'Write it as a question number and its key, like "12, B".'})
            continue
        n, k = int(m[1]), m[2].upper()
        reason = ('A row for question %d is already in this key.' % n if n in seen else
                  f'Question {n} is not in this paper ({count} questions).' if not 1 <= n <= count else
                  f"Key '{m[2]}' is not A–D. NEET UG answer keys are A, B, C or D." if k not in ('A', 'B', 'C', 'D') else '')
        seen.add(n)
        if reason:
            rejected.append({'row': i, 'number': n, 'text': line.strip()[:60], 'reason': reason})
        else:
            rows[n] = k
    return rows, rejected


def set_key(q, k):
    q['answer'] = k
    q.setdefault('input', {})['answer'] = k
    if q.get('solution_kind') == 'answer_key_only':
        q['solution'] = q['solution_accessible_text'] = f'Answer: {k}.'
    if q.get('flag') in ('No answer was found for it.', 'The answer does not match its options.') or (q.get('flag') or '').startswith("Key '"):
        q['flag'] = ''


async def draft(id):
    s = await written_doc(id)
    if s['status'] == 'published':
        raise HTTPException(409, 'This paper is Live. Change a Live key with Key sudhaaro, so results are re-graded.')
    await guard_series(s)
    return s


@router.post('/written/{id}/key-import')
async def import_key(id: str, body: KeyInput, u=Depends(owner)):
    s = await draft(id)
    qs = [dict(q) for q in s.get('questions', [])]
    rows, rejected = read_rows(body.text, len(qs))
    filled, same, mismatches = [], [], []
    for n, k in sorted(rows.items()):
        q = qs[n - 1]
        printed = q.get('answer') if q.get('answer') in ('A', 'B', 'C', 'D') else ''
        if not printed:
            set_key(q, k); filled.append(n)
        elif printed == k:
            same.append(n)
        else:
            mismatches.append({'number': n, 'qid': q['id'], 'subject': q.get('subject', ''), 'printed': printed, 'imported': k})
    if filled:
        await save_questions(s, qs, u, f'Answer key imported: {len(filled)} keys filled')
    report = {'at': now(), 'by': u['id'], 'rows': len(rows), 'same': len(same), 'filled': filled, 'rejected': rejected, 'mismatches': mismatches, 'decided': []}
    await sets.update_one({'id': id}, {'$set': {'key_import': report}})
    await audit(u['id'], 'Answer key imported (report)', id, f'{len(rows)} rows, {len(rejected)} refused, {len(mismatches)} to decide')
    return report


@router.post('/written/{id}/key-import/decide')
async def decide(id: str, body: DecideInput, u=Depends(owner)):
    s = await draft(id)
    report = s.get('key_import') or {}
    open_ = {m['number']: m for m in report.get('mismatches', [])}
    numbers = [c.number for c in body.choices]
    if len(set(numbers)) != len(numbers):
        raise HTTPException(422, 'Choose once for each question.')
    bad = [n for n in numbers if n not in open_]
    if bad:
        raise HTTPException(422, f"Question {bad[0]} is not waiting for a decision in the key report.")
    qs = [dict(q) for q in s.get('questions', [])]
    decided = []
    for c in body.choices:
        m = open_.pop(c.number)
        q = qs[c.number - 1]
        if q['id'] != m['qid']:
            raise HTTPException(409, 'The paper changed after the key was imported. Import the key again.')
        if c.use == 'imported':
            set_key(q, m['imported'])
        decided.append({**m, 'use': c.use, 'key': m[c.use], 'by': u['id'], 'at': now()})
    if any(d['use'] == 'imported' for d in decided):
        await save_questions(s, qs, u, f"Key report: {sum(d['use'] == 'imported' for d in decided)} imported keys chosen")
    report.update(mismatches=list(open_.values()), decided=report.get('decided', []) + decided)
    await sets.update_one({'id': id}, {'$set': {'key_import': report}})
    await audit(u['id'], 'Key report decided', id, ', '.join(f"Q{d['number']} {d['use']} {d['key']}" for d in decided))
    return report
