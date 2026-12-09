"""Run Your Institute, Phase 2 pocket 4: reports and report cards (Super Admin switch "reports"). Read-only: nothing here changes a record.
A batch report (one row per student: attendance, online DPPs and tests, offline tests, homework, and fees for those who may see fees) as a
table or an Excel file, and report cards as A4 PDFs (one student, or a whole batch to print). Owner and managers: every batch, with fees.
Counsellor: every batch, no fees. A teacher: the batches he teaches, no fees. A student and his linked parents: his own card."""
import asyncio
import io
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response

from ..db import attempts, now
from . import inst_fees as FE
from . import inst_homework as HW
from . import inst_offline as OF
from . import inst_parents as PR
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT
from . import inst_today as TD
from . import inst_work as W

router = APIRouter(prefix='/api/institutes/{iid}/reports', tags=['Run Your Institute'])
ID = r'^[0-9a-f-]{36}$'
BID = Path(pattern=ID)
_STAFF = 'institute_staff_and_counsellor_teacher_own_batches_fees_for_managers_only'
CONTRACTS = {
    'inst_reports.batch_report': (_STAFF, 'normal', 'read'),
    'inst_reports.batch_excel': (_STAFF, 'normal', 'read'),
    'inst_reports.batch_cards': (_STAFF, 'normal', 'read'),
    'inst_reports.student_card': ('institute_staff_or_own_student_or_linked_parent', 'normal', 'read'),
}
MODELS = {}
ROLES = S.STAFF + ('counsellor',)
SPAN = 400          # days in one report
CARDS_MAX = 150     # report cards in one batch PDF
NOT_OPEN = 'This report card is not open to you.'


def period(start, end, future=False):
    """(start, end, first second, last second) in India time; the end is never after today unless future (the workload report)."""
    a, b = TT._day(start, 'The start date'), TT._day(end, 'The end date')
    today = TT.ist_now().date()
    if a > today and not future:
        raise HTTPException(422, 'The start date is after today.')
    b = b if future else min(b, today)
    if a > b:
        raise HTTPException(422, 'The start date is after the end date.')
    if (b - a).days > SPAN:
        raise HTTPException(422, f'Keep one report within {SPAN} days.')
    t0 = int(datetime(a.year, a.month, a.day, tzinfo=W.IST).timestamp())
    t1 = int(datetime(b.year, b.month, b.day, tzinfo=W.IST).timestamp()) + 86399
    return a.isoformat(), b.isoformat(), t0, t1


def _avg(xs):
    return round(sum(xs) / len(xs), 1) if xs else None


def _blank():
    return {'attendance': {'present': 0, 'late': 0, 'absent': 0, 'excused': 0, 'percent': None, 'subjects': {}},
            'work': {'given': 0, 'done': 0, 'missed': 0, 'late': 0, 'average': None, 'items': []},
            'offline': {'count': 0, 'absent': 0, 'average': None, 'items': []},
            'homework': {'given': 0, 'handed': 0, 'checked': 0, 'average': None}}


async def _attendance(iid, places, start, end, out, subjects):
    sids, bids = list(places), sorted({b for v in places.values() for b in v})
    per = {}
    async for g in TD.attendance.aggregate([{'$match': {'institute_id': iid, 'user_id': {'$in': sids}, 'batch_id': {'$in': bids}, 'date': {'$gte': start, '$lte': end}}},
                                            {'$group': {'_id': {'u': '$user_id', 'b': '$batch_id', 'sub': '$subject_id', 's': '$status'}, 'n': {'$sum': 1}}}]):
        k = g['_id']
        if k['b'] not in places[k['u']] or k['s'] not in out[k['u']]['attendance']:
            continue
        out[k['u']]['attendance'][k['s']] += g['n']
        c = per.setdefault((k['u'], subjects.get(k['sub'], 'Other')), {})
        c[k['s']] = c.get(k['s'], 0) + g['n']
    for (sid, name), c in per.items():
        out[sid]['attendance']['subjects'][name] = {'classes': sum(c.values()), 'percent': TD.pct(c)}
    for sid in sids:
        out[sid]['attendance']['percent'] = TD.pct(out[sid]['attendance'])


