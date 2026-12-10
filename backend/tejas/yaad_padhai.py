"""Matched engine, pocket 4: the database's AI reading (money, only when the owner presses). First a mixed sample of 100 cards, then the
whole: each card still missing a field is read once by the website's Astra model (pictures sent as pictures) and fills only its empty
fields (owner edit > owner sheet > reading). Guards: a price and time worked out before it starts, a stop at 1.5 times that price, a stop
after 3 useless replies in a row, no call for a card whose picture cannot come, Yaad's own daily limit inside Matched's, AITS Matched first,
the owner's "Roko". Each run reads only the cards there were when it was pressed: a card that comes later waits for the owner's next press.
A card put aside (failed twice, or its picture missing) can be sent again alone or all together."""
import asyncio
import hashlib
import json
import logging
import time
from collections import deque
from datetime import UTC, date, datetime
from functools import partial
from zoneinfo import ZoneInfo

from . import astra
from . import exam_pack as EP
from . import matched_ai as A
from . import matched_store as S
from . import yaad_cards as Y
from . import yaad_fill as YF
from . import yaad_read as YR
from . import yaad_sync as YS
from .db import attempts, db, now, sets, uid

cards = db.tejas_yaad_cards
runs = db.tejas_yaad_runs
log = logging.getLogger(__name__)
LOCK, LEASE = 'yaad_padhai', 180
VERSION = 'yaad-db-v1'
SAMPLE = 100
STREAK = 3
CAP = 1.5
PREFLIGHT = {'cost': 0.12, 'seconds': 20}   # one real picture question read on 8 Dec 2026 (one question: an estimate, not a measure)
NEED_OK = 10
TODO = {'gone': {'$ne': True}, 'card.state': 'needs_ai', 'ai_read': {'$exists': False}}
TARGET = date(2026, 12, 20)   # a paced run reads each day the share that finishes by this day (after it: as fast as the daily limit lets)
BUSY = 20                     # students writing the day's AITS at once that pause every reading (their test first)
IST = ZoneInfo('Asia/Kolkata')
CARE = """CARE This is a second, careful reading. Look at every printed figure and every option before you answer. Take the chapter family,
topic and subtopic family exactly as the list writes them. Fill every one of F1 to F10 and all six ratings; never leave one empty."""
READ = f"""ROLE You read one JEE Main practice question from the website's own database and fill its card, so it can later be compared with
real JEE Main questions.
INPUT subject; answer format; the question as images and/or text; its options; its key; the chapter families of the subject with their
topics and subtopic families (one per line: family | topic | subtopic family).
DO 1. If images are given, copy the stem and the options exactly (mathematics in LaTeX); with no images leave stem and options empty.
2. If a figure, graph, circuit, structure or table is printed, describe in words what it shows, with every label and value.
3. Paths: the primary chapter family, topic and subtopic family from the list; a second path only if that chapter is really needed. If no
listed topic or subtopic fits, write a new name and set is_new to true. 4. Two alternative chapter families another tagger might use.
5. Fingerprint F1 to F10 by the rules below. 6. Rate six parts of the work, each a whole number 0 to 100: concept_depth (how deep the idea
is), reasoning_load (how many linked reasoning steps), execution_load (how much calculation or algebra), recall_demand (how much must be
remembered), interpretation (how much reading of the words, figure or data it takes to set up), trap_risk (how likely a prepared student
slips). 7. key_agrees: does the key fit the question? 8. If the question is incomplete or unreadable, say so under problems.
OUTPUT JSON {{"stem": "", "options": [], "visual": {{"type": "None|Graph|Circuit|Diagram|Structure|Reaction scheme|Table", "description": ""}},
"paths": [{{"family": "", "topic": "", "subtopic_family": "", "is_new": false}}], "alt_families": [],
"fingerprint": {{"F1": "", "F2": "", "F3": "", "F4": "", "F5": "", "F6": "", "F7": "", "F8": "", "F9": "", "F10": ""}},
"ratings": {{"concept_depth": 0, "reasoning_load": 0, "execution_load": 0, "recall_demand": 0, "interpretation": 0, "trap_risk": 0}},
"key_agrees": true, "problems": []}}
{A.FINGERPRINT}
{A.RULES}"""


