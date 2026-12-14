"""Score 200 store: owner uploads (4 MB sha-checked parts), the private originals, the dry run, "Lagao" (a numbered bank version),
the crop job (every item's question block, option pieces and worked-solution picture saved once in storage) and the item states.
Writes only tejas_t200_* and new tejas_files picture records; never a set, attempt or another feature's record."""
from types import SimpleNamespace
import asyncio
import hashlib
import io
import logging
import math
import time
import uuid

from bson import Binary
from pymongo import ReturnDocument, UpdateOne
from starlette.concurrency import run_in_threadpool

from .db import db, files, now
from .t200_check import reconcile, skill_of
from .t200_machine import machine_cuts
from .t200_meta import MetaError, read_meta, tag
from .t200_read import NAME, read_pdf  # noqa: F401  (read_pdf kept importable; it runs only in the sealed worker)
from . import pdf_seal
from .t200_pdf import SCALE, _crops  # noqa: F401
from .exam_profile import profile as _exam_profile
SCORE = _exam_profile()['score_name']   # 'Score 200' (JeeLive) / 'Score 650' (NEET UG)

CHUNK, LEASE = 4 * 2**20, 600
MAX = 100 * 2**20   # the main upload machine's own limit (book_pdf.LIMIT): it makes the second cut, so a bigger PDF could never be checked
SERIES = ('bloodline', 'wingfire')
ROLES = {'pdf': ('.pdf', 'Question bank PDF'), 'text': ('.txt', 'Wing Fire source text'), 'xlsx': ('.xlsx', 'Bloodline DNA workbook')}
_tasks = set()


def col(name):
    return db['tejas_t200_' + name]


def spawn(coro):
    task = asyncio.get_running_loop().create_task(coro)
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)
    return task


def digest(b):
    return hashlib.sha256(b).hexdigest()


class StateError(ValueError):
    pass


# ------------------------------------------------------------------ uploads

async def open_file(series, role, filename, size, sha, actor):
    if series not in SERIES or role not in ROLES:
        raise ValueError('Series ya file ka kaam galat.')
    if role == 'text' and series != 'wingfire' or role == 'xlsx' and series != 'bloodline':
        raise ValueError(f'{NAME[series]} ke saath yeh file nahi jaati.')
    if not 0 < size <= MAX:
        raise ValueError('File 100 MB tak ki ho: sawaal kaatne wali machine isse bada PDF nahi kholti. PDF ki picture quality thodi kam karke dobara bhejiye.')
    fid = f'{series}-{role}-{sha[:24]}'
    doc = await col('files').find_one({'_id': fid})
    if not doc:
        doc = {'_id': fid, 'series': series, 'role': role, 'filename': filename[:200], 'size': size, 'sha256': sha, 'parts': max(1, math.ceil(size / CHUNK)),
               'state': 'uploading', 'created_at': now(), 'created_by': actor}
        await col('files').update_one({'_id': fid}, {'$setOnInsert': doc}, upsert=True)
        doc = await col('files').find_one({'_id': fid})
    return await file_view(doc)


async def file_view(f):
    got = sorted(await col('parts').distinct('n', {'file_id': f['_id'], 'data': {'$exists': True}})) if f['state'] == 'uploading' else []
    return {'id': f['_id'], 'series': f['series'], 'role': f['role'], 'filename': f['filename'], 'size': f['size'], 'sha256': f['sha256'], 'parts': f['parts'],
            'chunk_size': CHUNK, 'state': f['state'], 'received_parts': got, 'say': f.get('say', ''), 'pages': f.get('pages'), 'items': f.get('items')}


async def put_part(fid, n, data, sha):
    f = await col('files').find_one({'_id': fid})
    if not f:
        raise LookupError('File nahi mili.')
    if f['state'] != 'uploading':
        raise StateError('Is file ke saare hisse aa chuke hain.')
    if not 0 <= n < f['parts']:
        raise ValueError('Hisse ka number galat.')
    want = CHUNK if n < f['parts'] - 1 else f['size'] - CHUNK * (f['parts'] - 1)
    if len(data) != want or digest(data) != sha:
        raise ValueError(f'Hissa {n + 1} sahi nahi pahuncha. Dobara bhejiye.')
    await col('parts').update_one({'_id': f'{fid}:{n}'}, {'$set': {'file_id': fid, 'n': n, 'data': Binary(data), 'at': now()}}, upsert=True)
    return await col('parts').count_documents({'file_id': fid, 'data': {'$exists': True}})


