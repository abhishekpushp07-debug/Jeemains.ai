"""Score 200 papers: the 24 original mocks (supplied order, opened to every signed-in student only after Live) and the student's own
weightage papers. Both go into the Student Choice papers collection as test_kind 'score200', so the usual start, timer, grading,
results and solutions run unchanged; an attempt keeps its own sealed copy, so a later correction never changes it."""
import asyncio
import hashlib
import uuid

from pymongo.errors import DuplicateKeyError

from .choice import papers
from .db import attempts, now
from .t200_check import phase_of
from .t200_engine import check_paper, generate, rotation, shortage, _cells, _dp
from .t200_read import NAME, PAPER, PER, SUBJECTS
from .t200_store import col, state
from .exam_profile import profile as _exam_profile
SCORE = _exam_profile()['score_name']   # 'Score 200' (JeeLive) / 'Score 650' (NEET UG)

KIND = 'score200'
from .exam_profile import profile as _pp
_T = _pp()['score_target']
TAG = {'bloodline': f'Push to {round(_T * 0.8)}', 'wingfire': f'Fly to {_T}'}   # JeeLive 160 / 200; NEET 520 / 650
SHORT = {'bloodline': 'bl', 'wingfire': 'wf'}
RULES = {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0}
SAMPLES = 5


def phase_label(m):
    a = (m - 1) // 4 * 4 + 1
    return f'{a:02d}–{a + 3:02d} · {phase_of(m)}'


def fingerprint(items):
    raw = '|'.join(f"{x['qid']}:{x.get('rev', 0)}:{','.join(r['file_id'] for r in (x.get('crop') or {}).get('c_refs') or [])}" for x in items)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def token_of(series, qid):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f'jeelive:score200:{series}:{qid}'))


def qid_of(q):
    return q['source_evidence']['score200']['qid']


def question(it, number):
    c, mcq = it['crop'], it['format'] == 'mcq'
    opts = {L: ((it['options'][k] if k < len(it['options']) else '') or f'Option {L} (figure)') for k, L in enumerate('ABCD')} if mcq else {}
    words = it.get('stem') or f"Question {it['qid']}"
    return {'id': token_of(it['series'], it['qid']), 'number': number, 'subject': it['subject'], 'section': it['subject'], 'type': 'mcq' if mcq else 'integer',
            'text': words, 'options': opts, 'answer': str(it['key']).replace('−', '-'), 'solution': it.get('solution_text') or 'Worked solution picture.',
            'topic': it.get('alloc') or (it.get('primary') or {}).get('chapter') or '', 'render_mode': 'source', 'accessible_text': words,
            'solution_accessible_text': (it.get('solution_text') or 'Worked solution picture.')[:6000], 'solution_kind': 'original',
            'q_refs': c['q_refs'], 's_refs': c['s_refs'], 'c_refs': c['c_refs'], 'disposition': 'standard', 'approved': True, 'issues': [],
            'review_note': f'{SCORE} source PDF; supplied key preserved.',
            'source_evidence': {'score200': {'series': it['series'], 'qid': it['qid'], 'mock': it['mock'], 'pos': it['pos'], 'rev': it.get('rev', 0),
                                             'alloc': it.get('alloc'), 'bin': it.get('bin'), 'band': it.get('band'), 'level': it.get('level'),
                                             'primary': it.get('primary'), 'secondary': it.get('secondary'), 'third': it.get('third'),
                                             'credited': it.get('credited'), 'route': it.get('route'), 'seconds': it.get('seconds')}}}


async def _fresh_minutes(questions):
    from collections import Counter
    from .choice import paper_minutes, rates
    return paper_minutes(Counter(q['subject'] for q in questions), await rates())


