"""High Chance Tag Bank (new Phase 1, pocket 3): the owner's "High Chance 900 Tag Bank" .xlsx (sheet "Question Tags": AITS ID PHY-001 ...,
Primary / Secondary chapter, Primary topic, Difficulty /100, Answer format) put on the subject's list questions that carry that printed label
(cut by "Machine se kaato"). The same three fields the tags sheet sets: chapter, tag (= Primary topic), score (= Difficulty /100, so its level).
The book's own printed chapter is never changed: a different bank chapter is only reported. An empty chapter takes the bank's, matched to the
official NTA unit (Primary, else Secondary, else a plain-name equivalent below), or stays empty and is listed. Dry run first, then "Lagao".
Questions without a label (older uploads, AI-read PDFs) and other subjects' rows are left as they are."""
import io
from collections import Counter

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from pymongo import UpdateOne
from starlette.concurrency import run_in_threadpool

from . import high_chance as HC
from . import matched_rubric as R
from .auth import owner
from .db import audit, db
from .hc_ai_read import unit_name
from .hc_chapters import key_of
from .hc_gaps import unit_of

router = APIRouter(prefix='/api/admin/high-chance', tags=['High chance tag bank'])
CONTRACTS = {'hc_tagbank.tag_bank': ('owner_only_high_chance_list_and_settings', 'control', 'revision_checked_update_audited')}
MODELS = {}
SHEET = 'Question Tags'
NEED = ('AITS ID', 'Subject', 'Primary chapter', 'Primary topic', 'Difficulty /100')
SAME = {'Organic Chemistry: Basic Principles': 'Some Basic Principles of Organic Chemistry', 'Amines and Diazonium Salts': 'Organic Compounds Containing Nitrogen',
        'Carboxylic Acids and Their Derivatives': 'Organic Compounds Containing Oxygen', 'Centre of Mass and Collisions': 'Rotational Motion'}
KIND = {'Single-correct MCQ': 'mcq', 'Numerical answer': 'integer'}


def official(subject, *names):
    """The official NTA unit for the first name that is one (or has a plain-name equivalent), else ''."""
    for n in names:
        if n and (u := unit_of(subject, key_of(n))):
            return unit_name(subject, u)
    return next((SAME[n] for n in names if n in SAME), '')


def score_of(v):
    try:
        n = float(str(v).strip())
    except (TypeError, ValueError):
        return None
    return int(n) if n == int(n) and 0 <= n <= 100 else None


def read_bank(raw, subject):
    """{label: {chapter, bank, topic, score, kind}} for the subject's rows of the "Question Tags" sheet. A label written twice gets
    {'dup': True} and is left alone (the report names it)."""
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    if SHEET not in wb.sheetnames:
        raise ValueError(f'Is sheet mein "{SHEET}" naam ka panna nahi hai.')
    rows = wb[SHEET].iter_rows(values_only=True)
    head = [str(x or '').strip() for x in next(rows, ())]
    if missing := [k for k in NEED if k not in head]:
        raise ValueError('"Question Tags" mein yeh column nahi mile: ' + ', '.join(missing) + '.')
    ix = {k: head.index(k) for k in head if k}
    get = lambda r, k: (str(r[ix[k]]).strip() if k in ix and ix[k] < len(r) and r[ix[k]] is not None else '')  # noqa: E731
    out = {}
    for r in rows:
        label = get(r, 'AITS ID').upper()
        if not label or get(r, 'Subject') != subject:
            continue
        primary = get(r, 'Primary chapter')
        if label in out:
            out[label] = {'dup': True}
            continue
        out[label] = {'chapter': official(subject, primary, get(r, 'Secondary chapter')), 'bank': primary, 'topic': get(r, 'Primary topic')[:120],
                      'score': score_of(r[ix['Difficulty /100']] if ix['Difficulty /100'] < len(r) else None), 'kind': KIND.get(get(r, 'Answer format'), '')}
    wb.close()
    return out


def plan(bank, items):
    """What "Lagao" would write, and what it reports without writing. A blank bank cell keeps what the question has."""
    rows, conflicts, empty, kinds, seen = [], [], [], [], set()
    for it in items:
        b = bank.get(it['source_label'])
        if not b or b.get('dup'):
            continue
        seen.add(it['source_label'])
        have = it.get('chapter') or ''
        if have and b['chapter'] and have != b['chapter']:
            conflicts.append({'label': it['source_label'], 'book': have, 'bank': b['bank']})
        if not have and not b['chapter']:
            empty.append(it['source_label'])
        if b['kind'] and b['kind'] != (it.get('question') or {}).get('type'):
            kinds.append(it['source_label'])
        new = (have or b['chapter'] or None, b['topic'] or it.get('tag') or '', b['score'] if b['score'] is not None else it.get('score'))
        rows.append((it['_id'], new, new != (it.get('chapter') or None, it.get('tag') or '', it.get('score')), not have and bool(b['chapter'])))
    return rows, conflicts, empty, kinds, len({k for k, v in bank.items() if not v.get('dup')} - seen)


