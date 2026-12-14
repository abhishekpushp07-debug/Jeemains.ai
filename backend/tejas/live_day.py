"""Phase 98 (NeetLive `live_day`, REQ-548–561): the owner's live-day control room in Super Admin.
- Live numbers (live_counters), students in a test now, queues, cache hits, alerts, incidents, checklists, the extend tool, the integrity check.
- Switches, all Off by default: naye start roko, PDF roko, share picture roko, analysis baad mein, board baad mein (and email alerts,
  pending). Each is audited and gives students calm words. With every switch Off no student answer changes.
- Students read only GET /api/live/status (the banner and which switches are on, the same for everyone, cached 5 s).
JeeLive (flag off): the switches always read Off and the doors of the control room answer 404."""
import time
from datetime import datetime
from typing import Literal
from zoneinfo import ZoneInfo
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import Field
from .auth import owner
from .db import db, sets, attempts, jobs, audit
from .canonical import database_now
from .exam_site import SITE
from .request_contracts import Payload
from . import live_counters as LC

router = APIRouter(prefix='/api', tags=['Live day'])
state = db.tejas_live_day
incidents = db.tejas_live_incidents
IST = ZoneInfo('Asia/Kolkata')
SWITCHES = ('starts', 'pdf', 'share', 'analysis', 'board', 'email')
NAMES = {'starts': 'Naye start roko', 'pdf': 'PDF roko', 'share': 'Share picture roko', 'analysis': 'Analysis baad mein',
         'board': 'Board baad mein', 'email': 'Email alerts'}
WORDS = {'starts': 'Naye test thodi der ke liye ruke hain. Jo test chal rahe hain, woh bilkul safe hain. Thodi der baad Start dabao.',
         'pdf': 'PDF thodi der baad milegi. Aapka score aur analysis safe hai.',
         'share': 'Share picture thodi der baad banegi. Aapka score safe hai.',
         'analysis': 'Analysis thodi der baad khulega. Aapka score bilkul safe hai.',
         'board': 'Leaderboard thodi der baad dikhega. Aapka score bilkul safe hai.'}
EMAIL_PENDING = 'Email alerts abhi pending hain: Emergent managed email is app mein abhi nahi hai. Alerts yahin app mein dikhte hain.'
TTL = 5.0
MAX_EXTEND = 240
_now = {'until': 0.0, 'doc': {}}
_dash = {}
CONTRACTS = {'live_day.student_status': ('public_live_day_status_same_for_everyone_no_personal_data', 'normal', 'read'),
             'live_day.dashboard': ('owner_only_live_day_numbers_no_personal_data', 'normal', 'read'),
             'live_day.flip': ('owner_only_live_day_switch', 'control', 'idempotent_set_audited'),
             'live_day.set_banner': ('owner_only_live_day_banner', 'control', 'idempotent_set_audited'),
             'live_day.all_clear': ('owner_only_live_day_all_switches_off_and_banner_cleared', 'control', 'idempotent_set_audited'),
             'live_day.add_incident': ('owner_only_live_day_incident_note', 'control', 'not_idempotent_audited'),
             'live_day.checklist': ('owner_only_live_day_checklist_read_only', 'control', 'read_only_run_audited'),
             'live_day.extend': ('owner_only_series_day_extension', 'control', 'extension_never_shortens_audited'),
             'live_day.integrity': ('owner_only_day_integrity_read_only', 'control', 'read_only_run_kept')}


class Flip(Payload):
    name: Literal['starts', 'pdf', 'share', 'analysis', 'board', 'email']
    on: bool


class Banner(Payload):
    text: str = Field(max_length=200)


class Note(Payload):
    note: str = Field(min_length=1, max_length=500)


DAY = r'^\d{4}-\d{2}-\d{2}$'


class Checklist(Payload):
    kind: Literal['pre', 'post']
    day: str = Field(pattern=DAY)


class Extend(Payload):
    day: str = Field(pattern=DAY)
    minutes: int = Field(ge=1, le=120)
    reason: str = Field(min_length=5, max_length=300)


