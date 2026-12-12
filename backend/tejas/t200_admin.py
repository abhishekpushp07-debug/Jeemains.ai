"""Score 200 (Bloodline, Wing Fire) Super Admin routes. Owner only; reads and writes only tejas_t200_*, its own picture records
and its own score200 papers."""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, Response
from pydantic import Field
from starlette.concurrency import run_in_threadpool

from . import t200_papers as P
from . import t200_store as S
from .auth import owner
from .db import audit, files, get, now
from .request_contracts import Payload
from .exam_profile import profile as _exam_profile
SCORE = _exam_profile()['score_name']   # 'Score 200' (JeeLive) / 'Score 650' (NEET UG)

router = APIRouter(prefix='/api/admin/score200', tags=[f'{SCORE}'])
Series = Literal['bloodline', 'wingfire']
SER = Path(pattern=r'^(bloodline|wingfire)$')
from .t200_read import PAPER as PAGE, POS   # one mock a page (JeeLive 75, NEET UG 180); ID positions 2 / 3 digits
MOCK = Path(ge=1, le=24 if POS == 2 else 99)
QID = Path(pattern=r'^(BL|WF)-\d{2}-\d{%d}$' % POS)


class NewFile(Payload):
    series: Series
    role: Literal['pdf', 'text', 'xlsx']
    filename: str = Field(min_length=1, max_length=200)
    size: int = Field(ge=1, le=2**31)   # the 100 MB rule is t200_store.open_file's, with its own sentence
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')


class NewImport(Payload):
    series: Series
    pdf: str = Field(min_length=10, max_length=120)
    meta: str | None = Field(default=None, max_length=120)


class CropDecide(Payload):
    ok: bool
    note: str = Field(default='', max_length=500)


class Flag(Payload):
    on: bool
    why: str = Field(default='', max_length=500)


class Switches(Payload):
    live: bool | None = None
    weightage_on: bool | None = None


class AllNote(Payload):
    note: str = Field(default='', max_length=500)


class Chosen(Payload):
    mocks: list[Annotated[int, Field(ge=1, le=24 if POS == 2 else 99)]] = Field(min_length=1, max_length=24 if POS == 2 else 99)


_OWN = 'owner_only_score200_admin_own_collections'
CONTRACTS = {f't200_admin.{name}': (_OWN, tier, mode) for name, tier, mode in (
    ('overview', 'normal', 'read'), ('format_file', 'normal', 'read'), ('new_file', 'control', 'owner_file_hash_identity'), ('part', 'control', 'immutable_part_hash'),
    ('complete_file', 'control', 'leased_completion'), ('new_import', 'control', 'not_idempotent_audited'), ('import_view', 'normal', 'read'),
    ('apply_import', 'control', 'state_checked_single_apply_audited'), ('mock_list', 'normal', 'read'), ('mock_gallery', 'normal', 'read'),
    ('crop_decide', 'control', 'fingerprint_bound_audited'), ('live_change', 'control', 'idempotent_flag_audited'),
    ('make_samples', 'batch', 'replace_by_mock'), ('samples_view', 'normal', 'read'), ('recipe_view', 'normal', 'read'),
    ('switches', 'control', 'replace_fields_audited'), ('hold_change', 'control', 'idempotent_flag_audited'),
    ('release_change', 'control', 'idempotent_flag_audited'), ('item_list', 'normal', 'read'), ('item_view', 'normal', 'read'),
    ('picture', 'batch', 'read'), ('crop_run', 'control', 'single_flight_lease'), ('issued_list', 'normal', 'read'),
    ('crop_pass_all', 'control', 'fingerprint_bound_audited'), ('samples_all', 'batch', 'replace_by_mock'), ('live_chosen', 'control', 'idempotent_flag_audited'))}
MODELS = {'t200_admin.new_file': NewFile, 't200_admin.new_import': NewImport, 't200_admin.crop_decide': CropDecide,
          't200_admin.live_change': Flag, 't200_admin.switches': Switches, 't200_admin.hold_change': Flag, 't200_admin.release_change': Flag,
          't200_admin.crop_pass_all': AllNote, 't200_admin.live_chosen': Chosen}


async def guard(coro):
    try:
        return await coro
    except LookupError as e:
        raise HTTPException(404, str(e)) from None
    except S.StateError as e:
        raise HTTPException(409, str(e)) from None
    except ValueError as e:
        raise HTTPException(422, str(e)) from None


def clean(d, drop=()):
    return {k: v for k, v in (d or {}).items() if k not in ('_id', 'path', *drop)}


