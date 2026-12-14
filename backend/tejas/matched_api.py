"""Matched (AITS JEE Main), Super Admin routes. Owner only. Reads and writes only tejas_matched_* (and reads the website's papers and
question records). Students see nothing of it yet."""
import csv
import io
import re
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import Field

from .exam_profile import id_cells, id_cols  # noqa: E402
from . import matched_ai as A
from . import matched_engine as E
from . import matched_intake as I
from . import matched_pairs as MP
from . import matched_review as V
from . import matched_rubric as R
from . import matched_store as S
from .auth import owner
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/matched', tags=['Matched'])
PAGE = 50
Revision = Annotated[int, Field(ge=0, le=10**9)]


class NewFile(Payload):
    role: Literal['A', 'B', 'pack', 'atlas', 'cards']
    filename: str = Field(min_length=1, max_length=200)
    size: int = Field(ge=1, le=200 * 2**20)
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')


class FieldEdit(Payload):
    value: int | str | None = Field(default=None)
    clear: Literal['unknown', 'not_applicable'] | None = None
    expected_revision: Revision


class IssueChange(Payload):
    state: Literal['needs_review', 'confirmed', 'disputed', 'resolved']
    note: str = Field(default='', max_length=2000)
    expected_revision: Revision


class SettingsChange(Payload):
    aim: int = Field(ge=1, le=R.PER_MOCK)
    floor: int = Field(ge=1, le=R.PER_MOCK)
    gate: Literal['A', 'B', 'C1', 'C2', 'D', 'S', 'T', 'F']
    ai_on: bool
    ai_daily: int = Field(ge=0, le=20000)
    bar: int | None = Field(default=None, ge=20, le=100)
    extra_on: bool | None = None
    second_on: bool | None = None
    expected_revision: Revision


class PaperNew(Payload):
    set_id: str = Field(min_length=1, max_length=100)
    origin: Literal['memory', 'nta']


class PaperChange(Payload):
    on: bool | None = None
    origin: Literal['memory', 'nta'] | None = None


class TrialStart(Payload):
    paper: str = Field(min_length=1, max_length=100)


class PairChange(Payload):
    status: Literal['SUGGESTED', 'CONFIRMED', 'REMOVED']
    owner_grade: Literal['A', 'B', 'C1', 'C2', 'D', 'E'] | None = None
    note: str = Field(default='', max_length=1000)
    expected_revision: Revision


KEY_RE = rf'M\d{{2}}-Q\d{{{R.QW}}}'   # a card key (JeeLive M01-Q01; NeetLive M01-Q001)
CardKey = Annotated[str, Field(pattern=f'^{KEY_RE}$')]
RealId = Annotated[str, Field(min_length=8, max_length=120)]


class Decide(Payload):
    card: CardKey
    real: RealId
    status: Literal['SUGGESTED', 'CONFIRMED', 'REMOVED']
    expected_revision: Revision | None = None


class PassAbove(Payload):
    min: int = Field(ge=20, le=100)
    hi: int = Field(default=100, ge=20, le=100)
    mock: int | None = Field(default=None, ge=1, le=50)
    paper: str = Field(default='', max_length=100)
    subject: Literal[('', *R.SUBJECTS)] = ''


class Hand(Payload):
    real: RealId
    aits_id: str = Field(min_length=5, max_length=20)


_OWN = 'owner_only_matched_admin_own_collections'
CONTRACTS = {f'matched_api.{name}': (_OWN, tier, mode) for name, tier, mode in (
    ('summary_view', 'normal', 'read'), ('new_file', 'control', 'owner_file_hash_identity'), ('part', 'control', 'immutable_part_hash'),
    ('complete_file', 'control', 'leased_completion'), ('import_view', 'normal', 'read'), ('apply_import', 'control', 'leased_apply_single_flight'),
    ('join_now', 'control', 'idempotent_recompute'), ('card_list', 'normal', 'read'), ('card_export', 'normal', 'read'), ('card_view', 'normal', 'read'),
    ('edit_field', 'control', 'revision_checked_update'), ('unedit_field', 'control', 'revision_checked_update'), ('reread_card', 'control', 'idempotent_flag'),
    ('issue_list', 'normal', 'read'), ('issue_change', 'control', 'revision_checked_update'), ('ladder_view', 'normal', 'read'),
    ('paper_list', 'normal', 'read'), ('paper_new', 'control', 'upsert_by_paper'), ('paper_change', 'control', 'replace_fields_audited'),
    ('paper_view', 'normal', 'read'), ('reread_real', 'control', 'idempotent_flag'), ('pair_change', 'control', 'revision_checked_update'),
    ('settings_change', 'control', 'revision_checked_update'), ('ai_run', 'control', 'single_flight_lease'),
    ('paper_retry', 'control', 'idempotent_flag'), ('mock_pairs', 'normal', 'read'), ('count_view', 'normal', 'read'), ('review_list', 'normal', 'read'),
    ('pair_detail', 'normal', 'read'), ('review_decide', 'control', 'revision_checked_upsert_audited'), ('review_pass_above', 'control', 'bulk_open_to_passed_audited'),
    ('review_hand', 'control', 'upsert_by_pair_audited'), ('rehearsal_view', 'normal', 'read'), ('report_export', 'normal', 'read'),
    ('trial_view', 'normal', 'read'), ('trial_start', 'control', 'single_flight_lease'))}
