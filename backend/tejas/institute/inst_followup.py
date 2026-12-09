"""Run Your Institute, second stage pocket 6: the follow-up queue (behind Super Admin's "Follow-up queue" switch).
Every night at 10 pm India time JeeLive reads what each coaching already records and lists the students who need a follow-up:
absent twice in a row or below 75% attendance in the last 30 days, a DPP or test missed, a test score far below the student's own
recent average, low accuracy in one chapter. Each item has an owner (the batch's teacher for that subject or the one who gave the work;
otherwise the managers), a next action, a review date and a kept history. Teachers see only their own items; owners and managers see
all; students and parents never. Nothing is deleted: items move from open to done or dismissed with a note. An event already listed
(that absence streak, that DPP, that month's weak chapter) is never listed again. "Extra practice" on a weak chapter makes a short paper
from JeeLive's questions on that chapter, ready to check and give."""
import logging
import os
import random
import re
import secrets
from datetime import date, timedelta
from typing import Literal, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from ..canonical import database_now
from ..db import SafeIndexes, attempts, db, now, uid
from ..request_contracts import CronEnvelope, Payload
from . import inst_bank as B
from . import inst_papers as PA
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT
from . import inst_today as TD
from . import inst_work as WK

router = APIRouter(prefix='/api/institutes/{iid}/followups', tags=['Run Your Institute'])
cron = APIRouter(prefix='/api', tags=['Run Your Institute'])
items = db.tejas_inst_followups
runs = db.tejas_inst_followup_runs
receipts = db.tejas_cron_receipts
log = logging.getLogger(__name__)
# the starting thresholds (a coaching will be able to change them later)
RULES = {'absent_row': 2, 'attendance_pct': 75, 'attendance_days': 30, 'attendance_min': 6, 'missed_days': 7,
         'drop_points': 20, 'drop_history': 3, 'drop_days': 7, 'weak_pct': 40, 'weak_min': 8, 'weak_days': 60}
KIND = {'absent': 'Missed classes', 'attendance': 'Low attendance', 'missed_work': 'Missed work', 'drop': 'Sudden drop', 'weak': 'Weak chapter'}
ACTION = {'call_parent': 'Call the parent', 'talk_student': 'Talk to the student', 'extra_practice': 'Extra practice', 'other': 'Other'}
STATUS = {'open': 'Opened again', 'done': 'Marked done', 'dismissed': 'Dismissed'}
PRACTICE_Q, LINES_MAX, HISTORY_MAX, REFRESH_GAP = 10, 12, 60, 600
DAY = r'^(|\d{4}-\d{2}-\d{2})$'
_TEACH, _MANAGE = 'institute_staff_teacher_own_followups_counsellor_all', 'institute_owner_or_manager_own_institute_only'
WHOLE = ('owner', 'manager', 'counsellor')   # see and act on every follow-up; a teacher sees his own
CONTRACTS = {
    'inst_followup.queue': (_TEACH, 'normal', 'read'),
    'inst_followup.change': (_TEACH, 'control', 'revision_checked_history_kept'),
    'inst_followup.practice': (_TEACH, 'control', 'one_paper_per_item'),
    'inst_followup.refresh': (_MANAGE, 'control', 'rate_limited_dedup_by_event'),
    'inst_followup.cron_followups': ('cron_secret_dependency', 'batch', 'once_per_institute_per_night'),
}


class Change(Payload):
    action: Optional[Literal['call_parent', 'talk_student', 'extra_practice', 'other']] = None
    note: Optional[str] = Field(default=None, max_length=500)
    review_on: Optional[str] = Field(default=None, pattern=DAY)
    status: Optional[Literal['open', 'done', 'dismissed']] = None
    revision: int = Field(ge=1)


MODELS = {'inst_followup.change': Change, 'inst_followup.cron_followups': CronEnvelope}
_rnd = random.SystemRandom()


def _norm(name):
    n = re.sub(r'[^a-z0-9]+', ' ', str(name or '').lower()).strip()
    return 'mathematics' if n in ('maths', 'math') else n


def _same(a, b):
    a, b = _norm(a), _norm(b)
    return bool(a and b) and (a == b or (min(len(a), len(b)) >= 5 and (a in b or b in a)))