def said(n, rows, conflicts, empty, kinds, absent):
    filled = sum(r[3] for r in rows)
    out = f'Tag Bank mein {n} rows; list ke {len(rows)} sawaal mile, {sum(r[2] for r in rows)} badlenge'
    out += f', {filled} ko chapter milega' if filled else ''
    out += f'. {len(conflicts)} ka chapter kitaab se alag: kitaab wala rahega' if conflicts else ''
    out += f'. {len(empty)} ka chapter ab bhi nahi' if empty else ''
    out += f'. {len(kinds)} ka answer format alag' if kinds else ''
    out += f'. {absent} rows ke sawaal list mein nahi' if absent else ''
    return out + '.'


@router.post('/{exam}/{subject}/tag-bank')
async def tag_bank(exam: str, subject: str, revision: int = Query(..., ge=0, le=10**9), dry: bool = Query(False), file: UploadFile = File(...),
                   book: str = Query('', max_length=80), u=Depends(owner)):
    """The Tag Bank on this subject's labelled list questions. dry=true reads and says what would change, writing nothing. When the labels
    are in more than one book of the list, the owner picks the book (book=its id) and only that book's questions change."""
    HC._exam(exam); HC._subject(subject)
    raw = await file.read(10 * 1024 * 1024 + 1)
    if len(raw) > 10 * 1024 * 1024 or not (file.filename or '').lower().endswith('.xlsx') or not raw.startswith(b'PK'):
        raise HTTPException(422, '10 MB tak ki .xlsx Tag Bank chuniye.')
    try:
        bank = await run_in_threadpool(read_bank, raw, subject)
    except ValueError as exc:
        raise HTTPException(422, str(exc)[:600]) from None
    except Exception:  # noqa: BLE001  a damaged workbook
        raise HTTPException(422, 'Yeh .xlsx khul nahi payi. Excel mein dobara save karke bhejiye.') from None
    if not bank:
        raise HTTPException(422, f'Tag Bank mein {subject} ki koi row nahi mili.')
    items = await HC.items.find({'subject': subject, 'removed': {'$ne': True}, 'source_label': {'$in': list(bank)}, **({'import_id': book} if book else {})},
                                {'_id': 1, 'import_id': 1, 'source_label': 1, 'chapter': 1, 'tag': 1, 'score': 1, 'question.type': 1}).to_list(None)
    count = Counter(it['import_id'] for it in items)
    names = {b['_id']: (b.get('payload') or {}).get('title') or 'PDF' async for b in db.tejas_books.find({'_id': {'$in': list(count)}}, {'payload.title': 1})}
    books = [{'id': i, 'title': names.get(i, 'PDF'), 'matched': n} for i, n in count.most_common()]
    if len(books) > 1:
        msg = f'Yeh label {len(books)} kitaabon mein hain. Kis kitaab par lagana hai, chuniye; sirf usi ke sawaal badlenge.'
        if not dry:
            raise HTTPException(422, msg)
        return {'dry_run': True, 'books': books, 'bank': len(bank), 'matched': 0, 'changed': 0, 'filled': 0, 'conflicts': [], 'conflict_count': 0,
                'no_chapter': [], 'format_mismatch': [], 'not_in_list': 0, 'duplicates': [], 'levels': {}, 'message': msg}
    rows, conflicts, empty, kinds, absent = plan(bank, items)
    dups = sorted(k for k, v in bank.items() if v.get('dup'))
    msg = said(len(bank), rows, conflicts, empty, kinds, absent) + (f' {len(dups)} label do baar likhe hain, unhe chhoda: {", ".join(dups[:10])}.' if dups else '')
    levels = {k: sum((R.level(r[1][2]) or 'none') == k for r in rows) for k in ('easy', 'medium', 'hard', 'extremely_hard', 'none')}
    report = {'books': books, 'bank': len(bank), 'matched': len(rows), 'changed': sum(r[2] for r in rows), 'filled': sum(r[3] for r in rows), 'conflicts': conflicts[:20],
              'conflict_count': len(conflicts), 'no_chapter': empty[:40], 'format_mismatch': kinds[:20], 'not_in_list': absent, 'duplicates': dups[:20], 'levels': levels}
    if dry:
        return {'dry_run': True, **report, 'message': 'Dry run: ' + msg + (' Abhi kuch nahi badla; lagane ke liye "Lagao" dabaiye.' if rows else '')}
    if not rows:
        raise HTTPException(422, msg + ' Lagane ko kuch nahi.')
    await HC.claim(revision, u)
    await HC.items.bulk_write([UpdateOne({'_id': i, 'removed': {'$ne': True}}, {'$set': {'chapter': c, 'tag': t, 'score': s, 'level': R.level(s)}})
                               for i, (c, t, s), _, _ in rows], ordered=False)
    await audit(u['id'], 'High chance tag bank', f'high-chance:{subject}', f'{len(rows)} sawaal of {books[0]["title"]} ({file.filename}); {len(conflicts)} chapter kitaab wale rahe'[:300])
    return {**report, 'message': msg.replace('badlenge', 'badle').replace('milega', 'mila'), **(await HC.page())}
