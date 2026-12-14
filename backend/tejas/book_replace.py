"""The owner's "Picture badlo": one picture of a mock question (the question, one option, or one solution picture) is replaced by a part of
an image or PDF the owner uploads and crops right here. Draft mock: the new picture is used when the mock goes Live. Live mock: the saved
picture is switched in place (the new one is saved beside the old one, never over it), so every student sees it at once, also those who
already gave the paper. "Machine wala wapas" puts the machine's own picture back. No AI anywhere."""
import asyncio, base64, io, math, re, tempfile, time
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from starlette.concurrency import run_in_threadpool
from PIL import Image, ImageOps
import fitz
import tejas_storage as store
from .auth import owner
from .db import db, sets, files, now, audit
from .book_models import Input, BookMock
from .book_store import identity, digest, load_book, lock_book, unlock, save_mock, original
from .book_cuts import slot, SHOWN
from .book_pdf import inspect
from .png_small import shrink_many

router = APIRouter(prefix='/api', tags=['Picture replace'])
sources, parts = db.tejas_book_replace_sources, db.tejas_book_replace_parts
CHUNK, LIMIT, PIXELS, SIDE = 512 * 1024, 20 * 1024 * 1024, 60_000_000, 4000
CACHE = Path(tempfile.gettempdir()) / 'jeelive-replace-sources'
TARGET = r'^(?:(question|solution):(\d{1,2})|piece:(q|[A-E]|[1-4]))$'
WORDS = {'question': 'Sawaal', 'solution': 'Solution'}
NOT_FILE = 'Yeh file image ya PDF nahi lagti. PNG, JPG, WebP ya PDF chuno.'
CONTRACTS = {f'book_replace.{name}': ('owner_only_mock_picture_replace', tier, mode) for name, tier, mode in (
    ('new_source', 'control', 'owner_source_hash'), ('source_part', 'control', 'immutable_part_hash'), ('source_complete', 'control', 'idempotent_complete'),
    ('source_page', 'batch', 'read'), ('replace', 'control', 'lease_mock_revision'), ('undo', 'control', 'lease_mock_revision'), ('replaced_image', 'batch', 'read'))}


class ReplaceSource(Input):
    filename: str = Field(min_length=1, max_length=200)
    size: int = Field(ge=1, le=LIMIT)
    sha256: str = Field(pattern=r'^[a-f0-9]{64}$')


class ReplacePicture(Input):
    revision: int = Field(ge=0)
    question_id: str = Field(min_length=1, max_length=120)
    target: str = Field(pattern=TARGET)
    source_id: str = Field(min_length=1, max_length=120)
    page: int = Field(ge=1, le=5000)
    rect: list[float] = Field(min_length=4, max_length=4)
    save: bool = False


class ReplaceUndo(Input):
    revision: int = Field(ge=0)
    question_id: str = Field(min_length=1, max_length=120)
    target: str = Field(pattern=TARGET)


MODELS = {'book_replace.new_source': ReplaceSource, 'book_replace.replace': ReplacePicture, 'book_replace.undo': ReplaceUndo}


def parse(target):
    m = re.match(TARGET, target)
    return (m[1], int(m[2])) if m[1] else ('piece', m[3])


def name_of(target):
    kind, at = parse(target)
    return ('Sawaal' if at == 'q' else 'Option ' + at) if kind == 'piece' else f'{WORDS[kind]} picture {at + 1}'


def swap_in(q, entries):
    """A Draft mock going Live: each picture the owner replaced is used instead of the machine's own (same place, same size)."""
    for target, e in entries.items():
        kind, at = parse(target)
        # The machine's own picture is remembered with the entry, so "Machine wala wapas" can bring it back on the Live paper.
        if kind == 'piece':
            for r in q.get('c_refs', []):
                if r.get('part') == at:
                    e['machine'] = r['file_id']; r['file_id'] = e['file_id']
            continue
        refs = q.get('q_refs' if kind == 'question' else 's_refs', [])
        if at < len(refs):
            e['machine'] = refs[at]['file_id']; refs[at] = {**refs[at], 'file_id': e['file_id']}