def _day_text(d):
    x = date.fromisoformat(d)
    return f'{x.day} {x:%b}'


def _title(kind, counts, fallback):
    if kind == 'missed_work':
        parts = [f"{n} {'DPP' if k == 'dpp' else 'test'}{'s' if n != 1 else ''}" for k, n in sorted(counts.items()) if n]
        return ' and '.join(parts) + ' missed'
    if kind == 'drop':
        n = counts.get('tests', 1)
        return f"Score fell in {n} test{'s' if n != 1 else ''}"
    return fallback


# ------------------------------------------------------------------ building the queue

class _Found:
    def __init__(self):
        self.groups = {}

    def add(self, student, batch, kind, key, ref, owner, line, title, inc=None, extra=None):
        g = self.groups.setdefault((student, key), {'student_id': student, 'batch_id': batch, 'kind': kind, 'key': key, 'owner_id': owner,
                                                    'refs': [], 'lines': [], 'counts': {}, 'title': title, 'extra': extra or {}})
        if ref not in g['refs']:
            g['refs'].append(ref); g['lines'].append(line); g['title'] = title
            for k, v in (inc or {}).items():
                g['counts'][k] = g['counts'].get(k, 0) + v


async def _people(iid):
    students = await S.members.distinct('user_id', {'institute_id': iid, 'role': 'student', 'status': 'active'})
    staff = set(await S.members.distinct('user_id', {'institute_id': iid, 'role': {'$in': list(S.STAFF)}, 'status': 'active'}))
    enrolled = {}
    async for e in PE.enrol.find({'institute_id': iid, 'status': 'active', 'user_id': {'$in': students}}, {'_id': 0, 'user_id': 1, 'batch_id': 1, 'from_at': 1}):
        enrolled.setdefault(e['user_id'], []).append(e)
    teach = {}
    async for a in T.assignments.find({'institute_id': iid}, {'_id': 0, 'batch_id': 1, 'subject_id': 1, 'teacher_ids': 1}):
        teach[(a['batch_id'], a['subject_id'])] = [x for x in a.get('teacher_ids') or [] if x in staff]
    subjects = {s['id']: s['name'] async for s in T.subjects.find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1})}
    return students, staff, enrolled, teach, subjects


def _teacher(teach, batches, subject_id):
    for b in batches:
        if teach.get((b, subject_id)):
            return teach[(b, subject_id)][0]
    return None


async def _attendance(iid, f, day, enrolled, teach, subjects):
    since = (day - timedelta(days=RULES['attendance_days'])).isoformat()
    rows = await TD.attendance.find({'institute_id': iid, 'date': {'$gte': since, '$lte': day.isoformat()}, 'user_id': {'$in': list(enrolled)}},
                                    {'_id': 0, 'user_id': 1, 'class_id': 1, 'batch_id': 1, 'subject_id': 1, 'date': 1, 'status': 1}).to_list(300000)
    starts = {c['id']: c.get('start') or 0 async for c in TT.classes.find({'id': {'$in': list({r['class_id'] for r in rows})}}, {'_id': 0, 'id': 1, 'start': 1})}
    by = {}
    for r in rows:
        if r['status'] != 'excused':
            by.setdefault(r['user_id'], []).append(r)
    month = f'{day:%Y-%m}'
    for user, seq in by.items():
        seq.sort(key=lambda r: (r['date'], starts.get(r['class_id'], 0)))
        streak = 0
        while streak < len(seq) and seq[-1 - streak]['status'] == 'absent':
            streak += 1
        if streak >= RULES['absent_row']:
            first, last = seq[-streak], seq[-1]
            f.add(user, last['batch_id'], 'absent', 'absent', 'absent:' + first['class_id'], _teacher(teach, [last['batch_id']], last['subject_id']),
                  'Absent: ' + ', '.join(f"{subjects.get(r['subject_id'], 'Class')} {_day_text(r['date'])}" for r in seq[-streak:][-6:]),
                  f'Absent {streak} classes in a row')
        came = sum(r['status'] in ('present', 'late') for r in seq)
        if len(seq) >= RULES['attendance_min'] and came * 100 < RULES['attendance_pct'] * len(seq):
            pct = round(100 * came / len(seq))
            f.add(user, seq[-1]['batch_id'], 'attendance', 'attendance', 'attendance:' + month, None,
                  f"Came to {came} of {len(seq)} classes in the last {RULES['attendance_days']} days", f'Attendance {pct}% in the last 30 days')