def paper_doc(pid, title, questions, extra, user_id=None, is_open=False, revision=1, minutes=None):
    from .content import valid_rules
    t = now()
    from .exam_profile import key as exam_key, slug as exam_slug
    return {'_id': pid, 'id': pid, 'user_id': user_id, 'open': is_open, 'exam': exam_key(), 'exam_slug': exam_slug(), 'mode': KIND, 'title': title,
            'rules': valid_rules({**RULES, 'minutes': minutes or RULES['minutes']}),   # the 24 original mocks: fixed 180; fresh papers by the rates
            'count': len(questions), 'maximum': len(questions) * 4,
            'counts': {s: sum(q['subject'] == s for q in questions) for s in SUBJECTS},
            'types': {k: sum(q['type'] == k for q in questions) for k in ('mcq', 'integer')},
            'items': [{'token': q['id'], 'qid': qid_of(q), 'subject': q['subject'], 'type': q['type']} for q in questions], 'questions': questions,
            'rights_report': True, 'frozen_at': t, 'test_kind': KIND, 'version': 1, 'revision': revision, 'created_at': t, 'score200': extra}


async def bank_of(series):
    return await col('banks').find_one({'_id': series}) or {}


async def items_of(series, ids):
    found = {x['qid']: x async for x in col('items').find({'series': series, 'qid': {'$in': list(ids)}})}
    return [found[q] for q in ids if q in found]


# ------------------------------------------------------------------ original mocks

CROP_WAIT = 'Crop check baaki hai (gallery dekh kar Pass kijiye).'


async def refresh_mocks(series):
    """Each mock's readiness from its items. A Live mock whose content changed goes back to draft (its started attempts stay)."""
    bank = await bank_of(series)
    sha = bank.get('pdf_sha')
    async for m in col('mocks').find({'series': series}):
        rows = await items_of(series, m['ids'])
        states = [state(x, sha) for x in rows]
        fp = fingerprint(rows)
        blocked = [x for x in m.get('issues') or [] if str(PAPER) in x or 'order' in x.lower() or 'Locator' in x]
        if len(rows) != PAPER:
            blocked.append(f'{len(rows)} sawaal mile, {PAPER} chahiye.')
        count = {k: states.count(k) for k in ('matched', 'held', 'unresolved', 'crop')}
        if count['held'] or count['unresolved']:
            blocked.append(f"{count['held']} held, {count['unresolved']} unresolved sawaal.")
        if count['crop']:
            blocked.append(f"{count['crop']} sawaalon ki tasveer abhi nahi bani.")
        passed = (m.get('crop_pass') or {}).get('fp') == fp
        if not blocked and not passed:
            blocked.append(CROP_WAIT)
        upd = {'fp': fp, 'count': count, 'blocked': blocked, 'ready': not blocked, 'crop_passed': passed}
        if m.get('status') == 'live' and (blocked or m.get('paper_fp') != fp):
            upd.update(status='draft', note='Sawaal ya tasveer badli: crop check karke dobara Live kijiye. Purane attempts waise hi rahenge.')
            if m.get('paper_id'):
                await papers.update_one({'id': m['paper_id']}, {'$set': {'open': False}})
        await col('mocks').update_one({'_id': m['_id']}, {'$set': upd})


async def crop_check(series, mock, ok, note, actor):
    m = await col('mocks').find_one({'_id': f'{series}:{mock}'})
    if not m:
        raise LookupError('Mock nahi mila.')
    await refresh_mocks(series)
    m = await col('mocks').find_one({'_id': m['_id']})
    if ok and m['count'].get('crop'):
        raise ValueError('Pehle saari tasveerein ban jaane dijiye.')
    entry = {'fp': m['fp'] if ok else None, 'by': actor, 'at': now(), 'note': note[:500], 'ok': ok}
    await col('mocks').update_one({'_id': m['_id']}, {'$set': {'crop_pass': entry}, '$push': {'crop_log': {**entry, 'fp': m['fp']}}})
    await refresh_mocks(series)
    return await col('mocks').find_one({'_id': m['_id']}, {'_id': 0, 'ids': 0, 'recipe': 0, 'crop_log': 0})