def live_ref(q, target):
    kind, at = parse(target)
    if kind == 'piece':
        return next((r for r in q.get('c_refs', []) if r.get('part') == at), None)
    refs = q.get('q_refs' if kind == 'question' else 's_refs', [])
    return refs[at] if at < len(refs) else None


def as_pdf(raw):
    """An uploaded picture becomes a one-page PDF (2 pixels per point), so the sealed PDF worker shows and cuts it like any page."""
    if raw.startswith(b'%PDF-'):
        return raw
    Image.MAX_IMAGE_PIXELS = PIXELS
    try:
        with Image.open(io.BytesIO(raw)) as im:
            kind = im.format
            if kind not in ('PNG', 'JPEG', 'WEBP'):
                raise ValueError(NOT_FILE)
            if im.width * im.height > PIXELS:
                raise ValueError('Picture bahut badi hai. 60 megapixel tak ki picture chuno.')
            im = ImageOps.exif_transpose(im)
            if im.mode not in ('RGB', 'L'):
                rgba = im.convert('RGBA'); flat = Image.new('RGB', im.size, 'white'); flat.paste(rgba, mask=rgba.split()[3]); im = flat
            if max(im.size) > SIDE:
                s = SIDE / max(im.size); im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
            if min(im.size) < 8:
                raise ValueError('Picture bahut chhoti hai.')
            buf = io.BytesIO()
            im.save(buf, 'PNG') if kind == 'PNG' else im.save(buf, 'JPEG', quality=95)
            w, h = im.size
    except (OSError, Image.DecompressionBombError, SyntaxError):
        raise ValueError(NOT_FILE) from None
    doc = fitz.open(); page = doc.new_page(width=w / 2, height=h / 2)
    page.insert_image(page.rect, stream=buf.getvalue())
    out = doc.tobytes(); doc.close()
    return out