@router.get('')
async def overview(u=Depends(owner)):
    out = {}
    for s in S.SERIES:
        await S.kick(s)
        b = await P.bank_of(s)
        mocks = [m async for m in S.col('mocks').find({'series': s}, {'status': 1, 'ready': 1, 'crop_passed': 1})]
        out[s] = {'name': P.NAME[s], 'tag': P.TAG[s], 'version': b.get('version', 0), 'summary': b.get('summary'), 'crop': b.get('crop'),
                  'live': bool(b.get('live')), 'weightage_on': bool(b.get('weightage_on')), 'applied_at': b.get('applied_at'),
                  'history': (b.get('history') or [])[-10:], 'mocks_live': sum(m.get('status') == 'live' for m in mocks),
                  'mocks_ready': sum(bool(m.get('ready')) for m in mocks), 'mocks_passed': sum(bool(m.get('crop_passed')) for m in mocks), 'mocks_total': len(mocks),
                  'files': [await S.file_view(f) async for f in S.col('files').find({'series': s}).sort('created_at', -1).limit(8)],
                  'imports': [clean(i, ('report', 'mocks', 'problems')) | {'id': i['_id'], 'summary': (i.get('report') or {}).get('summary')}
                              async for i in S.col('imports').find({'series': s}).sort('created_at', -1).limit(5)],
                  'issued': await S.col('issued').count_documents({'series': s})}
    return {'series': out, 'chunk_size': S.CHUNK}


@router.post('/files')
async def new_file(body: NewFile, u=Depends(owner)):
    return await guard(S.open_file(body.series, body.role, body.filename, body.size, body.sha256, u['id']))


@router.put('/files/{fid}/parts/{n}')
async def part(fid: str, n: int, request: Request, sha256: str = Query(pattern=r'^[0-9a-f]{64}$'), u=Depends(owner)):
    declared = request.headers.get('content-length')
    if declared and (not declared.isdigit() or int(declared) > S.CHUNK):
        raise HTTPException(413, 'Hissa 4 MB se bada hai.')
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > S.CHUNK:
            raise HTTPException(413, 'Hissa 4 MB se bada hai.')
    return {'received': await guard(S.put_part(fid, n, bytes(data), sha256))}


@router.post('/files/{fid}/complete')
async def complete_file(fid: str, u=Depends(owner)):
    return await guard(S.complete(fid))


@router.post('/imports')
async def new_import(body: NewImport, u=Depends(owner)):
    iid = await guard(S.start_import(body.series, body.pdf, body.meta, u['id']))
    await audit(u['id'], f'{SCORE} dry run', iid, body.series)
    return {'id': iid, 'message': 'Dry run shuru. Kuch bhi students tak nahi jaata jab tak aap "Lagao" na dabayein.'}


@router.get('/imports/{iid}')
async def import_view(iid: str, status: str = Query('', pattern=r'^(|matched|held|unresolved|noted)$'), page: int = Query(1, ge=1, le=100), u=Depends(owner)):
    imp = await S.col('imports').find_one({'_id': iid})
    if not imp:
        raise HTTPException(404, 'Dry run nahi mila.')
    if imp['state'] == 'reading' and imp.get('until', 0) < now():
        await S.col('imports').update_one({'_id': iid}, {'$set': {'state': 'failed', 'say': 'Padhai beech mein ruk gayi (server restart). Dobara dry run chalaiye.'}})
        imp = await S.col('imports').find_one({'_id': iid})
    q = {'import_id': iid}
    if status == 'noted':
        q['notes.0'] = {'$exists': True}
    elif status:
        q['status'] = status
    fields = {'_id': 0, 'qid': 1, 'mock': 1, 'pos': 1, 'subject': 1, 'format': 1, 'key': 1, 'status': 1, 'reasons': 1, 'notes': 1, 'alloc': 1, 'bin': 1,
              'credited': 1, 'supplied': 1, 'pages': 1}
    total = await S.col('import_items').count_documents(q) if imp['state'] in ('ready', 'applied') else 0
    rows = await S.col('import_items').find(q, fields).sort([('mock', 1), ('pos', 1)]).skip((page - 1) * PAGE).limit(PAGE).to_list(PAGE) if total else []
    return {**clean(imp, ('mocks',)), 'id': iid, 'items': rows, 'items_total': total, 'page': page, 'per_page': PAGE}


@router.post('/imports/{iid}/apply')
async def apply_import(iid: str, u=Depends(owner)):
    got = await guard(S.apply(iid, u['id']))
    await audit(u['id'], f'{SCORE} applied', iid, f"version {got['version']}, {got['changed']} badle")
    return {**got, 'message': f"Version {got['version']} lag gaya ({got['changed']} sawaal naye/badle). Tasveerein ab ban rahi hain."}


