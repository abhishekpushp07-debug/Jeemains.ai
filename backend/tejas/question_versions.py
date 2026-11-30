"""Charan 8, "Badle hue sawaal" (JEE Main): 3 Chemistry questions in each of the 50 AITS mocks changed at the same printed numbers. The old
chapter-wise tests keep them as they were; the new ones come as chapter-wise tests of their own ("Organic Mix 1 / 2 / 3").
"Inhe purana version maano": at those addresses the old copies go to a record of their own and keep their old card; the address's record
(the AITS paper's question and its new chapter-wise copy) gets its level and tags from the owner's 150-row sheet (the AITS card workbook).
Writes only the owner's decisions, the sheet's cards and, through "Jod banao", the records. A paper, a test, an attempt or a score is never touched."""
from collections import Counter

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from pydantic import Field
from pymongo import UpdateOne
from starlette.concurrency import run_in_threadpool

from . import levels as LV
from . import matched_cards as C
from . import matched_sources as MS
from . import matched_store as S
from . import question_records as QR
from . import question_tags as QT
from .auth import owner
from .book_store import identity
from .db import audit, now
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/links', tags=['Question links'])
MAX_ITEMS, MAX_BYTES, MAX_ROWS = 300, 10 * 2**20, 300
_OWN = 'owner_only_changed_questions_own_collections_only'
CONTRACTS = {'question_versions.mark': (_OWN, 'control', 'audited_upsert_then_single_flight_rebuild'),
             'question_versions.undo': (_OWN, 'control', 'audited_delete_then_single_flight_rebuild'),
             'question_versions.new_sheet': (_OWN, 'control', 'dry_run_then_all_rows_or_none_audited')}
STRICT = {'invalid', 'pending'}   # a score outside 0-100 or left blank: the 150-row sheet takes all rows or none
BUSY = ' Jod abhi kahin aur ban raha hai; thodi der mein "Dobara jodo" dabaiye, tab yeh lagega.'


class OldItem(Payload):
    id: str = Field(min_length=8, max_length=120)
    old: list[str] = Field(min_length=1, max_length=50)


class MarkOld(Payload):
    items: list[OldItem] = Field(min_length=1, max_length=MAX_ITEMS)


class UndoOld(Payload):
    id: str = Field(min_length=8, max_length=120)


MODELS = {'question_versions.mark': MarkOld, 'question_versions.undo': UndoOld}


async def _exam(slug):
    from .structure import exams
    if not await exams.find_one({'_id': slug}, {'_id': 1}):
        raise HTTPException(404, 'Exam not found.')


def _who(u):
    return (u.get('name') or u.get('email') or 'Owner')[:80]


async def _again(slug, u, message):
    """The records are made again at once; another server's run in progress only delays it."""
    try:
        await QR.rebuild(slug, u['id'])
    except HTTPException as exc:
        if exc.status_code != 409:
            raise
        message += BUSY
    QT.forget()
    return {'message': message, **(await QR.view(slug))}