def fitted(png, size=None, width=None):
    """The crop at the shape students already get: an option or question piece keeps its box (white around it), a whole picture its width."""
    with Image.open(io.BytesIO(png)) as im:
        im = im.convert('RGB')
    if size:
        W, H = size; s = min(W / im.width, H / im.height)
        nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
        box = Image.new('RGB', (W, H), 'white'); box.paste(im.resize((nw, nh), Image.LANCZOS), ((W - nw) // 2, (H - nh) // 2)); im = box
    elif width and abs(im.width - width) > 1:
        im = im.resize((width, max(1, min(8000, round(im.height * width / im.width)))), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'PNG')
    return buf.getvalue(), im.width, im.height


def cache_file(sid, load):
    """The upload as a PDF on this server's disk (fetched again from storage after a restart); only the 12 newest stay."""
    CACHE.mkdir(mode=0o700, exist_ok=True)
    target = CACHE / f'{sid}.pdf'
    tmp = CACHE / f'{sid}.{time.time_ns()}.part'
    tmp.write_bytes(as_pdf(load())); tmp.replace(target)
    for old in sorted(CACHE.glob('*.pdf'), key=lambda p: p.stat().st_mtime)[:-12]:
        old.unlink(missing_ok=True)
    return target


async def source_pdf(row):
    target = CACHE / f"{row['_id']}.pdf"
    if target.exists():
        target.touch(); return target
    if row.get('path'):
        load = lambda: store.get_object(row['path'])
    else:
        rows = await parts.find({'source_id': row['_id']}).sort('number', 1).to_list(None)
        load = lambda: b''.join(r['data'] for r in rows)
    try:
        return await run_in_threadpool(cache_file, row['_id'], load)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    except store.StorageError:
        raise HTTPException(503, 'Storage abhi aapki file nahi de raha. Thodi der baad dobara dabao.') from None


async def mock_question(id, mid, qid=None):
    row = await db.tejas_book_mocks.find_one({'_id': mid, 'book_id': id})
    if not row:
        raise HTTPException(404, 'Mock not found.')
    mock = BookMock.from_mongo(row)
    if qid is None:
        return mock, None
    q = next((x for x in mock.questions if x['id'] == qid), None)
    if not q:
        raise HTTPException(404, 'Yeh sawaal ab is mock me nahi hai. Refresh karo.')
    return mock, q


async def own_source(id, mid, sid, u):
    row = await sources.find_one({'_id': sid, 'book_id': id, 'mock_id': mid, 'owner_id': u['id']})
    if not row:
        raise HTTPException(404, 'Upload nahi mila. File dobara chuno.')
    return row


def frozen(mock):
    return mock.published_generation == mock.generation


async def shape(book, mock, q, target):
    """What the new picture must look like: the box of the piece it replaces, or the width of the whole picture it replaces."""
    kind, at = parse(target)
    if frozen(mock):
        s = await sets.find_one({'id': mock.set_id}, {'_id': 0, 'questions': {'$elemMatch': {'id': q['id']}}})
        ref = live_ref(next(iter((s or {}).get('questions') or []), {}), target)
        if not ref:
            raise HTTPException(409, f'Live paper me is sawaal ki "{name_of(target)}" nahi hai.')
        if kind == 'piece':
            return {'size': (max(8, round(ref['w'] * 2)), max(8, round(ref['h'] * 2)))}
        f = await files.find_one({'id': ref['file_id']}, {'_id': 0, 'path': 1, 'kind': 1})
        if not f or f.get('kind') != 'rendered_png' or not f.get('path'):
            raise HTTPException(409, 'Is Live picture ka saved record nahi mila, isliye yeh yahan se nahi badal sakti.')
        try:
            raw = await run_in_threadpool(store.get_object, f['path'])
        except store.StorageError:
            raise HTTPException(503, 'Storage abhi purani picture nahi de raha. Thodi der baad dobara dabao.') from None
        with Image.open(io.BytesIO(raw)) as im:
            return {'width': im.width}
    if kind == 'piece':
        cut = q.get('cut') or {}
        part = next((p for p in cut.get('parts', []) if p.get('part') == at), None) if cut.get('status') in SHOWN else None
        if not part:
            raise HTTPException(409, f'Is sawaal me "{name_of(target)}" ka alag hissa nahi hai.')
        r, size = part['rect'], part['size']
        return {'size': (max(8, round((r[2] - r[0]) * size[0] * 2)), max(8, round((r[3] - r[1]) * size[1] * 2)))}
    regions = q['source_regions'][kind]
    if at >= len(regions):
        raise HTTPException(409, f'Is sawaal ki "{name_of(target)}" nahi hai.')
    try:
        crop = await run_in_threadpool(inspect, await original(book), 'crop', regions[at]['page'], regions[at]['rect'])
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    return {'width': crop['width']}


async def save_picture(book, mock, png, key, target):
    """The new picture as a saved picture of its own (in the upload's folder), so a Live mock made later from this Draft uses it too.
    Its record belongs to this mock's one slot: the same picture used in another slot or mock gets a record of its own."""
    fid = identity(book.id, mock.id, key, target, digest(png), 'replace')
    row = await files.find_one({'id': fid}, {'_id': 0, 'sha256': 1})
    if row and row.get('sha256') != digest(png):
        # That record now shows other bytes (a Live paper got its machine picture back through it): this picture gets a record of its own.
        fid, row = identity(book.id, mock.id, key, target, digest(png), 'replace', now()), None
    if not row:
        try:
            path = await run_in_threadpool(store.put_object, store.inner(f'books/{book.id}/crops/{fid}.png'), png, 'image/png')
        except store.StorageError:
            raise HTTPException(503, 'Storage ne nayi picture abhi nahi li. Thodi der baad "Replace karo" dobara dabao. Kuch nahi badla.') from None
        try:
            await files.update_one({'id': fid}, {'$setOnInsert': {'id': fid, 'set_id': mock.set_id or identity(mock.id, mock.generation), 'path': path,
                'sha256': digest(png), 'size': len(png), 'kind': 'rendered_png', 'source_sha256': book.payload['sha256'], 'book_import_id': book.id,
                'source_mask': {'state': 'none', 'at': now(), 'reason': 'owner replacement'}, 'replacement': True, 'mock_id': mock.id, 'slot': key, 'target': target, 'created_at': now()}}, upsert=True)
        except DuplicateKeyError:
            pass
    return fid


async def only_here(fid, q):
    """A saved picture is switched in place only when no other question uses it (copies of this same question may)."""
    uses = 0
    async for s in sets.find({'$or': [{f'questions.{k}.file_id': fid} for k in ('q_refs', 's_refs', 'c_refs')]},
                             {'_id': 0, 'title': 1, **{f'questions.{k}': 1 for k in ('id', 'number', 'source_question_id', 'q_refs', 's_refs', 'c_refs')}}):
        for x in s.get('questions', []):
            n = sum(r.get('file_id') == fid for k in ('q_refs', 's_refs', 'c_refs') for r in x.get(k, []))
            if not n:
                continue
            if q['id'] not in (x.get('id'), x.get('source_question_id')):
                raise HTTPException(409, f'Bilkul yahi picture "{(s.get("title") or "")[:80]}" ke Q{x.get("number", "?")} me bhi lagi hai (jaise same option). Live paper me seedha badalne se woh bhi badal jati, isliye nahi badli. Kuch nahi badla.')
            uses = max(uses, n)
    if uses > 1:
        raise HTTPException(409, 'Yeh picture is sawaal me ek se zyada jagah lagi hai, isliye seedha nahi badli. Kuch nahi badla.')


async def not_elsewhere(sha, q, mock, key):
    """Phase 38: a picture byte for byte the same as one another question already uses is refused, so one switch never changes two questions."""
    from .exam_site import SITE
    if not SITE['unique_pictures']:
        return
    rows = await files.find({'sha256': sha}, {'_id': 0, 'id': 1, 'mock_id': 1, 'slot': 1, 'target': 1}).to_list(200)
    ids = [f['id'] for f in rows]
    if not ids:
        return
    for f in rows:   # a Draft replacement still in use in another question's slot
        if f.get('mock_id') and (f['mock_id'], f.get('slot')) != (mock.id, key):
            m = await db.tejas_book_mocks.find_one({'_id': f['mock_id']}, {'_id': 0, 'label': 1, f"replaced.{f.get('slot')}": 1, 'questions.coverage_key': 1, 'questions.number': 1})
            if m and ((m.get('replaced') or {}).get(f.get('slot')) or {}).get(f.get('target'), {}).get('file_id') == f['id']:
                n = next((x.get('number') for x in m.get('questions', []) if slot(x.get('coverage_key')) == f.get('slot')), '?')
                raise HTTPException(409, f'Bilkul yahi picture "{(m.get("label") or "")[:80]}" ke Q{n} me pehle se lagi hai. Ek hi picture do sawaalon me nahi lagti; doosri picture chuno. Kuch nahi badla.')
    own = {q['id'], q.get('source_question_id')} - {None}
    match = {'$or': [{f'questions.{k}.file_id': {'$in': ids}} for k in ('q_refs', 's_refs', 'c_refs')]}
    for coll in (sets, db.tejas_book_mocks):
        async for s in coll.find(match, {'_id': 0, 'title': 1, 'label': 1, **{f'questions.{k}': 1 for k in ('id', 'number', 'original_number', 'source_question_id', 'q_refs', 's_refs', 'c_refs')}}):
            for x in s.get('questions', []):
                if own & {x.get('id'), x.get('source_question_id')}:
                    continue
                if any(r.get('file_id') in ids for k in ('q_refs', 's_refs', 'c_refs') for r in x.get(k, [])):
                    raise HTTPException(409, f'Bilkul yahi picture "{(s.get("title") or s.get("label") or "")[:80]}" ke Q{x.get("number") or x.get("original_number") or "?"} me pehle se lagi hai. Ek hi picture do sawaalon me nahi lagti; doosri picture chuno. Kuch nahi badla.')


async def switch_live(book, mock, q, target, png, u, machine=None):
    """machine: the machine's own picture when the Live paper shows a picture the owner chose while it was a Draft."""
    from .source_repaint import keep
    s = await sets.find_one({'id': mock.set_id}, {'_id': 0, 'id': 1, 'questions': {'$elemMatch': {'id': q['id']}}})
    ref = live_ref(next(iter((s or {}).get('questions') or []), {}), target)
    if not ref:
        raise HTTPException(409, f'Live paper me is sawaal ki "{name_of(target)}" nahi hai.')
    row = await files.find_one({'id': ref['file_id']}, {'_id': 0, 'id': 1, 'path': 1, 'sha256': 1, 'size': 1, 'kind': 1, 'replaced': 1, 'source_mask': 1})
    if not row or row.get('kind') != 'rendered_png' or not row.get('path'):
        raise HTTPException(409, 'Is Live picture ka saved record nahi mila, isliye yeh yahan se nahi badal sakti.')
    await only_here(row['id'], q)
    try:
        path = await run_in_threadpool(keep, {**row, 'book_import_id': book.id}, png, 'r' + digest(png)[:12])
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from None
    except store.StorageError:
        raise HTTPException(503, 'Storage ne nayi picture abhi nahi li. Thodi der baad dobara dabao. Live paper jaisa tha waisa hai.') from None
    first = row
    if not row.get('replaced') and machine and machine != row['id']:
        first = await files.find_one({'id': machine}, {'_id': 0, 'path': 1, 'sha256': 1, 'size': 1}) or row
    was = (row.get('replaced') or {}).get('from') or {'path': first['path'], 'sha256': first['sha256'], **({'size': first['size']} if isinstance(first.get('size'), int) else {})}
    change = {'path': path, 'sha256': digest(png), 'size': len(png), 'replaced': {'at': now(), 'by': u['id'], 'mock': mock.id, 'target': target, 'from': was}}
    if (row.get('source_mask') or {}).get('state') not in ('painted', 'none', 'cut'):
        change['source_mask'] = {'state': 'none', 'at': now(), 'reason': 'owner replacement'}  # the source-line repaint leaves it alone
    done = await files.update_one({'id': row['id'], 'path': row['path'], 'sha256': row['sha256']}, {'$set': change})
    if not done.modified_count:
        raise HTTPException(409, 'Yeh picture isi beech badal gayi. Refresh karke dobara dabao.')
    return [{'file_id': row['id'], 'set_id': s['id']}], {k: row[k] for k in ('path', 'sha256', 'size', 'replaced', 'source_mask') if k in row}


async def tell_servers():
    """Saved pictures were switched: every server forgets the picture parts and revisions it built from the old ones."""
    from .pictures import EPOCH, epoch
    told = await db.tejas_operations.find_one_and_update({'_id': EPOCH}, {'$inc': {'n': 1}, '$set': {'at': now()}}, upsert=True, return_document=ReturnDocument.AFTER)
    await epoch(told['n'])


@router.post('/admin/books/{id}/mocks/{mid}/replace/sources')
async def new_source(id: str, mid: str, body: ReplaceSource, u=Depends(owner)):
    await load_book(id, u); await mock_question(id, mid)
    sid = identity(id, mid, u['id'], body.sha256, body.size)
    try:
        await sources.insert_one({'_id': sid, 'book_id': id, 'mock_id': mid, 'owner_id': u['id'], 'filename': body.filename, 'size': body.size,
                                  'sha256': body.sha256, 'state': 'uploading', 'pages': 0, 'created_at': now()})
    except DuplicateKeyError:
        pass
    row = await sources.find_one({'_id': sid})
    have = sorted(await parts.distinct('number', {'source_id': sid}))
    return {'id': sid, 'chunk_size': CHUNK, 'state': row['state'], 'pages': row.get('pages', 0), 'received_parts': have}


@router.put('/admin/books/{id}/mocks/{mid}/replace/sources/{sid}/parts/{number}')
async def source_part(id: str, mid: str, sid: str, number: int, request: Request, sha256: str = Query(..., pattern=r'^[a-f0-9]{64}$'), u=Depends(owner)):
    row = await own_source(id, mid, sid, u)
    if row['state'] == 'ready':
        raise HTTPException(409, 'Yeh file pehle hi poori pahunch chuki hai.')
    total = math.ceil(row['size'] / CHUNK)
    if not 0 <= number < total:
        raise HTTPException(422, 'Part number is outside this file.')
    if request.headers.get('content-type', '').split(';')[0] != 'application/octet-stream' or request.headers.get('content-encoding', 'identity') != 'identity':
        raise HTTPException(415, 'Use binary upload parts.')
    expected = min(CHUNK, row['size'] - number * CHUNK); data = bytearray()
    async def receive():
        async for chunk in request.stream():
            data.extend(chunk)
            if len(data) > expected:
                raise HTTPException(413, 'Upload part exceeds its declared size.')
    try:
        await asyncio.wait_for(receive(), 30)
    except asyncio.TimeoutError:
        raise HTTPException(408, 'Upload part interrupted. Retry this part.') from None
    raw = bytes(data)
    if len(raw) != expected or digest(raw) != sha256:
        raise HTTPException(422, 'Upload part is incomplete or does not match its checksum. Retry this part.')
    try:
        await parts.insert_one({'_id': f'{sid}:{number}', 'source_id': sid, 'number': number, 'sha256': sha256, 'data': raw})
    except DuplicateKeyError:
        if (await parts.find_one({'_id': f'{sid}:{number}'}, {'sha256': 1}))['sha256'] != sha256:
            raise HTTPException(409, 'This part belongs to different bytes. Choose the same file again.') from None
    return {'number': number, 'received_bytes': expected}


@router.post('/admin/books/{id}/mocks/{mid}/replace/sources/{sid}/complete')
async def source_complete(id: str, mid: str, sid: str, u=Depends(owner)):
    row = await own_source(id, mid, sid, u)
    if row['state'] != 'ready':
        rows = await parts.find({'source_id': sid}, {'data': 1, 'number': 1}).sort('number', 1).to_list(None)
        raw = b''.join(r['data'] for r in rows)
        if len(rows) != math.ceil(row['size'] / CHUNK) or len(raw) != row['size'] or digest(raw) != row['sha256']:
            raise HTTPException(409, 'File ke kuch hisse nahi pahunche. Wahi file dobara chuno.')
        path = await source_pdf(row)
        try:
            info = await run_in_threadpool(inspect, str(path), 'info')
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        try:
            ref = await run_in_threadpool(store.put_object, store.inner(f'books/{id}/replace-sources/{sid}.pdf'), path.read_bytes(), 'application/pdf')
        except store.StorageError:
            raise HTTPException(503, 'Storage abhi file nahi le raha. Thodi der baad wahi file dobara chuno; bheje hue hisse rakhe gaye hain.') from None
        await sources.update_one({'_id': sid}, {'$set': {'state': 'ready', 'pages': info['pages'], 'kind': 'pdf' if raw.startswith(b'%PDF-') else 'image', 'path': ref}})
        await parts.delete_many({'source_id': sid})  # the upload now lives in storage, like a book's original
        row = await sources.find_one({'_id': sid})
    return {'id': sid, 'state': row['state'], 'pages': row['pages'], 'kind': row.get('kind', 'pdf'), 'filename': row['filename']}


@router.get('/admin/books/{id}/mocks/{mid}/replace/sources/{sid}/page/{number}')
async def source_page(id: str, mid: str, sid: str, number: int, u=Depends(owner)):
    row = await own_source(id, mid, sid, u)
    if row['state'] != 'ready' or not 1 <= number <= row['pages']:
        raise HTTPException(404, 'Is file me yeh page nahi hai.')
    try:
        data = await run_in_threadpool(inspect, str(await source_pdf(row)), 'page', number)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    return Response(data['image_bytes'], media_type='image/png', headers={'Cache-Control': 'private, no-store'})


@router.post('/admin/books/{id}/mocks/{mid}/replace')
async def replace(id: str, mid: str, body: ReplacePicture, u=Depends(owner)):
    """save=false: the new picture as students will get it (a preview); save=true: it is used."""
    book = await load_book(id, u)
    mock, q = await mock_question(id, mid, body.question_id)
    live = frozen(mock)
    r = body.rect
    if not (0 <= r[0] < r[2] <= 1 and 0 <= r[1] < r[3] <= 1) or (r[2] - r[0]) < .01 or (r[3] - r[1]) < .005:
        raise HTTPException(422, 'Page par jo hissa chahiye uske upar ek box banao.')
    src = await own_source(id, mid, body.source_id, u)
    if src['state'] != 'ready' or body.page > src['pages']:
        raise HTTPException(409, 'Upload abhi poora nahi hua ya yeh page is file me nahi hai.')
    want = await shape(book, mock, q, body.target)
    try:
        crop = await run_in_threadpool(inspect, str(await source_pdf(src)), 'crop', body.page, r)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    png, w, h = await run_in_threadpool(fitted, crop['image_bytes'], **want)
    if not body.save:
        return {'ok': True, 'live': live, 'width': w, 'height': h, 'image': 'data:image/png;base64,' + base64.b64encode(png).decode()}
    png = (await run_in_threadpool(shrink_many, [png]))[0]
    book, token = await lock_book(id)
    try:
        mock, q = await mock_question(id, mid, body.question_id)
        if mock.revision != body.revision or frozen(mock) != live:
            raise HTTPException(409, 'Yeh mock abhi dobara check hua. Refresh karke dobara karo.')
        await not_elsewhere(digest(png), q, mock, slot(q['coverage_key']))
        fid = await save_picture(book, mock, png, slot(q['coverage_key']), body.target)
        old = (mock.replaced.get(slot(q['coverage_key'])) or {}).get(body.target) or {}
        entry = {'file_id': fid, 'width': w, 'height': h, 'by': u['id'], 'at': now(), 'source': src['filename'][:120], 'page': body.page,
                 **({'machine': old['machine']} if old.get('machine') else {})}
        before = None
        if live:
            entry['live'], before = await switch_live(book, mock, q, body.target, png, u, None if old.get('live') else old.get('machine'))
        mock.replaced.setdefault(slot(q['coverage_key']), {})[body.target] = entry
        mock.revision += 1
        try:
            await save_mock(mock)
        except Exception:
            if before:  # the Live picture goes back as it was: nothing stays switched without its record
                await files.update_one({'id': entry['live'][0]['file_id']}, {'$set': before, '$unset': {k: '' for k in ('replaced', 'size') if k not in before}})
            raise
        await audit(u['id'], 'Book picture replaced', mid, f"{mock.label} {q['subject']} Q{q['original_number']}: {name_of(body.target)}"
                    + (' · Live paper switched in place' if live else ' · used when this mock goes Live'))
    finally:
        await unlock(book, token)
    if live:
        await tell_servers()
    words = f"{q['subject']} Q{q['original_number']} ki {name_of(body.target)} badal gayi."
    return {'ok': True, 'saved': True, 'live': live, 'message': words + (' Har student ko ab nayi picture dikhegi.' if live else ' Live karte waqt yahi lagegi.')}


@router.post('/admin/books/{id}/mocks/{mid}/replace/undo')
async def undo(id: str, mid: str, body: ReplaceUndo, u=Depends(owner)):
    await load_book(id, u)
    book, token = await lock_book(id)
    told = False
    try:
        mock, q = await mock_question(id, mid, body.question_id)
        if mock.revision != body.revision:
            raise HTTPException(409, 'Yeh mock abhi dobara check hua. Refresh karke dobara karo.')
        key = slot(q['coverage_key']); entry = (mock.replaced.get(key) or {}).get(body.target)
        if not entry:
            raise HTTPException(404, 'Yeh picture badli hi nahi gayi thi.')
        if frozen(mock) and not entry.get('live'):
            told = await machine_back(mock, q, body.target, entry) or told
        for item in entry.get('live', []):
            row = await files.find_one({'id': item['file_id']}, {'_id': 0, 'id': 1, 'path': 1, 'replaced': 1})
            was = (row or {}).get('replaced', {}).get('from')
            if was:
                back = {'$set': {'path': was['path'], 'sha256': was['sha256'], **({'size': was['size']} if 'size' in was else {})}, '$unset': {'replaced': ''}}
                if 'size' not in was:
                    back['$unset']['size'] = ''
                told = bool((await files.update_one({'id': row['id'], 'path': row['path']}, back)).modified_count) or told
        mock.replaced[key].pop(body.target, None)
        if not mock.replaced[key]:
            mock.replaced.pop(key)
        mock.revision += 1; await save_mock(mock)
        await audit(u['id'], 'Book picture replacement undone', mid, f"{mock.label} {q['subject']} Q{q['original_number']}: {name_of(body.target)} back to the machine's picture")
    finally:
        await unlock(book, token)
    if told:
        await tell_servers()
    return {'ok': True, 'message': f"{name_of(body.target)}: machine wali picture wapas aa gayi."}


async def machine_back(mock, q, target, entry):
    """A picture chosen while the mock was a Draft is on the Live paper as its own record: that record is pointed back at the machine's
    own saved picture (both stay in storage), so every student gets the machine picture again."""
    s = await sets.find_one({'id': mock.set_id}, {'_id': 0, 'questions': {'$elemMatch': {'id': q['id']}}})
    ref = live_ref(next(iter((s or {}).get('questions') or []), {}), target)
    if not ref or ref['file_id'] != entry['file_id']:
        return False
    m = await files.find_one({'id': entry.get('machine') or ''}, {'_id': 0, 'path': 1, 'sha256': 1, 'size': 1})
    if not m or not m.get('path'):
        raise HTTPException(409, 'Is picture ki machine wali copy nahi mili, isliye Live paper me wapas nahi aa sakti. Kuch nahi badla.')
    await only_here(entry['file_id'], q)
    row = await files.find_one({'id': entry['file_id']}, {'_id': 0, 'path': 1, 'sha256': 1})
    back = {'$set': {'path': m['path'], 'sha256': m['sha256'], **({'size': m['size']} if isinstance(m.get('size'), int) else {})}, '$unset': {'replaced': ''}}
    if not isinstance(m.get('size'), int):
        back['$unset']['size'] = ''
    done = await files.update_one({'id': entry['file_id'], 'path': row['path'], 'sha256': row['sha256']}, back)
    if not done.modified_count:
        raise HTTPException(409, 'Yeh picture isi beech badal gayi. Refresh karke dobara dabao.')
    return True


async def replaced_bytes(mock, q, target):
    entry = ((mock.replaced or {}).get(slot(q.get('coverage_key', ''))) or {}).get(target)
    if not entry:
        return None
    f = await files.find_one({'id': entry['file_id']}, {'_id': 0, 'path': 1})
    try:
        return await run_in_threadpool(store.get_object, f['path']) if f else None
    except store.StorageError:
        raise HTTPException(503, 'Storage abhi nayi picture nahi de raha. Thodi der baad Refresh karo.') from None


@router.get('/admin/books/{id}/mocks/{mid}/questions/{qid}/replaced/{target}')
async def replaced_image(id: str, mid: str, qid: str, target: str, u=Depends(owner)):
    if not re.match(TARGET, target):
        raise HTTPException(404, 'Picture not found.')
    await load_book(id, u)
    mock, q = await mock_question(id, mid, qid)
    raw = await replaced_bytes(mock, q, target)
    if raw is None:
        raise HTTPException(404, 'Yeh picture badli nahi gayi hai.')
    return Response(raw, media_type='image/png', headers={'Cache-Control': 'private, no-store'})