async def complete(fid):
    f = await col('files').find_one({'_id': fid})
    if not f:
        raise LookupError('File nahi mili.')
    if f['state'] == 'kept':
        return await file_view(f)
    have = await col('parts').count_documents({'file_id': fid, 'data': {'$exists': True}})
    if have != f['parts']:
        raise ValueError(f"{f['parts']} mein se {have} hisse aaye hain. Wahi file dobara chuniye.")
    raw = b''.join([bytes(p['data']) async for p in col('parts').find({'file_id': fid}).sort('n', 1)])
    if digest(raw) != f['sha256']:
        raise ValueError('Jodi hui file ka sha256 nahi mila. Dobara bhejiye.')
    extra = await run_in_threadpool(_check, f, raw)
    from tejas_storage import put_object, inner
    path = await run_in_threadpool(put_object, inner(f"score200/{f['series']}/source/{f['sha256']}{ROLES[f['role']][0]}"), raw,
                                   'application/pdf' if f['role'] == 'pdf' else 'application/octet-stream')
    await col('files').update_one({'_id': fid}, {'$set': {'state': 'kept', 'path': path, 'kept_at': now(), **extra}})
    await col('parts').update_many({'file_id': fid}, {'$unset': {'data': ''}})
    return await file_view(await col('files').find_one({'_id': fid}))


def _check(f, raw):
    if f['role'] == 'pdf':
        try:   # Phase 39 S1 (L1): opened only in the sealed worker
            m = pdf_seal.call(raw, 'meta')
        except ValueError as e:
            if str(e) in pdf_seal.MACHINE_FAULTS:
                raise
            raise ValueError('PDF khul nahi saka.') from None
        except Exception:  # noqa: BLE001
            raise ValueError('PDF khul nahi saka.') from None
        d = SimpleNamespace(metadata={'title': m.get('title') or ''})   # the sealed worker's answer, shaped like the old fitz doc (label unchanged)
        if not (d.metadata or {}).get('title', '').lower().startswith(NAME[f['series']].lower()):
            raise ValueError(f"Yeh {NAME[f['series']]} ka PDF nahi lagta (title: {(d.metadata or {}).get('title', '')}).")
        return {'pages': m['pages']}
    try:
        meta = read_meta(raw, f['filename'])
    except MetaError as e:
        raise ValueError(str(e)) from None
    return {'items': len(meta['items'])}


async def source_bytes(fid):
    from tejas_storage import get_object
    f = await col('files').find_one({'_id': fid, 'state': 'kept'})
    if not f:
        raise LookupError('File abhi poori nahi aayi.')
    return f, await run_in_threadpool(get_object, f['path'])


# ------------------------------------------------------------------ dry run and "Lagao"

async def start_import(series, pdf_fid, meta_fid, actor):
    if series == 'wingfire' and not meta_fid:
        raise ValueError('Wing Fire ke saath uski text file bhi chahiye.')
    for fid, role in ((pdf_fid, 'pdf'), (meta_fid, 'text' if series == 'wingfire' else 'xlsx')):
        if fid:
            f = await col('files').find_one({'_id': fid, 'series': series, 'role': role, 'state': 'kept'})
            if not f:
                raise ValueError('Chuni hui file is series ki nahi hai ya abhi poori nahi aayi.')
            if (f.get('size') or 0) > MAX:   # a file kept under the old 120 MB rule: the machine would refuse every item after the whole dry run
                raise ValueError('File 100 MB tak ki ho: sawaal kaatne wali machine isse bada PDF nahi kholti. PDF ki picture quality thodi kam karke dobara bhejiye.')
    iid = f'{series}-{uuid.uuid4().hex[:12]}'
    await col('imports').insert_one({'_id': iid, 'series': series, 'pdf': pdf_fid, 'meta': meta_fid, 'state': 'reading', 'step': 'shuru', 'created_at': now(),
                                     'created_by': actor, 'until': now() + LEASE})
    spawn(run_import(iid))
    return iid