MODELS = {'matched_api.new_file': NewFile, 'matched_api.edit_field': FieldEdit, 'matched_api.issue_change': IssueChange,
          'matched_api.settings_change': SettingsChange, 'matched_api.paper_new': PaperNew, 'matched_api.paper_change': PaperChange,
          'matched_api.pair_change': PairChange, 'matched_api.review_decide': Decide, 'matched_api.review_pass_above': PassAbove, 'matched_api.review_hand': Hand,
          'matched_api.trial_start': TrialStart}
LIMITS = {'matched_api.edit_field': 48 * 1024, 'matched_api.issue_change': 8 * 1024, 'matched_api.pair_change': 8 * 1024}


async def guard(coro):
    try:
        return await coro
    except LookupError as e:
        raise HTTPException(404, str(e)) from None
    except S.StateError as e:
        raise HTTPException(409, str(e)) from None
    except ValueError as e:
        raise HTTPException(422, str(e)) from None


def _key(key):
    if not re.fullmatch(KEY_RE, key):
        raise HTTPException(404, 'Card nahi mila.')
    return key


@router.get('/summary')
async def summary_view(u=Depends(owner)):
    took = await I.safe_sync()
    A.kick()
    return {**await S.summary(), 'ai': await A.status(), 'aits': await I.aits_line(), 'syncing': took is None}  # syncing: the page asks again in a moment


@router.post('/files')
async def new_file(body: NewFile, u=Depends(owner)):
    return await guard(S.open_file(body.role, body.filename, body.size, body.sha256, u['id']))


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
    return await guard(S.complete(fid, u['id']))


@router.get('/imports/{iid}')
async def import_view(iid: str, s: str = Query('', max_length=20), page: int = Query(1, ge=1, le=400), u=Depends(owner)):
    imp = await S.col('imports').find_one({'_id': iid})
    if not imp:
        raise HTTPException(404, 'Import nahi mila.')
    items = [x for x in imp.pop('items', None) or [] if not s or x['s'] == s]
    return {**imp, 'id': imp.pop('_id'), 'items': items[(page - 1) * 100:page * 100], 'items_total': len(items), 'page': page}


@router.post('/imports/{iid}/apply')
async def apply_import(iid: str, u=Depends(owner)):
    out = {'applied': await guard(S.apply(iid, u['id']))}
    MP.forget()
    return out


@router.post('/join')
async def join_now(u=Depends(owner)):
    out = await S.join(u['id'])
    MP.forget()
    E._cache['at'] = 0
    return out


EXPORT = (*id_cols(), 'Mock', 'Q', 'Subject', 'Chapter', 'Topic', 'Subtopic', 'Difficulty /100', 'Level', 'Excel mein likha (A)', 'B Level /100', 'B ka level',
          'Excel mein likha (B)', 'A-B level ka farq', 'Website')


def _cards_filter(mock, subject, state, flag, q, level):
    f = {}
    if level in R.LEVEL_KEYS:
        f['brief.level'] = level
    elif level == 'pending':
        f['brief.level'] = None
    if mock:
        f['mock'] = mock
    if subject in R.SUBJECTS:
        f['brief.subject'] = subject
    if state in ('attached', 'review', S.HELD):
        f['link.state'] = state
    elif state == 'waiting':
        f['link.state'] = {'$nin': ['attached', 'review', S.HELD]}
    elif state in ('done', 'failed'):
        f['read.state'] = state
    if flag == 'two_chapters':
        f['family.rule'] = MP.TWO
    elif flag:
        f['flags'] = flag
    if q.strip():
        rx = {'$regex': re.escape(q.strip()), '$options': 'i'}
        f['$or'] = [{'aits_id': rx}, {'brief.path1_chapter': rx}, {'brief.path1_topic': rx}, {'family.family': rx}]
    return f


def _cell(v):
    """A sheet never runs a card's words as a formula."""
    s = '' if v is None else str(v)
    return "'" + s if s[:1] in ('=', '+', '-', '@', '\t', '\r') else s


