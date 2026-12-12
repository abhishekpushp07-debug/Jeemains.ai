"""Matched (AITS JEE Main), Super Admin: the owner's files come in by parts, are checked, kept privately (Supabase), read as a dry run
first and applied only on the owner's word, into one card per AITS question where every value keeps its source. Cards join the
website's own question records when the locks open (subject, MCQ/numerical, printed key); a mock not on the website yet waits.
Only tejas_matched_* is written: a paper, a record, a test, an attempt or a score is never touched."""
import asyncio
import logging
import math
import uuid

from bson import Binary
from pymongo import ReturnDocument, UpdateOne
from pymongo.errors import DuplicateKeyError
from starlette.concurrency import run_in_threadpool

import tejas_storage

from . import matched_cards as C
from . import matched_grade as G
from . import matched_pack as P
from . import matched_rubric as R
from .exam_profile import profile as _profile   # "AI apne aap padhe" starts On on JeeLive, Off on NeetLive (matched_auto_ai)
from .series_const import JEE_ID as JEE_SERIES   # the JEE AITS book's known defects (below) are JeeLive's only
from . import matched_sources as S
from . import question_link as L
from .book_store import digest, identity
from .db import audit, db, now, uid

log = logging.getLogger(__name__)
CHUNK, LEASE = 4 * 2**20, 300
ROLES = {'A': ('.xlsx', 40 * 2**20, 'Source A workbook (ChatGPT tags)'), 'B': ('.xlsx', 40 * 2**20, 'Source B workbook (Claude tag cards)'),
         'pack': ('.zip', 20 * 2**20, 'Engine Pack (.zip)'), 'atlas': ('.pdf', 150 * 2**20, 'Question Atlas PDF'),
         'cards': ('.pdf', 80 * 2**20, 'Tag Cards PDF')}
TYPES = {'.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', '.zip': 'application/zip', '.pdf': 'application/pdf'}
MAGIC = {'.xlsx': b'PK\x03\x04', '.zip': b'PK\x03\x04', '.pdf': b'%PDF-'}
PROFILE = {**S.PROFILES, 'pack': 'pack-v1'}
_SCALE = R.PER_MOCK / 75   # the ladder's aim / minimum were set on JeeLive's 75-question shift; NeetLive's 180 paper scales them (108 / 96)
SETTINGS = {'aim': round(G.DEFAULTS['aim'] * _SCALE), 'floor': round(G.DEFAULTS['floor'] * _SCALE), 'gate': G.DEFAULTS['gate'], 'ai_on': _profile()['matched_auto_ai'], 'ai_daily': 1500, 'bar': 60, 'extra_on': False,
            'second_on': False, 'revision': 0}
ISSUE_STATES = ('needs_review', 'confirmed', 'disputed', 'resolved')
DEFECTS = [] if R.SERIES != JEE_SERIES else [*[(m, 45, 'print', 'Printed book mein do options aadhe kate hain. Day 1 (9 Dec) se pehle theek karein.') for m in (1, 3, 5, 6, 7, 12)],
           (30, 57, 'key', 'Key par sawaal uth sakta hai (quality note). Key dobara jaanchiye.'),
           (43, 51, 'key', 'Key par sawaal uth sakta hai (quality note). Key dobara jaanchiye.'),
           (25, 25, 'syllabus', '2027 syllabus se hata topic (quality note). Sawaal badalna hai.'),
           (49, 65, 'syllabus', '2027 syllabus se hata topic (quality note). Sawaal badalna hai.')]
CONFLICT = {'ab_subject': 'A aur B ka subject alag hai.', 'ab_format': 'A aur B mein MCQ/numerical alag hai.',
            'ab_printed_answer': 'A aur B ki printed key alag hai.'}
# A card is of the question first printed at its address (Level aur Tags' own rule). Where the website's copies there differ, or the owner
# called the paper's question a new version ("Inhe purana version maano"), the card is held: joined to nothing, paired with nothing.
HELD = 'held'
HOLD = {'changed': 'Is pate par AITS ka sawaal badal gaya hai (aapne "Inhe purana version maano" kaha). Yeh card purane sawaal ka hai: '
                   'naye sawaal par nahi lagta, kisi real sawaal se nahi judta. Naye sawaal ka level aur tags 150 wali nayi sheet se aate hain.',
        'differs': 'Is pate par chhapi copies aapas mein nahi miltin (AITS paper aur chapter-wise ka sawaal alag). Jod ki "Aap dekhiye" '
                   'list mein faisla hone tak yeh card na kisi sawaal par lagta hai, na kisi real sawaal se judta hai.'}
LEVEL_NOTE = '4 level ke baad lagu nahi'
LEVEL_CLOSE = 'A aur B ke level mein ab 2 se kam ka farq hai.'
_tasks = set()


class StateError(RuntimeError):
    """The request is right but the moment is not: another run holds it, or the card changed meanwhile (HTTP 409)."""


def col(name):
    return db['tejas_matched_' + name]


def spawn(coro):
    task = asyncio.get_running_loop().create_task(coro)
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)
    return task


async def take(name, seconds=LEASE):
    """A lease every server respects; None when another holds it."""
    token, t = uuid.uuid4().hex, now()
    try:
        r = await col('locks').find_one_and_update({'_id': name, 'until': {'$lt': t}}, {'$set': {'token': token, 'until': t + seconds}},
                                                   upsert=True, return_document=ReturnDocument.AFTER)
    except DuplicateKeyError:
        return None
    return token if r and r.get('token') == token else None