async def run_import(iid):
    imp = await col('imports').find_one({'_id': iid})
    try:
        _, raw = await source_bytes(imp['pdf'])
        meta = None
        if imp.get('meta'):
            mf, mraw = await source_bytes(imp['meta'])
            meta = await run_in_threadpool(read_meta, mraw, mf['filename'])

        async def mark(text):
            await col('imports').update_one({'_id': iid}, {'$set': {'step': text, 'until': now() + LEASE}})

        def step(kind, done, total):
            asyncio.run_coroutine_threadsafe(mark(f'{kind} {done}/{total}'), loop)
        loop = asyncio.get_running_loop()
        pdf = await run_in_threadpool(lambda: pdf_seal.call(raw, 'read_release', step))   # Phase 39 S1 (L3): the sealed worker reads it
        if pdf['series'] != imp['series']:
            raise ValueError('PDF doosri series ka hai.')
        try:
            machine = await run_in_threadpool(machine_cuts, raw, pdf['items'], step)
        except Exception:  # noqa: BLE001  the release check then says the machine did not run; nothing is passed on its word
            machine = None
        items, mocks, report = await run_in_threadpool(reconcile, imp['series'], pdf, meta, machine)
        for k in range(0, len(items), 300):
            await col('import_items').bulk_write([UpdateOne({'_id': f"{iid}:{x['qid']}"}, {'$set': {**x, '_id': f"{iid}:{x['qid']}", 'import_id': iid}}, upsert=True)
                                                  for x in items[k:k + 300]], ordered=False)
        report['summary']['pdf_sha'] = (await col('files').find_one({'_id': imp['pdf']}))['sha256']
        report['summary']['meta_sha'] = (await col('files').find_one({'_id': imp['meta']}))['sha256'] if imp.get('meta') else None
        report['tables'] = {k: len(v) for k, v in ((meta or {}).get('tables') or {}).items()}
        await col('imports').update_one({'_id': iid}, {'$set': {'state': 'ready', 'step': '', 'report': report, 'mocks': {str(k): v for k, v in mocks.items()},
                                                                 'read_at': now(), 'pages': pdf['pages'], 'problems': pdf['problems'][:200]}})
    except Exception as e:  # noqa: BLE001  the owner sees why; nothing else changes
        await col('imports').update_one({'_id': iid}, {'$set': {'state': 'failed', 'say': str(e)[:500] or e.__class__.__name__}})


CONTENT = ('key', 'format', 'stem', 'options', 'crops', 'blocks', 'solution', 'subject', 'alloc', 'bin', 'credited', 'supplied', 'pages')


async def apply(iid, actor):
    imp = await col('imports').find_one({'_id': iid})
    if not imp or imp['state'] != 'ready':
        raise StateError('Yeh dry run taiyaar nahi hai (ya pehle lag chuka hai).')
    series = imp['series']
    bank = await col('banks').find_one({'_id': series}) or {}
    version = int(bank.get('version') or 0) + 1
    pdf = await col('files').find_one({'_id': imp['pdf']})
    old = {x['qid']: x async for x in col('items').find({'series': series})}
    ops, changed = [], 0
    async for x in col('import_items').find({'import_id': iid}):
        x.pop('import_id', None)
        x['_id'] = f"{series}:{x['qid']}"
        prev = old.get(x['qid'])
        same = prev and all(prev.get(k) == x.get(k) for k in CONTENT)
        x['rev'] = (prev or {}).get('rev', 0) + (0 if same else 1)
        x['version'] = version if not same else (prev or {}).get('version', version)
        x['hold'] = (prev or {}).get('hold')
        x['release'] = (prev or {}).get('release') if same else None
        x['crop'] = (prev or {}).get('crop') if same and ((prev or {}).get('crop') or {}).get('pdf_sha') == pdf['sha256'] else None
        changed += not same
        ops.append(UpdateOne({'_id': x['_id']}, {'$set': x}, upsert=True))
    for k in range(0, len(ops), 300):
        await col('items').bulk_write(ops[k:k + 300], ordered=False)
    for m, mk in (imp.get('mocks') or {}).items():
        prev = await col('mocks').find_one({'_id': f'{series}:{int(m)}'}) or {}
        moved = prev and prev.get('ids') != mk['ids']
        await col('mocks').update_one({'_id': f'{series}:{int(m)}'}, {'$set': {'series': series, 'mock': int(m), 'phase': mk['phase'], 'ids': mk['ids'],
                                                                                'recipe': mk['recipe'], 'issues': mk['issues'], 'version': version,
                                                                                **({'status': 'draft'} if moved or not prev else {})}}, upsert=True)
    t = now()
    await col('banks').update_one({'_id': series}, {'$set': {'version': version, 'import_id': iid, 'pdf_file': imp['pdf'], 'pdf_sha': pdf['sha256'], 'pdf_path': pdf['path'],
                                                             'meta_file': imp.get('meta'), 'applied_at': t, 'applied_by': actor, 'summary': imp['report']['summary'],
                                                             'crop': {'state': 'queued', 'done': 0, 'total': 0, 'failed': []}},
                                                    '$setOnInsert': {'weightage_on': False, 'revision': 0},
                                                    '$push': {'history': {'version': version, 'import_id': iid, 'pdf_sha': pdf['sha256'], 'at': t, 'by': actor, 'changed': changed}}},
                                   upsert=True)
    await col('imports').update_one({'_id': iid}, {'$set': {'state': 'applied', 'applied_at': t, 'version': version}})
    if bank.get('pdf_sha') and bank['pdf_sha'] != pdf['sha256']:
        await col('banks').update_one({'_id': series}, {'$set': {'gallery': None}})
    from . import t200_papers
    await t200_papers.refresh_mocks(series)
    spawn(crop_job(series))
    return {'version': version, 'changed': changed}


