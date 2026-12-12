"""High Chance "Poori PDF, AI se" (Phase 5A), pocket 2: the worker. A High Chance PDF sent as "poori" is received by the main machine
as usual (parts, original in private storage, page count); then this reads EVERY page with AI (4 a step, its own daily page allowance,
carrying on where it stopped), keeps each page's reading, joins them (hc_ai_read), crops each question and solution from the original
PDF page into the same private picture files the main machine makes, and puts the usable questions in the subject's list with their
official chapter. A question that cannot be used is kept with its reason for the owner ("Theek karo"). Nothing else in the machine runs."""
import time

from pydantic import ValidationError
from pymongo.errors import BulkWriteError, DuplicateKeyError
from starlette.concurrency import run_in_threadpool

from . import high_chance as HC
from .astra import AstraUnavailable
from .book_pdf import inspect
from .book_store import digest, fence, identity, renew, save_book
from .db import audit, db, files, now
from .hc_ai_read import assemble, chapters, give_page, read_page, take_page
from .step_guard import beat

PER_STEP = 4
BAD_STOP = 3   # "AI se padho" stops after this many bad AI answers in a row (Phase 66)
pages_read = db.tejas_hc_pages
held = db.tejas_hc_held


def rect_of(box):
    x0, y0, x1, y1 = (min(1.0, max(0.0, float(v))) for v in box)
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    x0, y0, x1, y1 = max(0.0, x0 - .01), max(0.0, y0 - .005), min(1.0, x1 + .01), min(1.0, y1 + .005)
    return [round(x0, 4), round(y0, 4), round(x1, 4), round(y1, 4)] if x1 - x0 > .02 and y1 - y0 > .005 else None


async def picture(book, source, page, box):
    """One crop of the original page as a private picture file (same kind as the main machine's), as a question ref; None if unusable."""
    from tejas_storage import put_object, inner
    rect = rect_of(box)
    if not rect:
        return None
    png = (await run_in_threadpool(inspect, source, 'crop', page, rect))['image_bytes']
    fid = identity(book.id, digest(png), 'hc-whole')
    if not await files.find_one({'id': fid}, {'_id': 1}):
        path = await run_in_threadpool(put_object, inner(f'books/{book.id}/hc/{fid}.png'), png, 'image/png')
        await files.update_one({'id': fid}, {'$setOnInsert': {'id': fid, 'path': path, 'sha256': digest(png), 'size': len(png), 'kind': 'rendered_png',
                                                              'source_sha256': book.payload['sha256'], 'original_page': page, 'original_rect': rect,
                                                              'book_import_id': book.id, 'created_at': now()}}, upsert=True)
    return {'file_id': fid, 'page': page, 'rect': rect, 'prerendered': True}


def question_of(subject, k, q, q_refs, s_refs):
    qid = f"p{q['page']}-n{q['number']}-{k}"
    options = {chr(65 + i): (o or f'({chr(65 + i)})')[:600] for i, o in enumerate(q['options'][:4])} if q['type'] == 'mcq' else {}
    # options written out as printed ('(A) ...'), like the machine's own questions: the list shows the words before them
    text = q['text'].strip() + ''.join(f'\n({k}) {v}' for k, v in options.items())
    return {'id': qid, 'number': k, 'original_number': q['number'], 'subject': subject, 'section': subject, 'type': q['type'], 'text': text,
            'options': options, 'answer': q['answer'], 'render_mode': 'source', 'q_refs': q_refs, 's_refs': s_refs, 'solution': '',
            'accessible_text': text, 'topic': q['chapter'], 'solution_number': q['number'], 'source_page': q['page'], 'read_by': 'ai' if not q.get('label') else 'machine',
            **({'source_label': q['label']} if q.get('label') else {})}


def item_of(book, subject, k, q, q_refs, s_refs, pos, t):
    """One list row of a cut question (the reader's own, or one the owner filled in "Theek karo")."""
    question = question_of(subject, k, q, q_refs, s_refs)
    iid = HC.item_id(subject, book.id, question['id'])
    return {'_id': iid, 'id': iid, 'subject': subject, 'import_id': book.id, 'import_title': book.payload.get('title', '')[:120],
            'source_number': q['number'], 'position': pos, 'removed': False, 'chapter': q['chapter'][:120], 'tag': '', 'score': None,
            'level': None, 'question': question, 'added_at': t, 'added_by': book.owner_id, 'read_by': question['read_by'],
            **({'source_label': q['label']} if q.get('label') else {})}


