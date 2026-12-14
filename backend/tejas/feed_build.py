"""Witcircle feed v1 builders: every named feed as {id: record}, built only from what students can see now (Live / released).
Never Draft, Library, TEST-titled, TEST fixture, owner-only or restricted-audience material; never a key, solution or `correct` before release."""
import os
import asyncio
import hashlib
import json
import time

from starlette.concurrency import run_in_threadpool

from . import exam_profile as EP
from .db import db
from .feed_core import pseudonym

EXAM = EP.slug()
PUBLIC = {'id': '', 'role': 'student'}   # the catalogue as a signed-out-equal learner sees it: audience "all" only
Q_FIELDS = ('id', 'number', 'subject', 'section', 'type', 'text', 'options', 'chapter', 'topic', 'bonus')
PICS, PIC_SRC = db.tejas_feed_pics, db.tejas_feed_pic_src
VOLATILE = ('server_now', 'today', 'today_slot')


def hidden(doc):
    title = str(doc.get('display_title') or doc.get('title') or '').strip().upper()
    return title.startswith('TEST') or bool(doc.get('test_fixture'))


def pic_path(sha):
    return f'feed/pics/{sha}.png'


def pic_url(sha):
    """A content-hash URL; on the CDN host when MEDIA_CDN_URL is set (Phase 99 K / REQ-569), else on the API host (unchanged)."""
    cdn = os.environ.get('MEDIA_CDN_URL', '').strip().rstrip('/')
    return f'{cdn}/api/media/feed/v1/{sha}.png' if cdn else f'/api/media/feed/v1/{sha}.png'


def crop_bytes(source, ref):
    from .derivatives import render_crop
    return render_crop(source, ref)


def put_bytes(path, data):
    from tejas_storage import request
    request('PUT', path, data, 'image/png')


def get_bytes(path):
    from tejas_storage import request
    return request('GET', path).content


async def pictures(refs, files):
    """[ref] → [hash URL]. A picture is rendered and stored once (under the site's own storage root); a changed picture is a new hash,
    the old one keeps its bytes. The original upload stays private (never addressed)."""
    out = []
    for r in refs or []:
        src_id = hashlib.sha256(json.dumps(r, sort_keys=True, default=str).encode()).hexdigest()
        known = await PIC_SRC.find_one({'_id': src_id}, {'sha': 1})
        if not known:
            f = files.get(r.get('file_id')) or await db.files.find_one({'id': r.get('file_id'), 'is_deleted': {'$ne': True}}, {'_id': 0})
            if not f:
                continue
            raw = await run_in_threadpool(crop_bytes, f, r)
            sha = hashlib.sha256(raw).hexdigest()
            if not await PICS.find_one({'_id': sha}, {'_id': 1}):
                await run_in_threadpool(put_bytes, pic_path(sha), raw)
                await PICS.update_one({'_id': sha}, {'$setOnInsert': {'path': pic_path(sha), 'size': len(raw), 'at': time.time()}}, upsert=True)
            await PIC_SRC.update_one({'_id': src_id}, {'$set': {'sha': sha}}, upsert=True)
            known = {'sha': sha}
        out.append(pic_url(known['sha']))
    return out


async def question(q, files, ctx):
    """A question as a student sees it before release: no answer, no solution, no correct flag."""
    out = {k: q[k] for k in Q_FIELDS if k in q}
    out['pictures'] = await pictures(q.get('q_refs'), files)
    ctx['pics'].update(out['pictures'])
    return out


async def _files_of(questions):
    ids = list({r['file_id'] for q in questions for r in (q.get('q_refs') or []) + (q.get('s_refs') or []) if r.get('file_id')})
    return {f['id']: f async for f in db.files.find({'id': {'$in': ids}, 'is_deleted': {'$ne': True}}, {'_id': 0})} if ids else {}


async def paper_record(s, ctx, kind):
    qs = s.get('questions') or []
    files = await _files_of(qs)
    return {'kind': kind, 'title': s.get('display_title') or s.get('title'), 'exam': s.get('exam'), 'exam_slug': EXAM,
            'section_id': s.get('catalog_section_id'), 'test_kind': s.get('test_kind'), 'series_id': s.get('series_id'), 'series_date': s.get('series_date'),
            'pyq_year': s.get('pyq_year'), 'version': s.get('version'), 'revision': s.get('revision'), 'rules': s.get('rules'),
            'count': len(qs), 'questions': [await question(q, files, ctx) for q in qs]}