async def crop_pass_all(series, note, actor):
    """One tap: crop check Pass on every mock whose only wait is the crop check (bound to its pictures, like one Pass); any other wait is told, never passed over."""
    await refresh_mocks(series)
    passed, skipped, already = [], [], []
    async for m in col('mocks').find({'series': series}, {'mock': 1, 'fp': 1, 'blocked': 1, 'crop_passed': 1}).sort('mock', 1):
        if m.get('crop_passed'):
            already.append(m['mock'])
            continue
        other = [b for b in m.get('blocked') or [] if b != CROP_WAIT]
        if other:
            skipped.append({'mock': m['mock'], 'why': ' '.join(other)})
            continue
        entry = {'fp': m['fp'], 'by': actor, 'at': now(), 'note': note[:500], 'ok': True, 'all': True}
        got = await col('mocks').update_one({'_id': m['_id'], 'fp': m['fp'], 'crop_pass.fp': {'$ne': m['fp']}},
                                            {'$set': {'crop_pass': entry}, '$push': {'crop_log': entry}})
        if got.modified_count:
            passed.append(m['mock'])
        elif await col('mocks').count_documents({'_id': m['_id'], 'crop_pass.fp': m['fp']}):
            already.append(m['mock'])  # a second tap at the same moment passed it first
        else:
            skipped.append({'mock': m['mock'], 'why': 'Abhi badla, dobara dabaiye.'})
    await refresh_mocks(series)
    return {'passed': passed, 'skipped': skipped, 'already': already}


async def go_live(series, mock, on, actor, fresh=True):
    m = await col('mocks').find_one({'_id': f'{series}:{mock}'})
    if not m:
        raise LookupError('Mock nahi mila.')
    if not on:
        if m.get('paper_id'):
            await papers.update_one({'id': m['paper_id']}, {'$set': {'open': False}})
        await col('mocks').update_one({'_id': m['_id']}, {'$set': {'status': 'draft', 'note': '', 'changed_at': now(), 'changed_by': actor}})
        return {'message': 'Wapas le liya. Students ko ab yeh mock nahi dikhega; purane attempts waise hi rahenge.'}
    if fresh:
        await refresh_mocks(series)
    m = await col('mocks').find_one({'_id': m['_id']})
    if not m.get('ready'):
        raise ValueError('Live nahi ho sakta: ' + ' '.join(m.get('blocked') or []))
    rows = await items_of(series, m['ids'])
    questions = [question(x, n) for n, x in enumerate(rows, 1)]
    if [q['subject'] for q in questions] != [s for s in SUBJECTS for _ in range(PER)]:
        raise ValueError('Paper ka subject order ' + ', '.join(f'{s} {PER}' for s in SUBJECTS) + ' nahi.')
    from .exam_profile import mcq_only
    bad = [q['number'] for q in questions if mcq_only() and (q['type'] != 'mcq' or q['answer'] not in ('A', 'B', 'C', 'D'))]
    if bad:
        raise ValueError(f"NEET UG MCQ only (key A–D): Q{', Q'.join(map(str, bad[:8]))} numerical ya key A–D se bahar.")
    pid = m.get('paper_id')
    if not pid or m.get('paper_fp') != m['fp']:
        rev = int(m.get('paper_rev') or 0) + 1
        pid = f"s200-{SHORT[series]}-{mock:02d}-r{rev}"
        doc = paper_doc(pid, f'{NAME[series]} · Mock {mock:02d}', questions,
                        {'series': series, 'kind': 'original', 'mock': mock, 'phase': phase_label(mock), 'fp': m['fp'], 'bank_version': m.get('version')},
                        is_open=True, revision=rev)
        if m.get('paper_id'):
            await papers.update_one({'id': m['paper_id']}, {'$set': {'open': False}})
        await papers.replace_one({'_id': pid}, doc, upsert=True)
        await col('mocks').update_one({'_id': m['_id']}, {'$set': {'paper_id': pid, 'paper_rev': rev, 'paper_fp': m['fp']}})
    else:
        await papers.update_one({'id': pid}, {'$set': {'open': True}})
    flip = await col('mocks').update_one({'_id': m['_id'], 'status': {'$ne': 'live'}},
                                         {'$set': {'status': 'live', 'note': '', 'changed_at': now(), 'changed_by': actor, 'live_at': now()}})
    return {'message': f'Mock {mock:02d} Live ho gaya.', 'paper_id': pid, 'flipped': bool(flip.modified_count)}