async def _work(iid, f, t, enrolled, staff, rel):
    week = t - RULES['missed_days'] * 86400
    for r in rel.values():
        if r['kind'] not in WK.PAPER_KINDS or r['status'] != 'active':
            continue
        deadline = r['due_at'] if r['kind'] == 'dpp' else r['last_start_at']
        if not week <= deadline < t:
            continue
        took = set(await attempts.distinct('user_id', {'institute_release_id': r['id']}))
        owner = r['by'] if r['by'] in staff else None
        for user, es in enrolled.items():
            b = next((e['batch_id'] for e in es if e['batch_id'] in r['batch_ids'] and (e.get('from_at') or 0) < deadline), None)
            if b and user not in took:
                f.add(user, b, 'missed_work', f'missed:{owner or "-"}', 'work:' + r['id'], owner,
                      f"{WK.LABEL[r['kind']]} \u201c{r['title']}\u201d, due {WK.at_text(deadline)}", '', inc={r['kind']: 1})


def _pct(a):
    s = a['summary']
    return 100 * s['score'] / s['maximum'] if s.get('maximum') else None


async def _scores(iid, f, t, enrolled, staff, teach, rel, graded):
    by = {}
    for a in graded:
        if _pct(a) is not None:
            by.setdefault(a['user_id'], []).append(a)
    for user, seq in by.items():
        seq.sort(key=lambda a: a.get('submitted_at') or 0)
        for i, a in enumerate(seq):
            if (a.get('submitted_at') or 0) < t - RULES['drop_days'] * 86400 or i < RULES['drop_history']:
                continue
            before = [_pct(x) for x in seq[max(0, i - 5):i]]
            avg, p = sum(before) / len(before), _pct(a)
            r = rel.get(a['institute_release_id'])
            if r and avg - p >= RULES['drop_points']:
                owner = r['by'] if r['by'] in staff else None
                f.add(user, a.get('institute_batch_id') or enrolled[user][0]['batch_id'], 'drop', f'drop:{owner or "-"}', 'drop:' + r['id'], owner,
                      f"\u201c{r['title']}\u201d: {round(p)}% (usually about {round(avg)}%)", '', inc={'tests': 1})
    # weak chapters: accuracy per chapter across the coaching's papers in the last 60 days
    recent = [a for a in graded if (a.get('submitted_at') or 0) >= t - RULES['weak_days'] * 86400]
    if not recent:
        return
    qs = {}
    async for r in WK.releases.find({'id': {'$in': list({a['institute_release_id'] for a in recent})}},
                                    {'_id': 0, 'questions.id': 1, 'questions.subject': 1, 'questions.chapter': 1, 'questions.jeelive.unit': 1, 'questions.jeelive.source': 1}):
        for q in r.get('questions') or []:
            j = q.get('jeelive') or {}
            ch = str(q.get('chapter') or '').strip() or (j.get('unit', '') if j.get('source') != 'aits' else '')
            if ch and _norm(ch) != 'mixed':
                qs[q['id']] = (str(q.get('subject') or '').strip(), ch)
    who = {a['id']: a for a in recent}
    tally = {}
    async for led in WK.ledgers.find({'id': {'$in': list(who)}}, {'_id': 0, 'id': 1, 'rows.id': 1, 'rows.outcome': 1}):
        user = who[led['id']]['user_id']
        for row in led.get('rows') or []:
            sc = qs.get(row.get('id'))
            if sc:
                c = tally.setdefault((user, _norm(sc[0]), _norm(sc[1])), {'subject': sc[0], 'chapter': sc[1], 'right': 0, 'all': 0})
                c['all'] += 1; c['right'] += row.get('outcome') == 'correct'
    subject_ids = {_norm(n): i for i, n in (await _subject_names(iid)).items()}
    month = f"{date.fromtimestamp(t + 19800):%Y-%m}"
    for (user, sk, ck), c in tally.items():
        if c['all'] >= RULES['weak_min'] and c['right'] * 100 < RULES['weak_pct'] * c['all'] and user in enrolled:
            batches = [e['batch_id'] for e in enrolled[user]]
            sid = subject_ids.get(sk)
            f.add(user, batches[0], 'weak', f'weak:{sk}:{ck}', f'weak:{sk}:{ck}:{month}', _teacher(teach, batches, sid) if sid else None,
                  f"{c['right']} of {c['all']} right in {c['chapter']} ({c['subject'] or 'subject'})", f"Weak chapter: {c['chapter']}",
                  extra={'subject': c['subject'], 'chapter': c['chapter']})