class Stop(RuntimeError):
    """The run stops here with this reason (a guard, the owner, the limit); what was read is kept. code: owner, cap or streak."""

    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


SPENT = [0.0]   # dollars of every call this reader made (a failed reply's money too); one run at a time


def call_db(system, text, images):
    """One Astra call (blocking) with its own money count; tests put a script in its place (YR.CALLS['db'])."""
    costs = []
    try:
        return astra._call(system, text, list(images), None, 6000, 120, costs=costs)
    finally:
        spent = sum(c for c in costs if isinstance(c, (int, float)))
        SPENT[0] += spent
        A._state['cost'] += spent


async def ask(text, images, care=False):
    await YR.gate()
    await A._reserve()
    f = YR.CALLS.get('db') or call_db
    system = READ + '\n' + CARE if care else READ
    value, meta = await asyncio.get_running_loop().run_in_executor(A._POOL, partial(f, system, text, list(images)))
    await YR.count('db', len(system) + len(text) + len(json.dumps(value, default=str)))
    if not isinstance(value, dict):
        raise TypeError('reply')
    return value, meta or {}


# ---------- what a run reads ----------

def _h(x):
    return hashlib.sha256(x.encode()).hexdigest()


async def control():
    """The owner's "Padhai" switch (Off until he turns it On: nothing is read while Off) and the types he does not want read."""
    st = await db.tejas_yaad_settings.find_one({'_id': 'auto'}, {'on': 1, 'skip': 1}) or {}
    return bool(st.get('on')), [s for s in st.get('skip') or [] if s in Y.SECTIONS]


def todo_of(skip):
    """Cards still to read in the wanted types (a card in two types is read when either is wanted)."""
    return {**TODO, 'sections': {'$elemMatch': {'$nin': list(skip)}}} if skip else TODO


async def types(on, skip, rate):
    """Each type with its cards still to read and their price, for the owner's toggles."""
    left = {x['_id']: x['n'] async for x in cards.aggregate([{'$match': TODO}, {'$unwind': '$sections'}, {'$group': {'_id': '$sections', 'n': {'$sum': 1}}}])}
    rows = [{'name': s, 'read': s not in skip, 'left': left.get(s, 0), 'cost': round(left.get(s, 0) * rate['cost'], 2)} for s in Y.SECTIONS]
    n = await cards.count_documents(todo_of(skip))
    return {'on': on, 'types': rows, 'left': n, 'cost': round(n * rate['cost'], 2)}


async def sample_ids(n=None, skip=()):
    """A mixed sample: round the groups (first section x subject x picture or not), each group in a fixed shuffled order."""
    n, groups = n or SAMPLE, {}
    async for c in cards.find(todo_of(skip), {'sections': 1, 'subject': 1, 'pictures': 1}):
        groups.setdefault(((c.get('sections') or ['-'])[0], c.get('subject') or '', bool(c.get('pictures'))), []).append(c['_id'])
    for v in groups.values():
        v.sort(key=_h)
    out, keys = [], sorted(groups)
    while len(out) < n and any(groups.values()):
        for k in keys:
            if groups[k] and len(out) < n:
                out.append(groups[k].pop(0))
    return out


async def rates():
    """Price and seconds a card: measured on finished reads once there are 5, else the one-question estimate."""
    t = {'cost': 0.0, 'seconds': 0, 'read': 0}
    async for r in runs.aggregate([{'$group': {'_id': None, 'cost': {'$sum': '$cost'}, 'seconds': {'$sum': '$seconds'}, 'read': {'$sum': '$read'}}}]):
        t.update({k: r[k] for k in t})
    if t['read'] >= 5:
        return {'cost': round(t['cost'] / t['read'], 4), 'seconds': round(t['seconds'] / t['read'], 1), 'from': 'measured', 'read': t['read']}
    return {**PREFLIGHT, 'from': 'preflight', 'read': t['read']}