# ------------------------------------------------------------------ the crop job

def render_many(raw, items, scale=SCALE):
    """Phase 39 S1 (L2): [(qid, [(role, part, page, rect, png)])], rendered in the sealed worker."""
    import base64
    keep = [{k: it.get(k) for k in ('qid', 'pages', 'crops', 'solution')} for it in items]
    return [(qid, [(role, part, page, rect, base64.b64decode(png)) for role, part, page, rect, png in crops])
            for qid, crops in pdf_seal.call(raw, 'render_many', items=keep, scale=scale)]


async def crop_job(series, batch=24, scale=None):
    """Saves every item's pictures that are not saved for the bank's current PDF. Resumable: a stopped job goes on from where it was."""
    from tejas_storage import put_object, inner
    t = now()
    bank = await col('banks').find_one_and_update({'_id': series, '$or': [{'crop.state': {'$in': ['queued', 'done', 'failed']}}, {'crop.until': {'$lt': t}}]},
                                                  {'$set': {'crop.state': 'running', 'crop.until': t + LEASE, 'crop.started_at': t}},
                                                  return_document=ReturnDocument.AFTER)
    if not bank:
        return False
    sha = bank['pdf_sha']
    try:
        from tejas_storage import get_object
        raw = await run_in_threadpool(get_object, bank['pdf_path'])
        todo_q = {'series': series, 'status': {'$ne': 'unresolved'}, 'crop.pdf_sha': {'$ne': sha}}
        total = await col('items').count_documents({'series': series, 'status': {'$ne': 'unresolved'}})
        failed = []
        sem = asyncio.Semaphore(6)

        async def save(qid, role, part, page, rect, png):
            fid = str(uuid.uuid5(uuid.NAMESPACE_URL, f'score200:{series}:{sha}:{qid}:{role}:{part}:{digest(png)[:16]}'))
            if not await files.find_one({'id': fid}, {'_id': 1}):
                async with sem:
                    path = await run_in_threadpool(put_object, inner(f'score200/{series}/crops/{sha[:12]}/{fid}.png'), png, 'image/png')
                await files.update_one({'id': fid}, {'$setOnInsert': {'id': fid, 'path': path, 'kind': 'rendered_png', 'sha256': digest(png), 'size': len(png),
                                                                       'source_sha256': sha, 'score200': {'series': series, 'qid': qid, 'part': part},
                                                                       'original_page': page, 'original_rect': [round(v, 2) for v in rect], 'created_at': now()}},
                                       upsert=True)
            x0, y0, x1, y1 = rect   # the sealed worker gives the box as a list (Phase 66: the old .width broke every crop)
            w, h = x1 - x0, y1 - y0
            return {'file_id': fid, 'page': page, 'rect': [round(v, 2) for v in rect], 'prerendered': True, 'part': part, 'w': round(w, 1), 'h': round(h, 1)}
        while True:
            chunk = await col('items').find(todo_q, {'qid': 1, 'pages': 1, 'blocks': 1, 'crops': 1, 'solution': 1}).limit(batch).to_list(batch)
            chunk = [x for x in chunk if x['qid'] not in failed]
            if not chunk:
                break
            rendered = await run_in_threadpool(render_many, raw, chunk, scale or SCALE)
            for qid, crops in rendered:
                try:
                    refs = await asyncio.gather(*(save(qid, *c) for c in crops))
                except Exception as e:  # noqa: BLE001  one item waits, the rest go on
                    failed.append(qid)
                    await col('items').update_one({'_id': f'{series}:{qid}'}, {'$set': {'crop_error': str(e)[:200]}})
                    continue
                q_refs = [{k: v for k, v in r.items() if k not in ('part', 'w', 'h')} for r in refs if r['part'] == 'q']
                c_refs = [r for r in refs if r['part'] in ('q', 'A', 'B', 'C', 'D')]
                s_refs = [{k: v for k, v in r.items() if k not in ('part', 'w', 'h')} for r in refs if r['part'] == 'solution']
                await col('items').update_one({'_id': f'{series}:{qid}'}, {'$set': {'crop': {'pdf_sha': sha, 'q_refs': q_refs, 'c_refs': c_refs, 's_refs': s_refs,
                                                                                            'at': now()}}, '$unset': {'crop_error': ''}})
            done = await col('items').count_documents({'series': series, 'crop.pdf_sha': sha})
            await col('banks').update_one({'_id': series}, {'$set': {'crop.done': done, 'crop.total': total, 'crop.until': now() + LEASE, 'crop.failed': failed[:50]}})
            await asyncio.sleep(0)
        done = await col('items').count_documents({'series': series, 'crop.pdf_sha': sha})
        await col('banks').update_one({'_id': series}, {'$set': {'crop.state': 'failed' if failed else 'done', 'crop.done': done, 'crop.total': total,
                                                                 'crop.finished_at': now(), 'crop.failed': failed[:50]}})
        from . import t200_papers
        await t200_papers.refresh_mocks(series)
        return True
    except Exception as e:  # noqa: BLE001
        await col('banks').update_one({'_id': series}, {'$set': {'crop.state': 'failed', 'crop.say': str(e)[:300]}})
        return False


