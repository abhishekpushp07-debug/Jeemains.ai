"""Matched › Abhyaas (plan 1C.4–1C.5): the owner picks one already-published JEE Main shift and it is matched against Yaad as if it were
held today. Every Yaad card holding any of that paper's own questions is left out, so book copies of the same question do not count. The
same engine and the same 38–51 and five checks as a real shift, kept apart: its own collections, no Publish, never in the students' Matched
list or the app. One run at a time; its AI calls are shown before it starts and counted as it goes (inside Yaad's daily limit, AITS first).
A run is hidden or brought back, never deleted."""
import logging
import uuid
from datetime import datetime

from pymongo.errors import DuplicateKeyError

from . import astra
from . import bank_match as BM
from . import bank_view as BV
from . import matched_ai as A
from . import matched_store as S
from . import yaad_cards as Y
from . import yaad_read as YR
from . import yaad_sync as YS
from .db import db, now

log = logging.getLogger(__name__)
runs, reals, pairs = db.tejas_abhyaas_runs, db.tejas_abhyaas_reals, db.tejas_abhyaas_pairs
claim = db.tejas_yaad_settings   # {'_id': 'abhyaas', 'active': the running run's id or None}
KINDS = ('pyq', 'shift')
OPEN = ('reading', 'queued', 'listed', 'shortlisted')
_state = {'running': False}


async def shifts():
    """The published JEE Main shifts the owner can pick (never a TEST one)."""
    out = []
    async for s in db.tejas_sets.find({'exam': 'JEE Main', 'status': 'published', 'archived': {'$ne': True}, 'test_kind': {'$in': list(KINDS)}},
                                      {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'questions.id': 1}).sort('published_at', -1):
        title = s.get('display_title') or s.get('title') or ''
        if not YS.hidden(title):
            out.append({'set_id': s['id'], 'title': title, 'questions': len(s.get('questions') or [])})
    return out


async def _paper(set_id):
    s = await db.tejas_sets.find_one({'id': set_id, 'exam': 'JEE Main', 'status': 'published', 'archived': {'$ne': True}, 'test_kind': {'$in': list(KINDS)}},
                                     {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'questions.id': 1, 'questions.number': 1, 'questions.subject': 1,
                                      'questions.type': 1, 'questions.disposition': 1})
    title = (s or {}).get('display_title') or (s or {}).get('title') or ''
    if not s or YS.hidden(title):
        raise LookupError('Yeh shift nahi mili (sirf published JEE Main shift).')
    qs = [x for x in s.get('questions') or [] if x.get('subject') in Y.SUBJECTS and x.get('type') and x.get('disposition') != 'dropped']
    own = {}
    async for c in BM.cards.find({'locations.set_id': set_id, 'gone': {'$ne': True}}, {'locations': 1, 'read.state': 1, 'pictures': 1, 'figure.text': 1}):
        for loc in c.get('locations') or []:
            if loc.get('set_id') == set_id:
                own[loc.get('question_id')] = c
    return title, qs, own


async def plan(set_id):
    """What a run of this shift will need, before it starts (no AI): its own cards still to read (pictures too), then per question one
    shortlist and one to three deep checks of two AIs."""
    title, qs, own = await _paper(set_id)
    mine = [own[x['id']] for x in qs if x['id'] in own]
    reads = sum(1 for c in mine if c['read'].get('state') == 'unread')
    reads += sum(1 for c in mine if c['read'].get('state') == 'unread' and c.get('pictures') and not c.get('figure'))
    n = len(mine)
    return {'set_id': set_id, 'title': title, 'questions': len(qs), 'ready': n, 'left_out': len({c['_id'] for c in mine}), 'reads': reads,
            'low': reads + 3 * n, 'high': reads + 7 * n}


def paper_of(run):
    return {'_id': run['_id'], 'set_id': run['set_id'], 'title': run['title'], 'date': run['date'], 'origin': 'nta', 'questions': run['plan']['questions']}


async def pool(subject, paper):
    """Every card of the subject a student could see before today, except any card holding one of the shift's own questions."""
    start, out = BM.shift_start(paper), []
    async for c in BM.cards.find({'subject': subject, 'gone': {'$ne': True}, 'locations.set_id': {'$ne': paper['set_id']}},
                                 {'words': 1, 'numbers': 1, 'answer': 1, 'read': 1, 'locations': 1, 'text': 1, 'figure.text': 1, 'type': 1}):
        if BM.eligible(c, paper, start):
            out.append(c)
    return out


def box():
    """This run's collections, looked up at call time (never held from import)."""
    return BM.Box(reals, pairs, pool)


