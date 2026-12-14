"""High Chance 900, Phase 1: a wrong High Chance PDF (or an older upload) leaves High Chance, and can come back.
Hatao: the machine stops at once (like delete-for-good: removed, and the running step's lock taken away so it cannot save), the PDF's private
tests are withdrawn, and only its own questions leave the list, each marked with this removal. Nothing is erased: storage, pictures,
records and students' mocks stay. Wapas lao: exactly those questions return to the end of the list with their chapter, tag and score;
an unfinished PDF carries on from its saved pages. Saare tests list mein jodo: every test of one PDF joins, in the PDF's order, once each."""
import uuid
from typing import Literal

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi import Path as PathParam
from pydantic import Field
from pymongo import UpdateOne
from pymongo.errors import BulkWriteError

from . import high_chance as HC
from .auth import owner
from .db import audit, db, now
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/high-chance', tags=['High chance PDFs'])
marks = db.tejas_hc_pdf_removals
ID = PathParam(min_length=3, max_length=120, pattern=r'^[A-Za-z0-9_:.-]+$')
RUNS = ('received', 'reading', 'matching')   # the machine is on it; "chapters_needed" waits for the owner

_OWN = 'owner_only_high_chance_pdf_remove_restore'
CONTRACTS = {'hc_pdf.remove_facts': (_OWN, 'normal', 'read'), 'hc_pdf.remove_pdf': (_OWN, 'control', 'revision_checked_update_audited'),
             'hc_pdf.restore_pdf': (_OWN, 'control', 'revision_checked_update_audited'), 'hc_pdf.add_all': (_OWN, 'control', 'revision_checked_update_audited')}


class Ask(Payload):
    expected_revision: int = Field(ge=0, le=10**9)


MODELS = {'hc_pdf.remove_pdf': Ask, 'hc_pdf.restore_pdf': Ask, 'hc_pdf.add_all': Ask}


def key_of(kind, id):
    return f'{kind}:{id}'


async def source(kind, id):
    """The High Chance PDF (or older upload) still on the page; 404 otherwise."""
    if kind == 'book':
        b = await db.tejas_books.find_one({'_id': id, 'removed': False, 'payload.destination.high_chance': {'$in': list(HC.SUBJECTS)}},
                                          {'state': 1, 'paused': 1, 'payload.title': 1, 'payload.destination.high_chance': 1})
        if not b:
            raise HTTPException(404, 'Yeh PDF High Chance mein nahi mili. Page reload kijiye.')
        return {'kind': kind, 'id': id, 'subject': b['payload']['destination']['high_chance'], 'title': b['payload'].get('title') or '', 'row': b}
    r = await db.tejas_imports.find_one({'id': id, 'high_chance': {'$in': list(HC.SUBJECTS)}, 'hc_removed': {'$exists': False}}, {'_id': 0, 'id': 1, 'title': 1, 'high_chance': 1})
    if not r:
        raise HTTPException(404, 'Yeh upload High Chance mein nahi mila. Page reload kijiye.')
    return {'kind': kind, 'id': id, 'subject': r['high_chance'], 'title': r.get('title') or '', 'row': r}