class Day(Payload):
    day: str = Field(pattern=DAY)


MODELS = {'live_day.flip': Flip, 'live_day.set_banner': Banner, 'live_day.add_incident': Note, 'live_day.checklist': Checklist,
          'live_day.extend': Extend, 'live_day.integrity': Day}


def on():
    return bool(SITE.get('live_day'))


async def now_state():
    """The switches and banner, at most 5 s old on every process. Off site: always nothing."""
    if not on():
        return {}
    if _now['until'] > time.monotonic():
        return _now['doc']
    try:
        doc = await state.find_one({'_id': 'now'}, {'_id': 0}) or {}
    except Exception:  # noqa: BLE001  a database blip keeps the last known state
        doc = _now['doc']
    _now.update(until=time.monotonic() + TTL, doc=doc)
    return doc


async def paused(name):
    return bool((await now_state()).get(name))


async def refuse(name):
    """A student door under a switch: the calm words (429 with Retry-After, never an error page)."""
    if await paused(name):
        raise HTTPException(429, WORDS[name], headers={'Retry-After': '300'})


def gate():
    if not on():
        raise HTTPException(404, 'Not found.')


def clock(t):
    return datetime.fromtimestamp(t, IST).strftime('%d %b %H:%M') if t else '—'


async def note_incident(u, kind, text):
    await incidents.insert_one({'at': time.time(), 'by': u['id'], 'kind': kind, 'text': text[:500]})


@router.get('/live/status')
async def student_status(response: Response):
    d = await now_state()
    response.headers['Cache-Control'] = 'public, max-age=5'
    return {'banner': d.get('banner') or None, **{k: bool(d.get(k)) for k in ('starts', 'pdf', 'share', 'analysis', 'board')},
            'deadline_v': int(d.get('deadline_v') or 0)}   # bumped by every extension: an open player re-reads its own deadline (nothing personal here)


async def kept(key, seconds, make):
    hit = _dash.get(key)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    v = await make()
    _dash[key] = (time.monotonic() + seconds, v)
    return v


async def queues():
    out = {}
    for kind in ('grade', 'regrade'):
        out[kind] = {s: await jobs.count_documents({'kind': kind, 'status': s}) for s in ('queued', 'running')}
    return out


def alerts(nums, q, d):
    out = []
    if nums['errors'] >= 10:
        out.append({'level': 'high', 'text': f"Errors badh rahe hain: {nums['errors']} pichhle 5 minute mein."})
    if nums['slow'] >= 50:
        out.append({'level': 'medium', 'text': f"{nums['slow']} requests 1 second se dheemi (5 minute)."})
    waiting = q['grade']['queued'] + q['regrade']['queued']
    if waiting > 200:
        out.append({'level': 'medium', 'text': f'Grading queue lambi hai: {waiting} intezaar mein.'})
    for k in SWITCHES[:5]:
        if d.get(k):
            out.append({'level': 'info', 'text': f'{NAMES[k]} On hai.'})
    return out