async def renew(name, token, seconds=LEASE):
    await col('locks').update_one({'_id': name, 'token': token}, {'$set': {'until': now() + seconds}})


async def release(name, token):
    await col('locks').update_one({'_id': name, 'token': token}, {'$set': {'until': 0}})


async def settings():
    doc = await col('settings').find_one({'_id': 'settings'}) or {}
    return {**SETTINGS, **{k: v for k, v in doc.items() if k in SETTINGS or k == 'updated_at'}}


async def save_settings(change, expected, actor):
    t = now()
    cur = await settings()
    if cur['revision'] != expected:
        raise StateError('Settings kisi aur ne badal di. Page dobara kholiye.')
    new = {**{k: cur[k] for k in SETTINGS}, **change, 'revision': expected + 1, 'updated_at': t, 'by': actor}
    if not 1 <= new['floor'] <= new['aim'] <= R.PER_MOCK:
        raise ValueError('Kam se kam ≤ aim ≤ 75 hona chahiye.' if R.PER_MOCK == 75 else f'Kam se kam ≤ aim ≤ {R.PER_MOCK} hona chahiye.')
    if new['gate'] not in G.LADDER:
        raise ValueError('Gate samajh nahi aaya.')
    if not 20 <= new['bar'] <= 100:
        raise ValueError('Bar 20 se 100 % ke beech hona chahiye.')
    try:
        r = await col('settings').update_one({'_id': 'settings', 'revision': expected}, {'$set': new}, upsert=True)
    except DuplicateKeyError:
        raise StateError('Settings kisi aur ne badal di. Page dobara kholiye.') from None
    if not (r.modified_count or r.upserted_id):
        raise StateError('Settings kisi aur ne badal di. Page dobara kholiye.')
    await audit(actor, 'matched.settings', 'settings', str(change)[:500])
    return await settings()


async def history(card, kind, detail, actor):
    await col('history').insert_one({'_id': uid(), 'card': card, 'kind': kind, 'detail': detail, 'by': actor, 'at': now()})


# ---------- files ----------

def file_view(f, parts=None):
    out = {k: f.get(k) for k in ('role', 'filename', 'size', 'sha256', 'state', 'say', 'pages', 'stored', 'import_id', 'created_at', 'updated_at')}
    out.update(id=f['_id'], label=ROLES[f['role']][2], chunk_size=CHUNK, parts=f['parts'])
    if parts is not None:
        out['received_parts'] = parts
    return out


async def open_file(role, filename, size, sha, actor):
    ext, top, label = ROLES[role]
    if not filename.lower().endswith(ext):
        raise ValueError(f'{label} ke liye {ext} file chahiye.')
    if size > top:
        raise ValueError(f'{label} {top // 2**20} MB tak.')
    fid, t = identity('matched-file', role, sha), now()
    doc = {'_id': fid, 'role': role, 'filename': filename[:200], 'size': size, 'sha256': sha, 'parts': max(1, math.ceil(size / CHUNK)),
           'state': 'uploading', 'stored': False, 'created_at': t, 'updated_at': t, 'by': actor}
    try:
        await col('files').insert_one(doc)
        await audit(actor, 'matched.file', fid, f'{role} {filename[:120]} {size}')
    except DuplicateKeyError:
        doc = await col('files').find_one_and_update({'_id': fid, 'state': 'failed'}, {'$set': {'state': 'uploading', 'say': '', 'updated_at': t}},
                                                     return_document=ReturnDocument.AFTER) or await col('files').find_one({'_id': fid})
    parts = sorted([p['n'] async for p in col('parts').find(_held(fid), {'n': 1})]) if doc['state'] == 'uploading' else None
    return file_view(doc, parts)


async def put_part(fid, n, data, sha):
    f = await col('files').find_one({'_id': fid})
    if not f:
        raise LookupError('File nahi mili.')
    if f['state'] != 'uploading':
        raise StateError('Is file ke saare hisse aa chuke hain.')
    if not 0 <= n < f['parts']:
        raise ValueError('Hisse ka number galat.')
    want = CHUNK if n < f['parts'] - 1 else f['size'] - CHUNK * (f['parts'] - 1)
    if len(data) != want:
        raise ValueError(f'Hissa {n + 1} ka size galat aaya. Dobara bhejiye.')
    if digest(data) != sha:
        raise ValueError(f'Hissa {n + 1} raste mein badal gaya (sha256 nahi mila). Dobara bhejiye.')
    ext = ROLES[f['role']][0]
    if n == 0 and not data.startswith(MAGIC[ext]):
        raise ValueError(f'File andar se {ext} jaisi nahi hai.')
    await col('parts').update_one({'_id': f'{fid}:{n}'}, {'$set': {'file_id': fid, 'n': n, 'data': Binary(data), 'at': now()}}, upsert=True)
    return await col('parts').count_documents(_held(fid))


async def complete(fid, actor):
    f = await col('files').find_one({'_id': fid})
    if not f:
        raise LookupError('File nahi mili.')
    have, t = await col('parts').count_documents(_held(fid)), now()
    if f['state'] == 'uploading' and have != f['parts']:
        raise ValueError(f"{f['parts']} mein se {have} hisse aaye hain. Wahi file dobara chuniye: baaki hisse jayenge.")
    claim = await col('files').find_one_and_update(
        {'_id': fid, '$or': [{'state': {'$in': ['uploading', 'kept']}}, {'state': 'checking', 'until': {'$lt': t}}]},
        {'$set': {'state': 'checking', 'until': t + LEASE, 'updated_at': t, 'say': ''}}, return_document=ReturnDocument.AFTER)
    if claim:
        spawn(finish(fid, actor))
    return file_view(claim or f)