@router.post('/{slug}/old-versions')
async def mark(slug: str, body: MarkOld, u=Depends(owner)):
    """"Inhe purana version maano" for the addresses the owner saw, each with the very copies the screen showed him."""
    await _exam(slug)
    want = {i.id: sorted(set(i.old)) for i in body.items}
    found = [r async for r in QR.recs().find({'_id': {'$in': list(want)}, 'exam_slug': slug, 'offer': {'$exists': True}}, {'series': 1, 'mock': 1, 'q': 1, 'address': 1, 'offer.old': 1})]
    ok = [r for r in found if r['offer']['old'] == want[r['_id']]]
    if not ok or len(ok) != len(want):
        raise HTTPException(409, 'Yeh list ab badal gayi hai (naya upload ya Draft). Page dobara kholiye.')
    t, who = now(), _who(u)
    ids = {r['_id']: identity('question-version', slug, r['series'], r['mock'], r['q']) for r in ok}
    kept = {d['_id']: set(d.get('old') or []) async for d in QR.versions().find({'_id': {'$in': list(ids.values())}, 'off': {'$ne': True}}, {'old': 1})}
    await QR.versions().bulk_write([UpdateOne({'_id': ids[r['_id']]},
                                              {'$set': {'exam_slug': slug, 'series': r['series'], 'mock': r['mock'], 'q': r['q'], 'address': r.get('address') or '', 'at': t, 'by': u['id'], 'by_name': who,
                                                        'old': sorted(kept.get(ids[r['_id']], set()) | set(r['offer']['old'])), 'off': False},
                                               '$unset': {'off_at': '', 'off_by': ''}, '$setOnInsert': {'created_at': t}}, upsert=True) for r in ok],
                                   ordered=False)
    await audit(u['id'], 'Changed questions: old version', QR.OP + slug, f'{len(ok)} addresses: their old chapter-wise copies get a record of their own. No paper, test, attempt or score is changed.')
    return await _again(slug, u, f'{len(ok)} pate par purana sawaal apne alag record par gaya.')


@router.post('/{slug}/old-versions/undo')
async def undo(slug: str, body: UndoOld, u=Depends(owner)):
    """The owner takes one decision back (kept on file as taken back): the address's copies meet on one record again ("Medium" while they differ)."""
    await _exam(slug)
    d = await QR.versions().find_one_and_update({'_id': body.id, 'exam_slug': slug, 'off': {'$ne': True}}, {'$set': {'off': True, 'off_at': now(), 'off_by': u['id']}})
    if not d:
        raise HTTPException(404, 'Yeh faisla nahi mila. Page dobara kholiye.')
    await audit(u['id'], 'Changed questions: old version taken back', QR.OP + slug, f"{d.get('address') or ''}: one record again. No paper, test, attempt or score is changed.")
    return await _again(slug, u, f"{d.get('address') or 'Yeh pata'}: faisla wapas liya.")


def read(raw):
    """The AITS card workbook's format: Source A ("Question Tags" + "Search Evidence") or Source B ("Cards")."""
    try:
        return MS.read('A', raw)
    except MS.SourceError as exc:
        if exc.code != 'sheet':
            raise
    try:
        return MS.read('B', raw)
    except MS.SourceError as exc:
        if exc.code != 'sheet':
            raise
        raise MS.SourceError('sheet', 'Sheet nahi mili. AITS card wali workbook bhejiye: "Question Tags" + "Search Evidence" (Source A), ya "Cards" (Source B).') from None


def cards_from(rep):
    """([card], [what is wrong]) for every row; one wrong row and nothing is applied."""
    if rep['paused']:
        lost = sorted({h for s in rep['sheets'] for h in s.get('missing') or []})
        return [], ['workbook ke column poore nahi' + (': ' + ', '.join(lost[:8]) if lost else ' (ek column do baar hai)')]
    rows, bad, cards = rep['rows'], [], []
    for r in rows:
        n = next(iter(r['sheet_rows'].values()), None)
        say = [p['say'] for p in r['problems'] if p['level'] == 'reject' or p['code'] in STRICT]
        if rep['source'] == 'A' and all(r['raw'].get(f) in (None, '') for f in ('aits_id', 'mock', 'q')):
            say.append('AITS ID, Mock aur Question teeno khaali.')
        if r['state'] == 'rejected' or say:
            bad.append(f"row {n}: " + ' '.join(say))
            continue
        fields, _, diff, _ = C.resolve(r['values'], None, None) if rep['source'] == 'A' else C.resolve(None, r['values'], None)
        cards.append({'_id': r['key'], 'mock': r['mock'], 'q': r['q'], 'brief': C.brief(fields, diff), 'fields': {k: v for k, v in fields.items() if v is not None},
                      'difficulty': {k: diff[k] for k in ('value', 'band', 'level', 'level_from', 'pending')}, 'row': n, 'notes': [p['say'] for p in r['problems']][:6]})
    if not rows:
        bad.append('sheet mein koi bhari row nahi')
    if len(rows) > MAX_ROWS:
        bad.append(f'{MAX_ROWS} se zyada rows (yeh sheet sirf badle hue sawaalon ki hai)')
    return cards, bad


