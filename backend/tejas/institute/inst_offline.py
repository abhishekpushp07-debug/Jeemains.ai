"""Run Your Institute, Phase 2 pocket 2a: offline (OMR) test results (Super Admin switch "omr", Off until turned On).
A teacher records a test held on paper: title, date, batches and its subjects with full marks. Marks come from an Excel/CSV sheet (the
template lists every student with a Student ID; a Phone column works too, so an OMR machine's sheet can be used) or are typed in; an
absent student can be given marks later (marked "makeup"). Nothing is shown to students or parents until the teacher publishes; then
each sees only his own marks with his batch and institute rank. Its own collections: online DPPs/tests and public JeeLive are untouched."""
import asyncio
import csv
import io
import re
from datetime import date
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from fastapi import Path as FPath
from pydantic import Field

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_parents as PR
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT
from . import inst_work as W

router = APIRouter(prefix='/api/institutes/{iid}/offline', tags=['Run Your Institute'])
tests = db.tejas_inst_offline
marks = db.tejas_inst_offline_marks
ID = r'^[0-9a-f-]{36}$'
TID = FPath(pattern=ID)
SHEET_BYTES = 2 * 1024 * 1024
ROWS_MAX = 3000
ABSENT = {'a', 'ab', 'abs', 'absent', 'y', 'yes', '1', 'true', 'x'}
_STAFF = 'institute_staff_teacher_own_batches'
CONTRACTS = {
    'inst_offline.new_test': (_STAFF, 'control', 'single_create'),
    'inst_offline.listing': (_STAFF, 'normal', 'read'),
    'inst_offline.mine': ('institute_student_own_marks', 'normal', 'read'),
    'inst_offline.one': (_STAFF, 'normal', 'read'),
    'inst_offline.template': (_STAFF, 'normal', 'read'),
    'inst_offline.sheet': (_STAFF, 'control', 'preview_only'),
    'inst_offline.save_marks': ('institute_giver_or_manager', 'control', 'upsert_per_student'),
    'inst_offline.publish': ('institute_giver_or_manager', 'control', 'idempotent_set'),
    'inst_offline.take_back': ('institute_giver_or_manager', 'control', 'soft_withdraw'),
}
Bid = Annotated[str, Field(pattern=ID)]


class Subject(Payload):
    name: str = Field(min_length=1, max_length=40)
    max: float = Field(gt=0, le=1000)


class NewTest(Payload):
    title: str = Field(min_length=2, max_length=120)
    held_on: str = Field(pattern=r'^\d{4}-\d{2}-\d{2}$')
    batch_ids: list[Bid] = Field(min_length=1, max_length=20)
    subjects: list[Subject] = Field(min_length=1, max_length=8)


class Row(Payload):
    user_id: Bid
    marks: list[Optional[float]] = Field(default_factory=list, max_length=8)
    absent: bool = False


class SaveMarks(Payload):
    rows: list[Row] = Field(min_length=1, max_length=ROWS_MAX)


class Publish(Payload):
    on: bool


MODELS = {'inst_offline.new_test': NewTest, 'inst_offline.save_marks': SaveMarks, 'inst_offline.publish': Publish}
LIMITS = {'inst_offline.save_marks': 512 * 1024, 'inst_offline.new_test': 8 * 1024}


async def _on(iid, u, roles=None):
    await S.need_part('omr')
    return await S.need(iid, u, roles)


def _view(t, names=None):
    out = {k: t.get(k) for k in ('id', 'title', 'held_on', 'batch_ids', 'subjects', 'published', 'published_at', 'status', 'created_at')}
    out['out_of'] = round(sum(s['max'] for s in t['subjects']), 2)
    if names is not None:
        out['batches'] = [names.get(b, 'Batch') for b in t['batch_ids']]
    return out


def ranks(rows):
    """{user_id: (institute rank, batch rank)} among students with marks; equal totals share a rank."""
    got = [r for r in rows if not r.get('absent') and r.get('total') is not None]
    totals = [r['total'] for r in got]
    by_b = {}
    for r in got:
        by_b.setdefault(r['batch_id'], []).append(r['total'])
    return {r['user_id']: (1 + sum(x > r['total'] for x in totals), 1 + sum(x > r['total'] for x in by_b[r['batch_id']])) for r in got}


