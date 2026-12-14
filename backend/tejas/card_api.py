"""Matched engine, Phase 2: the owner's card doors (owner only). Matched › Yaad › one card "Badlo" (the owner's own edit of chapter path,
tags, scores, level); the card Excel (all cards, one section, one upload) and the filled sheet back (check first, then "Lagao"); per upload,
its cards still missing a field with the price of reading them and "AI se padhwayein" (money only when the owner presses, after the
approved sample). Nothing here reaches students."""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, HTTPException, Path, Query, Response, UploadFile
from pydantic import Field, StringConstraints

from . import matched_store as MS
from . import yaad_cards as Y
from . import yaad_edit as YE
from . import yaad_padhai as YP
from . import yaad_sheet as SH
from .auth import owner
from .db import audit
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/matched', tags=['Matched cards'])
YID = r'^Y[0-9a-f]{20}$'
UNIT = r'^[A-Za-z0-9_:.-]{3,100}$'
_OWN = 'owner_only_matched_yaad'
CONTRACTS = {'card_api.card_options': (_OWN, 'normal', 'read'),
             'card_api.card_edit': (_OWN, 'control', 'compare_and_set_audited'),
             'card_api.sheet_out': (_OWN, 'normal', 'read'),
             'card_api.sheet_in': (_OWN, 'control', 'all_or_nothing_audited'),
             'card_api.sheet_uploads': (_OWN, 'normal', 'read'),
             'card_api.upload_read': (_OWN, 'control', 'single_run_lock_audited')}


class PathIn(Payload):
    chapter: str = Field(default='', max_length=200)
    topic: str = Field(default='', max_length=200)
    subtopic: str = Field(default='', max_length=300)


class CardEdit(Payload):
    path: PathIn | None = None
    tags: dict[Annotated[str, StringConstraints(pattern=r'^F\d{1,2}$')], Annotated[str, StringConstraints(max_length=400)]] | None = Field(default=None, max_length=12)
    scores: dict[Annotated[str, StringConstraints(pattern=r'^[a-z_]{3,40}$')], int | None] | None = Field(default=None, max_length=30)
    level: str | None = Field(default=None, max_length=40)
    clear: list[Literal['path', 'tags', 'scores', 'level']] = Field(default_factory=list, max_length=4)


class UnitRead(Payload):
    unit: str = Field(pattern=UNIT)
    confirm: bool


MODELS = {'card_api.card_edit': CardEdit, 'card_api.upload_read': UnitRead}


@router.get('/card/{yid}/edit')
async def card_options(yid: str = Path(pattern=YID), u=Depends(owner)):
    d = await YE.options(yid)
    if not d:
        raise HTTPException(404, 'Yeh card nahi mila.')
    return d


@router.put('/card/{yid}/edit')
async def card_edit(body: CardEdit, yid: str = Path(pattern=YID), u=Depends(owner)):
    """"Badlo": the owner's own value beats every sheet and reading; "Mera hatao" (clear) gives a part back to them."""
    try:
        card, changed = await YE.save(yid, body.model_dump(), u['id'])
    except ValueError as e:
        raise HTTPException(422, str(e)[:400]) from None
    if card is None:
        raise HTTPException(404, 'Yeh card nahi mila.')
    if changed:
        await audit(u['id'], 'Matched card edited', yid, ', '.join(changed))
    return {'card': card, 'changed': changed, 'message': ('Card badal gaya: ' + ', '.join(changed) + '.') if changed else 'Kuch nahi badla.'}


@router.get('/card-sheet.xlsx')
async def sheet_out(unit: str = Query('', pattern=r'^(|[A-Za-z0-9_:.-]{3,100})$'), section: str = Query('', max_length=40), u=Depends(owner)):
    """The card Excel: all cards, one section's, or one upload's. An upload whose cards are not made yet gets them first (no AI)."""
    if section and section not in Y.SECTIONS:
        raise HTTPException(422, 'Yeh section nahi hai.')
    if unit and not await SH.cards.count_documents(SH.where(unit), limit=1):
        from . import yaad_fill as YF
        from . import yaad_sync as YS
        await YS.sync()
        await YF.fill()
    raw, n = await SH.export(unit, section)
    name = 'Cards_' + ''.join(ch if ch.isalnum() else '_' for ch in (unit or section or 'sab'))[:60] + '.xlsx'
    return Response(raw, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': f'attachment; filename="{name}"', 'Cache-Control': 'private, no-store', 'X-Card-Rows': str(n)})


@router.post('/card-sheet')
async def sheet_in(dry: bool = Query(False), file: UploadFile = File(...), u=Depends(owner)):
    """The filled card Excel back. All rows or none; dry=true only says what would change (the owner then presses "Lagao")."""
    raw = await file.read(5 * 1024 * 1024 + 1)
    if len(raw) > 5 * 1024 * 1024 or not (file.filename or '').lower().endswith('.xlsx') or not raw.startswith(b'PK'):
        raise HTTPException(422, '5 MB tak ki .xlsx sheet chuniye.')
    try:
        got = await SH.take(raw, file.filename, u['id'], dry)
    except ValueError as e:
        raise HTTPException(422, str(e)[:900]) from None
    p = got['parts']
    what = f"{got['changed']} card badlenge (raasta {p['path']}, tags {p['tags']}, score {p['scores']}, level {p['level']})"
    if got['dry_run']:
        return {**got, 'message': f"Jaanch theek: {got['rows']} rows sahi. {what}. Abhi kuch nahi badla; lagane ke liye \"Lagao\" dabaiye."
                + (f" {got['under_owner']} card par aapka apna edit upar rahega." if got['under_owner'] else '')}
    if got['changed']:
        await audit(u['id'], 'Matched card sheet', 'yaad', f"{got['changed']} cards from {file.filename}"[:300])
    return {**got, 'message': (what.replace('badlenge', 'badal gaye') + '.') if got['changed'] else 'Sheet mein card ki abhi ki value se alag kuch nahi tha; kuch nahi badla.'}


@router.get('/card-sheet/uploads')
async def sheet_uploads(q: str = Query('', max_length=60), u=Depends(owner)):
    return await SH.uploads(q)


@router.post('/card-sheet/uploads/read')
async def upload_read(body: UnitRead, u=Depends(owner)):
    """"AI se padhwayein": this upload's cards still missing a field, read by the database reading (its guards, its price shown first)."""
    if not body.confirm:
        raise HTTPException(422, 'Andaaza dekh kar "haan" kijiye.')
    ids = await SH.unit_ids(body.unit)
    if not ids:
        raise HTTPException(409, 'Is upload ka koi card padhne ko baaki nahi.')
    try:
        v = await YP.start('some', u['id'], ids)
    except MS.StateError as e:
        raise HTTPException(409, str(e)) from None
    await audit(u['id'], 'Matched upload cards reading started', body.unit, f"{len(ids)} cards, estimate {(v.get('run') or {}).get('estimate')}"[:300])
    return {**v, 'message': f'{len(ids)} card padhe ja rahe hain.'}