async def b_papers(ctx):
    from .catalog import available
    from .series_admin import visible_series
    t = time.time()
    out = {}
    async for s in db.tejas_sets.find({**available(None), 'exam': {'$in': ctx['names']}}, {'_id': 0}):
        if not hidden(s):
            out[s['id']] = await paper_record(s, ctx, 'paper')
            ctx['sets'][s['id']] = s
    series_ids = [c['id'] for c in await visible_series()]
    async for s in db.tejas_sets.find({'series_id': {'$in': series_ids}, 'status': 'published', 'archived': {'$ne': True}, 'owner_unlive': {'$ne': True},
                                       'audience': 'all', 'exam': {'$in': ctx['names']}}, {'_id': 0}):
        w = s.get('series_window') or {}
        if hidden(s) or not w.get('opens_at') or t < w['opens_at']:   # a series paper leaves only once its day has opened
            continue
        out[s['id']] = await paper_record(s, ctx, 'series_paper')
        ctx['sets'][s['id']] = s
    return out


def released(s, t):
    """Keys and solutions are global only for a series paper after its day's result release; every other paper's key reaches Witcircle
    only inside a submitted attempt's result (the website shows it to that student after submit)."""
    w = s.get('series_window') or {}
    at = s.get('result_release_at') or w.get('closes_at')
    return bool(s.get('series_id') and at and t >= at)


async def b_keys(ctx):
    t, out = time.time(), {}
    for sid, s in ctx['sets'].items():
        if not released(s, t):
            continue
        qs = s.get('questions') or []
        files = await _files_of(qs)
        old = [{'version': v.get('version'), 'at': v.get('created_at')} async for v in db.tejas_set_versions.find({'set_id': sid}, {'_id': 0, 'version': 1, 'created_at': 1}).sort('version', 1)]
        sol = []
        for q in qs:
            pics = await pictures(q.get('s_refs'), files)
            ctx['pics'].update(pics)
            sol.append({'id': q['id'], 'answer': q.get('answer'), 'disposition': q.get('disposition'), 'solution': q.get('solution'), 'solution_pictures': pics})
        out[sid] = {'set_id': sid, 'key_version': s.get('version'), 'versions': old + [{'version': s.get('version'), 'current': True}], 'questions': sol}
    return out


async def b_series(ctx):
    from .series_admin import schedule, visible_series
    out = {}
    for cfg in await visible_series():
        d = await schedule(cfg)
        d = {k: v for k, v in d.items() if k not in VOLATILE}
        d['slots'] = [{k: v for k, v in x.items() if k not in VOLATILE and k not in ('state', 'opened', 'early', 'can_start')} for x in d.get('slots') or []]
        for x in d['slots']:   # a day's paper id only once that paper is in the papers feed
            if x.get('set_id') and x['set_id'] not in ctx['sets']:
                x['set_id'] = None
            x.pop('paper', None)
        out[cfg['id']] = d
    return out


async def b_catalogue(ctx):
    from .structure import student_exam
    e = await student_exam(EXAM, u=PUBLIC)
    out = {'exam:' + EXAM: {k: v for k, v in e.items() if k != 'sections'}}
    counts = {}
    for s in ctx['sets'].values():
        counts[s.get('catalog_section_id')] = counts.get(s.get('catalog_section_id'), 0) + 1
    for s in e.get('sections') or []:
        out['section:' + s['id']] = {**s, 'live_count': counts.get(s['id'], s.get('live_count', 0))}
    return out


async def b_score650(ctx):
    out = {}
    async for p in db.tejas_choice_papers.find({'test_kind': 'score200', 'user_id': None, 'open': True}, {'_id': 0}):
        if hidden(p):
            continue
        sc = p.get('score200') or {}
        files = await _files_of(p.get('questions') or [])
        out[p['id']] = {'title': p.get('title'), 'series': sc.get('series'), 'mock': sc.get('mock'), 'kind': sc.get('kind'), 'version': sc.get('version'),
                        'rules': p.get('rules'), 'count': len(p.get('questions') or []), 'questions': [await question(q, files, ctx) for q in p.get('questions') or []]}
        ctx['sets'].setdefault(p['id'], {**p, 'kind': 'score650'})
    return out