async def _subject_names(iid):
    return {s['id']: s['name'] async for s in T.subjects.find({'institute_id': iid, 'status': 'active'}, {'_id': 0, 'id': 1, 'name': 1})}


async def build(iid):
    """Find tonight's follow-ups for one coaching and add them to its queue. Returns {'new': n, 'updated': n}."""
    t = await database_now()
    day = TT.ist_now().date()
    _, staff, enrolled, teach, subjects = await _people(iid)
    f = _Found()
    if enrolled:
        rel = {r['id']: r async for r in WK.releases.find({'institute_id': iid, 'kind': {'$in': list(WK.PAPER_KINDS)}, 'created_at': {'$gte': t - 150 * 86400}},
                                                       {'_id': 0, 'questions': 0})}
        live = [r for r in rel if rel[r]['status'] == 'active']
        graded = [a for a in await attempts.find({'institute_release_id': {'$in': live}, 'status': 'completed', 'grading_status': 'ready',
                                                  'mode': {'$ne': 'preview'}, 'user_id': {'$in': list(enrolled)}},
                                                 {'_id': 0, 'id': 1, 'user_id': 1, 'summary': 1, 'submitted_at': 1, 'institute_release_id': 1,
                                                  'institute_batch_id': 1}).to_list(200000) if a.get('summary')]
        await _attendance(iid, f, day, enrolled, teach, subjects)
        await _work(iid, f, t, enrolled, staff, rel)
        await _scores(iid, f, t, enrolled, staff, teach, rel, graded)
    seen = {}
    async for it in items.find({'institute_id': iid, 'student_id': {'$in': list({g['student_id'] for g in f.groups.values()})}}, {'_id': 0, 'student_id': 1, 'refs': 1}):
        seen.setdefault(it['student_id'], set()).update(it.get('refs') or [])
    stamp = now()
    new = updated = 0
    for g in f.groups.values():
        fresh = [i for i, ref in enumerate(g['refs']) if ref not in seen.get(g['student_id'], set())]
        if not fresh:
            continue
        refs, lines = [g['refs'][i] for i in fresh], [{'at': stamp, 'text': g['lines'][i]} for i in fresh]
        inc = {}
        for i in fresh:
            ref = g['refs'][i]
            kind = 'tests' if g['kind'] == 'drop' else (rel[ref[5:]]['kind'] if g['kind'] == 'missed_work' else None)
            if kind:
                inc[kind] = inc.get(kind, 0) + 1
        old = await items.find_one({'institute_id': iid, 'student_id': g['student_id'], 'key': g['key'], 'status': 'open'}, {'_id': 0, 'id': 1, 'counts': 1})
        if old:
            counts = {k: (old.get('counts') or {}).get(k, 0) + inc.get(k, 0) for k in {*inc, *(old.get('counts') or {})}}
            await items.update_one({'id': old['id'], 'status': 'open'}, {
                '$push': {'refs': {'$each': refs}, 'lines': {'$each': lines, '$slice': -LINES_MAX},
                          'history': {'$each': [{'at': stamp, 'by': None, 'what': 'JeeLive found again: ' + l['text']} for l in lines], '$slice': -HISTORY_MAX}},
                '$set': {'title': _title(g['kind'], counts, g['title']), 'counts': counts, 'updated_at': stamp, 'batch_id': g['batch_id']},
                '$inc': {'revision': 1}})
            updated += 1
            continue
        doc = {'id': uid(), 'institute_id': iid, 'student_id': g['student_id'], 'batch_id': g['batch_id'], 'kind': g['kind'], 'key': g['key'],
               'refs': refs, 'lines': lines, 'counts': inc, 'title': _title(g['kind'], inc, g['title']), 'owner_id': g['owner_id'], **g['extra'],
               'status': 'open', 'action': None, 'note': '', 'review_on': None, 'practice_paper_id': None, 'revision': 1,
               'history': [{'at': stamp, 'by': None, 'what': 'JeeLive found: ' + '; '.join(l['text'] for l in lines)[:600]}],
               'created_at': stamp, 'updated_at': stamp}
        try:
            await items.insert_one(doc)
            new += 1
        except DuplicateKeyError:
            pass
    await runs.update_one({'_id': f'{iid}:last'}, {'$set': {'institute_id': iid, 'at': stamp, 'new': new, 'updated': updated}}, upsert=True)
    return {'new': new, 'updated': updated}