async def facts(src):
    """What would leave, counted; nothing is written."""
    tests, owners = [], [src['id']]
    if src['kind'] == 'book':
        made = await db.tejas_sets.find({'book_import_id': src['id']}, {'_id': 0, 'id': 1, 'status': 1, 'live_enabled': 1}).to_list(1000)
        # a "poori" PDF's questions name the book itself (it makes no tests); an older book's never do
        tests, owners = [s for s in made if s.get('status') not in ('withdrawn', 'deleted')], [s['id'] for s in made] + [src['id']]
    active = [d['_id'] async for d in HC.items.find({'import_id': {'$in': owners}, 'removed': {'$ne': True}}, {'_id': 1})]
    off = await HC.items.count_documents({'import_id': {'$in': owners}, 'removed': True})
    working = src['kind'] == 'book' and src['row'].get('state') in RUNS and not src['row'].get('paused')
    short = HC.SHORT[src['subject']]
    words = (f"{len(tests)} test chhip jayenge aur {len(active)} sawaal {short} ki list se jayenge." if src['kind'] == 'book'
             else f"{len(active)} sawaal {short} ki list se jayenge.")
    if off:
        words += f' Iske {off} sawaal pehle se list se hate hue hain; woh waise hi rahenge.'
    if working:
        words += ' Machine abhi is PDF par kaam kar rahi hai; woh turant ruk jayegi.'
    words += ' Students ke bane mock waise hi rahenge. Kuch hamesha ke liye delete nahi hota: "Hataaye hue" se wapas la sakte hain.'
    return {'kind': src['kind'], 'id': src['id'], 'subject': src['subject'], 'title': src['title'][:160], 'tests': len(tests), 'questions': len(active),
            'already_off': off, 'working': working, 'message': words}, tests, active


@router.get('/{exam}/pdfs/{kind}/{id}/remove')
async def remove_facts(exam: str, kind: Literal['book', 'upload'], id: str = ID, u=Depends(owner)):
    HC._exam(exam)
    return (await facts(await source(kind, id)))[0]


@router.post('/{exam}/pdfs/{kind}/{id}/remove')
async def remove_pdf(exam: str, kind: Literal['book', 'upload'], body: Ask, id: str = ID, u=Depends(owner)):
    """Hatao. Checked against the page the owner read; a second press finds it already gone."""
    HC._exam(exam)
    src = await source(kind, id)
    f, tests, active = await facts(src)
    await HC.claim(body.expected_revision, u)
    t, mid, row = now(), str(uuid.uuid4()), src['row']
    await marks.insert_one({'_id': mid, 'key': key_of(kind, id), 'kind': kind, 'id': id, 'subject': src['subject'], 'title': src['title'][:160], 'state': 'removed',
                            'at': t, 'by': u['id'], 'by_name': (u.get('name') or u.get('email') or 'Owner')[:80], 'items': active,
                            'tests': [{'id': s['id'], 'status': s.get('status'), 'live_enabled': bool(s.get('live_enabled'))} for s in tests],
                            'book': {'state': row.get('state'), 'paused': bool(row.get('paused'))} if kind == 'book' else None,
                            'events': [{'what': 'removed', 'at': t, 'by': u['id']}]})
    if kind == 'book':
        # From this moment no list shows it and no running step can save into it (its lock is taken away), as with delete-for-good.
        done = await db.tejas_books.update_one({'_id': id, 'removed': False}, {'$set': {'removed': True, 'paused': True, 'state': 'removed', 'payload.hc_removed': {'at': t, 'mark': mid}},
                                                                            '$unset': {'lock_token': '', 'lock_until': ''}})
    else:
        done = await db.tejas_imports.update_one({'id': id, 'hc_removed': {'$exists': False}}, {'$set': {'hc_removed': {'at': t, 'mark': mid}}})
    if not done.modified_count:
        await marks.update_one({'_id': mid}, {'$set': {'state': 'void'}})
        raise HTTPException(409, 'Yeh PDF abhi kisi aur raaste se hat chuki hai. Page reload kijiye.')
    if kind == 'book' and tests:
        await db.tejas_sets.update_many({'id': {'$in': [s['id'] for s in tests]}}, {'$set': {'status': 'withdrawn', 'live_enabled': False}})
    if active:
        await HC.items.update_many({'_id': {'$in': active}, 'removed': {'$ne': True}}, {'$set': {'removed': True, 'removed_at': t, 'removed_with': mid}})
    HC.forget()
    await audit(u['id'], 'High chance PDF removed', key_of(kind, id), f"{src['title'][:120]}: {f['tests']} tests withdrawn, {f['questions']} questions off the list. Nothing erased.")
    return {'message': f"Hat gayi: {f['tests']} test chhipe, {f['questions']} sawaal list se gaye. \"Hataaye hue\" se wapas la sakte hain.", **(await HC.page())}