@router.get('/admin/live-day')
async def dashboard(u=Depends(owner)):
    gate()
    from . import series_days as SD
    from .attempts import READY_SECONDS
    t = time.time()
    d = await state.find_one({'_id': 'now'}, {'_id': 0}) or {}
    from . import infra
    infra_alerts = infra.alerts(await infra.pieces()) if SITE.get('infra_card') else []
    nums = await kept('nums', 8, LC.read)
    in_test = await kept('in_test', 8, lambda: attempts.count_documents({'status': 'active', 'deadline': {'$gt': t}}))
    q = await kept('queues', 8, queues)
    q['pdf_in_flight'] = nums.pop('pdf_in_flight', 0)
    ext = [x async for x in state.find({'_id': {'$regex': '^ext:'}}, {'_id': 0}).sort('day', -1).limit(10)]
    runs = {x['_id']: {k: v for k, v in x.items() if k != '_id'} async for x in state.find({'_id': {'$in': ['pre', 'post', 'integrity']}})}
    log = [{k: v for k, v in x.items() if k != '_id'} async for x in incidents.find({}, {'_id': 0}).sort('at', -1).limit(50)]
    await SD.fresh()
    return {'at': t, 'in_test': in_test, 'numbers': nums, 'queues': q, 'switches': {k: bool(d.get(k)) for k in SWITCHES},
            'names': NAMES, 'banner': d.get('banner') or '', 'alerts': infra_alerts + alerts(nums, q, d), 'email': {'on': False, 'pending': EMAIL_PENDING},
            'late_start': {**SD.times(), 'ready_seconds': READY_SECONDS,
                           'words': f"Din {SD.times()['open_time']} par khulta hai, aakhri Start {SD.times()['last_start']} tak, band {SD.times()['close_time']}. "
                                    'Der se shuru karne wale ko utna hi time milta hai jitna band hone tak bacha hai (yeh niyam nahi badla).'},
            'backup': {'available': False, 'words': 'Platform se nahi milta'}, 'extensions': ext, 'runs': runs, 'incidents': log, 'poll_seconds': 10}


@router.put('/admin/live-day/switch')
async def flip(data: Flip, u=Depends(owner)):
    gate()
    if data.name == 'email' and data.on:
        raise HTTPException(409, EMAIL_PENDING)
    await state.update_one({'_id': 'now'}, {'$set': {data.name: data.on, 'updated_at': time.time(), 'updated_by': u['id']}}, upsert=True)
    _now['until'] = 0
    text = f"{NAMES[data.name]}: {'On' if data.on else 'Off'}"
    await audit(u['id'], 'Live day switch', data.name, text)
    await note_incident(u, 'switch', text)
    return {'message': text, 'name': data.name, 'on': data.on}


@router.post('/admin/live-day/all-clear')
async def all_clear(u=Depends(owner)):
    """"Sab theek": every live-day switch Off and the banner cleared in one audited step. Extensions stay as they are."""
    gate()
    d = await state.find_one({'_id': 'now'}, {'_id': 0}) or {}
    was = [NAMES[k] for k in SWITCHES if d.get(k)] + (['Banner'] if d.get('banner') else [])
    await state.update_one({'_id': 'now'}, {'$set': {**{k: False for k in SWITCHES}, 'banner': '', 'updated_at': time.time(), 'updated_by': u['id']}}, upsert=True)
    _now['until'] = 0
    text = 'Sab theek: sab switch Off, banner hataya' + (f" ({', '.join(was)} the)" if was else ' (pehle se sab Off tha)')
    await audit(u['id'], 'Live day all clear', 'all', text)
    await note_incident(u, 'all_clear', text)
    return {'message': 'Sab switch band, banner hata diya.', 'was': was}


@router.put('/admin/live-day/banner')
async def set_banner(data: Banner, u=Depends(owner)):
    gate()
    text = ' '.join(data.text.split())
    await state.update_one({'_id': 'now'}, {'$set': {'banner': text, 'updated_at': time.time(), 'updated_by': u['id']}}, upsert=True)
    _now['until'] = 0
    await audit(u['id'], 'Live day banner', 'banner', text or '(cleared)')
    await note_incident(u, 'banner', ('Banner: ' + text) if text else 'Banner hataya')
    return {'message': 'Banner laga diya.' if text else 'Banner hata diya.', 'banner': text}


@router.post('/admin/live-day/incident')
async def add_incident(data: Note, u=Depends(owner)):
    gate()
    await note_incident(u, 'note', data.note.strip())
    await audit(u['id'], 'Live day incident note', 'incident', data.note.strip())
    return {'message': 'Note jud gaya.'}


async def day_sets(day, full=False):
    from .series_const import ID
    proj = {'_id': 0} if full else {'_id': 0, 'questions': 0}
    return await sets.find({'series_id': ID, 'series_date': day}, proj).to_list(5)


def row(key, ok, why):
    return {'key': key, 'ok': bool(ok), 'why': why}