def _check(role, raw):
    ext = ROLES[role][0]
    if ext == '.xlsx':
        S.check_file(raw)
        return {}
    if ext == '.zip':
        P.read(raw)
        return {}
    from . import pdf_seal
    try:   # Phase 39 S1 (L5): opened only in the sealed worker
        return {'pages': pdf_seal.call(raw, 'meta')['pages']}
    except ValueError as e:
        if str(e) in pdf_seal.MACHINE_FAULTS:   # the machine's fault, not the PDF's: said as it is
            raise S.SourceError('machine', str(e)) from None
        raise S.SourceError('not_pdf', 'PDF khul nahi saka. Sahi PDF bhejiye.') from None
    except Exception:  # noqa: BLE001  a damaged PDF is the owner's to replace, never a crash
        raise S.SourceError('not_pdf', 'PDF khul nahi saka. Sahi PDF bhejiye.') from None


def _held(fid):
    return {'file_id': fid, 'data': {'$exists': True}}


async def _clear_parts(fid):
    """Frees this one upload's bytes once its original is kept (or the file was refused); the part records stay, without data."""
    await col('parts').update_many(_held(fid), {'$unset': {'data': ''}, '$set': {'cleared_at': now()}})


async def _mark(fid, **fields):
    await col('files').update_one({'_id': fid}, {'$set': {**fields, 'updated_at': now()}})


async def finish(fid, actor=''):
    """Joins the parts, proves the file is the one announced, keeps the original privately, then reads it as a dry run."""
    f = await col('files').find_one({'_id': fid})
    try:
        raw = b''.join([p['data'] async for p in col('parts').find(_held(fid)).sort('n', 1)])
        if len(raw) != f['size'] or digest(raw) != f['sha256']:
            await _clear_parts(fid)   # only this upload's own parts, so the owner can send it once more
            return await _mark(fid, state='failed', say='Jodne par file wahi nahi bani jo chuni thi. Dobara upload kijiye.')
        try:
            info = await run_in_threadpool(_check, f['role'], raw)
        except (S.SourceError, P.PackError) as e:
            await _clear_parts(fid)
            return await _mark(fid, state='refused', say=e.say)
        ext = ROLES[f['role']][0]
        say, stored = '', False
        try:
            ref = await run_in_threadpool(tejas_storage.put_object, f"matched/{f['role']}/{f['sha256']}{ext}", raw, TYPES[ext])
            stored = True
        except tejas_storage.StorageError as e:
            ref, say = '', f'Original abhi storage mein nahi gaya ({str(e)[:160]}). Upload ka "Phir rakho" dabaiye; padhai nahi ruki.'
        imp = await dry_run(f, raw) if f['role'] in ('A', 'B', 'pack') else None
        await _mark(fid, state='stored' if stored else 'kept', stored=stored, ref=ref, say=say, import_id=imp, **info)
        if stored:
            await _clear_parts(fid)
    except Exception:
        log.exception('matched file %s', fid)
        await _mark(fid, state='kept', say='Rakhte waqt ruk gaya. "Phir rakho" dabaiye; jo hisse aaye hain woh rakhe gaye hain.')


# ---------- dry run and apply ----------

async def paper_records():
    """{card key: the website's question record of that AITS paper question}, only records that carry the paper's copy. An address with more
    than one such record is marked '_many' (which one is the paper's question now is not known, so its card is held)."""
    out = {}
    async for r in db.tejas_question_records.find({'exam_slug': R.EXAM, 'has_paper': True},
                                                   {'series': 1, 'mock': 1, 'q': 1, 'subject': 1, 'type': 1, 'answer': 1, 'places': 1, 'words_sha': 1, 'state': 1, 'version': 1}).sort('_id', 1):
        if L.letters(r.get('series') or '') == 'aitsmock' and R.in_scope(r.get('mock'), r.get('q')):
            k = R.card_key(r['mock'], r['q'])
            out[k] = {**out[k], '_many': True} if k in out else r
    return out


async def dry_run(f, raw):
    role = f['role']
    iid, t = identity('matched-import', role, f['sha256'], PROFILE[role]), now()
    old = await col('imports').find_one({'_id': iid}, {'state': 1})
    if old and old['state'] not in ('reading', 'failed'):
        return iid
    await col('imports').update_one({'_id': iid}, {'$set': {'state': 'reading', 'updated_at': t}, '$setOnInsert': {
        'role': role, 'file_id': f['_id'], 'filename': f['filename'], 'sha256': f['sha256'], 'profile': PROFILE[role], 'created_at': t}}, upsert=True)
    try:
        out = await (_dry_pack(iid, raw) if role == 'pack' else _dry_rows(iid, role, raw))
    except (S.SourceError, P.PackError) as e:
        out = {'state': 'refused', 'say': e.say}
    except Exception:
        log.exception('matched dry run %s', iid)
        out = {'state': 'failed', 'say': 'Padhte waqt ruk gaya. Wahi file dobara upload karke dekhiye.'}
    await col('imports').update_one({'_id': iid}, {'$set': {**out, 'updated_at': now()}})
    return iid


