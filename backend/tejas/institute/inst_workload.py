"""Run Your Institute, Phase 2 pocket 6a: the teacher workload and substitution report (Super Admin switch "workload"). Read-only.
For a period (India time): per teacher, classes held and hours (by subject and batch), classes still ahead, classes he took for others,
his classes others took, leave days, cancelled classes, classes left uncovered, and held classes with attendance not marked. Classes
hidden by a holiday are not counted. Owner and managers see every teacher (and an Excel file); a teacher sees only his own row."""
import asyncio
import io
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from . import inst_cover as CV
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT
from .inst_reports import period

router = APIRouter(prefix='/api/institutes/{iid}/workload', tags=['Run Your Institute'])
_READ = 'institute_managers_all_teachers_teacher_own_row'
CONTRACTS = {
    'inst_workload.workload': (_READ, 'normal', 'read'),
    'inst_workload.workload_excel': ('institute_owner_or_manager_only', 'normal', 'read'),
}
MODELS = {}
KEYS = ('held', 'minutes', 'ahead', 'took_for_others', 'covered_by_others', 'leave_days', 'cancelled', 'uncovered', 'unmarked')


def _blank():
    return {**{k: 0 for k in KEYS}, 'subjects': {}, 'batches': {}}


async def _leave_days(iid, a, z, only):
    out = {}
    q = {'institute_id': iid, 'status': 'active', 'class_id': None, 'from_date': {'$lte': z}, 'to_date': {'$gte': a}, **({'teacher_id': only} if only else {})}
    async for lv in CV.leaves.find(q, {'_id': 0, 'teacher_id': 1, 'from_date': 1, 'to_date': 1}):
        d, end = date.fromisoformat(max(lv['from_date'], a)), date.fromisoformat(min(lv['to_date'], z))
        days = out.setdefault(lv['teacher_id'], set())
        while d <= end:
            days.add(d.isoformat()); d += timedelta(days=1)
    return {k: len(v) for k, v in out.items()}


async def gather(iid, a, z, only=None):
    """{teacher_id: his row} for the period; only = one teacher's id."""
    t = TT.ist_now()
    today, mins = t.date().isoformat(), t.hour * 60 + t.minute
    holidays = await TT.holiday_days(iid, a, z)
    q = {'institute_id': iid, 'date': {'$gte': a, '$lte': z}, 'status': {'$in': ['scheduled', 'cancelled']}}
    if only:
        q['$or'] = [{'teacher_id': only}, {'substitute_for': only}, {'absent_teacher_id': only}]
    rows = await TT.classes.find(q, {'_id': 0, 'date': 1, 'start': 1, 'end': 1, 'teacher_id': 1, 'substitute_for': 1, 'absent_teacher_id': 1, 'status': 1,
                                     'uncovered': 1, 'attendance_at': 1, 'subject_id': 1, 'batch_id': 1, 'series_id': 1, 'edited': 1}).to_list(60000)
    subj = {x['id']: x['name'] async for x in T.subjects.find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1})}
    bat = {x['id']: x['name'] async for x in T.batches.find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1})}
    out = {}

    def row(k):
        return out.setdefault(k, _blank())
    for c in rows:
        if TT.hidden_by_holiday(c, holidays):
            continue
        me, was = c['teacher_id'], c.get('substitute_for')
        if c['status'] == 'cancelled':
            row(me)['cancelled'] += 1
            continue
        if c.get('uncovered') and c.get('absent_teacher_id'):
            row(c['absent_teacher_id'])['uncovered'] += 1
            continue
        r = row(me)
        if was and was != me:
            r['took_for_others'] += 1
            row(was)['covered_by_others'] += 1
        if c['date'] < today or (c['date'] == today and c['end'] <= mins):
            r['held'] += 1
            r['minutes'] += c['end'] - c['start']
            s, b = subj.get(c['subject_id'], 'Other'), bat.get(c['batch_id'], 'Batch')
            r['subjects'][s] = r['subjects'].get(s, 0) + c['end'] - c['start']
            r['batches'][b] = r['batches'].get(b, 0) + 1
            r['unmarked'] += not c.get('attendance_at')
        else:
            r['ahead'] += 1
    for k, n in (await _leave_days(iid, a, z, only)).items():
        row(k)['leave_days'] = n
    return {k: v for k, v in out.items() if not only or k == only}


def _view(k, names, r):
    return {'id': k, 'name': names.get(k, 'Teacher'), **{x: r[x] for x in KEYS}, 'hours': round(r['minutes'] / 60, 1),
            'subjects': [{'name': s, 'hours': round(m / 60, 1)} for s, m in sorted(r['subjects'].items(), key=lambda x: -x[1])],
            'batches': [{'name': b, 'classes': n} for b, n in sorted(r['batches'].items(), key=lambda x: -x[1])]}


@router.get('')
async def workload(iid: str = S.IID, start: str = Query(pattern=TT.DAY), end: str = Query(pattern=TT.DAY), u=Depends(S.account)):
    await S.need_part('workload')
    _, m = await S.need(iid, u, S.STAFF)
    a, z, _, _ = period(start, end, future=True)
    only = None if m['role'] in S.MANAGE else u['id']
    data = await gather(iid, a, z, only)
    if not only:   # every teaching member gets a row, even with nothing in the period
        for k in await S.members.distinct('user_id', {'institute_id': iid, 'status': 'active', 'role': 'teacher'}):
            data.setdefault(k, _blank())
    elif only not in data:
        data[only] = _blank()
    names = await S.names(list(data), iid)
    rows = sorted((_view(k, names, r) for k, r in data.items()), key=lambda r: r['name'].lower())
    return {'start': a, 'end': z, 'all': not only, 'rows': rows, 'totals': {x: sum(r[x] for r in rows) for x in KEYS if x != 'minutes'}
            | {'hours': round(sum(r['minutes'] for r in rows) / 60, 1)}}


HEAD = ['Teacher', 'Classes held', 'Hours', 'Classes ahead', 'Took for others', 'Covered by others', 'Leave days', 'Cancelled', 'Left uncovered',
        'Attendance not marked', 'Hours by subject']


def _xlsx(d):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = 'Workload'
    ws.append([f"Teacher workload: {d['start']} to {d['end']}"])
    ws.append(HEAD)
    for r in d['rows']:
        ws.append([r['name'], r['held'], r['hours'], r['ahead'], r['took_for_others'], r['covered_by_others'], r['leave_days'], r['cancelled'], r['uncovered'],
                   r['unmarked'], ', '.join(f"{s['name']} {s['hours']}" for s in r['subjects'])])
    for c in ws[1] + ws[2]:
        c.font = Font(bold=True)
    ws.column_dimensions['A'].width = 26
    ws.column_dimensions['K'].width = 40
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


@router.get('/excel')
async def workload_excel(iid: str = S.IID, start: str = Query(pattern=TT.DAY), end: str = Query(pattern=TT.DAY), u=Depends(S.account)):
    await S.need_part('workload')
    await S.need(iid, u, S.MANAGE)
    d = await workload(iid, start, end, u)
    if not d['all']:
        raise HTTPException(403, 'Only the owner and managers download the workload of every teacher.')
    raw = await asyncio.to_thread(_xlsx, d)
    return Response(raw, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': f'attachment; filename="Teacher workload {d["start"]} to {d["end"]}.xlsx"', 'Cache-Control': 'private, no-store'})