async def _work(iid, places, t0, t1, out, detail):
    sids, bids, t = list(places), sorted({b for v in places.values() for b in v}), now()
    rels = await W.releases.find({'institute_id': iid, 'status': 'active', 'kind': {'$in': list(W.PAPER_KINDS)}, 'batch_ids': {'$in': bids}},
                                 {'_id': 0, 'questions': 0}).to_list(3000)
    tries = {(a['institute_release_id'], a['user_id']): a for a in await attempts.find(
        {'institute_release_id': {'$in': [r['id'] for r in rels]}, 'user_id': {'$in': sids}, 'mode': {'$ne': 'preview'}},
        {'_id': 0, 'id': 1, 'institute_release_id': 1, 'user_id': 1, 'status': 1, 'summary': 1, 'grading_status': 1, 'submitted_at': 1, 'deadline': 1}
    ).sort('submitted_at', 1).to_list(100000)}   # if ever two, the latest submitted counts
    graded_of = {}
    for sid in sids:
        w, pcts = out[sid]['work'], []
        for r in rels:
            if not set(r['batch_ids']) & set(places[sid]):
                continue
            rs = W.for_student(r, sid)
            when = rs['start_at'] if r['kind'] == 'test' else rs['due_at']
            a = tries.get((r['id'], sid))
            st = W._state(rs, a, t)
            if not t0 <= when <= t1 or st not in ('done', 'missed'):
                continue   # outside the period, or still open: not counted yet
            w['given'] += 1
            w[st] += 1
            score = a['summary'] if a and W._graded(a) else None
            if score:
                pcts.append(score.get('percentage') or 0)
            if r['kind'] == 'dpp' and a and a['status'] == 'completed' and (a.get('submitted_at') or 0) > rs['due_at']:
                w['late'] += 1
            if detail:
                rank = None
                if score and W.opens(rs) <= t:
                    if r['id'] not in graded_of:
                        graded_of[r['id']] = [x for x in await W._attempts_of(r) if W._graded(x)]
                    g = graded_of[r['id']]
                    rank = (W.ranks_of(g).get(a['id'], (None,))[0], len(g))
                w['items'].append({'when': when, 'title': r['title'], 'kind': W.LABEL[r['kind']], 'state': st,
                                   'score': score and {k: score.get(k) for k in ('score', 'maximum', 'percentage')}, 'rank': rank})
        w['average'] = _avg(pcts)
        w['items'].sort(key=lambda x: x['when'])


async def _offline(iid, places, start, end, out, detail):
    sids, bids = list(places), sorted({b for v in places.values() for b in v})
    ts = await OF.tests.find({'institute_id': iid, 'status': 'active', 'published': True, 'batch_ids': {'$in': bids}, 'held_on': {'$gte': start, '$lte': end}},
                             {'_id': 0}).sort('held_on', 1).to_list(500)
    find = {'test_id': {'$in': [x['id'] for x in ts]}} if detail else {'test_id': {'$in': [x['id'] for x in ts]}, 'user_id': {'$in': sids}}
    rows = await OF.marks.find(find, {'_id': 0}).to_list(200000)
    by_test = {}
    for r in rows:
        by_test.setdefault(r['test_id'], []).append(r)
    for t in ts:
        got, full = by_test.get(t['id'], []), sum(s['max'] for s in t['subjects'])
        rk, n = (OF.ranks(got), sum(1 for x in got if not x.get('absent'))) if detail else ({}, 0)
        for r in got:
            if r['user_id'] not in places or not set(t['batch_ids']) & set(places[r['user_id']]):
                continue
            o = out[r['user_id']]['offline']
            o['count'] += 1
            o['absent'] += bool(r.get('absent'))
            if not r.get('absent') and r.get('total') is not None:
                o.setdefault('_p', []).append(100 * r['total'] / full)
            if detail:
                o['items'].append({'held_on': t['held_on'], 'title': t['title'], 'subjects': [s['name'] for s in t['subjects']], 'marks': r.get('marks'),
                                   'total': r.get('total'), 'out_of': round(full, 2), 'absent': bool(r.get('absent')),
                                   'rank': (rk[r['user_id']][0], n) if r['user_id'] in rk else None})
    for sid in sids:
        out[sid]['offline']['average'] = _avg(out[sid]['offline'].pop('_p', []))