@router.get('/cards.csv')
async def card_export(mock: int | None = Query(None, ge=1, le=R.MOCKS), subject: str = Query('', max_length=20), state: str = Query('', max_length=20),
                      flag: str = Query('', max_length=40), q: str = Query('', max_length=80), level: str = Query('', max_length=20), u=Depends(owner)):
    """The cards of the list's filter as one sheet: the score, its level, and beside it the band each workbook wrote."""
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(EXPORT)
    rows = S.col('cards').find(_cards_filter(mock, subject, state, flag, q, level), {'mock': 1, 'q': 1, 'aits_id': 1, 'brief': 1, 'difficulty': 1, 'link.state': 1, 'family.family': 1})
    async for c in rows.sort([('mock', 1), ('q', 1)]).limit(5000):
        b, d = c.get('brief') or {}, c.get('difficulty') or {}
        w.writerow([_cell(x) for x in (*id_cells(c.get('aits_id')), c.get('mock'), c.get('q'), b.get('subject'), (c.get('family') or {}).get('family') or b.get('path1_chapter'), b.get('path1_topic'),
                                       b.get('path1_subtopic'), b.get('difficulty'), b.get('band'), d.get('band_a'), d.get('imported_b'), R.band(d.get('imported_b')),
                                       d.get('band_b'), R.level_gap(b.get('difficulty'), d.get('imported_b')), (c.get('link') or {}).get('state') or 'waiting')])
    return Response('\ufeff' + out.getvalue(), media_type='text/csv; charset=utf-8',
                    headers={'Content-Disposition': 'attachment; filename="Matched_cards_4_level.csv"', 'Cache-Control': 'private, no-store'})


@router.get('/cards')
async def card_list(mock: int | None = Query(None, ge=1, le=R.MOCKS), subject: str = Query('', max_length=20), state: str = Query('', max_length=20),
                    flag: str = Query('', max_length=40), q: str = Query('', max_length=80), level: str = Query('', max_length=20),
                    page: int = Query(1, ge=1, le=200), u=Depends(owner)):
    f = _cards_filter(mock, subject, state, flag, q, level)
    total = await S.col('cards').count_documents(f)
    rows = await S.col('cards').find(f, {'mock': 1, 'q': 1, 'aits_id': 1, 'brief': 1, 'flags': 1, 'link.state': 1, 'read.state': 1, 'family.family': 1,
                                          'revision': 1, 'sources.A.at': 1, 'sources.B.at': 1}).sort([('mock', 1), ('q', 1)]).skip((page - 1) * PAGE).limit(PAGE).to_list(PAGE)
    return {'items': [{**c, 'key': c.pop('_id')} for c in rows], 'total': total, 'page': page, 'page_size': PAGE}


async def _with_pairs(out):
    out['pairs'] = [{**p, 'id': p.pop('_id')} async for p in S.col('pairs').find({'card': out['key']}, {'model1.reasons': 0}).limit(40)]
    return out


@router.get('/cards/{key}')
async def card_view(key: str, u=Depends(owner)):
    return await _with_pairs(await guard(S.card_detail(_key(key))))


@router.put('/cards/{key}/fields/{field}')
async def edit_field(key: str, field: str, body: FieldEdit, u=Depends(owner)):
    out = await _with_pairs(await guard(S.edit(_key(key), field, body.value, body.clear, body.expected_revision, u['id'])))
    MP.forget()
    return out


@router.delete('/cards/{key}/fields/{field}')
async def unedit_field(key: str, field: str, expected_revision: int = Query(ge=0, le=10**9), u=Depends(owner)):
    out = await _with_pairs(await guard(S.unedit(_key(key), field, expected_revision, u['id'])))
    MP.forget()
    return out


@router.post('/cards/{key}/reread')
async def reread_card(key: str, u=Depends(owner)):
    await guard(A.reread_card(_key(key), u['id']))
    return {'queued': True}


@router.get('/issues')
async def issue_list(state: str = Query('', max_length=20), kind: str = Query('', max_length=20), page: int = Query(1, ge=1, le=200), u=Depends(owner)):
    f = {**({'state': state} if state else {'state': {'$in': ['needs_review', 'disputed']}}), **({'kind': kind} if kind else {})}
    total = await S.col('issues').count_documents(f)
    rows = await S.col('issues').find(f).sort([('kind', 1), ('card', 1)]).skip((page - 1) * PAGE).limit(PAGE).to_list(PAGE)
    return {'items': [{**i, 'id': i.pop('_id')} for i in rows], 'total': total, 'page': page, 'page_size': PAGE}