async def extension(day):
    return int(((await state.find_one({'_id': 'ext:' + day})) or {}).get('minutes') or 0)


async def pre_open(day, t):
    from . import series_days as SD
    from .live_series import set_window, window
    from .media import warm_set
    from .picture_proof import prove
    from tejas_storage import StorageError
    found = await day_sets(day, full=True)
    if not found:
        return [row('paper', False, 'Is din koi paper nahi laga.')]
    out, ext = [], await extension(day) * 60
    for s in found:
        name = s.get('display_title') or s.get('title') or s['id']
        w, want = set_window(s), window(day, SD.times())
        minutes = (s.get('rules') or {}).get('minutes') or 180
        bad = [k for k in ('opens_at',) if abs(w[k] - want[k]) > 1] + [k for k in ('last_start_at', 'closes_at') if abs(w[k] - want[k] - ext) > 1]
        if bad:
            out.append(row('times', False, f"{name}: samay series se alag hai ({', '.join(bad)}: {', '.join(clock(w[k]) for k in bad)})."))
        elif w['closes_at'] - w['last_start_at'] < minutes * 60:
            out.append(row('times', False, f"{name}: aakhri Start ke baad {minutes} minute nahi bachte."))
        else:
            out.append(row('times', True, f"{name}: khulta {clock(w['opens_at'])}, aakhri Start {clock(w['last_start_at'])}, band {clock(w['closes_at'])}."))
        try:
            proof = await prove(s)
            if proof is None or proof.get('ok'):
                out.append(row('pictures', True, f"{name}: saari pictures mil gayi" + (f" ({proof.get('proven')}/{proof.get('total')})." if proof else '.')))
            else:
                out.append(row('pictures', False, f"{name}: pictures poori nahi: {proof.get('reason') or 'kuch picture nahi mili'}."))
        except StorageError:
            out.append(row('pictures', False, f'{name}: storage se jawab nahi aaya, pictures jaanch nahi paaye.'))
        qids = [q['id'] for q in s.get('questions') or [] if q.get('id')]
        leak = await sets.find_one({'id': {'$ne': s['id']}, 'status': 'published', 'questions.id': {'$in': qids}, 'start_at': {'$lte': t}},
                                   {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1}) if qids else None
        early = s.get('status') == 'published' and (s.get('start_at') or 0) < w['opens_at'] - 60
        release = s.get('result_release_at')
        if leak:
            out.append(row('key', False, f"{name}: yahi sawaal '{leak.get('display_title') or leak.get('title')}' mein abhi khule hain, wahan key dikh sakti hai."))
        elif early:
            out.append(row('key', False, f"{name}: paper {clock(s.get('start_at'))} se khula hai, din ke samay se pehle."))
        elif release and release < w['closes_at']:
            out.append(row('key', False, f"{name}: result {clock(release)} par khulta hai, band hone se pehle."))
        else:
            out.append(row('key', True, f'{name}: key band hone tak chhupi hai.'))
        try:
            t0 = time.perf_counter()
            await warm_set(s)   # the Phase 93 warm-up
            out.append(row('packs', True, f'{name}: pack aur pictures garam ({round((time.perf_counter() - t0) * 1000)} ms).'))
        except Exception as exc:  # noqa: BLE001
            out.append(row('packs', False, f'{name}: pack garam nahi hua ({type(exc).__name__}).'))
    return out


