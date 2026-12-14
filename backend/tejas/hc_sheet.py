"""High Chance 900, Phase 2: the tags sheet with each question's id. Download: id, number, chapter, tag, score of the list as it is now
(the chapter as stored, or the chapter-wise PDF's own name). An uploaded sheet (high_chance.tags_sheet) first passes its rows here: a row of
a question taken off the list since, and a row with nothing filled, are left out and counted; rows with only a number are checked against
the list as it was when the last sheet was applied, and numbers that now point at other questions are counted in a warning. Lagao still
works after the warning: the owner decides."""
import io

from fastapi import APIRouter, Depends, Response

from . import high_chance as HC
from .auth import owner
from .db import db, now
from .hc_chapters import key_of, tidy, titles_of

router = APIRouter(prefix='/api/admin/high-chance', tags=['High chance tags sheet'])
marks = db.tejas_hc_sheet_marks
CONTRACTS = {'hc_sheet.download': ('owner_only_high_chance_list_and_settings', 'normal', 'read')}
MODELS = {}
HEAD = ['id', 'number', 'chapter', 'tag', 'score']
NOTE = ('Har row ek sawaal hai. "id" mat badaliye: sheet id se lagti hai, number se nahi (list badalne par number khisak sakte hain). '
        'chapter zaroori; tag aur score (0-100 poora ank) chahein to. Jo row na bharni ho use khaali chhodiye ya mita dijiye. Pehle dry run, phir Lagao.')
XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


async def active_rows(subject):
    """The list in the same order and numbering the tags sheet reads."""
    return [r async for r in HC.items.find({'subject': subject, 'removed': {'$ne': True}}, {'_id': 0, 'id': 1, 'chapter': 1, 'tag': 1, 'score': 1, 'import_id': 1})
            .sort([('position', 1), ('id', 1)]).limit(HC.MAX_LIST)]


def shown(chapter, title):
    """The chapter the sheet shows, by the chapters card's rule: the stored one, else the chapter-wise PDF's own name."""
    return tidy(chapter) if key_of(chapter) or not key_of(title) else tidy(title)


async def settle(rows):
    """(rows, stored): a chapter sent back exactly as the download showed it keeps what is stored, so an unedited sheet changes nothing
    and the PDF's own name or a tidied spelling is never written into old rows."""
    have = {d['id']: d async for d in HC.items.find({'id': {'$in': [r[0] for r in rows]}}, {'_id': 0, 'id': 1, 'chapter': 1, 'tag': 1, 'score': 1, 'import_id': 1})}
    titles = await titles_of({d.get('import_id') for d in have.values()})
    out = [(hc, have[hc].get('chapter') if tidy(chapter) == shown(have[hc].get('chapter'), titles.get(have[hc].get('import_id'))) else chapter, tag, score)
           for hc, chapter, tag, score in rows]
    return out, have


def workbook(rows, titles):
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = 'High chance tags'
    ws.append(HEAD)
    for n, r in enumerate(rows, 1):
        ws.append([r['id'], n, shown(r.get('chapter'), titles.get(r.get('import_id'))), r.get('tag') or '', r.get('score')])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value, str) and c.value.startswith('='):
                c.data_type = 's'   # owner's words, never a formula
    for col, w in zip('ABCDE', (24, 9, 36, 36, 8)):
        ws.column_dimensions[col].width = w
    wb.create_sheet('Padhiye').append([NOTE])
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


@router.get('/{exam}/{subject}/tags-sheet')
async def download(exam: str, subject: str, u=Depends(owner)):
    """The subject's tags sheet to fill: every listed question with its id. Reads only."""
    HC._exam(exam)
    HC._subject(subject)
    rows = await active_rows(subject)
    raw = workbook(rows, await titles_of({r.get('import_id') for r in rows}))
    return Response(raw, media_type=XLSX, headers={'Content-Disposition': f'attachment; filename="High_chance_{HC.SHORT[subject]}_tags.xlsx"',
                                                   'Cache-Control': 'private, no-store'})


def columns(head_row):
    head = {}
    for i, h in enumerate(head_row or []):
        k = HC.HEADS.get(' '.join(str(h or '').split()).lower())
        if k and k not in head:
            head[k] = i
    return head


def blank(v):
    return v is None or str(v).strip() == ''


async def number_warning(subject, numbers, active):
    if not numbers:
        return ''
    m = await marks.find_one({'_id': subject}, {'_id': 0, 'ids': 1})
    if m:
        was = m.get('ids') or []
        moved = sum(1 for n in numbers if n <= len(was) and n <= len(active) and was[n - 1] != active[n - 1])
    elif await HC.items.count_documents({'subject': subject, 'removed': True}, limit=1):
        moved = -1   # no sheet applied yet, but questions have left the list since
    else:
        return ''
    if not moved:
        return ''
    what = f'{moved} number ab doosre sawaal par hain' if moved > 0 else 'kuch number ab doosre sawaal par ho sakte hain'
    return (f'Chetavni: is sheet mein {len(numbers)} rows sirf number se hain, aur list badli hai: {what}. '
            'Behtar: "Sheet download (id ke saath)" karke bhariye. Phir bhi lagana ho to Lagao dabaiye.')


async def prepare(subject, rows, active):
    """(rows for sheet_rows, notes). Leaves out rows of questions since taken off and rows with nothing filled; warns on moved numbers."""
    notes = {'gone': 0, 'empty': 0, 'warning': ''}
    if not rows:
        return rows, notes
    head = columns(rows[0])
    cell = lambda row, k: row[head[k]] if k in head and head[k] < len(row) else None  # noqa: E731
    off = {d['id'] async for d in HC.items.find({'subject': subject, 'removed': True}, {'_id': 0, 'id': 1})}
    keep, numbers = [rows[0]], []
    for row in rows[1:]:
        if all(blank(v) for v in row):
            keep.append(row)
            continue
        ident = str(cell(row, 'id') or '').strip()
        if ident and ident in off:
            notes['gone'] += 1
            continue
        if all(blank(cell(row, k)) for k in ('chapter', 'tag', 'score')):
            notes['empty'] += 1
            continue
        if not ident and HC.whole(cell(row, 'number')):
            numbers.append(HC.whole(cell(row, 'number')))
        keep.append(row)
    notes['warning'] = await number_warning(subject, numbers, active)
    return keep, notes


def said(notes):
    out = ''
    if notes['gone']:
        out += f" {notes['gone']} rows chhodi: woh sawaal ab list mein nahi hain."
    if notes['empty']:
        out += f" {notes['empty']} khaali rows chhodi."
    return out + (' ' + notes['warning'] if notes['warning'] else '')


async def remember(subject, active, u):
    """The list as this sheet was applied: an old number-only sheet is checked against it."""
    await marks.update_one({'_id': subject}, {'$set': {'ids': active, 'at': now(), 'by': u['id']}}, upsert=True)