async def _dry_rows(iid, role, raw):
    summary = await run_in_threadpool(S.read, role, raw)
    rows = summary.pop('rows')
    if summary['paused']:
        return {'state': 'paused', 'summary': summary, 'say': 'Zaroori column nahi mile ya ek naam ke do column hain. Sheet ki report dekhiye.'}
    have = {c['_id']: ((c.get('sources') or {}).get(role) or {}).get('digest') async for c in col('cards').find({}, {f'sources.{role}.digest': 1})}
    papers = set(await paper_records())
    ops, items = [], []
    for r in rows:
        rid = identity('matched-row', role, r['key'], r['digest'])
        ops.append(UpdateOne({'_id': rid}, {'$setOnInsert': {
            'role': role, 'key': r['key'], 'mock': r['mock'], 'q': r['q'], 'values': r['values'], 'problems': r['problems'], 'state': r['state'],
            'digest': r['digest'], 'sheet_rows': r['sheet_rows'], 'first_import': iid, 'at': now(),
            'raw': {k: v for k, v in r['raw'].items() if v != r['values'].get(k)}}}, upsert=True))
        prior = have.get(r['key'])
        shown = r['state'] if r['state'] != 'ok' else 'ready' if r['key'] in papers else 'waiting'
        items.append({'k': r['key'], 'r': rid, 's': shown, 'c': 'new' if prior is None else 'same' if prior == r['digest'] else 'changed',
                      'p': [p['code'] for p in r['problems']][:6]})
    for i in range(0, len(ops), 500):
        await col('rows').bulk_write(ops[i:i + 500], ordered=False)
    shown = {s: sum(1 for x in items if x['s'] == s) for s in ('ready', 'waiting', 'review', 'rejected')}
    changes = {c: sum(1 for x in items if x['c'] == c and x['s'] != 'rejected') for c in ('new', 'changed', 'same')}
    return {'state': 'ready', 'summary': {**summary, 'shown': shown, 'changes': changes}, 'items': items, 'say': ''}


async def _dry_pack(iid, raw):
    pk = await run_in_threadpool(P.read, raw)
    pk['aliases'] = sorted(pk['aliases'].items())
    await col('reference').update_one({'_id': 'pack:' + iid}, {'$set': {'data': pk, 'at': now()}}, upsert=True)
    have = {c['_id']: (c.get('family') or {}).get('family') async for c in col('cards').find({}, {'family.family': 1})}
    changes = {'new': 0, 'changed': 0, 'same': 0}
    for k, v in pk['identity'].items():
        changes['new' if have.get(k) is None else 'same' if have[k] == v['family'] else 'changed'] += 1
    return {'state': 'ready', 'summary': {'counts': pk['counts'], 'problems': pk['problems'][:50], 'changes': changes}, 'items': [], 'say': ''}


async def aliases():
    ref = await col('reference').find_one({'_id': 'current'}, {'aliases': 1}) or {}
    return dict(ref.get('aliases') or [])


def family_of(alias, subject, chapter):
    return alias.get(f'{subject}|{G.norm(chapter)}') or (chapter or '')


def card_fields(a, b, over, fam=None, alias=None):
    """What a card keeps beside its sources: the brief, where each value came from, Difficulty, flags, tag paths and search words."""
    fields, where, diff, flags = C.resolve(a, b, over)
    a = a or {}
    words = G.words(*(a.get(f) for f in ('asked_target', 'givens', 'decisive_concept', 'solution_route', 'decisive_step', 'retrieval_text', 'stem')),
                    (b or {}).get('concept_gist'), *(fields.get(f) for f in C.PATHS))
    paths = [[fields.get(f'path{i}_chapter'), fields.get(f'path{i}_topic'), fields.get(f'path{i}_subtopic')] for i in (1, 2, 3)]
    return {'brief': C.brief(fields, diff), 'where': where, 'difficulty': diff, 'flags': flags, 'paths': paths, 'words': words}


async def _values(ids):
    return {r['_id']: r['values'] async for r in col('rows').find({'_id': {'$in': [i for i in ids if i]}}, {'values': 1})}


def _src(card, role):
    return ((card.get('sources') or {}).get(role) or {}).get('row')


async def _issue(key, kind, code, say, extra=None):
    iid = identity('matched-issue', key, kind, code)
    t = now()
    await col('issues').update_one({'_id': iid}, {'$set': {'say': say, 'updated_at': t, **(extra or {})}, '$setOnInsert': {
        'card': key, 'kind': kind, 'code': code, 'state': 'needs_review', 'note': '', 'created_at': t, 'revision': 0}}, upsert=True)


async def seed_defects():
    if await col('settings').find_one({'_id': 'seeded-defects'}):
        return
    for m, q, code, say in DEFECTS:
        await _issue(R.card_key(m, q), 'book', code, say)
    await col('settings').update_one({'_id': 'seeded-defects'}, {'$set': {'at': now()}}, upsert=True)