async def post_close(day, t):
    from .live_series import set_window
    found = await day_sets(day)
    if not found:
        return [row('paper', False, 'Is din koi paper nahi laga.')], {}
    ids = [s['id'] for s in found]
    base = {'set_id': {'$in': ids}, 'mode': 'series_live'}
    started = await attempts.count_documents(base)
    submitted = await attempts.count_documents({**base, 'status': 'completed'})
    still = await attempts.count_documents({**base, 'status': 'active'})
    waiting = await attempts.count_documents({**base, 'status': 'completed', 'grading_status': {'$nin': ['ready', 'failed']}})
    queued = await jobs.count_documents({'kind': {'$in': ['grade', 'regrade']}, 'status': {'$in': ['queued', 'running']}})
    closes = max(set_window(s)['closes_at'] for s in found)
    release = min((s.get('result_release_at') or set_window(s)['closes_at']) for s in found)
    out = [row('submitted', still == 0, f'{submitted} submit / {started} shuru' + (f', {still} abhi khule hain.' if still else ', sab submit ho gaye.')),
           row('grading', waiting == 0 and queued == 0, 'Grading khaali hai.' if waiting == 0 and queued == 0 else f'Grading baaki: {waiting} attempts, queue mein {queued}.'),
           row('release', bool(release) and release >= closes, f'Result / rank {clock(release)} par khulega.' if release and release >= closes else 'Release ka samay set nahi hai.')]
    if t < closes:
        out.insert(0, row('closed', False, f'Din abhi band nahi hua ({clock(closes)} par band hoga).'))
    return out, {'started': started, 'submitted': submitted, 'open': still, 'grading_waiting': waiting, 'queue': queued}


@router.post('/admin/live-day/checklist')
async def checklist(data: Checklist, u=Depends(owner)):
    """Read-only checks of a series day; the run itself is kept and audited."""
    gate()
    t = await database_now()
    if data.kind == 'pre':
        rows, counts = await pre_open(data.day, t), {}
    else:
        rows, counts = await post_close(data.day, t)
    ok = all(r['ok'] for r in rows)
    doc = {'kind': data.kind, 'day': data.day, 'at': t, 'by': u['id'], 'ok': ok, 'rows': rows, 'counts': counts}
    await state.replace_one({'_id': data.kind}, doc, upsert=True)
    await audit(u['id'], 'Live day checklist', data.kind + ':' + data.day, ('pass' if ok else 'fail') + ' · ' + '; '.join(r['key'] + ('' if r['ok'] else ' FAIL') for r in rows))
    return doc


@router.post('/admin/live-day/extend')
async def extend(data: Extend, u=Depends(owner)):
    """One series day's last start and close move later by N minutes (never earlier). Its open attempts that the close was cutting get
    the same minutes (never more than their own paper time), and its results open N minutes later. Other days are untouched."""
    gate()
    from .live_series import set_window
    t = await database_now()
    found = await day_sets(data.day)
    if not found:
        raise HTTPException(404, 'Is din koi paper nahi laga.')
    done = await extension(data.day)
    if done + data.minutes > MAX_EXTEND:
        raise HTTPException(409, f'Ek din ko kul {MAX_EXTEND} minute tak hi badha sakte hain (abhi tak {done}).')
    add = data.minutes * 60
    moved = 0
    for s in found:
        w = set_window(s)
        if t >= w['archive_at']:
            raise HTTPException(409, 'Yeh din khatam ho chuka hai; ab badha nahi sakte.')
        old = w['closes_at']
        nw = {**w, 'last_start_at': w['last_start_at'] + add, 'closes_at': old + add}
        nw['archive_at'] = max(w['archive_at'], nw['closes_at'])
        await sets.update_one({'id': s['id']}, {'$set': {'series_window': nw, 'end_at': nw['closes_at']}, '$inc': {'revision': 1}})
        live = {'set_id': s['id'], 'mode': 'series_live'}
        r = await attempts.update_many({**live, 'status': 'active', 'deadline': {'$gte': old - 1}}, [{'$set': {'deadline': {'$min': [
            {'$add': ['$deadline', add]}, {'$add': [{'$ifNull': ['$ready_until', '$started_at']}, {'$multiply': ['$rules.minutes', 60]}]}]}}}])
        moved += r.modified_count
        await attempts.update_many({**live, 'competition_end': old}, {'$set': {'competition_end': nw['closes_at']}})
    total = done + data.minutes
    await state.update_one({'_id': 'now'}, {'$inc': {'deadline_v': 1}}, upsert=True)
    _now['until'] = 0
    await state.update_one({'_id': 'ext:' + data.day}, {'$set': {'day': data.day, 'minutes': total, 'updated_at': t},
                                                        '$push': {'log': {'at': t, 'by': u['id'], 'minutes': data.minutes, 'reason': data.reason}}}, upsert=True)
    text = f'{data.day}: +{data.minutes} minute (kul {total}) · {data.reason}'
    await audit(u['id'], 'Live day window extended', data.day, text)
    await note_incident(u, 'extend', 'Samay badhaya ' + text)
    return {'message': f'{data.day} ka samay {data.minutes} minute badh gaya.', 'day': data.day, 'minutes': total, 'attempts_given_time': moved}