async def start(set_id, actor):
    """(run id, True) for a new run, or (the running one's id, False): a second press while a run goes does nothing."""
    p = await plan(set_id)
    if not p['questions'] or p['ready'] < p['questions']:
        raise ValueError(f"Yaad mein is shift ke {p['questions'] - p['ready']} sawaal abhi nahi hain. Pehle Yaad mein \"Taaza karo\" dabaiye.")
    try:
        await claim.update_one({'_id': 'abhyaas'}, {'$setOnInsert': {'active': None}}, upsert=True)
    except DuplicateKeyError:
        pass
    rid = 'A' + uuid.uuid4().hex[:16]
    if not await claim.find_one_and_update({'_id': 'abhyaas', 'active': None}, {'$set': {'active': rid, 'at': now()}}):
        return ((await claim.find_one({'_id': 'abhyaas'})) or {}).get('active'), False
    try:
        await _begin(rid, set_id, actor, p)
    except Exception as e:
        await end(rid, 'failed')   # a start that broke half-way frees the one-run lock (plan 1E.2 review)
        await note(rid, 'Shuru nahi ho paya.')
        if isinstance(e, KeyError):
            raise ValueError('Yeh Abhyaas shuru nahi ho paya: shift ka ek sawaal Yaad mein nahi mila. Yaad mein "Taaza karo" dabakar dobara koshish kariye.') from None
        raise
    kick()
    return rid, True


async def _begin(rid, set_id, actor, p):
    title, qs, own = await _paper(set_id)
    t = now()
    await runs.insert_one({'_id': rid, 'set_id': set_id, 'title': title, 'date': datetime.fromtimestamp(t, BM.IST).date().isoformat(), 'status': 'running',
                           'started_at': t, 'by': actor, 'plan': p, 'calls': 0, 'hidden': False, 'note': ''})
    rows = []
    for x in qs:
        c = own[x['id']]
        st = c['read'].get('state')
        rows.append({'_id': f"{rid}:{x['id']}", 'run': rid, 'paper': rid, 'qid': x['id'], 'number': x.get('number'), 'subject': x['subject'],
                     'format': 'numerical' if x.get('type') == 'integer' else 'mcq', 'card': c['_id'], 'seen': [], 'tries': 0, 'created_at': t,
                     'stage': 'queued' if st == 'done' else 'failed' if st == 'failed' else 'reading'})
    await reals.insert_many(rows)


async def real(b):
    """The engine's real question, from the shift question's own Yaad reading."""
    c = await BM.cards.find_one({'_id': b['card']}, {'answer': 1, 'words': 1, 'read': 1})
    f, read = await BM.full(b['card']), c.get('read') or {}
    key = (c.get('answer') or [''])[0]
    return {'_id': b['_id'], 'subject': b['subject'], 'number': b['number'], 'format': b['format'], 'key': key,
            'read': {'stem': f['stem'], 'options': f['options'], 'visual': f['visual'], 'fingerprint': read.get('fingerprint'), 'paths': read.get('paths') or [],
                     'alt_families': read.get('alt_families') or [], 'words': sorted(set(read.get('words') or []) | set(c.get('words') or [])),
                     'solution': {'answer': key, 'text': f['solution']}}}


async def one(b, paper, alias):
    if b['stage'] == 'reading':
        c = await BM.cards.find_one({'_id': b['card']})
        if (c.get('read') or {}).get('state') == 'unread':
            await YR.read_card(c, alias)
            c = await BM.cards.find_one({'_id': b['card']}, {'read.state': 1})
        st = (c.get('read') or {}).get('state')
        if st != 'unread':   # one bad reply leaves it unread for its second try
            await BM.step(b, 'queued' if st == 'done' else 'failed', {}, box())
        return
    r = await real(b)
    try:
        if b['stage'] == 'queued':
            await BM.listed(b, r, paper, box())
        elif b['stage'] == 'listed':
            await BM.shortlist(b, r, box())
        else:
            await BM.deep(b, r, paper, box())
    except (ValueError, KeyError, TypeError, AttributeError):
        tries = b.get('tries', 0) + 1
        await reals.update_one({'_id': b['_id'], 'stage': b['stage']}, {'$set': {'tries': tries, 'updated_at': now(),
                                                                                  **({'stage': 'failed', 'failed_stage': b['stage']} if tries >= 2 else {})}})
    except astra.AstraUnavailable as e:
        if A.BAD_REPLY not in str(e):
            raise
        await reals.update_one({'_id': b['_id']}, {'$set': {'stage': 'failed', 'failed_stage': b['stage'], 'updated_at': now()}})


async def note(rid, text):
    await runs.update_one({'_id': rid}, {'$set': {'note': text[:400], 'note_at': now()}})


async def end(rid, status):
    t = now()
    r = await runs.find_one_and_update({'_id': rid, 'status': 'running'}, {'$set': {'status': status, 'finished_at': t}})
    if r:
        await runs.update_one({'_id': rid}, {'$set': {'seconds': round(t - r['started_at'])}})
    await claim.update_one({'_id': 'abhyaas', 'active': rid}, {'$set': {'active': None}})
    return bool(r)