def mock_row(m):
    return {k: m.get(k) for k in ('mock', 'status', 'ready', 'blocked', 'count', 'crop_passed', 'crop_pass', 'note', 'issues', 'paper_id', 'live_at', 'version')} | \
        {'phase': P.phase_label(m['mock'])}


@router.get('/{series}/mocks')
async def mock_list(series: str = SER, u=Depends(owner)):
    await P.refresh_mocks(series)
    rows = [mock_row(m) async for m in S.col('mocks').find({'series': series}, {'ids': 0, 'recipe': 0, 'crop_log': 0}).sort('mock', 1)]
    from .db import attempts
    for r in rows:
        r['attempts'] = await attempts.count_documents({'set_id': {'$regex': f'^s200-{P.SHORT[series]}-{r["mock"]:02d}-'}})
    return {'mocks': rows}


def item_card(x, sha):
    c = x.get('crop') or {}
    return {'qid': x['qid'], 'pos': x['pos'], 'subject': x['subject'], 'format': x['format'], 'key': x['key'], 'state': S.state(x, sha),
            'status': x['status'], 'reasons': x.get('reasons') or [], 'notes': x.get('notes') or [], 'alloc': x.get('alloc'), 'bin': x.get('bin'),
            'level': x.get('level'), 'credited': x.get('credited'), 'supplied': x.get('supplied'), 'hold': x.get('hold'), 'release': x.get('release'),
            'pieces': [{'file_id': r['file_id'], 'part': r['part'], 'w': r['w'], 'h': r['h']} for r in c.get('c_refs') or []],
            'solution': [r['file_id'] for r in c.get('s_refs') or []], 'whole': [r['file_id'] for r in c.get('q_refs') or []],
            'pages': x.get('pages'), 'crop_error': x.get('crop_error'), 'solution_parts': len((x.get('solution') or {}).get('parts') or [])}


@router.get('/{series}/mocks/{mock}')
async def mock_gallery(series: str = SER, mock: int = MOCK, u=Depends(owner)):
    await P.refresh_mocks(series)
    m = await S.col('mocks').find_one({'_id': f'{series}:{mock}'})
    if not m:
        raise HTTPException(404, 'Mock nahi mila.')
    sha = (await P.bank_of(series)).get('pdf_sha')
    rows = await P.items_of(series, m['ids'])
    return {**mock_row(m), 'recipe': m.get('recipe'), 'crop_log': (m.get('crop_log') or [])[-10:], 'items': [item_card(x, sha) for x in rows]}


@router.post('/{series}/mocks/{mock}/crop-check')
async def crop_decide(body: CropDecide, series: str = SER, mock: int = MOCK, u=Depends(owner)):
    m = await guard(P.crop_check(series, mock, body.ok, body.note, u['id']))
    await audit(u['id'], f'{SCORE} crop check', f'{series}:{mock}', 'pass' if body.ok else 'fail')
    return {'message': 'Crop check Pass.' if body.ok else 'Crop check Fail likha gaya; mock Live nahi ho sakta.', 'mock': mock_row(m)}


@router.post('/{series}/mocks/{mock}/live')
async def live_change(body: Flag, series: str = SER, mock: int = MOCK, u=Depends(owner)):
    got = await guard(P.go_live(series, mock, body.on, u['id']))
    await audit(u['id'], f'{SCORE} mock live' if body.on else f'{SCORE} mock taken back', f'{series}:{mock}', got.get('paper_id', ''))
    return got


@router.post('/{series}/mocks/{mock}/samples')
async def make_samples(series: str = SER, mock: int = MOCK, u=Depends(owner)):
    doc = await guard(P.samples(series, mock, u['id']))
    await audit(u['id'], f'{SCORE} samples', f'{series}:{mock}', f"{sum(1 for p in doc['papers'] if p.get('ok'))} bane")
    return doc


async def _has_mocks(series):
    if not await S.col('mocks').count_documents({'series': series}, limit=1):
        raise HTTPException(409, 'Pehle is series ka PDF lagaiye.')


def _why(rows):
    return ' '.join(f"Mock {r['mock']:02d}: {r['why']}" for r in rows[:3]) + (f' (+{len(rows) - 3} aur)' if len(rows) > 3 else '')