async def apply(iid, actor):
    t = now()
    imp = await col('imports').find_one_and_update({'_id': iid, '$or': [{'state': 'ready'}, {'state': 'applying', 'until': {'$lt': t}}]},
                                                   {'$set': {'state': 'applying', 'until': t + LEASE, 'by': actor}}, return_document=ReturnDocument.AFTER)
    if not imp:
        raise StateError('Yeh import abhi lag nahi sakta: pehle se laga hai, lag raha hai, ya taiyaar nahi.')
    token = await take('apply')
    if not token:
        await col('imports').update_one({'_id': iid}, {'$set': {'state': 'ready'}})
        raise StateError('Ek aur import abhi lag raha hai. Thodi der baad dabaiye.')
    try:
        n = await (_apply_pack(imp, actor, token) if imp['role'] == 'pack' else _apply_rows(imp, actor, token))
        await col('imports').update_many({'role': imp['role'], 'current': True, '_id': {'$ne': iid}}, {'$set': {'current': False}})
        await col('imports').update_one({'_id': iid}, {'$set': {'state': 'applied', 'current': True, 'applied_at': now(), 'applied': n}})
        await audit(actor, 'matched.apply', iid, f"{imp['role']} {n}")
    except Exception:
        await col('imports').update_one({'_id': iid}, {'$set': {'state': 'ready'}})
        raise
    finally:
        await release('apply', token)
    await join(actor)
    return n


async def _apply_rows(imp, actor, token):
    role, other, t = imp['role'], 'B' if imp['role'] == 'A' else 'A', now()
    todo = [x for x in imp['items'] if x['s'] != 'rejected' and x['c'] != 'same']
    alias = await aliases()
    for i in range(0, len(todo), 300):
        chunk = todo[i:i + 300]
        rows = {r['_id']: r async for r in col('rows').find({'_id': {'$in': [x['r'] for x in chunk]}}, {'values': 1, 'digest': 1, 'mock': 1, 'q': 1})}
        cards = {c['_id']: c async for c in col('cards').find({'_id': {'$in': [x['k'] for x in chunk]}}, {'sources': 1, 'overrides': 1, 'family': 1})}
        others = await _values([_src(c, other) for c in cards.values()])
        ops, made = [], []
        for x in chunk:
            row, card = rows[x['r']], cards.get(x['k']) or {}
            mine, theirs = row['values'], others.get(_src(card, other))
            a, b = (mine, theirs) if role == 'A' else (theirs, mine)
            f = card_fields(a, b, card.get('overrides'), card.get('family'), alias)
            made.append((x['k'], f['difficulty'], f['flags']))
            ops.append(UpdateOne({'_id': x['k']}, {
                '$set': {f'sources.{role}': {'row': x['r'], 'digest': row['digest'], 'import': imp['_id'], 'at': t},
                         **f, 'updated_at': t},
                '$inc': {'revision': 1},
                '$setOnInsert': {'mock': row['mock'], 'q': row['q'], 'aits_id': R.aits_id(row['mock'], row['q']), 'created_at': t}}, upsert=True))
        await col('cards').bulk_write(ops, ordered=False)
        await level_issues(made)
        await col('history').insert_many([{'_id': uid(), 'card': x['k'], 'kind': 'import', 'detail': {'role': role, 'change': x['c'], 'import': imp['_id']},
                                           'by': actor, 'at': t} for x in chunk])
        for x in chunk:
            for code in x['p']:
                if code in S.SAY and code not in S.INFO:
                    await _issue(x['k'], 'import', f'{role}:{code}', f'Source {role}: {S.SAY[code]}')
        async for c in col('cards').find({'_id': {'$in': [x['k'] for x in chunk]}, 'flags': {'$in': list(CONFLICT)}}, {'flags': 1}):
            for fl in c['flags']:
                if fl in CONFLICT:
                    await _issue(c['_id'], 'conflict', fl, CONFLICT[fl])
        await renew('apply', token)
    await bump()
    return len(todo)


async def _apply_pack(imp, actor, token):
    ref = (await col('reference').find_one({'_id': 'pack:' + imp['_id']}))['data']
    t = now()
    await col('reference').update_one({'_id': 'current'}, {'$set': {k: ref.get(k) or [] for k in ('families', 'aliases', 'topics', 'anchors', 'counts', 'rehearsal')}
                                                                   | {'import': imp['_id'], 'at': t}}, upsert=True)
    twins = {}
    for a, b, strength in ref['twins']:
        twins.setdefault(a, []).append([b, strength])
        twins.setdefault(b, []).append([a, strength])
    items = list(ref['identity'].items())
    for i in range(0, len(items), 500):
        ops = [UpdateOne({'_id': k}, {'$set': {'family': v, 'twins': twins.get(k, [])[:20], 'updated_at': t},
                                      '$setOnInsert': {'mock': int(k[1:3]), 'q': int(k[5:]), 'aits_id': 'AITS-' + k, 'created_at': t, 'revision': 0}},
                         upsert=True) for k, v in items[i:i + 500]]
        await col('cards').bulk_write(ops, ordered=False)
        await renew('apply', token)
    for k in ref['owner_check']:
        v = ref['identity'].get(k) or {}
        await _issue(k, 'family', 'owner_check', 'Source A, Source B aur book label teeno alag chapter bolte hain. Abhi: '
                     + (v.get('family') or '?') + '. Doosre: ' + ', '.join(v.get('others') or [])[:300])
    await history('*', 'pack', {'import': imp['_id'], 'cards': len(items)}, actor)
    return len(items)


# ---------- join to the website's question records ----------