async def _test(iid, tid, u, m):
    t = await tests.find_one({'id': tid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not t or not W._may_see(t, u, m, await W._taught(iid, u)):
        raise HTTPException(404, 'This test is not in your institute.')
    return t


def _may_change(t, u, m):
    if m['role'] not in S.MANAGE and t['by'] != u['id']:
        raise HTTPException(403, 'Only the teacher who added it (or a manager) changes its marks.')


async def _roster(iid, t):
    return {e['user_id']: e['batch_id'] async for e in PE.enrol.find({'institute_id': iid, 'batch_id': {'$in': t['batch_ids']}, 'status': 'active'},
                                                                     {'_id': 0, 'user_id': 1, 'batch_id': 1})}


@router.post('')
async def new_test(body: NewTest, iid: str = S.IID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    ids = list(dict.fromkeys(body.batch_ids))
    if await T.batches.count_documents({'institute_id': iid, 'id': {'$in': ids}, 'status': 'active'}) != len(ids):
        raise HTTPException(404, 'One of these batches is not in your institute.')
    if m['role'] == 'teacher' and set(ids) - await W._taught(iid, u):
        raise HTTPException(403, 'A teacher adds tests only for the batches he teaches.')
    try:
        held = date.fromisoformat(body.held_on)
    except ValueError:
        raise HTTPException(422, 'Give the date the test was held.') from None
    if held > TT.ist_now().date() or held.year < 2020:
        raise HTTPException(422, 'Give the date the test was held (today or earlier).')
    subjects = [{'name': S.text(s.name), 'max': round(s.max, 2)} for s in body.subjects]
    if any(not s['name'] for s in subjects) or len({s['name'].lower() for s in subjects}) != len(subjects):
        raise HTTPException(422, 'Give each subject its own name.')
    doc = {'id': uid(), 'institute_id': iid, 'title': S.text(body.title), 'held_on': body.held_on, 'batch_ids': ids, 'subjects': subjects,
           'published': False, 'status': 'active', 'by': u['id'], 'created_at': now(), 'revision': 1}
    await tests.insert_one(dict(doc))
    await S.log(iid, u, 'offline test added', doc['title'])
    return {'item': _view(doc, await W._batch_names(iid)), 'message': f"{doc['title']} added. Now fill its marks."}


@router.get('')
async def listing(iid: str = S.IID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    taught = await W._taught(iid, u)
    rows = [t for t in await tests.find({'institute_id': iid, 'status': 'active'}, {'_id': 0}).sort([('held_on', -1), ('created_at', -1)]).to_list(300)
            if W._may_see(t, u, m, taught)]
    names = await W._batch_names(iid)
    done = {x['_id']: x['n'] async for x in marks.aggregate([{'$match': {'test_id': {'$in': [t['id'] for t in rows]}}}, {'$group': {'_id': '$test_id', 'n': {'$sum': 1}}}])}
    out = []
    per = {x['_id']: x['n'] async for x in PE.enrol.aggregate([{'$match': {'institute_id': iid, 'status': 'active'}}, {'$group': {'_id': '$batch_id', 'n': {'$sum': 1}}}])}
    for t in rows:
        out.append({**_view(t, names), 'entered': done.get(t['id'], 0), 'students': sum(per.get(b, 0) for b in t['batch_ids']), 'mine': t['by'] == u['id']})
    return {'items': out}


async def results_of(iid, sid, published_only=True):
    """One student's offline results (newest first) with his ranks; used by his own page and his parents' page."""
    find = {'institute_id': iid, 'status': 'active', **({'published': True} if published_only else {})}
    my = {r['test_id']: r async for r in marks.find({'institute_id': iid, 'user_id': sid}, {'_id': 0})}
    out = []
    for t in await tests.find({**find, 'id': {'$in': list(my)}}, {'_id': 0}).sort('held_on', -1).to_list(200):
        rows = await marks.find({'test_id': t['id']}, {'_id': 0, 'user_id': 1, 'batch_id': 1, 'total': 1, 'absent': 1}).to_list(ROWS_MAX)
        rk, r = ranks(rows).get(sid), my[t['id']]
        n = sum(1 for x in rows if not x.get('absent'))
        totals = [x['total'] for x in rows if not x.get('absent')]
        out.append({**_view(t), 'absent': r.get('absent', False), 'marks': r.get('marks'), 'total': r.get('total'), 'makeup': r.get('makeup', False),
                    'rank': rk[0] if rk else None, 'of': n, 'batch_rank': rk[1] if rk else None,
                    'batch_of': sum(1 for x in rows if not x.get('absent') and x['batch_id'] == r['batch_id']),
                    'average': round(sum(totals) / len(totals), 2) if totals else None, 'top': max(totals) if totals else None})
    return out


@router.get('/mine')
async def mine(iid: str = S.IID, u=Depends(S.account)):
    _, m = await _on(iid, u)
    if m['role'] != 'student':
        raise HTTPException(403, 'This is the student page.')
    return {'items': await results_of(iid, u['id'])}


@router.get('/{tid}')
async def one(iid: str = S.IID, tid: str = TID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    t = await _test(iid, tid, u, m)
    roster = await _roster(iid, t)
    got = {r['user_id']: r async for r in marks.find({'test_id': tid}, {'_id': 0})}
    people, bn = await S.names(set(roster) | set(got), iid), await W._batch_names(iid)
    rk = ranks(list(got.values()))
    rows = []
    for sid in set(roster) | set(got):
        r = got.get(sid) or {}
        rows.append({'id': sid, 'code': sid[:8], 'name': people.get(sid, 'Student'), 'batch': bn.get(r.get('batch_id') or roster.get(sid), ''), 'in_batch': sid in roster,
                     'entered': bool(r), 'absent': r.get('absent', False), 'marks': r.get('marks'), 'total': r.get('total'), 'makeup': r.get('makeup', False),
                     'rank': rk.get(sid, (None,))[0], 'batch_rank': rk.get(sid, (None, None))[1]})
    rows.sort(key=lambda x: (x['rank'] or 10 ** 6, not x['entered'], x['name'].lower()))
    sat = [r for r in got.values() if not r.get('absent')]
    stats = {'entered': len(got), 'sat': len(sat), 'absent': len(got) - len(sat),
             'average': round(sum(r['total'] for r in sat) / len(sat), 2) if sat else None, 'top': max((r['total'] for r in sat), default=None),
             'subjects': [round(sum((r['marks'] or [0] * 8)[i] or 0 for r in sat) / len(sat), 2) if sat else None for i in range(len(t['subjects']))]}
    return {'item': _view(t, bn), 'students': rows, 'stats': stats, 'can_change': m['role'] in S.MANAGE or t['by'] == u['id']}


def _book(t, rows, phones):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = 'Marks'
    head = ['Student ID', 'Name', 'Batch'] + (['Phone'] if phones else []) + [f"{s['name']} (out of {s['max']:g})" for s in t['subjects']] + ['Absent (write A)']
    ws.append(head)
    for r in rows:
        ws.append([r['code'], r['name'], r['batch']] + ([phones.get(r['id'], '')] if phones else [])
                  + [(r['marks'] or [None] * 8)[i] if r['entered'] and not r['absent'] else None for i in range(len(t['subjects']))] + ['A' if r['absent'] else None])
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.column_dimensions['B'].width = 26
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


@router.get('/{tid}/template')
async def template(iid: str = S.IID, tid: str = TID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    t = await _test(iid, tid, u, m)
    data = await one(iid, tid, u)
    rows = sorted(data['students'], key=lambda r: (r['batch'], r['name'].lower()))
    phones = {}
    if m['role'] in S.MANAGE:   # only owners and managers see students' phone numbers
        phones = {p['id']: p.get('phone') or '' async for p in S.profiles.find({'id': {'$in': [r['id'] for r in rows]}}, {'_id': 0, 'id': 1, 'phone': 1})}
    raw = await asyncio.to_thread(_book, t, rows, phones)
    safe = re.sub(r'[^A-Za-z0-9 ._()-]', '_', t['title'])[:80] or 'marks'
    return Response(raw, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': f'attachment; filename="{safe} marks.xlsx"', 'Cache-Control': 'private, no-store'})


def _grid(raw, name):
    if name.lower().endswith('.xlsx'):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True, keep_links=False)
        return [[('' if c is None else str(c)).strip() for c in row] for row in wb.worksheets[0].iter_rows(values_only=True, max_row=ROWS_MAX + 5)]
    return [[c.strip() for c in row] for row in csv.reader(io.StringIO(raw.decode('utf-8-sig', errors='replace')))][:ROWS_MAX + 5]


def _num(v):
    v = v.replace(',', '').strip()
    if re.fullmatch(r'-?\d+(\.\d+)?', v):
        return float(v)
    raise ValueError(v)


def _columns(head, subjects):
    """The sheet column of each subject: its exact heading first ("Physics (out of 100)"), else a heading starting with its name that no
    longer subject name also starts (so "Physics" never takes "Physics Lab"); one column is never used for two subjects."""
    names = [s['name'].lower() for s in subjects]
    base = [c.split(' (out of')[0].strip() for c in head]
    cols = [next((i for i, b in enumerate(base) if b == n), None) for n in names]
    for k, n in enumerate(names):
        if cols[k] is None:
            cols[k] = next((i for i, c in enumerate(head) if c.startswith(n) and i not in cols and base[i] not in names
                            and not any(len(o) > len(n) and c.startswith(o) for o in names)), None)
    return cols


@router.post('/{tid}/sheet')
async def sheet(iid: str = S.IID, tid: str = TID, file: UploadFile = File(...), u=Depends(S.account)):
    """Reads a marks sheet and says, row by row, what it would save. Nothing is saved here."""
    _, m = await _on(iid, u, S.STAFF)
    t = await _test(iid, tid, u, m)
    if not (file.filename or '').lower().endswith(('.xlsx', '.csv')):
        raise HTTPException(422, 'Use an Excel (.xlsx) or CSV file.')
    raw = await file.read(SHEET_BYTES + 1)
    if len(raw) > SHEET_BYTES:
        raise HTTPException(413, 'Keep the sheet under 2 MB.')
    try:
        grid = [r for r in await asyncio.to_thread(_grid, raw, file.filename) if any(r)]
    except Exception:  # noqa: BLE001  any unreadable sheet
        raise HTTPException(422, 'This file could not be read. Save it again as .xlsx or .csv and try once more.') from None
    at = next((i for i, r in enumerate(grid[:10]) if any(re.search(r'student id|phone|mobile', c.lower()) for c in r)), None)
    if at is None:
        raise HTTPException(422, 'Keep the first row as headings, with a "Student ID" or "Phone" column (download the template to see).')
    head = [c.lower() for c in grid[at]]
    col = lambda *w: next((i for i, c in enumerate(head) if any(x in c for x in w)), None)  # noqa: E731
    c_id, c_ph, c_nm, c_ab = col('student id'), col('phone', 'mobile'), col('name'), col('absent')
    subj = _columns(head, t['subjects'])
    if len(t['subjects']) == 1 and subj[0] is None:
        subj = [col('total', 'marks', 'score')]
    if None in subj:
        raise HTTPException(422, 'The sheet needs a column for ' + ', '.join(s['name'] for s, c in zip(t['subjects'], subj) if c is None) + '.')
    roster = await _roster(iid, t)
    names = await S.names(roster, iid)
    by_code = {}
    for sid in roster:
        by_code.setdefault(sid[:8], []).append(sid)
    by_name = {}
    for sid, n in names.items():
        by_name.setdefault(n.lower(), []).append(sid)
    by_phone = {}
    if m['role'] in S.MANAGE:   # teachers never see phone numbers, so a sheet cannot be used to look them up either
        by_phone = {p['phone']: p['id'] async for p in S.profiles.find({'id': {'$in': list(roster)}}, {'_id': 0, 'id': 1, 'phone': 1}) if p.get('phone')}
    pick = lambda r, i: r[i] if i is not None and i < len(r) else ''  # noqa: E731
    out, seen = [], set()
    for n, r in enumerate(grid[at + 1:at + 1 + ROWS_MAX], at + 2):   # n = the row number the teacher sees in Excel
        row = {'row': n, 'name': S.text(pick(r, c_nm))[:60], 'status': 'ok'}
        sid = None
        code = pick(r, c_id).lower()
        if code:
            sid = (by_code.get(code) or [None])[0] if len(by_code.get(code, [])) == 1 else None
        if not sid and pick(r, c_ph):
            try:
                sid = by_phone.get(PE._phone(re.sub(r'\.0$', '', pick(r, c_ph))))
            except HTTPException:
                sid = None
        if not sid and not code and row['name'] and len(by_name.get(row['name'].lower(), [])) == 1:
            sid = by_name[row['name'].lower()][0]
        if not sid:
            hint = {'why': 'Phone numbers are matched for owners and managers only. Use the Student ID from the marks sheet.'} if pick(r, c_ph) and m['role'] not in S.MANAGE else {}
            out.append({**row, 'status': 'not_found', **hint}); continue
        if sid in seen:
            out.append({**row, 'status': 'repeat'}); continue
        seen.add(sid)
        row.update(user_id=sid, name=names.get(sid, row['name']))
        cells = [pick(r, i) for i in subj]
        if pick(r, c_ab).lower() in ABSENT or (all(c.lower() in ABSENT - {'1', 'y', 'yes', 'true'} for c in cells if c) and any(cells) and not any(re.search(r'\d', c) for c in cells)):
            out.append({**row, 'absent': True, 'marks': None}); continue
        if not any(cells):
            out.append({**row, 'status': 'empty'}); continue
        try:
            vals = [_num(c) if c else 0.0 for c in cells]
        except ValueError as e:
            out.append({**row, 'status': 'bad_marks', 'why': f'"{e}" is not a number'}); continue
        over = next((s for s, v in zip(t['subjects'], vals) if not -s['max'] <= v <= s['max']), None)
        if over:
            out.append({**row, 'status': 'bad_marks', 'why': f"{over['name']} goes from -{over['max']:g} to {over['max']:g}"}); continue
        out.append({**row, 'absent': False, 'marks': vals, 'blank_as_zero': any(not c for c in cells)})
    ok = [r for r in out if r['status'] == 'ok']
    return {'rows': out, 'summary': {'ok': len(ok), 'absent': sum(1 for r in ok if r['absent']), 'problems': len(out) - len(ok),
                                     'missing': len(set(roster) - seen)}}


@router.put('/{tid}/marks')
async def save_marks(body: SaveMarks, iid: str = S.IID, tid: str = TID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    t = await _test(iid, tid, u, m)
    _may_change(t, u, m)
    roster = await _roster(iid, t)
    old = {r['user_id']: r async for r in marks.find({'test_id': tid}, {'_id': 0, 'user_id': 1, 'absent': 1, 'batch_id': 1})}
    k = len(t['subjects'])
    for r in body.rows:
        if r.user_id not in roster and r.user_id not in old:
            raise HTTPException(404, 'One of these students is not in the batches of this test.')
        if not r.absent and (len(r.marks) != k or any(v is None or not -s['max'] <= v <= s['max'] for v, s in zip(r.marks, t['subjects']))):
            raise HTTPException(422, f"Give {k} mark{'s' if k > 1 else ''} for each student, each within its full marks.")
    t0, n = now(), 0
    for r in body.rows:
        vals = None if r.absent else [round(v, 2) for v in r.marks]
        prev = old.get(r.user_id)
        sets = {'test_id': tid, 'institute_id': iid, 'user_id': r.user_id, 'batch_id': roster.get(r.user_id) or prev['batch_id'], 'absent': r.absent,
                'marks': vals, 'total': None if r.absent else round(sum(vals), 2), 'at': t0, 'by': u['id']}
        if r.absent:
            sets['makeup'] = False
        elif prev and prev.get('absent') and t.get('published'):
            sets['makeup'] = True   # absent when results came out, marks given later
        await marks.update_one({'test_id': tid, 'user_id': r.user_id}, {'$set': sets, '$setOnInsert': {'id': uid(), 'created_at': t0}}, upsert=True)
        n += 1
    await S.log(iid, u, 'offline marks saved', f"{t['title']}: {n} students")
    return {'saved': n, 'message': f"Marks saved for {n} student{'s' if n != 1 else ''}." + ('' if t.get('published') else ' Publish when you are ready; students see nothing before that.')}


@router.post('/{tid}/publish')
async def publish(body: Publish, iid: str = S.IID, tid: str = TID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    t = await _test(iid, tid, u, m)
    _may_change(t, u, m)
    if body.on and not await marks.count_documents({'test_id': tid}):
        raise HTTPException(409, 'Fill some marks before you publish.')
    await tests.update_one({'id': tid}, {'$set': {'published': body.on, 'published_at': now() if body.on else None}})
    await S.log(iid, u, 'offline results ' + ('published' if body.on else 'hidden'), t['title'])
    return {'message': 'Published. Each student (and his parents) sees his own marks and rank.' if body.on else 'Hidden from students and parents again.'}


@router.post('/{tid}/take-back')
async def take_back(iid: str = S.IID, tid: str = TID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    t = await _test(iid, tid, u, m)
    _may_change(t, u, m)
    await tests.update_one({'id': tid, 'status': 'active'}, {'$set': {'status': 'withdrawn', 'withdrawn_at': now(), 'withdrawn_by': u['id']}})
    await S.log(iid, u, 'offline test removed', t['title'])
    return {'message': f'"{t["title"]}" removed. Its marks stay saved in your records.'}


async def _child_hook(iid, sid):
    if not (await S.settings())['parts'].get('omr'):
        return {}
    return {'offline_results': await results_of(iid, sid)}


PR.CHILD_EXTRA.append(_child_hook)


async def indexes():
    t = SafeIndexes(tests)
    await t.create_index('id', unique=True)
    await t.create_index([('institute_id', 1), ('status', 1), ('held_on', -1)])
    mk = SafeIndexes(marks)
    await mk.create_index([('test_id', 1), ('user_id', 1)], unique=True)
    await mk.create_index([('institute_id', 1), ('user_id', 1)])