@router.put('/issues/{iid}')
async def issue_change(iid: str, body: IssueChange, u=Depends(owner)):
    return await guard(S.set_issue(iid, body.state, body.note, body.expected_revision, u['id']))


@router.get('/ladder')
async def ladder_view(u=Depends(owner)):
    return await E.ladder()


@router.get('/papers')
async def paper_list(u=Depends(owner)):
    took = await I.safe_sync()
    return {'items': await E.candidates(), 'auto': await I.rows(), 'syncing': took is None}


@router.post('/papers/{set_id}/retry')
async def paper_retry(set_id: str, u=Depends(owner)):
    return await guard(I.retry(set_id, u['id']))


@router.post('/papers')
async def paper_new(body: PaperNew, u=Depends(owner)):
    out = await guard(E.register(body.set_id, body.origin, u['id']))
    MP.forget()
    return out


@router.put('/papers/{set_id}')
async def paper_change(set_id: str, body: PaperChange, u=Depends(owner)):
    out = await guard(E.change_paper(set_id, body.on, body.origin, u['id']))
    await I.safe_sync()   # the paper that stands for the shift may be another one now
    MP.forget()
    return out


@router.get('/papers/{set_id}')
async def paper_view(set_id: str, u=Depends(owner)):
    return await guard(E.paper_detail(set_id))


@router.post('/reals/{rid}/reread')
async def reread_real(rid: str, u=Depends(owner)):
    await guard(A.reread_real(rid, u['id']))
    return {'queued': True}


@router.put('/pairs/{pid}')
async def pair_change(pid: str, body: PairChange, u=Depends(owner)):
    out = await guard(E.change_pair(pid, body.status, body.owner_grade, body.note, body.expected_revision, u['id']))
    MP.forget()
    return out


@router.get('/mocks/{mock}/pairs')
async def mock_pairs(mock: int, u=Depends(owner)):
    if not 1 <= mock <= R.MOCKS:
        raise HTTPException(404, 'Mock 1 se 50 tak hota hai.')
    return await MP.of_mock(mock)


@router.get('/count')
async def count_view(u=Depends(owner)):
    return await MP.count()


@router.get('/review')
async def review_list(mock: int | None = Query(None, ge=1, le=R.MOCKS), paper: str = Query('', max_length=100), subject: str = Query('', max_length=20),
                      lo: int = Query(0, ge=0, le=100), hi: int = Query(100, ge=0, le=100), status: Literal['', 'open', 'passed', 'removed'] = '',
                      unpaired: bool = False, page: int = Query(1, ge=1, le=400), u=Depends(owner)):
    return await V.table({'mock': mock, 'paper': paper, 'subject': subject if subject in R.SUBJECTS else '', 'lo': lo, 'hi': hi, 'status': status, 'unpaired': unpaired}, page)


@router.get('/pair')
async def pair_detail(card: str = Query(pattern=f'^{KEY_RE}$'), real: str = Query(min_length=8, max_length=120), u=Depends(owner)):
    return await guard(V.pair_detail(card, real))


@router.post('/review/decide')
async def review_decide(body: Decide, u=Depends(owner)):
    return await guard(V.decide(body.card, body.real, body.status, body.expected_revision, u['id']))


@router.post('/review/pass-above')
async def review_pass_above(body: PassAbove, u=Depends(owner)):
    return await V.pass_above(body.min, body.hi, {'mock': body.mock, 'paper': body.paper, 'subject': body.subject}, u['id'])


@router.post('/review/hand')
async def review_hand(body: Hand, u=Depends(owner)):
    return await guard(V.hand(body.real, body.aits_id, u['id']))


@router.get('/rehearsal')
async def rehearsal_view(u=Depends(owner)):
    return await V.rehearsal()


@router.get('/report.xlsx')
async def report_export(u=Depends(owner)):
    return Response(await V.report(), media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': 'attachment; filename="Matched_report.xlsx"', 'Cache-Control': 'private, no-store'})


@router.put('/settings')
async def settings_change(body: SettingsChange, u=Depends(owner)):
    out = await guard(S.save_settings({k: getattr(body, k) for k in ('aim', 'floor', 'gate', 'ai_on', 'ai_daily', 'bar', 'extra_on', 'second_on')
                                       if getattr(body, k) is not None}, body.expected_revision, u['id']))
    E._cache['at'] = 0
    MP.forget()
    if out['ai_on']:
        A.kick()
    return out


@router.post('/ai/run')
async def ai_run(u=Depends(owner)):
    A.kick()
    return await A.status()


@router.get('/trial')
async def trial_view(u=Depends(owner)):
    return await A.trial_view()


@router.post('/trial')
async def trial_start(body: TrialStart, u=Depends(owner)):
    return await guard(A.start_trial(body.paper, u['id']))