@router.post('/{exam}/pdfs/{kind}/{id}/restore')
async def restore_pdf(exam: str, kind: Literal['book', 'upload'], body: Ask, bg: BackgroundTasks, id: str = ID, u=Depends(owner)):
    """Wapas lao: only the questions this removal took, at the end of the list in their old order; an unfinished PDF carries on."""
    HC._exam(exam)
    m = await marks.find_one({'key': key_of(kind, id), 'state': 'removed'})
    if not m:
        raise HTTPException(404, 'Yeh PDF "Hataaye hue" mein nahi hai. Page reload kijiye.')
    back = await HC.items.find({'removed_with': m['_id'], 'removed': True}, {'_id': 1}).sort([('position', 1), ('_id', 1)]).to_list(HC.MAX_LIST + 500)
    have = await HC.items.count_documents({'subject': m['subject'], 'removed': {'$ne': True}})
    if have + len(back) > HC.MAX_LIST:
        raise HTTPException(422, f'{HC.SHORT[m["subject"]]} ki list mein {have} sawaal hain; in {len(back)} ke lautne se {HC.MAX_LIST} se zyada ho jayenge. Pehle kuch sawaal hataiye.')
    b = None
    if kind == 'book':
        b = await db.tejas_books.find_one({'_id': id, 'removed': True, 'payload.hc_removed.mark': m['_id']}, {'payload.source_path': 1, 'payload.read_pages': 1, 'payload.pages': 1})
        if not b:
            raise HTTPException(409, 'Yeh PDF ab is tarah wapas nahi aa sakti (uski haalat badal chuki hai). Page reload kijiye.')
    await HC.claim(body.expected_revision, u)
    t = now()
    last = await HC.items.find_one({'subject': m['subject']}, {'_id': 0, 'position': 1}, sort=[('position', -1)])
    pos = (last or {}).get('position', 0)
    if back:
        await HC.items.bulk_write([UpdateOne({'_id': d['_id'], 'removed_with': m['_id']}, {'$set': {'removed': False, 'restored_at': t, 'position': pos + n},
                                                                                         '$unset': {'removed_with': ''}}) for n, d in enumerate(back, 1)], ordered=True)
    carry = False
    if kind == 'book':
        for s in m.get('tests') or []:
            await db.tejas_sets.update_one({'id': s['id'], 'status': 'withdrawn'}, {'$set': {'status': s.get('status') or 'published', 'live_enabled': s.get('live_enabled', True)}})
        was = m.get('book') or {}
        carry = was.get('state') in RUNS and not was.get('paused')
        p = b.get('payload') or {}
        state = ('received' if not p.get('source_path') else 'reading' if p.get('read_pages', 0) < p.get('pages', 0) else 'matching') if carry else was.get('state')
        await db.tejas_books.update_one({'_id': id, 'payload.hc_removed.mark': m['_id']}, {'$set': {'removed': False, 'paused': bool(was.get('paused')), 'state': state, 'restored_at': t},
                                                                                        '$unset': {'payload.hc_removed': '', **({'payload.hang': '', 'payload.stuck_round': ''} if carry else {})}})
    else:
        await db.tejas_imports.update_one({'id': id}, {'$unset': {'hc_removed': ''}})
    await marks.update_one({'_id': m['_id']}, {'$set': {'state': 'restored', 'restored_at': t, 'restored_by': u['id']},
                                               '$push': {'events': {'what': 'restored', 'at': t, 'by': u['id'], 'questions': len(back)}}})
    HC.forget()
    if carry:
        from .book_imports import dispatch
        from .book_store import load_book
        await dispatch(await load_book(id), bg)
    await audit(u['id'], 'High chance PDF restored', key_of(kind, id), f"{m['title'][:120]}: {len(back)} questions back at the end of the list" + ('; the machine carries on' if carry else ''))
    note = ' Machine wahin se aage chal rahi hai.' if carry else ''
    return {'message': f'Wapas aa gayi: {len(back)} sawaal list ke aakhir mein laute.{note}', **(await HC.page())}