async def drain():
    """The run's one worker (its own lease): the shift's own cards still unread are read, then each question goes through the engine.
    Stops on Yaad's limit, AITS first or a provider problem with the reason on the run; the 15-minute upkeep carries it on."""
    if _state['running']:
        return
    _state['running'] = True
    token = mark = rid = None
    try:
        token = await S.take('abhyaas', 180)
        rid = ((await claim.find_one({'_id': 'abhyaas'})) or {}).get('active') if token else None
        run = await runs.find_one({'_id': rid, 'status': 'running'}) if rid else None
        if not run:
            return
        mark = YR.RUN.set(rid)
        alias, paper = await S.aliases(), paper_of(run)
        await note(rid, '')
        while (await runs.find_one({'_id': rid}, {'status': 1}) or {}).get('status') == 'running':
            b = await reals.find_one({'run': rid, 'stage': {'$in': list(OPEN)}}, sort=[('number', 1)])
            if not b:
                await end(rid, 'done')
                break
            await one(b, paper, alias)
            await S.renew('abhyaas', token, 180)
    except A.Paused as e:
        await note(rid, str(e))
    except astra.AstraUnavailable as e:
        await note(rid, 'AI ruk gaya: ' + str(e))
    except Exception:
        log.exception('abhyaas')
        await note(rid, 'AI ruk gaya (andar ki gadbad). Agli 15-minute jaanch dobara koshish karegi.')
    finally:
        if mark:
            YR.RUN.reset(mark)
        if token:
            await S.release('abhyaas', token)
        _state['running'] = False
    if rid:
        try:
            nxt = ((await claim.find_one({'_id': 'abhyaas'})) or {}).get('active')
            if nxt and nxt != rid:
                kick()   # a run started while this one finished its last question (after "Roko") goes now, not at the next upkeep
        except Exception:  # noqa: BLE001
            log.exception('abhyaas: next run')


def kick():
    try:
        if not _state['running']:
            S.spawn(drain())
    except RuntimeError:
        pass


async def resume():
    """The 15-minute upkeep: a run left standing (a restart, Yaad's limit, AITS first) carries on. Never raises."""
    try:
        rid = ((await claim.find_one({'_id': 'abhyaas'})) or {}).get('active')
        lock = await S.col('locks').find_one({'_id': 'abhyaas'}, {'until': 1}) or {}
        if not rid or _state['running'] or lock.get('until', 0) > now():
            return False
        kick()
        return True
    except Exception:  # noqa: BLE001
        log.exception('abhyaas: resume')
        return False


RUN_FIELDS = ('set_id', 'title', 'date', 'status', 'started_at', 'finished_at', 'seconds', 'calls', 'plan', 'hidden', 'note')


def summary(r):
    return {'id': r['_id'], **{k: r.get(k) for k in RUN_FIELDS}}


async def listing():
    return [summary(r) async for r in runs.find({}).sort('started_at', -1).limit(200)]


async def view(rid):
    """One run as the owner sees it: the same nearest matches, 38–51 choice and five checks as a real shift, plus time and AI calls."""
    run = await runs.find_one({'_id': rid})
    if not run:
        raise LookupError('Yeh Abhyaas nahi mila.')
    bs = {b['_id']: b async for b in reals.find({'run': rid})}
    cs = {c['_id']: c async for c in BM.cards.find({'_id': {'$in': [b['card'] for b in bs.values()]}}, {'read.state': 1, 'read.paths': 1, 'read.fingerprint.F3': 1,
                                                                                                         'read.fingerprint.F10': 1})}
    rs = []
    for b in sorted(bs.values(), key=lambda x: x.get('number') or 0):
        read = (cs.get(b['card']) or {}).get('read') or {}
        rs.append({'_id': b['_id'], 'number': b.get('number'), 'subject': b['subject'], 'format': b['format'], 'qid': b['qid'],
                   'read': read if read.get('state') == 'done' else {}})
    ps = {}
    async for p in pairs.find({'paper': rid}):
        ps.setdefault(p['real'], []).append(p)
    out = await BV.build(paper_of(run), rs, {k: v for k, v in bs.items() if v['stage'] != 'reading'}, ps, set())
    return {**out, **summary(run), 'run': rid, 'failed': sum(1 for b in bs.values() if b['stage'] == 'failed')}


async def hide(rid, hidden):
    r = await runs.find_one({'_id': rid}, {'status': 1})
    if not r:
        raise LookupError('Yeh Abhyaas nahi mila.')
    if hidden and r['status'] == 'running':
        raise ValueError('Chalta hua Abhyaas chhupaya nahi ja sakta. Pehle "Roko" dabaiye.')
    await runs.update_one({'_id': rid}, {'$set': {'hidden': hidden, 'hidden_at': now()}})