async def b_high_chance(ctx):
    cfg = await db.tejas_hc_settings.find_one({'_id': EXAM}, {'open': 1}) or {}
    opened = [s for s in EP.SUBJECTS if (cfg.get('open') or {}).get(s) is True]
    out = {}
    async for i in db.tejas_hc_items.find({'subject': {'$in': opened}, 'removed': {'$ne': True}}):
        if str(i.get('import_title') or '').strip().upper().startswith('TEST'):   # a TEST-imported list never leaves
            continue
        q = i.get('question') or {}
        files = await _files_of([q])
        out[i['_id']] = {'subject': i['subject'], 'number': i.get('source_number'), 'order': i.get('order'), **(await question(q, files, ctx))}
    return out


async def b_chapterwise(ctx):
    from .hc_cw import allowed
    open_ = await allowed(PUBLIC)
    rec = {'open': bool(open_)}
    if open_:
        from . import syllabus as SY
        rec['syllabus'] = {'version': SY.pack()['version'], 'chapters': SY.listing()}
    return {'chapter-wise': rec}


async def b_choice(ctx):
    from .choice import settings_of
    s = await settings_of(EXAM)
    keep = ('pick', 'random', 'misfire', 'shuffle', 'minutes', 'max_questions', 'per_subject')
    return {'choice': {k: s.get(k) for k in keep if k in s}}


async def b_misfire(ctx):
    from .choice import settings_of
    s = await settings_of(EXAM)
    return {'rules': {'on': s.get('misfire') is True, 'daily_limit': s.get('misfire_daily_limit'), 'minutes_per_question': dict(s.get('minutes') or {}),
                      'derive_from': 'results: each answer whose state is wrong or skipped is a Misfire question for that pseudonym'}}


async def b_matched(ctx):
    from .matched_publish import matched_list, matched_shift
    lst = await matched_list()
    out = {}
    for r in lst.get('shifts') or []:
        d = await matched_shift(r['id'])
        out['paper:' + r['id']] = d
    for m in lst.get('mocks') or []:
        out['mock:' + str(m.get('number') or m.get('id'))] = m
    return out


async def b_matched_cards(ctx):
    from . import card_student as CS
    on = await CS.on()
    fed = set(ctx['sets']) | {'hc:' + i for i in ctx.get('hc', ())}
    out = {}
    async for c in db.tejas_yaad_cards.find({'gone': {'$ne': True}, 'exam': EXAM}, {'_id': 1, 'id': 1, 'subject': 1, 'type': 1, 'text': 1, 'options': 1, 'chapter': 1,
                                                                                  'locations': 1, 'pictures': 1, 'card': 1, 'exam': 1}):
        locs = [{k: x.get(k) for k in ('section', 'set_id', 'question_id', 'number', 'label')} for x in c.get('locations') or [] if x.get('set_id') in fed]
        if not locs:
            continue
        cid = c.get('id') or c['_id']
        out[cid] = {'exam': EXAM, 'subject': c.get('subject'), 'type': c.get('type'), 'text': c.get('text'), 'options': c.get('options'), 'chapter': c.get('chapter'),
                    'pictures': bool(c.get('pictures')), 'locations': locs, 'fields': CS.view(c.get('card') or {}, on)}
    return out