def _locks(brief, rec):
    bad, fmt = [], brief.get('format')
    if rec.get('subject') and brief.get('subject') and L.letters(rec['subject']) != L.letters(brief['subject']):
        bad.append({'code': 'subject', 'say': f"Subject alag: card {brief['subject']}, website paper {rec['subject']}."})
    kind = rec.get('type') or ''
    kind = 'mcq' if kind == 'mcq' else 'numerical' if kind else ''
    if kind and fmt and kind != fmt:
        bad.append({'code': 'format', 'say': f'MCQ/numerical alag: card {fmt}, website paper {kind}.'})
    key = R.answer(fmt, rec.get('answer')) if fmt else None
    if key and brief.get('printed_answer') and key != brief['printed_answer']:
        bad.append({'code': 'answer', 'say': f"Printed key alag: card {brief['printed_answer']}, website paper {key}."})
    return bad


def _hold_of(rec):
    """Why the card at this record's address is held, or None."""
    code = 'changed' if rec.get('version') == 'new' else 'differs' if rec.get('state') == 'review' or rec.get('_many') else None
    return {'code': code, 'say': HOLD[code]} if code else None


async def held():
    """The held cards' keys."""
    return set(await col('cards').distinct('_id', {'link.state': HELD}))


async def not_held(card):
    """ValueError with the reason when this card is held: no pair of it is made, passed or changed meanwhile."""
    c = await col('cards').find_one({'_id': card}, {'link': 1})
    if c and (c.get('link') or {}).get('state') == HELD:
        raise ValueError(next((p['say'] for p in c['link'].get('problems') or []), HOLD['changed']))


async def join(actor=''):
    """Every card against the website's records now. A card whose paper is not on the website waits; nothing is joined by a guess."""
    recs, t, ops, counts, holds = await paper_records(), now(), [], {'attached': 0, 'waiting': 0, 'review': 0, HELD: 0}, set()
    async for c in col('cards').find({}, {'brief': 1, 'link': 1, 'family.subject': 1}):
        rec, brief = recs.get(c['_id']), c.get('brief') or {'subject': (c.get('family') or {}).get('subject')}
        if not rec:
            link = {'state': 'waiting'}
        else:
            hold = _hold_of(rec)
            if hold:
                holds.add((c['_id'], hold['code']))
            bad = [hold] if hold else _locks(brief, rec)
            place = next((p for p in rec.get('places') or [] if p.get('side') == 'paper'), {})
            link = {'state': HELD if hold else 'review' if bad else 'attached', 'record': rec['_id'], 'set_id': place.get('set_id') or '', 'qid': place.get('qid') or '',
                    'words_sha': rec.get('words_sha') or '', 'problems': bad,
                    'read_key': identity('matched-read', 'aits-v1', rec.get('words_sha') or '', place.get('set_id') or '', place.get('qid') or '')}
            for p in bad:
                await _issue(c['_id'], 'lock', p['code'], p['say'])
        counts[link['state']] += 1
        old = c.get('link') or {}
        if any(old.get(k) != v for k, v in link.items()) or set(old) - set(link) - {'at'}:
            ops.append(UpdateOne({'_id': c['_id']}, {'$set': {'link': {**link, 'at': t}}}))
    for i in range(0, len(ops), 500):
        await col('cards').bulk_write(ops[i:i + 500], ordered=False)
    async for x in col('issues').find({'kind': 'lock', 'code': {'$in': list(HOLD)}, 'state': 'needs_review'}, {'card': 1, 'code': 1}):
        if (x['card'], x['code']) not in holds:   # the address is one question again: the card is not held for this reason any more
            await col('issues').update_one({'_id': x['_id'], 'state': 'needs_review'}, {'$set': {
                'state': 'resolved', 'note': 'Machine ne band kiya: is pate par ab yeh wajah nahi rahi, card phir se juda ya apne lock par hai.', 'updated_at': t}, '$inc': {'revision': 1}})
    await col('settings').update_one({'_id': 'join'}, {'$set': {'at': t, 'records': len(recs), **counts, 'by': actor}}, upsert=True)
    from . import matched_ai
    matched_ai.kick()
    return {**counts, 'records': len(recs), 'changed': len(ops)}


# ---------- four levels ----------

async def bump():
    """Every change of a card's level moves this number on: a saved analysis that shows card levels is then made again on its next read."""
    await col('settings').update_one({'_id': 'cards'}, {'$inc': {'gen': 1}, '$set': {'at': now()}}, upsert=True)
    from . import levels
    levels.forget()


async def level_issues(cards):
    """cards: [(key, difficulty, flags)]. A and B two or more levels apart: on the owner's list. No longer apart: its open note is closed
    with the reason. A note is never deleted, and one the owner closed himself is never opened again."""
    t = now()
    apart = [(k, d) for k, d, flags in cards if 'ab_level_gap' in flags]
    rest = [k for k, _, flags in cards if 'ab_level_gap' not in flags]
    if apart:
        await col('issues').bulk_write([UpdateOne({'_id': identity('matched-issue', k, 'level', 'ab_level')}, {
            '$set': {'say': f"Level mein farq: A {d['band']} ({d['value']}), B {R.LEVEL_NAME[d['level_b']]} ({d['imported_b']}). {d['gap']} level ka farq.", 'updated_at': t},
            '$setOnInsert': {'card': k, 'kind': 'level', 'code': 'ab_level', 'state': 'needs_review', 'note': '', 'created_at': t, 'revision': 0}}, upsert=True) for k, d in apart], ordered=False)
        await col('issues').update_many({'card': {'$in': [k for k, _ in apart]}, 'kind': 'level', 'state': 'resolved', 'by': 'system'},
                                        {'$set': {'state': 'needs_review', 'note': '', 'updated_at': t}, '$unset': {'by': ''}, '$inc': {'revision': 1}})
    if rest:
        await col('issues').update_many({'card': {'$in': rest}, 'kind': 'level', 'state': {'$in': ['needs_review', 'disputed']}},
                                        {'$set': {'state': 'resolved', 'note': LEVEL_CLOSE, 'by': 'system', 'updated_at': t}, '$inc': {'revision': 1}})