async def nightly():
    s = await S.settings(fresh=True)
    if s['mode'] == 'off' or not s['parts']['followup']:
        return
    day = TT.ist_now().date().isoformat()
    async for inst in S.institutes.find({'status': 'active'}, {'_id': 0, 'id': 1}):
        try:
            await runs.insert_one({'_id': f"{inst['id']}:{day}", 'institute_id': inst['id'], 'at': now()})
        except DuplicateKeyError:
            continue
        try:
            await build(inst['id'])
        except Exception:  # noqa: BLE001  one coaching failing never stops the others
            log.exception('Follow-up queue for institute %s failed', inst['id'])


@cron.post('/cron/followups')
async def cron_followups(request: Request, bg: BackgroundTasks):
    # Cron endpoints must ack 2xx immediately; enqueue/background the actual work.
    expected = os.environ.get('WEBHOOK_CRON_SECRET', '')
    if not expected or not secrets.compare_digest(request.headers.get('authorization', ''), 'Bearer ' + expected):
        raise HTTPException(401, 'Unauthorized')
    try:
        body = await request.json()
        rid = request.headers.get('x-webhook-id') or (body.get('run_id') if isinstance(body, dict) else None)
        if not isinstance(body, dict) or body.get('event') != 'schedule.triggered' or not isinstance(rid, str) or not 1 <= len(rid) <= 200:
            raise ValueError()
    except Exception:
        raise HTTPException(400, 'Invalid schedule envelope')
    try:
        await receipts.insert_one({'_id': 'followups:' + rid, 'at': now()})
    except DuplicateKeyError:
        return {'accepted': True, 'duplicate': True}
    bg.add_task(nightly)
    return {'accepted': True}


# ------------------------------------------------------------------ the queue (staff)

async def _staff(iid, u):
    await S.need_part('followup')
    return await S.need(iid, u, S.STAFF + ('counsellor',))


async def _item(iid, rid, u, m):
    it = await items.find_one({'id': rid, 'institute_id': iid}, {'_id': 0})
    if not it or (m['role'] not in WHOLE and it['owner_id'] != u['id']):
        raise HTTPException(404, 'This follow-up is not yours.')
    return it


def _view(it, names, batches, today, me, practice):
    due = it['status'] == 'open' and (not it.get('review_on') or it['review_on'] <= today)
    return {**{k: it.get(k) for k in ('id', 'kind', 'title', 'status', 'action', 'note', 'review_on', 'chapter', 'subject', 'practice_paper_id',
                                      'created_at', 'updated_at', 'revision')},
            'kind_name': KIND[it['kind']], 'lines': [x['text'] for x in reversed(it.get('lines') or [])],
            'student': {'id': it['student_id'], 'name': names.get(it['student_id'], 'Student')}, 'batch': batches.get(it.get('batch_id'), ''),
            'owner': names.get(it['owner_id'], 'Teacher') if it.get('owner_id') else 'Managers', 'mine': it.get('owner_id') == me, 'due': due,
            'can_practice': practice and it['kind'] == 'weak' and bool(it.get('chapter')),
            'history': [{'at': h['at'], 'by': names.get(h['by'], 'Staff') if h.get('by') else 'JeeLive', 'what': h['what']} for h in reversed(it.get('history') or [])][:20]}