@router.post('/{slug}/new-sheet')
async def new_sheet(slug: str, dry: bool = Query(False), file: UploadFile = File(...), u=Depends(owner)):
    """The 150-row sheet: each changed question's own level and tags, by its address (Mock, Q). All rows or none; a row left out keeps
    what it had. dry=true reads and checks it and says what would change, writing nothing (the owner then presses "Lagao")."""
    if slug != LV.EXAM:
        raise HTTPException(404, 'Badle hue sawaalon ki sheet abhi sirf JEE Main ke liye hai.')
    raw = await file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES or not (file.filename or '').lower().endswith('.xlsx'):
        raise HTTPException(422, '10 MB tak ki .xlsx sheet chuniye.')
    try:
        rep = await run_in_threadpool(read, raw)
    except MS.SourceError as exc:
        raise HTTPException(422, exc.say) from None
    cards, bad = cards_from(rep)
    if bad:
        raise HTTPException(422, ('Sheet nahi lagi, kuch nahi badla. ' + '; '.join(b.rstrip('.') for b in bad[:8]) + (f' (aur {len(bad) - 8})' if len(bad) > 8 else '') + '.')[:900])
    new = {(r['mock'], r['q']): r async for r in QR.recs().find({'exam_slug': slug, 'version': 'new'}, LV.REC)}
    joined = sum(1 for c in cards if LV.verdict(new.get((c['mock'], c['q'])), c)[0])
    waiting = sum(1 for c in cards if (c['mock'], c['q']) not in new)
    levels = Counter(c['brief']['level'] or 'none' for c in cards)
    have = {c['_id']: c.get('brief') async for c in S.col('new_cards').find({'_id': {'$in': [c['_id'] for c in cards]}}, {'brief': 1})}
    changed = sum(have.get(c['_id']) != c['brief'] for c in cards)
    notes = sum(bool(c['notes']) for c in cards)
    said = {'rows': len(cards), 'changed': changed, 'joined': joined, 'waiting': waiting, 'notes': notes, 'source': rep['source'],
            'levels': {k: levels.get(k, 0) for k in ('easy', 'medium', 'hard', 'extremely_hard', 'none')}}
    tail = (f' {joined} badle hue sawaalon ko inka level milega.' + (f' {waiting} pate abhi "purana version" nahi maane gaye; wahan yeh tab lagega.' if waiting else '')
            + (f' {notes} rows par dhyaan dijiye (unke note dekhiye).' if notes else ''))
    if dry:
        return {'dry_run': True, **said, 'message': f'Dry run theek: {len(cards)} rows sahi hain, {changed} badlengi.{tail} Abhi kuch nahi badla; lagane ke liye "Lagao" dabaiye.'}
    t, name = now(), (file.filename or '')[:120]
    await S.col('new_cards').bulk_write([UpdateOne({'_id': c['_id']}, {'$set': {**{k: v for k, v in c.items() if k != '_id'}, 'file': name, 'updated_at': t}, '$setOnInsert': {'created_at': t}}, upsert=True)
                                        for c in cards], ordered=False)
    await S.col('settings').update_one({'_id': 'new_cards'}, {'$set': {'filename': name, 'at': t, 'by_name': _who(u), 'rows': len(cards), 'source': rep['source']}}, upsert=True)
    await S.bump()   # a saved analysis that shows card levels is made again on its next read
    QT.forget()
    await audit(u['id'], 'Changed questions: 150-row sheet', QR.OP + slug, f'{len(cards)} rows ({name}); only levels and tags of the changed questions. No paper, test, attempt or score is changed.'[:300])
    return {**said, 'message': f'{len(cards)} rows lag gayi.{tail}', **(await QR.view(slug))}