@router.post('/{series}/all/crop-pass')
async def crop_pass_all(body: AllNote, series: str = SER, u=Depends(owner)):
    await _has_mocks(series)
    got = await P.crop_pass_all(series, body.note, u['id'])
    for n in got['passed']:
        await audit(u['id'], f'{SCORE} crop check', f'{series}:{n}', 'pass (sab ek saath)')
    msg = f"{len(got['passed'])} mock ka crop check Pass." + (f" {len(got['already'])} pehle se Pass." if got['already'] else '') + \
        (f" {len(got['skipped'])} ruke: " + _why(got['skipped']) if got['skipped'] else '')
    return {**got, 'message': msg}


@router.post('/{series}/all/samples')
async def samples_all(series: str = SER, u=Depends(owner)):
    await _has_mocks(series)
    if not await S.col('mocks').count_documents({'series': series, 'crop_passed': True}, limit=1):
        raise HTTPException(422, 'Pehle kisi mock ka crop check Pass kijiye.')
    got = await P.samples_all(series, u['id'])
    for x in got['made']:
        await audit(u['id'], f'{SCORE} samples', f"{series}:{x['mock']}", f"{x['ok']} bane (sab ek saath)")
    short = [x for x in got['made'] if x['ok'] < 5]
    msg = f"{len(got['made'])} mock ke samples bane, {len(got['made']) - len(short)} ke 5/5 theek." + \
        (f" {len(short)} mein kami: " + _why([{'mock': x['mock'], 'why': ' · '.join(x['shortage']) or f"{x['ok']}/5 theek"} for x in short]) if short else '')
    return {**got, 'message': msg}


@router.post('/{series}/all/live')
async def live_chosen(body: Chosen, series: str = SER, u=Depends(owner)):
    await _has_mocks(series)
    got = await P.live_many(series, body.mocks, u['id'])
    for x in got['live']:
        await audit(u['id'], f'{SCORE} mock live', f"{series}:{x['mock']}", x['paper_id'])
    msg = f"{len(got['live'])} mock Live ho gaye." + (f" {len(got['already'])} pehle se Live." if got['already'] else '') + \
        (f" {len(got['skipped'])} Live nahi hue: " + _why(got['skipped']) if got['skipped'] else '')
    return {**got, 'message': msg}


@router.get('/{series}/mocks/{mock}/samples')
async def samples_view(series: str = SER, mock: int = MOCK, u=Depends(owner)):
    doc = await S.col('samples').find_one({'_id': f'{series}:{mock}'})
    return clean(doc) if doc else {'papers': [], 'shortage': [], 'at': None}


@router.get('/{series}/recipes')
async def recipe_view(series: str = SER, u=Depends(owner)):
    return await P.recipes(series)


@router.put('/{series}/switches')
async def switches(body: Switches, series: str = SER, u=Depends(owner)):
    b = await P.bank_of(series)
    if not b:
        raise HTTPException(409, 'Pehle is series ka PDF lagaiye.')
    upd = {k: v for k, v in body.model_dump().items() if v is not None}
    if upd.get('weightage_on') and not await S.col('samples').find_one({'series': series, 'papers.ok': True}):
        raise HTTPException(422, 'Pehle kisi ek mock ke 5 sample paper bana kar dekhiye, phir Weightage chalu kijiye.')
    await S.col('banks').update_one({'_id': series}, {'$set': {**upd, 'switched_at': now(), 'switched_by': u['id']}})
    await audit(u['id'], f'{SCORE} switches', series, str(upd))
    return {'message': 'Badal diya.', **upd}


async def _flag(series, qid, field, body, u):
    x = await S.col('items').find_one({'_id': f'{series}:{qid}'})
    if not x:
        raise HTTPException(404, 'Sawaal nahi mila.')
    if field == 'release' and body.on and x['status'] != 'held':
        raise HTTPException(422, 'Sirf "held" sawaal chhode ja sakte hain; unresolved ko pehle PDF mein theek kijiye.')
    await S.col('items').update_one({'_id': x['_id']}, {'$set': {field: {'on': body.on, 'why': body.why, 'by': u['id'], 'at': now()}}})
    await P.refresh_mocks(series)
    await audit(u['id'], f'{SCORE} {field}', f'{series}:{qid}', f"{'on' if body.on else 'off'} {body.why}")
    y = await S.col('items').find_one({'_id': x['_id']})
    return {'message': 'Badal diya.', 'item': item_card(y, (await P.bank_of(series)).get('pdf_sha'))}


@router.post('/{series}/items/{qid}/hold')
async def hold_change(body: Flag, series: str = SER, qid: str = QID, u=Depends(owner)):
    return await _flag(series, qid, 'hold', body, u)