async def relevel():
    """Once for a level rule: every card's level, its A–B flag and its A–B note are made again from the scores the card already has.
    A note made under the seven bands that no longer holds is closed with its reason; nothing is deleted and no score is changed."""
    if (await col('settings').find_one({'_id': 'levels'}) or {}).get('rule') == R.LEVELS_RULE:
        return 0
    token = await take('relevel')
    if not token:
        return 0
    try:
        alias, t, n = await aliases(), now(), 0
        keys = [c['_id'] async for c in col('cards').find({'sources': {'$exists': True}}, {'_id': 1})]
        for i in range(0, len(keys), 300):
            cards = [c async for c in col('cards').find({'_id': {'$in': keys[i:i + 300]}}, {'sources': 1, 'overrides': 1, 'family': 1, 'flags': 1})]
            vals = await _values([_src(c, role) for c in cards for role in 'AB'])
            ops, made, notes = [], [], []
            for c in cards:
                f = card_fields(vals.get(_src(c, 'A')), vals.get(_src(c, 'B')), c.get('overrides'), c.get('family'), alias)
                ops.append(UpdateOne({'_id': c['_id']}, {'$set': f}))
                made.append((c['_id'], f['difficulty'], f['flags']))
                if {'ab_band_gap', 'ab_level_gap'} & set(c.get('flags') or []) and 'ab_level_gap' not in f['flags']:   # flags as the seven bands made them
                    notes.append({'_id': uid(), 'card': c['_id'], 'kind': 'level', 'detail': {'was': 'A-B level ka farq (7 band ke niyam se)', 'state': 'closed', 'note': LEVEL_NOTE},
                                  'by': 'system', 'at': t})
            if ops:
                await col('cards').bulk_write(ops, ordered=False)
                await level_issues(made)
            if notes:
                await col('history').insert_many(notes)
            n += len(ops)
            await renew('relevel', token)
        await col('settings').update_one({'_id': 'levels'}, {'$set': {'rule': R.LEVELS_RULE, 'at': now(), 'cards': n}}, upsert=True)
        if n:
            await bump()
            await audit('system', 'matched.relevel', 'cards', f'{n} cards read again by the four levels ({R.LEVELS_RULE}). No score was changed.')
        return n
    finally:
        await release('relevel', token)


async def level_counts():
    """How many cards stand at each level (the card's own level: the owner's edits, then Source A, then Source B), by subject; and Source B's
    own scores read by the same four levels."""
    blank = lambda: {**dict.fromkeys(R.LEVEL_KEYS, 0), 'pending': 0}   # noqa: E731
    a, by, b = blank(), {s: blank() for s in R.SUBJECTS}, blank()
    async for g in col('cards').aggregate([{'$group': {'_id': {'s': '$brief.subject', 'l': '$brief.level'}, 'n': {'$sum': 1}}}]):
        k = g['_id'].get('l') if g['_id'].get('l') in R.LEVEL_KEYS else 'pending'
        a[k] += g['n']
        if g['_id'].get('s') in by:
            by[g['_id']['s']][k] += g['n']
    async for g in col('cards').aggregate([{'$match': {'sources.B': {'$exists': True}}}, {'$group': {'_id': '$difficulty.imported_b', 'n': {'$sum': 1}}}]):
        b[R.level(g['_id']) or 'pending'] += g['n']
    low, ranges = 0, {}
    for top, key, _ in R.LEVELS:
        ranges[key], low = [low, top], top + 1
    return {'order': list(R.LEVEL_KEYS), 'names': R.LEVEL_NAME, 'ranges': ranges, 'all': a, 'by_subject': [{'name': s, 'levels': by[s]} for s in R.SUBJECTS], 'b': b,
            'gap': await col('cards').count_documents({'flags': 'ab_level_gap'}), 'rule': R.LEVELS_RULE}


# ---------- one card ----------

async def card_detail(key):
    c = await col('cards').find_one({'_id': key})
    if not c:
        raise LookupError('Card nahi mila.')
    vals = await _values([_src(c, 'A'), _src(c, 'B')])
    a, b = vals.get(_src(c, 'A')), vals.get(_src(c, 'B'))
    fields, where, diff, flags = C.resolve(a, b, c.get('overrides'))
    hist = [h async for h in col('history').find({'card': key}, {'_id': 0}).sort('at', -1).limit(40)]
    issues = [{**i, 'id': i.pop('_id')} async for i in col('issues').find({'card': key}).sort('created_at', 1).limit(40)]
    keep = {k: c.get(k) for k in ('mock', 'q', 'aits_id', 'revision', 'family', 'twins', 'link', 'read', 'overrides', 'updated_at')}
    return {'key': key, **keep, 'fields': fields, 'where': where, 'difficulty': diff, 'flags': flags, 'a': a, 'b': {k: (b or {}).get(k) for k in C.B_KEEP} if b else None,
            'history': hist, 'issues': issues, 'editable': sorted(C.EDITABLE)}