@router.get('')
async def queue(show: str = Query('open', pattern='^(open|closed)$'), iid: str = S.IID, u=Depends(S.account)):
    _, m = await _staff(iid, u)
    find = {'institute_id': iid, 'status': 'open' if show == 'open' else {'$in': ['done', 'dismissed']}}
    if m['role'] not in WHOLE:
        find['owner_id'] = u['id']
    rows = await items.find(find, {'_id': 0, 'refs': 0}).sort('updated_at', -1).to_list(500)
    active = set(await S.members.distinct('user_id', {'institute_id': iid, 'role': 'student', 'status': 'active', 'user_id': {'$in': list({r['student_id'] for r in rows})}}))
    rows = [r for r in rows if r['student_id'] in active]
    ids = {r['student_id'] for r in rows} | {r['owner_id'] for r in rows if r.get('owner_id')} | {h['by'] for r in rows for h in r.get('history') or [] if h.get('by')}
    names, batches = await S.names(ids, iid), await B._batches(iid)
    today, practice = TT.ist_now().date().isoformat(), (await S.settings())['parts']['bank'] and m['role'] != 'counsellor'
    out = [_view(r, names, batches, today, u['id'], practice) for r in rows]
    out.sort(key=lambda x: (not x['due'], x.get('review_on') or '', -x['updated_at']))
    last = await runs.find_one({'_id': f'{iid}:last'}, {'_id': 0, 'at': 1})
    return {'items': out, 'due': sum(x['due'] for x in out) if show == 'open' else None, 'last_run': (last or {}).get('at'),
            'can_refresh': m['role'] in S.MANAGE, 'kinds': KIND, 'actions': ACTION,
            'rules': f"Absent {RULES['absent_row']} classes in a row, attendance below {RULES['attendance_pct']}% in {RULES['attendance_days']} days, "
                     f"a DPP or test missed, a score {RULES['drop_points']} points below the student's recent average, "
                     f"under {RULES['weak_pct']}% right in a chapter."}


@router.post('/refresh')
async def refresh(iid: str = S.IID, u=Depends(S.account)):
    await S.need_part('followup')
    await S.need(iid, u, S.MANAGE)
    t = now()
    last = await runs.find_one({'_id': f'{iid}:manual'}, {'_id': 0, 'at': 1})
    if last and last['at'] > t - REFRESH_GAP:
        raise HTTPException(429, 'The queue was checked a few minutes ago. Try again in 10 minutes.')
    await runs.update_one({'_id': f'{iid}:manual'}, {'$set': {'institute_id': iid, 'at': t, 'by': u['id']}}, upsert=True)
    r = await build(iid)
    await S.log(iid, u, 'Follow-ups checked now', f"{r['new']} new, {r['updated']} updated")
    return {**r, 'message': f"Checked now: {r['new']} new, {r['updated']} updated." if r['new'] or r['updated'] else 'Checked now: nothing new.'}