async def kick(series):
    """A crop job that stopped (server restart) goes on when the owner opens the page."""
    b = await col('banks').find_one({'_id': series}, {'crop': 1})
    c = (b or {}).get('crop') or {}
    if c.get('state') == 'queued' or c.get('state') == 'running' and c.get('until', 0) < now():
        spawn(crop_job(series))


# ------------------------------------------------------------------ item state

def state(it, bank_sha):
    """matched (eligible) / held / unresolved / crop (pictures not ready)."""
    if (it.get('hold') or {}).get('on'):
        return 'held'
    if it['status'] == 'unresolved':
        return 'unresolved'
    if it['status'] == 'held' and not (it.get('release') or {}).get('on'):
        return 'held'
    if ((it.get('crop') or {}).get('pdf_sha')) != bank_sha:
        return 'crop'
    return 'matched'


def page_png(raw, page, scale=1.4):
    """Phase 39 S1 (L2): rendered in the sealed worker."""
    import base64
    return base64.b64decode(pdf_seal.call(raw, 'page_png', page=page, scale=scale))


def png_size(png):
    from PIL import Image
    with Image.open(io.BytesIO(png)) as im:
        return im.size


def clock():
    return time.time()


# ------------------------------------------------------------------ type and skill for a bank applied before the tags door (1 Dec)
_filling = {'on': False}


async def fill_tags():
    """A bank put in with "Lagao" before 1 Dec has no question style / skill on its items, so the tags door shows no type / skill for it.
    Once per DNA file, from the very file the bank was applied with (kept with the bank): only those two fields are set, only where they
    are missing. No version, crop, mock or other field changes, no AI. The 15-minute upkeep calls it. Returns the items filled; never raises."""
    if _filling['on']:
        return 0
    _filling['on'] = True
    n = 0
    try:
        async for b in col('banks').find({'meta_file': {'$nin': [None, '']}}, {'meta_file': 1, 'tags_from': 1}):
            if b.get('tags_from') != b['meta_file']:
                try:
                    n += await _fill(b)
                except Exception:  # noqa: BLE001  the other bank still goes, the next upkeep run tries this one again
                    logging.getLogger(__name__).warning(f'{SCORE} %s: type / skill could not be filled; the next run tries.', b['_id'], exc_info=True)
    finally:
        _filling['on'] = False
    return n


async def _fill(b):
    series, n = b['_id'], 0
    if await col('items').count_documents({'series': series, 'style': {'$exists': False}}, limit=1):
        mf, raw = await source_bytes(b['meta_file'])
        recs = (await run_in_threadpool(read_meta, raw, mf['filename']))['items']
        ops = [UpdateOne({'_id': x['_id'], 'style': {'$exists': False}}, {'$set': {'style': str(tag(r, 'Question style') or ''), 'skill': skill_of(r)}})
               async for x in col('items').find({'series': series, 'style': {'$exists': False}}, {'qid': 1}) if (r := recs.get(x['qid']))]
        for k in range(0, len(ops), 300):
            n += (await col('items').bulk_write(ops[k:k + 300], ordered=False)).modified_count
    await col('banks').update_one({'_id': series, 'meta_file': b['meta_file']}, {'$set': {'tags_from': b['meta_file'], 'tags_filled_at': now(), 'tags_filled': n}})
    return n