async def _homework(iid, places, t0, t1, out):
    sids, bids, t = list(places), sorted({b for v in places.values() for b in v}), now()
    hws = await HW.homework.find({'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': bids}, 'due_at': {'$gte': t0, '$lte': t1}},
                                 {'_id': 0, 'id': 1, 'batch_ids': 1, 'due_at': 1, 'out_of': 1, 'late': 1}).to_list(2000)
    ss = {(s['homework_id'], s['user_id']): s async for s in HW.subs.find({'homework_id': {'$in': [h['id'] for h in hws]}, 'user_id': {'$in': sids}},
                                                                        {'_id': 0, 'homework_id': 1, 'user_id': 1, 'status': 1, 'marks': 1})}
    for sid in sids:
        h_, pcts = out[sid]['homework'], []
        for h in hws:
            if not set(h['batch_ids']) & set(places[sid]):
                continue
            s = ss.get((h['id'], sid))
            if HW._state(h, s, t) == 'to_do':
                continue   # still open: not counted yet
            h_['given'] += 1
            h_['handed'] += bool(s)
            if s and s['status'] == 'checked':
                h_['checked'] += 1
                if h['out_of'] and s.get('marks') is not None:
                    pcts.append(100 * s['marks'] / h['out_of'])
        h_['average'] = _avg(pcts)


async def _fees(iid, sids, out):
    accs = await FE.accounts.find({'institute_id': iid, 'student_id': {'$in': sids}, 'status': 'active'}, {'_id': 0}).to_list(20 * len(sids) + 20)
    paid = await FE._paid(a['id'] for a in accs)
    for sid in sids:
        out[sid]['fees'] = {'net': 0, 'paid': 0, 'balance': 0, 'overdue': 0}
    for a in accs:
        st = FE.standing(a, paid.get(a['id'], 0))
        for k in ('net', 'paid', 'balance', 'overdue'):
            out[a['student_id']]['fees'][k] += st[k]


async def gather(iid, places, start, end, t0, t1, fees, detail=False):
    """{student_id: his report} for places = {student_id: [the batch ids this report covers for him]}."""
    out = {s: _blank() for s in places}
    if not places:
        return out
    subjects = {x['id']: x['name'] async for x in T.subjects.find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1})}
    await _attendance(iid, places, start, end, out, subjects)
    await _work(iid, places, t0, t1, out, detail)
    await _offline(iid, places, start, end, out, detail)
    if (await S.settings())['parts'].get('homework'):
        await _homework(iid, places, t0, t1, out)
    if fees:
        await _fees(iid, list(places), out)
    return out


# ------------------------------------------------------------------ who may read

async def _staff(iid, u, bid):
    await S.need_part('reports')
    inst, m = await S.need(iid, u, ROLES)
    b = await T.batches.find_one({'id': bid, 'institute_id': iid, 'status': {'$in': ['active', 'archived']}}, {'_id': 0, 'id': 1, 'name': 1, 'course_id': 1})
    if not b:
        raise HTTPException(404, 'This batch is not in your institute.')
    if m['role'] == 'teacher' and bid not in await W._taught(iid, u):
        raise HTTPException(403, 'A teacher sees reports of the batches he teaches.')
    return inst, b, m['role'] in S.MANAGE and (await S.settings())['parts']['fees']


