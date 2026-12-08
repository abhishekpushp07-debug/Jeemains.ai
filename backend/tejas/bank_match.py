"""Matched from the whole database (Phase 3, pocket 3): the AI work per real JEE question and the one worker. Per real question: the five
code routes list at most 40 Yaad cards (no AI); Claude Opus 5.5 shortlists at most 15, ranked; the deep check runs 5 at a time, Opus first
and the website's GPT (another company) second; the server grades by rule v1 and two different grades give the lower one. When the best of
5 stays under Close variant the next 5 are checked, 15 at most. A card is shortlisted or checked once for a question: when Yaad grows only
the new cards are looked at. One worker over every server: real papers first (exam day), then Yaad reads; the owner's switch and Matched's
daily allowance stop it. Writes only tejas_bank_* and tejas_yaad_* (the old AITS count is never touched)."""
import json
import logging
from datetime import date, datetime, time as dtime, timedelta, timezone

from pymongo import UpdateOne

from . import astra
from . import bank_pick as P
from . import bank_routes as BR
from . import matched_ai as A
from . import matched_grade as G
from . import matched_store as S
from . import yaad_read as YR
from .book_store import identity
from .db import db, now

log = logging.getLogger(__name__)
reals, pairs, settings = db.tejas_bank_reals, db.tejas_bank_pairs, db.tejas_yaad_settings
cards = db.tejas_yaad_cards
summaries = db.tejas_bank_summaries   # plan 1D.1: each shift's short summary for the Poora database list, saved when it is built
IST = timezone(timedelta(hours=5, minutes=30))
BATCH, MOST = 5, 15
_state = {'running': False}
SHORTLIST = f"""ROLE You pick database questions that could be the same question as one real JEE Main question.
INPUT the real question (stem, options, visual description, fingerprint); up to 40 database cards, one line each:
id | chapter family | concept | given | asked | route | decisive step (a card not read yet shows its words instead).
DO 1. Rank at most 15 cards a student would call the same question or nearly: the same question with other numbers, the same relation with
given and asked swapped, one changed condition, then the same concept. 2. Do not pick a card only because it shares the chapter or a formula.
3. If no card qualifies, return an empty list. An empty list is a correct answer.
OUTPUT JSON {{"picks": [{{"card_id": "", "why": ""}}], "none_reason": null}}
{A.RULES}"""
DEEP = A.DEEP.replace('AITS questions', 'database questions').replace('AITS question', 'database question').replace('AITS:', 'DATABASE:') \
    .replace('aits_id', 'card_id')


def shift_start(paper):
    """The first moment of the exam day (IST): a source must have been on the website before it."""
    try:
        return datetime.combine(date.fromisoformat(paper.get('date') or ''), dtime(0, 0), IST).timestamp()
    except ValueError:
        return 0.0


def eligible(card, paper, start):
    """The card's places a student could see before the shift, oldest first (never the real paper itself)."""
    return [x for x in card.get('locations') or [] if x.get('visible_from') and x['visible_from'] < start and x.get('set_id') != paper['_id']]


def exam_of(paper):
    """The exam pack of a real paper (every attempt paper so far is JEE Main)."""
    return paper.get('exam') or 'jee-main'


async def pool(subject, paper):
    start = shift_start(paper)
    out = []
    exam = exam_of(paper)   # a card from before exams were written down is JEE Main's; another exam's paper never sees it
    async for c in cards.find({'subject': subject, 'gone': {'$ne': True}, 'exam': {'$in': [exam, None]} if exam == 'jee-main' else exam},
                              {'words': 1, 'numbers': 1, 'answer': 1, 'read': 1, 'locations': 1, 'text': 1, 'figure.text': 1, 'type': 1}):
        if eligible(c, paper, start):
            out.append(c)
    return out


class Box:
    """Where a run keeps its work: the real shifts (box None = this module's collections, looked up at call time) or one Abhyaas run
    (plan 1C.4). The engine is the same."""
    def __init__(self, reals, pairs, pool):
        self.reals, self.pairs, self.pool = reals, pairs, pool


def real_box(box):
    return box or Box(reals, pairs, pool)


async def touched(*paper_ids):
    """The worker changed these real shifts: their saved summary is built again when the list next opens."""
    ids = [p for p in paper_ids if p]
    if ids:
        await summaries.update_many({'_id': {'$in': ids}}, {'$inc': {'ver': 1}})


def words_of(c):
    """The question's words: for a card whose words are only a pointer to its picture, what the database reading copied from the picture."""
    fig = (c.get('figure') or {}).get('text')
    return fig if fig and (c.get('read') or {}).get('by') == 'db' else c.get('text') or fig