async def attempts_of(ctx):
    if 'attempts' in ctx:
        return ctx['attempts']
    ids = list(ctx['sets'])
    rows = await db.tejas_attempts.find({'set_id': {'$in': ids}, 'status': 'completed', 'summary': {'$exists': True}, 'mode': {'$ne': 'preview'}},
                                        {'_id': 0, 'id': 1, 'user_id': 1, 'set_id': 1, 'mode': 1, 'series_id': 1, 'series_date': 1, 'started_at': 1, 'submitted_at': 1,
                                         'summary': 1, 'answers': 1, 'graded_version': 1, 'current_score_version': 1, 'test_kind': 1, 'version': 1, 'competition_end': 1}).to_list(None)
    from .live_window import answers_sealed
    t = time.time()
    from .test_accounts import ids as test_ids
    tests = await test_ids()
    real = set(await db.tejas_phone_profiles.distinct('id', {'id': {'$in': list({a['user_id'] for a in rows})}, 'deleted_at': None}))   # students only, never a staff login; Phase 99 O: a deleted student's rows leave (tombstones)
    rows = [a for a in rows if not answers_sealed(a, t) and a['user_id'] in real and a['user_id'] not in tests
            # a series day's results and rank rows wait for its result release (the website holds the day's rank until then)
            and (not ctx['sets'][a['set_id']].get('series_id') or released(ctx['sets'][a['set_id']], t))]
    ctx['attempts'] = rows
    return rows


async def b_results(ctx):
    out = {}
    for a in await attempts_of(ctx):
        vs = [{'id': v['id'], 'key_version': v.get('key_version'), 'score': ((v.get('ledger') or {}).get('summary') or {}).get('score'), 'note': v.get('note')}
              async for v in db.tejas_score_versions.find({'attempt_id': a['id']}, {'_id': 0, 'id': 1, 'key_version': 1, 'ledger.summary.score': 1, 'note': 1}).sort('key_version', 1)]
        first = await db.tejas_ledgers.find_one({'id': a['id']}, {'_id': 0, 'summary': 1}) or {}
        answers = {qid: (v.get('value') if isinstance(v, dict) else v) for qid, v in (a.get('answers') or {}).items()}
        out[a['id']] = {'student': pseudonym(a['user_id']), 'set_id': a['set_id'], 'mode': a.get('mode'), 'submitted_at': a.get('submitted_at'),
                        'summary': a.get('summary'), 'original_summary': first.get('summary') or a.get('summary'),
                        'score_versions': [{'id': 'original'}] + vs, 'default_version': vs[-1]['id'] if vs else 'original', 'answers': answers}
    return out


async def b_rank(ctx):
    out = {}
    for a in await attempts_of(ctx):
        s = a.get('summary') or {}
        out[a['id']] = {'student': pseudonym(a['user_id']), 'set_id': a['set_id'], 'series_id': a.get('series_id'), 'series_date': a.get('series_date'),
                        'mode': a.get('mode'), 'score': s.get('score'), 'maximum': s.get('maximum'), 'started_at': a.get('started_at'),
                        'submitted_at': a.get('submitted_at'), 'seconds': (a['submitted_at'] - a['started_at']) if a.get('submitted_at') and a.get('started_at') else None}
    return out


async def b_students(ctx):
    """Phase 99 O (additive v1 feed): one record per pseudonym that has results. A deleted student's record leaves → its tombstone
    {id: <pseudonym>, gone: true} is the sign to forget that pseudonym; no further record carries it."""
    return {p: {'student': p} for p in sorted({pseudonym(a['user_id']) for a in await attempts_of(ctx)})}


async def b_pictures(ctx):
    return {sha_url.rsplit('/', 1)[-1][:-4]: {'url': sha_url} for sha_url in sorted(ctx['pics'])}


# the named feeds, in build order (later ones read what earlier ones found)
FEEDS = {'papers': b_papers, 'series': b_series, 'catalogue': b_catalogue, 'score650': b_score650, 'high-chance': b_high_chance,
         'chapter-wise': b_chapterwise, 'choice': b_choice, 'misfire': b_misfire, 'keys': b_keys, 'results': b_results, 'rank': b_rank,
         'matched': b_matched, 'matched-cards': b_matched_cards, 'pictures': b_pictures, 'students': b_students}


async def build():
    from .feed_core import ensure
    await ensure()   # the pseudonym salt is loaded
    from .yaad_sync import SITE_NAMES
    ctx = {'sets': {}, 'pics': set(), 'names': list(SITE_NAMES.get(EXAM, (EP.key(),)))}
    out = {}
    for name, fn in FEEDS.items():
        out[name] = await fn(ctx)
        if name == 'high-chance':
            ctx['hc'] = set(out[name])
        await asyncio.sleep(0)
    return out