async def live_many(series, mocks, actor):
    """The chosen mocks Live in one tap, each through the same gate as one Live; one that cannot go Live says why, the others still go."""
    await refresh_mocks(series)
    live, skipped, already = [], [], []
    for n in sorted(set(mocks)):
        m = await col('mocks').find_one({'_id': f'{series}:{n}'}, {'status': 1})
        if not m:
            skipped.append({'mock': n, 'why': 'Mock nahi mila.'})
        elif m.get('status') == 'live':
            already.append(n)
        else:
            try:
                got = await go_live(series, n, True, actor, fresh=False)
            except ValueError as e:
                skipped.append({'mock': n, 'why': str(e)})
                continue
            if got['flipped']:
                live.append({'mock': n, 'paper_id': got['paper_id']})
            else:
                already.append(n)  # a second tap at the same moment made it Live first
    return {'live': live, 'skipped': skipped, 'already': already}


# ------------------------------------------------------------------ weightage papers

async def pool(series):
    """Released items of crop-passed mocks: the only questions a weightage paper may use."""
    bank = await bank_of(series)
    passed = [m async for m in col('mocks').find({'series': series, 'crop_passed': True}, {'mock': 1})]
    out = []
    fields = {'qid': 1, 'series': 1, 'subject': 1, 'format': 1, 'credited': 1, 'supplied': 1, 'alloc': 1, 'bin': 1, 'band': 1, 'route': 1, 'stem': 1,
              'seconds': 1, 'phase': 1, 'mock': 1, 'pos': 1, 'status': 1, 'hold': 1, 'release': 1, 'crop': 1, 'rev': 1, 'key': 1, 'options': 1,
              'solution_text': 1, 'primary': 1, 'secondary': 1, 'third': 1, 'level': 1}
    async for x in col('items').find({'series': series, 'mock': {'$in': [m['mock'] for m in passed]}}, fields):
        if state(x, bank.get('pdf_sha')) == 'matched':
            out.append(x)
    return out


async def seen_of(uid, series):
    head = f's200w?-{SHORT[series]}-'
    ids = {a['set_id'] async for a in attempts.find({'user_id': uid, 'test_kind': KIND, 'set_id': {'$regex': '^' + head}}, {'_id': 0, 'set_id': 1})}
    mine = [p['id'] async for p in papers.find({'user_id': uid, 'test_kind': KIND, 'score200.series': series}, {'_id': 0, 'id': 1})]
    seen = {}
    async for p in papers.find({'id': {'$in': list(ids | set(mine))}}, {'_id': 0, 'items.qid': 1}):
        for i in p.get('items') or []:
            seen[i['qid']] = seen.get(i['qid'], 0) + 1
    return seen


def supply(recipe, pool_rows):
    """Per subject: can this recipe be built from the pool at all, and if not, exactly which cells are short."""
    out = []
    for s in SUBJECTS:
        cells = _cells(s, recipe, pool_rows)
        if _dp(cells) is None:
            out += shortage(s, cells)
    return out


async def live_refs(series):
    return sorted([m['mock'] async for m in col('mocks').find({'series': series, 'status': 'live'}, {'mock': 1})])