@router.post('/{exam}/pdfs/book/{id}/add-all')
async def add_all(exam: str, body: Ask, id: str = ID, u=Depends(owner)):
    """Every made test of this PDF joins the subject's list, in the PDF's order; a question already there is not added twice."""
    HC._exam(exam)
    src = await source('book', id)
    subject = src['subject']
    order = {m['set_id']: m.get('order', 0) async for m in db.tejas_book_mocks.find({'book_id': id, 'set_id': {'$ne': None}}, {'_id': 0, 'set_id': 1, 'order': 1})}
    tests = await db.tejas_sets.find({**HC.OWN, 'high_chance_upload': subject, 'book_import_id': id}, {'_id': 0, 'id': 1, 'title': 1, 'questions': 1, 'chapter_title': 1}).to_list(1000)
    if not tests:
        raise HTTPException(409, 'Is PDF ka koi test abhi nahi bana.')
    tests.sort(key=lambda s: (order.get(s['id'], 10**6), s.get('title') or ''))
    have = await HC.items.count_documents({'subject': subject, 'removed': {'$ne': True}})
    last = await HC.items.find_one({'subject': subject}, {'_id': 0, 'position': 1}, sort=[('position', -1)])
    known = {d['_id'] async for d in HC.items.find({'import_id': {'$in': [s['id'] for s in tests]}}, {'_id': 1})}
    pos, new, skipped, already, t = (last or {}).get('position', 0), [], 0, 0, now()
    for s in tests:
        for q in s.get('questions') or []:
            if q.get('subject') != subject:
                continue
            iid = HC.item_id(subject, s['id'], q['id'])
            if iid in known:
                already += 1
                continue
            if not HC.shown_of(q):
                skipped += 1
                continue
            known.add(iid)
            pos += 1   # the same shape as high_chance._join
            new.append({'_id': iid, 'id': iid, 'subject': subject, 'import_id': s['id'], 'import_title': (s.get('title') or '')[:120], 'source_number': q.get('number'),
                        'position': pos, 'removed': False, 'chapter': str(q.get('topic') or s.get('chapter_title') or '')[:120], 'tag': '', 'score': None, 'level': None,
                        'question': {**q, 'subject': subject, 'section': subject}, 'added_at': t, 'added_by': u['id']})
    if have + len(new) > HC.MAX_LIST:
        raise HTTPException(422, f'Ek subject ki list mein {HC.MAX_LIST} se zyada sawaal nahi ho sakte ({have} hain, {len(new)} aur jud rahe the).')
    await HC.claim(body.expected_revision, u)
    if new:
        try:
            await HC.items.insert_many(new, ordered=False)
        except BulkWriteError:
            pass  # a second press at the same moment: each question is still there once
    await audit(u['id'], 'High chance list: whole PDF added', f'high-chance:{subject}', f'{id}: {len(new)} added from {len(tests)} tests, {already} already there, {skipped} without words or picture')
    words = f'{len(new)} sawaal {HC.SHORT[subject]} ki list mein jude ({len(tests)} test se).'
    if already:
        words += f' {already} pehle se list mein the.'
    if skipped:
        words += f' {skipped} nahi jude: unke shabd ya picture nahi mili.'
    return {'message': words, 'added': len(new), 'already': already, 'skipped': skipped, **(await HC.page())}


async def removed_of(subject):
    """The subject's removed PDFs and uploads, newest first, for "Hataaye hue"."""
    out = []
    async for m in marks.find({'subject': subject, 'state': 'removed'}, {'_id': 1, 'kind': 1, 'id': 1, 'title': 1, 'at': 1, 'by_name': 1, 'tests': 1}).sort('at', -1).limit(50):
        out.append({'kind': m['kind'], 'id': m['id'], 'title': m['title'], 'at': m['at'], 'by': m.get('by_name') or '', 'tests': len(m.get('tests') or []),
                    'questions': await HC.items.count_documents({'removed_with': m['_id'], 'removed': True})})
    return out