def line(c):
    fp, read = (c.get('read') or {}).get('fingerprint') or {}, c.get('read') or {}
    fam = ((read.get('paths') or [{}])[0] or {}).get('family') or ''
    if not fp:
        return ' | '.join([c['_id'], fam, 'unread: ' + A._text(words_of(c), 300)])
    return ' | '.join([c['_id'], fam, fp.get('F1', ''), fp.get('F2', '')[:160], fp.get('F4', ''), fp.get('F6', '')[:160], fp.get('F7', '')])


async def full(key):
    c = await cards.find_one({'_id': key}, {'text': 1, 'options': 1, 'read': 1, 'figure': 1, 'home': 1})
    q = await YR.home_question(c) if c else None
    sol = (q or {}).get('solution') if isinstance((q or {}).get('solution'), str) and (q or {}).get('solution_kind') != 'answer_key_only' else ''
    return {'card_id': key, 'stem': A._text(words_of(c), 3000), 'options': c.get('options') if any(c.get('options') or []) else (c.get('figure') or {}).get('options') or [],
            'visual': (c.get('read') or {}).get('visual') or {'description': (c.get('figure') or {}).get('figure', '')}, 'solution': A._text(sol, 3000),
            'fingerprint': (c.get('read') or {}).get('fingerprint')}


async def step(b, to, fields, box=None):
    await real_box(box).reals.update_one({'_id': b['_id'], 'stage': b['stage']}, {'$set': {**fields, 'stage': to, 'tries': 0, 'updated_at': now()}})
    b.update(fields, stage=to)


async def listed(b, r, paper, box=None):
    rows = BR.candidates(r, await real_box(box).pool(r['subject'], paper))
    seen = set(b.get('seen') or [])
    fresh = [k for k, _, _ in rows if k not in seen]
    await step(b, 'listed' if fresh else 'done', {'candidates': [{'card': k, 'routes': rs, 'score': s} for k, rs, s in rows], 'fresh': fresh}, box)


async def shortlist(b, r, box=None):
    by = {c['_id']: c async for c in cards.find({'_id': {'$in': b['fresh']}}, {'read': 1, 'text': 1, 'figure.text': 1})}
    text = json.dumps({'real': {k: r['read'].get(k) for k in ('stem', 'options', 'visual', 'fingerprint')}, 'cards': [line(by[k]) for k in b['fresh'] if k in by]},
                      ensure_ascii=False)
    value, _ = await YR.ask('opus', SHORTLIST, text)
    picks, got = [], set(b['fresh'])
    for p in value.get('picks') or []:
        k = A._text((p or {}).get('card_id'), 30) if isinstance(p, dict) else ''
        if k in got and k not in {x['card'] for x in picks} and len(picks) < MOST:
            picks.append({'card': k, 'why': A._text(p.get('why'), 300)})
    await step(b, 'shortlisted' if picks else 'done', {'picks': picks, 'next': 0, 'seen': sorted(set(b.get('seen') or []) | got),
                                                       'none_reason': A._text(value.get('none_reason'), 300)}, box)


def judged(item, memory):
    verdicts, reasons, same_data, transfer, visual, diffs = G.check_pair(item)
    score, grade = G.grade(verdicts, same_data, transfer, memory_based=memory)
    return {'verdicts': verdicts, 'reasons': reasons, 'same_data': same_data, 'transfer': transfer, 'visual_checked': visual, 'differences': diffs,
            'score': score, 'grade': grade}