async def _claim(uid, key):
    """The paper an earlier request with this key made; None when this request is the one to make it."""
    k = {'_id': f'{uid}:{key}'}
    try:
        await col('keys').insert_one({**k, 'at': now(), 'paper': None, 'free': False})
        return None
    except DuplicateKeyError:
        pass
    for _ in range(60):
        d = await col('keys').find_one(k)
        if d.get('paper'):
            return d['paper']
        # a refused or stopped earlier try leaves the key free: this request makes the paper
        if (d.get('free') or now() - d['at'] > 90) and (await col('keys').update_one({**k, 'paper': None, 'at': d['at']},
                                                                                    {'$set': {'at': now(), 'free': False}})).modified_count:
            return None
        await asyncio.sleep(0.25)
    raise PermissionError('Yeh paper abhi ban raha hai. Thodi der mein dobara kholiye.')


async def make_for(u, series, mock=None, key=None):
    """A weightage paper. The same request_key (a retry, a double tap) gives back the same paper, never a second one."""
    if not key:
        return await _make(u, series, mock)
    got = await _claim(u['id'], key)
    if got:
        return got
    try:
        out = await _make(u, series, mock)
    except Exception:
        await col('keys').update_one({'_id': f"{u['id']}:{key}", 'paper': None}, {'$set': {'free': True}})
        raise
    await col('keys').update_one({'_id': f"{u['id']}:{key}"}, {'$set': {'paper': out, 'done_at': now()}})
    return out


async def _make(u, series, mock=None):
    bank = await bank_of(series)
    if not bank.get('live'):
        raise LookupError('Yeh series abhi khuli nahi hai.')
    if not bank.get('weightage_on'):
        raise PermissionError('Weightage Precised Mocks abhi band hain. Original mocks de sakte hain.')
    last = await col('issued').find_one({'user_id': u['id']}, sort=[('at', -1)])
    if last and now() - last['at'] < 5:
        raise PermissionError('Ek paper abhi bana hai. Thodi der mein dobara try kijiye.')
    refs = await live_refs(series)
    mine = [r['mock'] async for r in col('issued').find({'user_id': u['id'], 'series': series}, {'mock': 1}).sort('at', 1)]
    mock = mock or rotation(mine, refs)
    if mock not in refs:
        raise ValueError('Yeh reference mock abhi Live nahi hai.')
    m = await col('mocks').find_one({'_id': f'{series}:{mock}'})
    rows_pool = await pool(series)
    seen = await seen_of(u['id'], series)
    avoid = {r['combo'] async for r in col('issued').find({'series': series, 'mock': mock}, {'combo': 1})}
    seed = uuid.uuid4().hex[:12]
    got = generate(series, mock, m['recipe'], rows_pool, seen=seen, avoid=avoid, seed=seed, reference=set(m['ids']))
    if not got['ok']:
        await col('refusals').insert_one({'user_id': u['id'], 'series': series, 'mock': mock, 'at': now(), 'shortage': got['shortage'][:20]})
        raise ValueError('Is recipe par abhi naya paper nahi ban sakta: ' + ' '.join(z['text'] for z in got['shortage'][:4]))
    rows = got['rows']
    problems = check_paper(m['recipe'], rows)
    if problems:
        await col('refusals').insert_one({'user_id': u['id'], 'series': series, 'mock': mock, 'at': now(), 'shortage': [{'text': p} for p in problems]})
        raise ValueError('Paper niyam par khara nahi utra, isliye nahi diya: ' + ' '.join(problems[:3]))
    full = {x['qid']: x for x in await items_of(series, [x['qid'] for x in rows])}
    questions = [question(full[x['qid']], n) for n, x in enumerate(rows, 1)]
    n = 1 + await col('issued').count_documents({'user_id': u['id'], 'series': series})
    pid = f"s200w-{SHORT[series]}-{uuid.uuid4().hex[:16]}"
    acc = got['account']
    doc = paper_doc(pid, f'{NAME[series]} · Weightage Precised Mock #{n} · Mock {mock:02d} recipe', questions,
                    {'series': series, 'kind': 'weightage', 'mock': mock, 'number': n, 'phase': phase_label(mock), 'combo': acc['combo'],
                     'bank_version': bank.get('version')}, user_id=u['id'], minutes=await _fresh_minutes(questions))
    await papers.insert_one(doc)
    await col('issued').insert_one({'_id': pid, 'paper_id': pid, 'user_id': u['id'], 'series': series, 'mock': mock, 'number': n, 'combo': acc['combo'],
                                    'account': acc, 'check': problems, 'bank_version': bank.get('version'), 'at': now()})
    return {'paper_id': pid, 'title': doc['title'], 'mock': mock, 'summary': student_account(acc)}