async def _rewrite(key, expected, change, actor, detail):
    c = await col('cards').find_one({'_id': key}, {'sources': 1, 'overrides': 1, 'revision': 1, 'family': 1})
    if not c:
        raise LookupError('Card nahi mila.')
    if c.get('revision', 0) != expected:
        raise StateError('Card abhi kisi aur ne badla. Dobara kholiye.')
    over = change(dict(c.get('overrides') or {}))
    vals = await _values([_src(c, 'A'), _src(c, 'B')])
    fields = card_fields(vals.get(_src(c, 'A')), vals.get(_src(c, 'B')), over, c.get('family'))
    r = await col('cards').update_one({'_id': key, 'revision': expected}, {'$set': {'overrides': over, **fields, 'updated_at': now()}, '$inc': {'revision': 1}})
    if not r.modified_count:
        raise StateError('Card abhi kisi aur ne badla. Dobara kholiye.')
    await history(key, 'edit', detail, actor)
    await audit(actor, 'matched.edit', key, str(detail)[:500])
    await level_issues([(key, fields['difficulty'], fields['flags'])])
    await bump()
    return await card_detail(key)


async def edit(key, field, value, clear, expected, actor):
    if clear is not None and clear not in C.CLEAR:
        raise ValueError('Khaali karne ke liye "unknown" ya "not_applicable".')
    if field not in C.EDITABLE:
        raise ValueError('Yeh field yahan nahi badalta. Printed answer sirf Fix se badalta hai.')
    typed = C.check_edit(field, value) if clear is None else None
    mark = {'value': typed, 'state': clear or 'set', 'at': now(), 'by': actor}
    return await _rewrite(key, expected, lambda o: {**o, field: mark}, actor, {'field': field, 'value': typed, 'state': mark['state']})


async def unedit(key, field, expected, actor):
    def drop(o):
        if field not in o:
            raise ValueError('Is field par aapka koi badlav nahi hai.')
        return {k: v for k, v in o.items() if k != field}
    return await _rewrite(key, expected, drop, actor, {'field': field, 'state': 'removed'})


async def set_issue(iid, state, note, expected, actor):
    if state not in ISSUE_STATES:
        raise ValueError('State samajh nahi aaya.')
    r = await col('issues').find_one_and_update({'_id': iid, 'revision': expected}, {'$set': {'state': state, 'note': note[:2000], 'updated_at': now(), 'by': actor},
                                                                                     '$inc': {'revision': 1}}, return_document=ReturnDocument.AFTER)
    if not r:
        if not await col('issues').find_one({'_id': iid}, {'_id': 1}):
            raise LookupError('Issue nahi mila.')
        raise StateError('Issue abhi kisi aur ne badla. Dobara kholiye.')
    await history(r['card'], 'issue', {'issue': iid, 'state': state, 'note': note[:200]}, actor)
    return {**r, 'id': r.pop('_id')}


# ---------- summary ----------

async def summary():
    await seed_defects()
    await relevel()
    files = {}
    async for f in col('files').find({}).sort('created_at', -1).limit(60):
        files.setdefault(f['role'], file_view(f))
    imports = [{**i, 'id': i.pop('_id')} async for i in col('imports').find({}, {'items': 0}).sort('created_at', -1).limit(12)]
    agg = await col('cards').aggregate([{'$group': {'_id': None, 'total': {'$sum': 1},
        'a': {'$sum': {'$cond': [{'$ifNull': ['$sources.A', False]}, 1, 0]}}, 'b': {'$sum': {'$cond': [{'$ifNull': ['$sources.B', False]}, 1, 0]}},
        'family': {'$sum': {'$cond': [{'$ifNull': ['$family', False]}, 1, 0]}},
        'attached': {'$sum': {'$cond': [{'$eq': ['$link.state', 'attached']}, 1, 0]}}, 'review': {'$sum': {'$cond': [{'$eq': ['$link.state', 'review']}, 1, 0]}},
        HELD: {'$sum': {'$cond': [{'$eq': ['$link.state', HELD]}, 1, 0]}},
        'read': {'$sum': {'$cond': [{'$eq': ['$read.state', 'done']}, 1, 0]}}}}]).to_list(1)
    cards = {k: v for k, v in (agg[0] if agg else {}).items() if k != '_id'} or {'total': 0}
    cards['waiting'] = cards.get('total', 0) - cards.get('attached', 0) - cards.get('review', 0) - cards.get(HELD, 0)
    issues = {r['_id']: r['n'] async for r in col('issues').aggregate([{'$match': {'state': {'$in': ['needs_review', 'disputed']}}}, {'$group': {'_id': '$kind', 'n': {'$sum': 1}}}])}
    joined = await col('settings').find_one({'_id': 'join'}, {'_id': 0}) or {}
    ref = await col('reference').find_one({'_id': 'current'}, {'counts': 1, 'at': 1, 'import': 1}) or {}
    return {'files': files, 'roles': {k: {'ext': v[0], 'max_mb': v[1] // 2**20, 'label': v[2]} for k, v in ROLES.items()}, 'imports': imports,
            'cards': cards, 'issues': issues, 'join': joined, 'reference': {k: ref.get(k) for k in ('counts', 'at', 'import')}, 'settings': await settings(), 'levels': await level_counts()}