def estimate(n, rate, a_day, x=CAP):
    days = -(-n // a_day) if n else 0
    return {'cards': n, 'cost': round(n * rate['cost'], 2), 'cap': round(n * rate['cost'] * x, 2), 'minutes': round(n * rate['seconds'] / 60), 'days': days,
            'from': rate['from']}


_seen = {'at': -1e9, 'n': 0}


async def aits_writing():
    """Students in the middle of today's AITS paper right now (looked at once a minute; started in the last 4 hours, not yet submitted)."""
    if time.monotonic() - _seen['at'] < 60:
        return _seen['n']
    day = datetime.now(IST).date().isoformat()
    ids = [s['id'] async for s in sets.find({'series_date': day, 'series_id': {'$exists': True}}, {'id': 1})]
    n = await attempts.count_documents({'set_id': {'$in': ids}, 'status': 'active', 'started_at': {'$gt': now() - 4 * 3600}}) if ids else 0
    _seen.update(at=time.monotonic(), n=n)
    return n


async def share_today():
    """(read today, today's share): the share is what is left, spread evenly over the days to TARGET (UTC days, like the daily limit)."""
    done = int((await YR.today()).get('db') or 0)
    days = max(1, (TARGET - datetime.now(UTC).date()).days + 1)
    return done, -(-(await cards.count_documents(todo_of((await control())[1])) + done) // days)


async def _may_read(r):
    """Before each card: students writing the AITS go first (every run); a paced run stops for the day once its share is read."""
    if (n := await aits_writing()) >= BUSY:
        raise A.Paused(f'AITS abhi {n} students de rahe hain: unka test pehle. Bheed kam hote hi padhai apne aap aage chalegi.')
    if r.get('pace'):
        done, share = await share_today()
        if done >= share:
            raise A.Paused(f'Aaj ka hissa ({share} card) poora: {TARGET:%d %b} tak ki raftaar se. Kal apne aap aage chalegi.')


# ---------- one card ----------

async def read_one(c, pack, alias, care=False):
    """Reads one card. Returns 'done', 'held' (no call: its picture cannot come) or raises (a useless reply: ValueError/TypeError/KeyError)."""
    q = await YR.home_question(c)
    images = await A._images(q) if q else []
    if (c.get('pictures') or (q or {}).get('render_mode') == 'source') and not images:
        await cards.update_one({'_id': c['_id']}, {'$set': {'ai_read': {'state': 'held', 'why': 'picture', 'at': now(), 'version': VERSION}}})
        return 'held'
    lines, _ = await A._topics(c['subject'])
    text = json.dumps({'subject': c['subject'], 'answer_format': 'NUM' if c.get('type') == 'integer' else 'MCQ', 'question_text': A._text(c.get('text'), 6000),
                       'options': c.get('options') or [], 'key': c.get('answer'), 'families': lines}, ensure_ascii=False)
    value, meta = await ask(text, images, care)
    fp = A.fingerprint(value.get('fingerprint'))
    paths = A._paths(value, c['subject'], alias)
    rated = value.get('ratings') if isinstance(value.get('ratings'), dict) else {}
    scores = {k: v for k in pack.inputs if (v := pack.score(rated.get(k))) is not None}
    vis = value.get('visual') if isinstance(value.get('visual'), dict) else {}
    stem = A._text(value.get('stem'), 6000) if images else ''
    opts = [A._text(o, 800) for o in (value.get('options') or [])[:4]] if images else []
    t, model = now(), meta.get('model')
    fields = {'tags': fp, 'path': {'chapter': paths[0]['family'], 'topic': paths[0]['topic'], 'subtopic': paths[0]['subtopic_family']}, 'scores': scores}
    change = {'ai_read': {'state': 'done', 'at': t, 'version': VERSION, 'model': model,
                          'key_agrees': value.get('key_agrees') if isinstance(value.get('key_agrees'), bool) else None,
                          'problems': [A._text(p, 300) for p in (value.get('problems') or [])[:6]]},
              'ai_fields': fields, **({'figure': {'text': stem, 'figure': A._text(vis.get('description'), 3000), 'options': opts}} if stem else {})}
    if (c.get('read') or {}).get('state') in (None, 'unread', 'failed'):
        change['read'] = {'state': 'done', 'by': 'db', 'fingerprint': fp, 'words': A.fp_words(fp), 'paths': paths, 'visual': vis,
                          'alt_families': [S.family_of(alias, c['subject'], A._text(x, 200)) for x in (value.get('alt_families') or [])[:2] if A._text(x)],
                          'key_agrees': change['ai_read']['key_agrees'], 'problems': change['ai_read']['problems'], 'at': t, 'version': VERSION, 'model': model}
    await cards.update_one({'_id': c['_id']}, {'$set': change})
    return 'done'


async def _missed(c, e):
    tries = (c.get('ai_try') or 0) + 1
    why = A._why(e)
    await cards.update_one({'_id': c['_id']}, {'$set': {'ai_try': tries, **({'ai_read': {'state': 'failed', 'why': why, 'at': now(), 'version': VERSION}}
                                                                          if tries >= 2 else {})}})
    return tries < 2


# ---------- a run ----------

def _view(r):
    return {k: v for k, v in (r or {}).items() if k not in ('ids', 'token')}


async def view():
    r = await runs.find_one({}, sort=[('started_at', -1)])
    lock = await S.col('locks').find_one({'_id': LOCK}) or {}
    if r and r.get('state') == 'running' and lock.get('until', 0) <= now():
        r.update(state='stopped', note=r.get('note') or 'Server beech mein ruka. "Aage chalao" dabaiye: jo padh liye, woh dobara nahi padhe jayenge.')
    sample = await runs.find_one({'kind': 'sample'}, {'ids': 1, 'state': 1, 'read': 1}, sort=[('started_at', -1)])
    sample_ids_ = (sample or {}).get('ids') or []
    rev = {x['_id']: x['n'] async for x in cards.aggregate([{'$match': {'_id': {'$in': sample_ids_}, 'review': {'$exists': True}}},
                                                           {'$group': {'_id': '$review.ok', 'n': {'$sum': 1}}}])}
    on, skip = await control()
    todo = await cards.count_documents(todo_of(skip))
    held = {str(x['_id']): x['n'] async for x in cards.aggregate([{'$match': {'gone': {'$ne': True}, 'ai_read.state': {'$in': ['failed', 'held']}}},
                                                                 {'$group': {'_id': '$ai_read.state', 'n': {'$sum': 1}}}])}
    rate, a_day, day = await rates(), await YS.a_day(), await YR.today()
    ok = rev.get(True, 0)
    can = {'sample': todo > 0, 'full': bool(sample) and sample.get('state') == 'done' and ok >= NEED_OK and todo > 0}
    why = '' if can['full'] else ('Pehle 100 ka namoona padhiye.' if not sample else 'Namoona abhi poora nahi.' if sample.get('state') != 'done'
                                  else f'Namoone ke kam se kam {NEED_OK} card "Theek" kijiye (abhi {ok}).' if ok < NEED_OK else 'Padhne ko kuch baaki nahi.')
    return {'run': _view(r) if r else None, 'busy': lock.get('until', 0) > now(), 'todo': todo, 'failed': held.get('failed', 0), 'held': held.get('held', 0),
            'sample': {'id': (sample or {}).get('_id'), 'state': (sample or {}).get('state'), 'cards': len(sample_ids_), 'ok': ok, 'bad': rev.get(False, 0)},
            'rate': rate, 'a_day': a_day, 'today': {k: day.get(k, 0) for k in ('calls', 'db', 'taken')}, 'can': can, 'why_not_full': why, 'need_ok': NEED_OK,
            'estimate': {'sample': estimate(min(SAMPLE, todo), rate, a_day), 'full': estimate(todo, rate, a_day)}, 'model': astra.MODEL,
            'control': await types(on, skip, rate)}


async def start(kind, actor, ids=None, auto=None):
    """kind: 'sample' (100 mixed), 'full' (every card still to read, after an approved sample), 'retry' (cards put aside: given ones or all),
    'resume' (the last stopped run, its own cards only), 'some' (the given cards still to read, e.g. one upload's, after an approved sample).
    auto (the no-hands reading, yaad_auto): {'cap_x', 'pace', 'care'}; its 'full' needs its own machine check passed instead of 10 "Theek"."""
    v = await view()
    on, skip = v['control']['on'], [t['name'] for t in v['control']['types'] if not t['read']]
    if not on:
        raise S.StateError('Padhai band hai. Upar "Padhai" switch chalu kijiye; tabhi koi card padha jayega.')
    passed = bool((await db.tejas_yaad_settings.find_one({'_id': 'auto'}, {'passed': 1}) or {}).get('passed')) if auto else False
    if kind == 'full' and not v['can']['full'] and not (passed and v['todo'] > 0):
        raise S.StateError(v['why_not_full'])
    if kind == 'some' and not (v['sample']['state'] == 'done' and v['sample']['ok'] >= NEED_OK):
        raise S.StateError(f'Pehle 100 ka namoona padh kar kam se kam {NEED_OK} card "Theek" kijiye; tab upload ke card padhe jayenge.')
    if not (await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'filled_at': 1}) or {}).get('filled_at'):
        raise S.StateError('Pehle "Card banao" dabaiye: kaun se khaane khaali hain, woh tabhi pata chalega.')
    token = await S.take(LOCK, LEASE)
    if not token:
        raise S.StateError('Padhai pehle se chal rahi hai.')
    try:
        if kind == 'resume':
            last = await runs.find_one({}, sort=[('started_at', -1)])
            if not last or last.get('state') == 'done':
                raise S.StateError('Aage chalane ko koi ruki hui padhai nahi.')
            rid, todo = last['_id'], last['ids']
            left = await cards.count_documents({'_id': {'$in': todo}, 'ai_read': {'$exists': False}, 'card.state': {'$ne': 'full'},
                                                **({'sections': {'$elemMatch': {'$nin': skip}}} if skip else {})})
            cap = round(float(last.get('cost') or 0) + estimate(left, await rates(), await YS.a_day(), last.get('cap_x') or CAP)['cap'], 2)
            if last.get('auto') and last.get('cap0') and actor == 'auto':
                cap = last['cap0']   # carrying on by itself keeps the money stop where it was; the owner's own "Aage chalao" sets a new one
            await runs.update_one({'_id': rid}, {'$set': {'state': 'running', 'note': '', 'why': '', 'resumed_at': now(), 'stop': False, 'estimate.cap': cap, 'cap0': cap}})
        else:
            if kind == 'retry':
                f = {'gone': {'$ne': True}, 'ai_read.state': {'$in': ['failed', 'held']}, **({'_id': {'$in': ids}} if ids else {}),
                     **({'sections': {'$elemMatch': {'$nin': skip}}} if skip else {})}
                todo = [c['_id'] async for c in cards.find(f, {'_id': 1}).sort('_id', 1)]
                if todo:
                    await cards.update_many({'_id': {'$in': todo}}, {'$unset': {'ai_read': '', 'ai_try': ''}})
            else:
                pick = {**todo_of(skip), '_id': {'$in': list(ids or [])}} if kind == 'some' else todo_of(skip)
                todo = await sample_ids(skip=skip) if kind == 'sample' else [c['_id'] async for c in cards.find(pick, {'_id': 1}).sort([('order', 1), ('_id', 1)])]
            if not todo:
                raise S.StateError('Padhne ko koi card nahi.')
            a = auto or {}
            est = estimate(len(todo), await rates(), await YS.a_day(), a.get('cap_x') or CAP)
            rid = uid()
            await db.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'reader': 'db'}})   # from now on only this reader reads cards
            await runs.insert_one({'_id': rid, 'kind': kind, 'ids': todo, 'state': 'running', 'by': actor, 'started_at': now(), 'cards': len(todo),
                                   'read': 0, 'held': 0, 'failed': 0, 'calls': 0, 'cost': 0.0, 'seconds': 0, 'note': '', 'estimate': est, 'stop': False,
                                   'cap_x': a.get('cap_x') or CAP, 'pace': bool(a.get('pace')), 'care': bool(a.get('care')), 'auto': bool(auto), 'cap0': est['cap']})
    except BaseException:
        await S.release(LOCK, token)
        raise
    S.spawn(_run(rid, token))
    return await view()