def student_account(acc):
    return {'new': acc['new'], 'seen': acc['seen'], 'minutes_estimate': acc['minutes_estimate'], 'reference_mock': acc['reference_mock'],
            'subjects': {s: {k: v[k] for k in ('count', 'mcq', 'num', 'fig', 'families')} for s, v in acc['subjects'].items()}}


async def samples(series, mock, actor, rows_pool=None):
    """Five inspection papers on one recipe, never issued; the owner sees each one's full accounting and its independent re-check."""
    m = await col('mocks').find_one({'_id': f'{series}:{mock}'})
    if not m:
        raise LookupError('Mock nahi mila.')
    rows_pool = await pool(series) if rows_pool is None else rows_pool
    short = supply(m['recipe'], rows_pool)
    out, avoid = [], set()
    if not short:
        for k in range(SAMPLES):
            got = generate(series, mock, m['recipe'], rows_pool, avoid=avoid, seed=f'sample-{k + 1}-{uuid.uuid4().hex[:6]}', reference=set(m['ids']))
            if not got['ok']:
                out.append({'ok': False, 'shortage': got['shortage']})
                continue
            avoid.add(got['account']['combo'])
            rows = got['rows']
            out.append({'ok': True, 'account': got['account'], 'check': check_paper(m['recipe'], rows),
                        'rows': [{'qid': x['qid'], 'subject': x['subject'], 'format': x['format'], 'alloc': x['alloc'], 'bin': x['bin'],
                                  'credited': bool(x['credited']), 'route': x.get('route'), 'mock': x.get('mock')} for x in rows]})
    doc = {'series': series, 'mock': mock, 'at': now(), 'by': actor, 'pool': len(rows_pool), 'shortage': short, 'papers': out}
    await col('samples').update_one({'_id': f'{series}:{mock}'}, {'$set': doc}, upsert=True)
    return doc


async def samples_all(series, actor):
    """Five inspection papers for every crop-passed mock in one tap, on one pool read once."""
    rows_pool = await pool(series)
    made = []
    async for m in col('mocks').find({'series': series, 'crop_passed': True}, {'mock': 1}).sort('mock', 1):
        doc = await samples(series, m['mock'], actor, rows_pool)
        made.append({'mock': m['mock'], 'ok': sum(1 for p in doc['papers'] if p.get('ok') and not p.get('check')),
                     'shortage': [z['text'] for z in doc['shortage']][:3]})
        await asyncio.sleep(0)
    return {'made': made, 'pool': len(rows_pool)}


async def recipes(series):
    rows_pool = await pool(series)
    out = []
    async for m in col('mocks').find({'series': series}, {'crop_log': 0}).sort('mock', 1):
        s = await col('samples').find_one({'_id': m['_id']}, {'at': 1, 'papers.ok': 1, 'papers.check': 1})
        out.append({'mock': m['mock'], 'phase': phase_label(m['mock']), 'status': m.get('status', 'draft'), 'recipe': m['recipe'],
                    'shortage': supply(m['recipe'], rows_pool), 'issued': await col('issued').count_documents({'series': series, 'mock': m['mock']}),
                    'samples_at': (s or {}).get('at'), 'samples_ok': sum(1 for p in (s or {}).get('papers') or [] if p.get('ok') and not p.get('check'))})
    return {'pool': len(rows_pool), 'mocks': out}