async def _roster(iid, bid):
    ids = await PE.enrol.distinct('user_id', {'institute_id': iid, 'batch_id': bid, 'status': 'active'})
    live = await S.members.distinct('user_id', {'institute_id': iid, 'role': 'student', 'status': 'active', 'user_id': {'$in': ids}})
    names = await S.names(live, iid)
    return sorted(live, key=lambda s: names.get(s, '').lower()), names


async def _card_reader(iid, sid, u):
    """(institute, fees shown, batches the reader is limited to or None) for the owner, managers, the counsellor, a teacher of the
    student's batch (only the batches he teaches), the student, or a linked parent."""
    await S.need_part('reports')
    inst = await S.institutes.find_one({'id': iid}, {'_id': 0})
    child = inst and inst.get('status') != 'deleted' and await S.members.find_one({'institute_id': iid, 'user_id': sid, 'role': 'student', 'status': 'active'}, {'_id': 1})
    if not child:
        raise HTTPException(404, NOT_OPEN)
    s = await S.settings()
    m = await S.members.find_one({'institute_id': iid, 'user_id': u['id'], 'status': 'active'}, {'_id': 0, 'role': 1})
    role = m and m['role']
    if role in S.OFFICE_ROLES and not s['parts']['roles']:
        role = None
    limit = None
    if role in S.MANAGE or (role == 'student' and sid == u['id']):
        ok, fees = True, s['parts']['fees']
    elif role == 'counsellor':
        ok, fees = True, False
    elif role == 'teacher':
        mine = set(await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': sid, 'status': 'active'}))
        limit = mine & await W._taught(iid, u)
        ok, fees = bool(limit), False
    else:
        ok = s['parts']['parents'] and bool(await PR.links.find_one({'institute_id': iid, 'student_id': sid, 'parent_id': u['id'], 'status': 'active'}, {'_id': 1}))
        fees = s['parts']['fees']
    if not ok:
        raise HTTPException(404, NOT_OPEN)
    if inst['status'] == 'suspended':
        raise HTTPException(423, S.PAUSED)
    return inst, fees, limit


# ------------------------------------------------------------------ routes

def _row(sid, names, d):
    return {'id': sid, 'name': names.get(sid, 'Student'), 'code': sid[:8], **d}


@router.get('/batches/{bid}')
async def batch_report(iid: str = S.IID, bid: str = BID, start: str = Query(pattern=TT.DAY), end: str = Query(pattern=TT.DAY), u=Depends(S.account)):
    _, b, fees = await _staff(iid, u, bid)
    a, z, t0, t1 = period(start, end)
    ids, names = await _roster(iid, bid)
    data = await gather(iid, {s: [bid] for s in ids}, a, z, t0, t1, fees)
    rows = [_row(s, names, data[s]) for s in ids]
    for r in rows:
        del r['work']['items'], r['offline']['items'], r['attendance']['subjects']

    def mean(path):
        return _avg([r[path[0]][path[1]] for r in rows if r[path[0]][path[1]] is not None])
    return {'batch': {'id': b['id'], 'name': b['name']}, 'start': a, 'end': z, 'fees': fees, 'rows': rows,
            'batch_average': {'attendance': mean(('attendance', 'percent')), 'work': mean(('work', 'average')), 'offline': mean(('offline', 'average')),
                              'homework': mean(('homework', 'average'))}}


HEAD = ['Student', 'Student ID', 'Attendance %', 'Present', 'Late', 'Absent', 'Excused', 'DPPs/tests given', 'Done', 'Missed', 'Online average %',
        'Offline tests', 'Offline absent', 'Offline average %', 'Homework given', 'Handed in', 'Checked', 'Homework average %']
FEE_HEAD = ['Fees due (Rs.)', 'Paid (Rs.)', 'Balance (Rs.)', 'Overdue (Rs.)']


def _xlsx(b, a, z, rows, fees):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = 'Report'
    ws.append([f"{b['name']}: {a} to {z}"])
    ws.append(HEAD + (FEE_HEAD if fees else []))
    for r in rows:
        at, w, o, h = r['attendance'], r['work'], r['offline'], r['homework']
        ws.append([r['name'], r['code'], at['percent'], at['present'], at['late'], at['absent'], at['excused'], w['given'], w['done'], w['missed'], w['average'],
                   o['count'], o['absent'], o['average'], h['given'], h['handed'], h['checked'], h['average']]
                  + ([r['fees'][k] / 100 for k in ('net', 'paid', 'balance', 'overdue')] if fees else []))
    for c in ws[1] + ws[2]:
        c.font = Font(bold=True)
    ws.column_dimensions['A'].width = 26
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def _file(raw, name, kind):
    media = 'application/pdf' if kind == 'pdf' else 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    safe = ''.join(ch if ch.isalnum() or ch in ' ._()-' else '_' for ch in name)[:90]
    return Response(raw, media_type=media, headers={'Content-Disposition': f'attachment; filename="{safe}.{kind}"', 'Cache-Control': 'private, no-store'})


@router.get('/batches/{bid}/excel')
async def batch_excel(iid: str = S.IID, bid: str = BID, start: str = Query(pattern=TT.DAY), end: str = Query(pattern=TT.DAY), u=Depends(S.account)):
    d = await batch_report(iid, bid, start, end, u)
    raw = await asyncio.to_thread(_xlsx, d['batch'], d['start'], d['end'], d['rows'], d['fees'])
    return _file(raw, f"{d['batch']['name']} report {d['start']} to {d['end']}", 'xlsx')


async def _cards(inst, iid, places, names, a, z, t0, t1, fees):
    from . import inst_reports_pdf as RP
    data = await gather(iid, places, a, z, t0, t1, fees, detail=True)
    bn = await W._batch_names(iid)
    cards = [{'name': names.get(s, 'Student'), 'code': s[:8], 'batches': sorted(bn.get(b, 'Batch') for b in places[s]), **data[s]} for s in places]
    return await RP.render(inst, cards, a, z, fees)


@router.get('/batches/{bid}/cards')
async def batch_cards(iid: str = S.IID, bid: str = BID, start: str = Query(pattern=TT.DAY), end: str = Query(pattern=TT.DAY), u=Depends(S.account)):
    inst, b, fees = await _staff(iid, u, bid)
    a, z, t0, t1 = period(start, end)
    ids, names = await _roster(iid, bid)
    if not ids:
        raise HTTPException(422, 'This batch has no students yet.')
    if len(ids) > CARDS_MAX:
        raise HTTPException(422, f'Up to {CARDS_MAX} report cards in one file. Download the rest one by one.')
    raw = await _cards(inst, iid, {s: [bid] for s in ids}, names, a, z, t0, t1, fees)
    return _file(raw, f"{b['name']} report cards {a} to {z}", 'pdf')


@router.get('/students/{sid}/card')
async def student_card(iid: str = S.IID, sid: str = Path(pattern=ID), start: str = Query(pattern=TT.DAY), end: str = Query(pattern=TT.DAY),
                       batch: str | None = Query(None, pattern=ID), u=Depends(S.account)):
    """All the student's batches; a teacher's copy covers only the batches he teaches; ?batch= narrows it to one (as on a batch report)."""
    inst, fees, limit = await _card_reader(iid, sid, u)
    a, z, t0, t1 = period(start, end)
    names = await S.names([sid], iid)
    mine = await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': sid, 'status': 'active'})
    mine = [b for b in mine if limit is None or b in limit]
    if batch:
        if batch not in mine:
            raise HTTPException(404, NOT_OPEN)
        mine = [batch]
    raw = await _cards(inst, iid, {sid: mine}, names, a, z, t0, t1, fees)
    return _file(raw, f"{names.get(sid, 'Student')} report card {a} to {z}", 'pdf')


async def _child_hook(iid, sid):
    return {'report_card': True} if (await S.settings())['parts'].get('reports') else {}


PR.CHILD_EXTRA.append(_child_hook)