async def deep(b, r, paper, box=None):
    """One batch of 5: Opus checks; GPT checks what Opus did not call "Not a match"; the lower grade stands."""
    batch = b['picks'][b['next']:b['next'] + BATCH]
    keys = [p['card'] for p in batch]
    memory = paper.get('origin') == 'memory'
    real = {k: r['read'].get(k) for k in ('stem', 'options', 'visual', 'solution', 'fingerprint')}
    fulls = {k: await full(k) for k in keys}
    first, meta1 = await YR.ask('opus', DEEP, json.dumps({'REAL': real, 'DATABASE': list(fulls.values())}, ensure_ascii=False))
    one = {}
    for item in first.get('pairs') or []:
        k = A._text((item or {}).get('card_id'), 30) if isinstance(item, dict) else ''
        if k in fulls and k not in one:
            try:
                one[k] = {**judged(item, memory), **meta1}
            except ValueError:
                continue
    two, ask2 = {}, [k for k, v in one.items() if v['grade'] != 'E']
    if ask2 and not paper.get('one_ai'):   # the owner's "Sirf ek AI se bhejo" for this paper: the second checker is not asked
        second, meta2 = await YR.ask('second', DEEP, json.dumps({'REAL': real, 'DATABASE': [fulls[k] for k in ask2]}, ensure_ascii=False))
        for item in second.get('pairs') or []:
            k = A._text((item or {}).get('card_id'), 30) if isinstance(item, dict) else ''
            if k in ask2 and k not in two:
                try:
                    two[k] = {**judged(item, memory), **meta2}
                except ValueError:
                    continue
    t, ops, best = now(), [], len(P.LADDER)
    why = {p['card']: p['why'] for p in batch}
    routes = {x['card']: x['routes'] for x in b.get('candidates') or []}
    for k, m1 in one.items():
        m2 = two.get(k)
        grade, agree = G.combine(m1['grade'], m2['grade']) if m2 else (m1['grade'], '')
        low = m2 if m2 and G.GRADES.index(m2['grade']) > G.GRADES.index(m1['grade']) else m1
        if grade in P.LADDER:
            best = min(best, P.LADDER.index(grade))
        ops.append(UpdateOne({'_id': identity('bank-pair', r['_id'], k)}, {
            '$set': {'model1': m1, 'model2': m2, 'grade': grade, 'agree': agree, 'score': low['score'], 'transfer': low['transfer'], 'rule_version': G.RULE,
                     'updated_at': t},
            '$setOnInsert': {'real': r['_id'], 'paper': paper['_id'], 'card': k, 'routes': routes.get(k, []), 'why': why.get(k, ''), 'created_at': t}}, upsert=True))
    if ops:
        await real_box(box).pairs.bulk_write(ops, ordered=False)
    nxt = b['next'] + BATCH
    more = best > P.LADDER.index(P.GATE) and nxt < min(len(b['picks']), MOST)
    await step(b, 'shortlisted' if more else 'done', {'next': nxt, 'checked': b.get('checked', 0) + len(one)}, box)


async def run_real(b, papers):
    try:
        await _run_real(b, papers)
    finally:
        await touched(b.get('paper'))


async def _run_real(b, papers):
    r = await S.col('reals').find_one({'_id': b['_id']}, {'read': 1, 'subject': 1, 'paper': 1, 'number': 1})
    paper = papers.get(b['paper'])
    if not r or not paper or not (r.get('read') or {}).get('paths'):
        await step(b, 'waiting', {})
        return
    try:
        if b['stage'] == 'queued':
            await listed(b, r, paper)
        elif b['stage'] == 'listed':
            await shortlist(b, r)
        elif b['stage'] == 'shortlisted':
            await deep(b, r, paper)
    except (ValueError, KeyError, TypeError, AttributeError):
        tries = b.get('tries', 0) + 1
        await reals.update_one({'_id': b['_id'], 'stage': b['stage']}, {'$set': {'tries': tries, 'updated_at': now(),
                                                                                  **({'stage': 'failed', 'failed_stage': b['stage']} if tries >= 2 else {})}})
    except astra.AstraUnavailable as e:
        if A.BAD_REPLY not in str(e):
            raise
        await reals.update_one({'_id': b['_id']}, {'$set': {'stage': 'failed', 'failed_stage': b['stage'], 'updated_at': now()}})


async def queue(new_only=False):
    """Every real question of a counted paper comes in; one whose read or whose Yaad changed since its last look is looked at again
    (only the new cards go to the AI). new_only: only questions never seen (the worker's check during a run)."""
    papers = {p['_id']: p async for p in S.col('papers').find({'on': True}, {'origin': 1, 'date': 1, 'shift': 1, 'title': 1, 'questions': 1, 'one_ai': 1})}
    read = {}
    async for x in cards.aggregate([{'$match': {'read.state': 'done', 'gone': {'$ne': True}}}, {'$group': {'_id': '$subject', 'n': {'$sum': 1}}}]):
        read[x['_id']] = x['n']
    have = {b['_id']: b async for b in reals.find({}, {'sig': 1, 'stage': 1})}
    ops, t, changed = [], now(), set()
    async for r in S.col('reals').find({'paper': {'$in': list(papers)}}, {'paper': 1, 'subject': 1, 'number': 1, 'read.at': 1, 'read.paths': 1}):
        sig = f"{(r.get('read') or {}).get('at')}|{read.get(r.get('subject'), 0)}"
        b = have.get(r['_id'])
        if b and new_only and b.get('stage') != 'waiting':   # a question that was waiting for its read goes on as soon as it is read
            continue
        if (r.get('read') or {}).get('paths') and (not b or b.get('sig') != sig) and (not b or b.get('stage') not in ('listed', 'shortlisted')):
            changed.add(r['paper'])
            ops.append(UpdateOne({'_id': r['_id']}, {'$set': {'paper': r['paper'], 'subject': r.get('subject'), 'number': r.get('number'), 'sig': sig,
                                                              'stage': 'queued', 'tries': 0, 'updated_at': t}, '$setOnInsert': {'created_at': t, 'seen': []}}, upsert=True))
        elif not b:
            changed.add(r['paper'])
            ops.append(UpdateOne({'_id': r['_id']}, {'$setOnInsert': {'paper': r['paper'], 'subject': r.get('subject'), 'number': r.get('number'), 'sig': '',
                                                                      'stage': 'waiting', 'created_at': t, 'seen': []}}, upsert=True))
    if ops:
        await reals.bulk_write(ops, ordered=False)
        await touched(*changed)
    return papers