@router.post('/{rid}')
async def change(body: Change, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await _staff(iid, u)
    it = await _item(iid, rid, u, m)
    note = S.text(body.note) if body.note is not None else None
    sets, notes = {}, []
    if body.action and body.action != it.get('action'):
        if body.action == 'other' and not (note or it.get('note')):
            raise HTTPException(422, 'Write what you will do in the note.')
        sets['action'] = body.action; notes.append('Next action: ' + ACTION[body.action])
    if body.review_on is not None and body.review_on != (it.get('review_on') or ''):
        if body.review_on:
            today = TT.ist_now().date()
            if not today <= date.fromisoformat(body.review_on) <= today + timedelta(days=90):
                raise HTTPException(422, 'Pick a review date from today up to 90 days ahead.')
        sets['review_on'] = body.review_on or None; notes.append('Review on ' + _day_text(body.review_on) if body.review_on else 'Review date cleared')
    if note is not None and note != it.get('note', ''):
        sets['note'] = note
    if body.status and body.status != it['status']:
        if body.status in ('done', 'dismissed') and not (note or '').strip():
            raise HTTPException(422, 'Write a short note on what happened before closing it.')
        sets['status'] = body.status; sets['closed_at'] = now() if body.status != 'open' else None
        notes.append(STATUS[body.status] + (': ' + note if note and body.status != 'open' else ''))
    elif 'note' in sets:
        notes.append('Note: ' + note)
    if not sets:
        return {'revision': it['revision'], 'message': 'Nothing changed.'}
    t = now()
    try:
        done = await items.update_one({'id': rid, 'revision': body.revision}, {
            '$set': {**sets, 'updated_at': t}, '$inc': {'revision': 1},
            '$push': {'history': {'$each': [{'at': t, 'by': u['id'], 'what': w[:600]} for w in notes], '$slice': -HISTORY_MAX}}})
    except DuplicateKeyError:
        raise HTTPException(409, 'A newer follow-up for this is already open. Use that one.')
    if not done.modified_count:
        raise HTTPException(409, 'This follow-up changed a moment ago (maybe on another screen). Reload and try again.')
    msg = {'done': 'Marked done.', 'dismissed': 'Dismissed.', 'open': 'Opened again.'}.get(sets.get('status'), 'Saved.')
    return {'revision': body.revision + 1, 'message': msg}


@router.post('/{rid}/practice')
async def practice(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    inst, m = await _staff(iid, u)
    await S.need_part('bank')
    if m['role'] == 'counsellor':
        raise HTTPException(403, 'Extra practice papers are made by teachers and managers.')
    it = await _item(iid, rid, u, m)
    if it['kind'] != 'weak' or not it.get('chapter'):
        raise HTTPException(422, 'Extra practice is made for a weak chapter.')
    if it.get('practice_paper_id') and await PA.papers.find_one({'id': it['practice_paper_id'], 'status': 'active'}, {'_id': 1}):
        return {'paper_id': it['practice_paper_id'], 'message': 'The extra practice paper is already made. Open it to check and give it.'}
    c = await B.catalog()
    subject = B.SUBJECT_OF.get(_norm(it.get('subject')))
    units = {x['id'] for x in c.units.values() if x['source'] != 'aits' and _same(x['title'], it['chapter'])}
    pool = [r for r in c.refs.values() if r['u'] in units and (not subject or r['subj'] == subject)]
    if not pool:
        raise HTTPException(409, "JeeLive has no questions on this chapter yet. Make the practice from your own questions.")
    given = await B._given(iid)
    fresh = [r for r in pool if it.get('batch_id') not in given.get(r['t'], ())] or pool
    picked = sorted(_rnd.sample(fresh, min(PRACTICE_Q, len(fresh))), key=lambda r: (B.SUBJECTS.index(r['subj']), r['o'], r['n']))
    made = await PA.new_paper(PA.NewPaper(title=f"Extra practice \u00b7 {it['chapter']}"[:120], subject=subject or ''), iid, u)
    p = await PA._paper(iid, made['item']['id'])
    try:
        await B.add_refs(iid, inst, u, p, picked, p['revision'])
    except HTTPException:
        await PA.papers.update_one({'id': p['id']}, {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
        raise
    t = now()
    await items.update_one({'id': rid}, {'$set': {'practice_paper_id': p['id'], 'action': 'extra_practice', 'updated_at': t}, '$inc': {'revision': 1},
                                         '$push': {'history': {'$each': [{'at': t, 'by': u['id'], 'what': f'Extra practice made: {len(picked)} questions'}], '$slice': -HISTORY_MAX}}})
    return {'paper_id': p['id'], 'message': f"Extra practice made: {len(picked)} questions on {it['chapter']}. Open it to check, then give it."}


async def indexes():
    i = SafeIndexes(items)
    await i.create_index('id', unique=True)
    await i.create_index([('institute_id', 1), ('status', 1), ('owner_id', 1), ('updated_at', -1)])
    await i.create_index([('institute_id', 1), ('student_id', 1)])
    await i.create_index([('institute_id', 1), ('student_id', 1), ('key', 1)], unique=True, partialFilterExpression={'status': 'open'}, name='one_open_per_key')
    await SafeIndexes(runs).create_index([('institute_id', 1), ('at', -1)])


async def _today_hook(iid, u, m):
    """Staff's Today shows how many follow-ups are due for them."""
    if m['role'] not in WHOLE + S.STAFF or not (await S.settings())['parts']['followup']:
        return {}
    find = {'institute_id': iid, 'status': 'open', '$or': [{'review_on': None}, {'review_on': {'$lte': TT.ist_now().date().isoformat()}}]}
    if m['role'] not in WHOLE:
        find['owner_id'] = u['id']
    who = await items.distinct('student_id', find)
    active = set(await S.members.distinct('user_id', {'institute_id': iid, 'role': 'student', 'status': 'active', 'user_id': {'$in': who}}))
    return {'followups': {'due': await items.count_documents({**find, 'student_id': {'$in': list(active)}})}}


TD.EXTRA.append(_today_hook)