def _filled(expr, key):
    return {'$map': {'input': {'$filter': {'input': expr, 'cond': {'$and': [{'$ne': ['$$this.' + key, '']}, {'$ne': [{'$ifNull': ['$$this.' + key, None]}, None]}]}}},
                     'as': 'x', 'in': {'q': '$$x.q', 'v': '$$x.' + key}}}


async def day_integrity(day, t):
    """Read-only: attempts vs answers vs results of one series day's papers. Each mismatch once, by kind (at most 200 listed)."""
    ids = [s['id'] for s in await day_sets(day)]
    scope = {'set_id': {'$in': ids}}
    from .integrity import absent, differs
    scored = {**scope, 'status': 'completed', 'grading_status': 'ready'}
    answers = [{'$match': scored},
               {'$project': {'id': 1, 'a': _filled({'$map': {'input': {'$objectToArray': {'$ifNull': ['$answers', {}]}}, 'as': 'x',
                                                             'in': {'q': '$$x.k', 'v': '$$x.v.normalized_value'}}}, 'v')}},
               {'$lookup': {'from': 'tejas_ledgers', 'localField': 'id', 'foreignField': 'id', 'as': 'l', 'pipeline': [
                   {'$project': {'_id': 0, 'r': _filled({'$map': {'input': '$rows', 'as': 'x', 'in': {'q': '$$x.id', 'v': '$$x.normalized_response'}}}, 'v')}}]}},
               {'$unwind': '$l'}, {'$match': {'$expr': {'$not': [{'$setEquals': ['$a', '$l.r']}]}}}]
    checks = [('no_result', 'Score dikh raha hai par uska record nahi', [{'$match': scored}] + absent('tejas_ledgers', 'id', 'id')),
              ('score_differs', 'Dikhaya score record se alag', [{'$match': scored}] + differs('id', '$summary.score_exact')),
              ('answers_differ', 'Answers aur result alag', answers),
              ('open_after_time', 'Time khatam, phir bhi khula', [{'$match': {**scope, 'status': 'active', 'deadline': {'$gt': 0, '$lte': t}}}]),
              ('waiting', '10 minute se zyada score ka intezaar', [{'$match': {**scope, 'status': 'completed', 'grading_status': {'$nin': ['ready', 'failed']},
                                                                               'submitted_at': {'$lt': t - 600}}}])]
    found, checked = [], await attempts.count_documents(scope) if ids else 0
    for key, label, pipe in checks if ids else []:
        async for d in attempts.aggregate(pipe + [{'$project': {'_id': 0, 'id': 1}}, {'$limit': 200}], allowDiskUse=True, maxTimeMS=120000):
            found.append({'kind': key, 'label': label, 'attempt_id': d['id']})
    return {'day': day, 'at': t, 'papers': len(ids), 'checked': checked, 'mismatches': found[:200], 'count': len(found)}


@router.post('/admin/live-day/integrity')
async def integrity(data: Day, u=Depends(owner)):
    """Reads only; the report is kept for the dashboard (no attempt, answer or result is changed)."""
    gate()
    rep = await day_integrity(data.day, await database_now())
    await state.replace_one({'_id': 'integrity'}, {**rep, 'by': u['id']}, upsert=True)
    await audit(u['id'], 'Live day integrity check', data.day, f"{rep['count']} mismatch / {rep['checked']} attempts")
    return rep