async def keep(book, token, source, subject, qs):
    """Usable questions into the list (once each, 2000 at most); the rest into "Theek karo" with the reason. -> (added, held)."""
    have = await HC.items.count_documents({'subject': subject, 'removed': {'$ne': True}})
    last = await HC.items.find_one({'subject': subject}, {'_id': 0, 'position': 1}, sort=[('position', -1)])
    known = {d['_id'] async for d in HC.items.find({'import_id': book.id}, {'_id': 1})}
    pos, new, out, t = (last or {}).get('position', 0), [], [], now()
    for k, q in enumerate(qs, 1):
        await fence(book, token)
        why = q['why'] or ('List bhari hai (2000)' if have + len(new) >= HC.MAX_LIST else '')
        q_refs = [r for p, b in q['boxes'] if (r := await picture(book, source, p, b))] if not why else []
        if not why and not q_refs:
            why = 'Sawaal ki jagah page par saaf nahi mili'
        if why:
            out.append({'_id': f'{book.id}:{k}', 'book_id': book.id, 'subject': subject, 'page': q['page'], 'number': q['number'], 'why': why,
                        'chapter': q['chapter'], 'text': q['text'][:300], 'boxes': q['boxes'], 'at': t, **({'label': q['label']} if q.get('label') else {}),
                        # what "Theek karo" needs to cut it later from the same PDF
                        'type': q['type'], 'options': list(q.get('options') or [])[:4], 'solutions': q.get('solutions') or [],
                        'answer': q.get('answer') or '', 'full_text': q['text'][:4000]})
            continue
        s_refs = [r for p, b in q['solutions'] if (r := await picture(book, source, p, b))]
        row = item_of(book, subject, k, q, q_refs, s_refs, pos + 1, t)
        if row['id'] in known:
            continue
        pos += 1
        new.append(row)
        if len(new) % 25 == 0:
            beat(book.id, 'hc questions cut')
            await renew(book, token)
    if new:
        await fence(book, token)   # removed (Hatao) while the last pictures were made: nothing joins the list
        try:
            await HC.items.insert_many(new, ordered=False)
        except BulkWriteError:
            pass  # a question already there stays there once
        HC.forget()
    for h in out:   # one row per question of this PDF; nothing is deleted, and a row the owner already fixed stays fixed
        try:
            await held.replace_one({'_id': h['_id'], 'fixed_at': {'$exists': False}}, h, upsert=True)
        except DuplicateKeyError:
            pass
    return len(new), len(out)


async def step(book, token, source):
    """One step of a "poori" High Chance PDF. True when there is more to do now."""
    if book.payload.get('hc_reader') == 'machine':   # "Machine se kaato": the book's own print, no AI
        from .hc_label import step as cut
        return await cut(book, token, source)
    p, subject = book.payload, book.payload['destination']['high_chance']
    total, done = p['pages'], p.get('hc_read', 0)
    if done < total:
        from .hc_switch import ai_pages
        limit = await ai_pages()   # the owner's own daily AI page allowance (Phase 5A, point 7)
        for n in range(done + 1, min(total, done + PER_STEP) + 1):
            await fence(book, token)
            if not await take_page(limit):
                p['message'] = f'Aaj ke AI pages poore ({limit}). Kal yahin se aage: {done} / {total} page padhe.'
                book.state = 'reading'
                await save_book(book, token)
                return False
            png = (await run_in_threadpool(inspect, source, 'page', n))['image_bytes']
            try:
                got, err = await read_page(png, subject), None
            except AstraUnavailable as exc:
                if not str(exc).startswith('AI could not return a validated response'):  # a real outage: nothing read, the page goes back
                    await give_page()
                    p['message'] = f'AI abhi nahi mila ({str(exc)[:120]}). Thodi der mein {done + 1} page se aage.'
                    book.state = 'reading'
                    await save_book(book, token)
                    return False
                got, err = None, 'AI ka jawab saaf nahi tha'  # an unreadable reply (not JSON): this page is kept as not read, the rest go on
            except (ValidationError, ValueError) as exc:
                got, err = None, str(exc)[:200]
            await pages_read.replace_one({'_id': f'{book.id}:{n}'}, {'_id': f'{book.id}:{n}', 'book_id': book.id, 'number': n, 'read': got,
                                                                    'error': err, 'at': time.time()}, upsert=True)
            done = p['hc_read'] = n
            p['hc_bad'] = p.get('hc_bad', 0) + 1 if err else 0
            if p['hc_bad'] >= BAD_STOP:   # paid reading never goes on giving bad answers: stop after 3 in a row, no more AI pages
                book.state = 'failed'
                p['message'] = f'AI ke {BAD_STOP} jawab lagatar saaf nahi the, isliye AI padhna roka gaya: {done} / {total} page padhe. Aage koi AI page kharch nahi hoga.'
                await save_book(book, token)
                await audit('system', 'High chance AI reading stopped', f'book:{book.id}', f'{BAD_STOP} bad AI answers in a row at page {n}')
                return False
            beat(book.id, 'hc page read')
            await renew(book, token)
        book.state = 'reading'
        p['message'] = f'AI ne {done} / {total} page padhe. Sawaal aakhir mein list mein judenge.'
        await save_book(book, token)
        return True
    book.state = 'matching'
    p['message'] = 'Saare page padhe gaye. Sawaal, jawab aur chapter jode ja rahe hain.'
    await save_book(book, token)
    rows = [r async for r in pages_read.find({'book_id': book.id}, {'_id': 0}).sort('number', 1)]

    async def tick():
        beat(book.id, 'hc chapters')
        await renew(book, token)
    qs = await chapters(subject, assemble([(r['number'], r['read']) for r in rows if r['read']]), book.id, tick)
    dropped = sum((r['read'] or {}).get('dropped', 0) for r in rows)
    added, kept = await keep(book, token, source, subject, qs)
    missed = sum(1 for r in rows if not r['read'])
    p['hc_result'] = {'pages': total, 'questions': len(qs), 'added': added, 'held': kept, 'unread_pages': missed, 'dropped': dropped, 'at': now()}
    p['message'] = (f'{total} page padhe · {len(qs)} sawaal mile · {added} list mein jude' + (f' · {kept} theek karne hain' if kept else '')
                    + (f' · {missed} page AI se nahi padhe gaye' if missed else '') + (f' · {dropped} sawaal AI se saaf nahi padhe' if dropped else '') + '.')
    book.state = 'published'
    await save_book(book, token)
    return False