async def next_real(papers):
    return await reals.find_one({'paper': {'$in': list(papers)}, 'stage': {'$in': ['queued', 'listed', 'shortlisted']}},
                                sort=[('paper', -1), ('number', 1)])


async def note(text):
    await settings.update_one({'_id': 'yaad'}, {'$set': {'note': text[:400], 'note_at': now()}}, upsert=True)


async def drain():
    """The one worker: real questions first, then Yaad cards (in the owner's order). Stops on "Roko", the day's allowance or a provider problem."""
    if _state['running']:
        return
    _state['running'] = True
    token = None
    try:
        token = await S.take('bank', 180)
        if not token:
            return
        alias = await S.aliases()
        papers, done = await queue(), 0
        await note('')
        while ((await settings.find_one({'_id': 'yaad'}, {'on': 1})) or {}).get('on'):
            b = await next_real(papers)
            if b:
                await run_real(b, papers)
            else:
                c = None if await db_reader() else await YR.next_card()   # the database reading reads the cards now (yaad_padhai)
                if not c:
                    if not await queue_again(papers):
                        break
                    continue
                await YR.read_card(c, alias)
            done += 1
            if done % 40 == 0:
                papers = await queue(new_only=True)   # a new exam paper goes ahead of the Yaad reads
            await S.renew('bank', token, 180)
        await settings.update_one({'_id': 'yaad'}, {'$set': {'last_run': now(), 'last_count': done}}, upsert=True)
        from .bank_api import auto_round
        await auto_round()   # "Naya Matched students ko": only when the owner has turned it On
    except A.Paused as e:
        await note(str(e))
    except astra.AstraUnavailable as e:
        await note('AI ruk gaya: ' + str(e))
    except Exception:
        log.exception('bank matched')
        await note('AI ruk gaya (andar ki gadbad). "Padhai chalao" dobara dabaiye.')
    finally:
        if token:
            await S.release('bank', token)
        _state['running'] = False


async def queue_again(papers):
    """After the Yaad reads: real questions whose subject has newly read cards are looked at again (only the new cards). True when any."""
    before = await reals.count_documents({'stage': 'queued'})
    papers.update(await queue())
    return await reals.count_documents({'stage': 'queued'}) > before


def kick():
    try:
        if not _state['running']:
            S.spawn(drain())
    except RuntimeError:
        pass


async def db_reader():
    """True once the owner has used the database reading (Yaad › Database ki padhai): from then on this worker only matches shifts."""
    return ((await settings.find_one({'_id': 'yaad'}, {'reader': 1})) or {}).get('reader') == 'db'


async def resume():
    """The 15-minute upkeep (plan 1B.3): after a restart, Yaad reading and shift matching carry on where they stopped, but only while the
    owner's Yaad switch is On, work is left and no worker (here or on another server) holds the lease. Off = nothing. Never raises."""
    try:
        if _state['running'] or not ((await settings.find_one({'_id': 'yaad'}, {'on': 1})) or {}).get('on'):
            return False
        lock = await S.col('locks').find_one({'_id': 'bank'}, {'until': 1})
        if lock and lock.get('until', 0) > now():
            return False
        ids = [p['_id'] async for p in S.col('papers').find({'on': True}, {'_id': 1})]
        left = await reals.find_one({'paper': {'$in': ids}, 'stage': {'$in': ['queued', 'listed', 'shortlisted']}}, {'_id': 1}) or (
            None if await db_reader() else await YR.next_card())
        if not left and ids:   # a read real question the matcher has not taken in yet (a new paper, or one whose read finished meanwhile)
            read = await S.col('reals').count_documents({'paper': {'$in': ids}, 'read.paths.0': {'$exists': True}})
            left = read > await reals.count_documents({'paper': {'$in': ids}, 'stage': {'$ne': 'waiting'}})
        if not left:
            return False
        kick()
        return True
    except Exception:  # noqa: BLE001  the upkeep's other work must never stop because of this
        log.exception('bank matched: resume')
        return False