async def stop(actor):
    r = await runs.find_one({'state': 'running'}, sort=[('started_at', -1)])
    if r:
        await runs.update_one({'_id': r['_id']}, {'$set': {'stop': True, 'stopped_by': actor}})
    return await view()


async def _run(rid, token):
    r = await runs.find_one({'_id': rid})
    t0, spent0, sec0, base = time.monotonic(), float(r.get('cost') or 0), int(r.get('seconds') or 0), SPENT[0]
    got = {k: int(r.get(k) or 0) for k in ('read', 'held', 'failed', 'calls')}
    state, say, why = 'done', '', ''

    def cost():
        return spent0 + SPENT[0] - base

    async def save(**extra):
        await runs.update_one({'_id': rid}, {'$set': {**got, 'cost': round(cost(), 4), 'seconds': sec0 + int(time.monotonic() - t0), **extra}})
    try:
        pack, alias = EP.load(YF.PACK), await S.aliases()
        queue, streak, n = deque(r['ids']), 0, 0
        while queue:
            if (await runs.find_one({'_id': rid}, {'stop': 1}) or {}).get('stop'):
                raise Stop('Aapne roka. Jo padh liye, woh save hain.', 'owner')
            on, skip = await control()
            if not on:
                raise Stop('Padhai band ki gayi. Jo padh liye, woh save hain; "Padhai" chalu karte hi wahin se aage chalegi.', 'off')
            if cost() >= r['estimate']['cap'] > 0:
                raise Stop(f"Kharcha andaaze ke {r.get('cap_x') or CAP} guna (${r['estimate']['cap']}) tak pahuncha, isliye ruka. Dekh kar \"Aage chalao\" dabaiye.", 'cap')
            c = await cards.find_one({'_id': queue.popleft()})
            if not c or c.get('gone') or c.get('ai_read') or (c.get('card') or {}).get('state') == 'full':
                continue
            if skip and not set(c.get('sections') or []) - set(skip):
                continue                                     # only in types the owner does not want read now; it stays to read
            try:
                await _may_read(r)
            except A.Paused:
                queue.appendleft(c['_id'])
                raise
            try:
                out = await read_one(c, pack, alias, r.get('care'))
                got['read' if out == 'done' else 'held'] += 1
                got['calls'] += out == 'done'
                streak = 0 if out == 'done' else streak
            except (ValueError, TypeError, KeyError, AttributeError, astra.AstraUnavailable) as e:
                if isinstance(e, astra.AstraUnavailable) and A.BAD_REPLY not in str(e):
                    raise
                got['calls'] += 1
                again = await _missed(c, e)
                queue.extend([c['_id']] if again else [])
                got['failed'] += not again
                streak += 1
            if streak >= STREAK:
                raise Stop('AI ke 3 jawab lagatar kaam ke nahi aaye, isliye padhai rok di (paise bachane ke liye). Thodi der baad "Aage chalao" dabaiye.', 'streak')
            n += 1
            await S.renew(LOCK, token, LEASE)
            await save()
            if n % 20 == 0:
                await YF.fill()
    except A.Paused as e:
        state, say, why = 'paused', str(e), 'paused'
    except Stop as e:
        state, say, why = 'stopped', str(e), e.code
    except astra.AstraUnavailable as e:
        low = str(e).lower()
        state, say, why = 'stopped', 'AI ruk gaya: ' + str(e)[:200], 'balance' if 'balance' in low or 'spending allowance' in low else 'provider'
    except Exception:
        log.exception('Yaad database reading')
        state, say, why = 'stopped', 'Padhai ruk gayi (andar ki gadbad). "Aage chalao" dabaiye.', 'error'
    finally:
        try:
            await YF.fill()
        except Exception:  # noqa: BLE001  the counts follow at the next "Card banao"
            log.exception('Yaad fill after reading')
        try:
            await save(state=state, note=say, why=why, finished_at=now())
        finally:
            await S.release(LOCK, token)


async def resume():
    """The 15-minute upkeep: a run the owner started that stopped only for the daily limit, for AITS Matched going first or for a server
    restart carries on (never one the owner or a guard stopped, never a new one)."""
    if not (await control())[0]:
        return
    r = await runs.find_one({}, sort=[('started_at', -1)])
    lock = await S.col('locks').find_one({'_id': LOCK}) or {}
    if r and (r.get('state') == 'paused' or (r.get('state') == 'running' and lock.get('until', 0) <= now())):
        try:
            await start('resume', r.get('by'))
        except (S.StateError, A.Paused):
            pass


async def review(yid, ok, note, actor):
    """The owner's word on one read card: right or not (and a note)."""
    res = await cards.update_one({'_id': yid, 'ai_read.state': 'done'}, {'$set': {'review': {'ok': ok, 'note': note[:300], 'by': actor, 'at': now()}}})
    return res.matched_count == 1