@router.post('/{series}/items/{qid}/release')
async def release_change(body: Flag, series: str = SER, qid: str = QID, u=Depends(owner)):
    return await _flag(series, qid, 'release', body, u)


@router.get('/{series}/items')
async def item_list(series: str = SER, state: str = Query('', pattern=r'^(|matched|held|unresolved|crop)$'), mock: int = Query(0, ge=0, le=24 if POS == 2 else 99),
                    page: int = Query(1, ge=1, le=100), u=Depends(owner)):
    sha = (await P.bank_of(series)).get('pdf_sha')
    q = {'series': series, **({'mock': mock} if mock else {})}
    rows = [item_card(x, sha) async for x in S.col('items').find(q, {'stem': 0, 'solution_text': 0, 'options': 0}).sort([('mock', 1), ('pos', 1)])]
    rows = [r for r in rows if not state or r['state'] == state]
    return {'items': rows[(page - 1) * PAGE:page * PAGE], 'total': len(rows), 'page': page, 'per_page': PAGE}


@router.get('/{series}/items/{qid}')
async def item_view(series: str = SER, qid: str = QID, u=Depends(owner)):
    x = await S.col('items').find_one({'_id': f'{series}:{qid}'})
    if not x:
        raise HTTPException(404, 'Sawaal nahi mila.')
    sha = (await P.bank_of(series)).get('pdf_sha')
    return {**item_card(x, sha), **{k: x.get(k) for k in ('stem', 'options', 'solution_text', 'primary', 'secondary', 'third', 'route', 'seconds',
                                                            'score', 'band', 'hist', 'figure_text', 'option_figures', 'rev', 'version')}}


@router.get('/picture/{fid}')
async def picture(fid: str = Path(pattern=r'^[0-9a-f-]{36}$'), u=Depends(owner)):
    f = await files.find_one({'id': fid, 'score200': {'$exists': True}}, {'_id': 0, 'id': 1})
    if not f:
        raise HTTPException(404, 'Tasveer nahi mili.')
    from .derivatives import render_crop
    return Response(await run_in_threadpool(render_crop, await get(files, fid), {}), media_type='image/png', headers={'Cache-Control': 'private, max-age=3600'})


@router.post('/{series}/crop/run')
async def crop_run(series: str = SER, u=Depends(owner)):
    b = await P.bank_of(series)
    if not b.get('pdf_sha'):
        raise HTTPException(409, 'Pehle PDF lagaiye.')
    await S.col('banks').update_one({'_id': series, 'crop.state': {'$in': ['done', 'failed']}}, {'$set': {'crop.state': 'queued'}})
    await S.kick(series)
    return {'message': 'Tasveerein ban rahi hain.'}


@router.get('/{series}/issued')
async def issued_list(series: str = SER, page: int = Query(1, ge=1, le=1000), u=Depends(owner)):
    q = {'series': series}
    total = await S.col('issued').count_documents(q)
    rows = await S.col('issued').find(q, {'_id': 0}).sort('at', -1).skip((page - 1) * 30).limit(30).to_list(30)
    refusals = await S.col('refusals').find(q, {'_id': 0}).sort('at', -1).limit(20).to_list(20)
    return {'items': rows, 'total': total, 'page': page, 'refusals': refusals}


FORMAT = {'format.pdf': ('application/pdf', 'NEET_Score650_bank_format.pdf'), 'sample_bank.pdf': ('application/pdf', 'TEST_NEET_Bloodline_Question_Bank.pdf'),
          'dna_template.xlsx': ('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'TEST_NEET_Bloodline_DNA.xlsx')}
_format = {}


@router.get('/format/{name}')
async def format_file(name: Literal['format.pdf', 'sample_bank.pdf', 'dna_template.xlsx'], u=Depends(owner)):
    """"Format aur sample" (owner only): the NEET bank format in plain words, and a synthetic TEST bank (2 mocks) and its DNA Excel to copy."""
    from pathlib import Path as _P
    from . import t200_sample as X
    if not _format:
        md = (_P(__file__).resolve().parent.parent / 'assets' / 'score650_bank_format.md').read_text()
        raw, xlsx, _ = await run_in_threadpool(X.bank, 2)
        _format.update({'format.pdf': await run_in_threadpool(X.spec_pdf, md), 'sample_bank.pdf': raw, 'dna_template.xlsx': xlsx})
    kind, filename = FORMAT[name]
    return Response(_format[name], media_type=kind, headers={'Content-Disposition': f'attachment; filename="{filename}"', 'Cache-Control': 'private, no-store'})
