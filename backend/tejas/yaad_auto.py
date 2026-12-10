"""Plan (10 Dec 2026) Phase 1, pockets 1-2: the database's card reading with no hand on it. The 15-minute upkeep (beside it, never holding
it up) looks once: first the free "Card banao", then a mixed sample of 100 read by Yaad's own reader (yaad_padhai), then the machine's check
of five things in place of the owner's 10-20 "Theek". A failed sample is read once more, with more care; failing again stops here with
the reason. A passed check starts the whole database at the pace that ends by 20 Dec; AITS students writing their test go first, each
day has its share, and the money stops at 1.2 times the estimate from the sample's own price. Stuck cards go back in line once a night
(three nights at most), new questions are read as they come, and a stop for the AI's balance carries on by itself once it is back.
The owner's "Roko" and the money stop are never undone here. The preview (a local database) reads one sample only, to prove the reading.
Writes only its own state doc (tejas_yaad_settings 'auto') and, once the whole database is read, the "AI wale level aur tags" switch, once."""
import logging
import os
from datetime import datetime, timedelta
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from . import exam_pack as EP
from . import matched_grade as G
from . import matched_store as S
from . import yaad_fill as YF
from . import yaad_padhai as YP
from . import yaad_sync as YS
from .db import db, now

log = logging.getLogger(__name__)
SETTINGS = db.tejas_yaad_settings
ID, ACTOR = 'auto', 'auto'
LOCK, LEASE = 'yaad_auto', 900
IST = ZoneInfo('Asia/Kolkata')
CAP_X = 1.2                       # the whole money stop: 20% above the estimate made from the sample's real price
FULL_SHARE, CHAPTER_OK, LEVEL_OK = 0.98, 0.9, 0.8
MIN_COMPARE = 10                  # fewer cards than this to compare: that check cannot fail on so little
STUCK_SHARE = 0.05                # at most 5 of 100 sample cards put aside
AGAIN_AFTER, AGAIN_A_DAY = 3600, 6
NIGHT_HOUR, NIGHTS = 3, 3
KNOWN_CHAPTER = {'Chapter-wise', 'PYQ'}


def _full_allowed():
    """The whole paid run only on the live site's own database; the preview runs on a local one."""
    return (urlsplit(os.environ['MONGO_URL']).hostname or '') not in ('localhost', '127.0.0.1', '::1')


FULL = {'on': _full_allowed()}   # tests set it


async def state():
    return await SETTINGS.find_one({'_id': ID}) or {}


async def _put(**kv):
    await SETTINGS.update_one({'_id': ID}, {'$set': {**kv, 'at': now()}}, upsert=True)


def _sheet_level(card, pack):
    """The level a sheet or the owner gives this card (its own, or the formula on scores that all came from a sheet), else None."""
    lv, where = card.get('level') or {}, (card.get('scores') or {}).get('from') or {}
    src = str(lv.get('from') or '')
    mine = lambda s: str(s).startswith(('sheet', 'owner'))  # noqa: E731
    if lv.get('value') in pack.level_keys and (mine(src) or (src == 'formula' and set(pack.inputs) <= set(where)
                                                             and all(mine(where[f]) for f in pack.inputs))):
        return lv['value']
    return None


async def judge(rid):
    """The machine's check of one sample: five things, each with its numbers. The reader never writes a key or a subject (the fifth)."""
    r = await YP.runs.find_one({'_id': rid}, {'ids': 1}) or {}
    ids = r.get('ids') or []
    pack, alias = EP.load(YF.PACK), await S.aliases()
    known = set(alias) | {f"{k.split('|', 1)[0]}|{G.norm(v)}" for k, v in alias.items()}   # chapters Matched knows (a label like "Previous-year paper" is not one)
    keys = list(pack.level_keys)
    n = {'done': 0, 'full': 0, 'stuck': 0, 'ch': 0, 'ch_ok': 0, 'lv': 0, 'lv_ok': 0}
    async for c in YP.cards.find({'_id': {'$in': ids}}, {'ai_read': 1, 'card': 1, 'ai_fields': 1, 'chapter': 1, 'subject': 1, 'sections': 1}):
        st = (c.get('ai_read') or {}).get('state')
        if st in ('failed', 'held'):
            n['stuck'] += 1
        if st != 'done':
            continue
        n['done'] += 1
        n['full'] += (c.get('card') or {}).get('state') == 'full'
        ai = c.get('ai_fields') or {}
        mine = (ai.get('path') or {}).get('chapter')
        if mine and c.get('chapter') and KNOWN_CHAPTER & set(c.get('sections') or []) and f"{c.get('subject')}|{G.norm(c['chapter'])}" in known:
            n['ch'] += 1
            n['ch_ok'] += G.norm(S.family_of(alias, c.get('subject'), mine)) == G.norm(S.family_of(alias, c.get('subject'), c['chapter']))
        sheet = _sheet_level(c.get('card') or {}, pack)
        value = pack.difficulty(ai.get('scores') or {})[0] if sheet else None
        if value is not None:
            n['lv'] += 1
            n['lv_ok'] += abs(keys.index(pack.level(value)) - keys.index(sheet)) <= 1
    pct = lambda a, b: round(100 * a / b) if b else None  # noqa: E731
    most = max(1, round(STUCK_SHARE * len(ids)))
    checks = [
        {'key': 'full', 'name': 'Har card poora bhara', 'ok': n['done'] > 0 and n['full'] >= FULL_SHARE * n['done'], 'value': pct(n['full'], n['done']),
         'need': round(100 * FULL_SHARE), 'n': n['done']},
        {'key': 'chapter', 'name': 'Chapter (Chapter-wise, PYQ) mila', 'ok': n['ch'] < MIN_COMPARE or n['ch_ok'] >= CHAPTER_OK * n['ch'],
         'value': pct(n['ch_ok'], n['ch']), 'need': round(100 * CHAPTER_OK), 'n': n['ch']},
        {'key': 'level', 'name': 'Level sheet se ek kadam ke andar', 'ok': n['lv'] < MIN_COMPARE or n['lv_ok'] >= LEVEL_OK * n['lv'],
         'value': pct(n['lv_ok'], n['lv']), 'need': round(100 * LEVEL_OK), 'n': n['lv']},
        {'key': 'stuck', 'name': f'{most} se zyada card na ruke', 'ok': n['stuck'] <= most, 'value': n['stuck'], 'need': most, 'n': len(ids)},
        {'key': 'key', 'name': 'Answer key aur subject nahi badle', 'ok': True, 'value': None, 'need': None, 'n': n['done']}]
    ok = all(c['ok'] for c in checks)
    bits = [f"chapter {checks[1]['value']}%" if checks[1]['value'] is not None else 'chapter: kam data',
            f"level {checks[2]['value']}%" if checks[2]['value'] is not None else 'level: kam data', f"poore {checks[0]['value']}%", f"ruke {n['stuck']}"]
    return {'pass': ok, 'checks': checks, 'line': ('Sample pass: ' if ok else 'Sample fail: ') + ', '.join(bits) + '.'}


async def _start(kind, **auto):
    v = await YP.start(kind, ACTOR, auto={'cap_x': CAP_X, **auto})
    return (v.get('run') or {}).get('_id')


async def _sample(tries, care):
    rid = await _start('sample', care=care)
    await _put(stage='sample', run=rid, tries=tries, care=care, note=f"Sample {tries} padha ja raha hai{' (zyada dhyan se)' if care else ''}.")


async def _night(st):
    """Once a night after 3 AM India time: cards put aside go back in line (each at most three nights; then its reason stays)."""
    t = datetime.now(IST)
    if t.hour < NIGHT_HOUR or st.get('night') == t.date().isoformat():
        return
    ids = [c['_id'] async for c in YP.cards.find({'gone': {'$ne': True}, 'ai_read.state': {'$in': ['failed', 'held']}, 'ai_nights': {'$not': {'$gte': NIGHTS}}},
                                                 {'_id': 1})]
    if ids:
        await YP.cards.update_many({'_id': {'$in': ids}}, {'$unset': {'ai_read': '', 'ai_try': ''}, '$inc': {'ai_nights': 1}})
    await _put(night=t.date().isoformat(), night_cards=len(ids))


async def _again(st, last):
    """A stopped run: the owner's "Roko" and the money stop stay stopped; the AI's balance, its provider or 3 useless replies carry on
    after an hour (the balance: every hour until it is back; the others at most six times a day)."""
    why = last.get('why') or ''
    if why == 'off' or (why == 'owner' and (st.get('on_at') or 0) > (last.get('finished_at') or 0)):
        await YP.start('resume', ACTOR)      # stopped by the switch (or "Roko" before the owner turned it On again): on again, carry on now
        return await _put(held='', note='Padhai chalu: ruki padhai wahin se aage chali.')
    if last.get('stopped_by') or why in ('owner', 'cap'):
        return await _put(note=last.get('note') or 'Ruki hai.', held=why or 'owner')
    if why not in ('balance', 'provider', 'streak', 'error') or now() - (last.get('finished_at') or 0) < AGAIN_AFTER:
        return
    day = datetime.now(IST).date().isoformat()
    tries = (st.get('again') or {}).get(day, 0)
    if why != 'balance' and tries >= AGAIN_A_DAY:
        return
    await YP.start('resume', ACTOR)
    await _put(again={day: tries + 1}, held='', note='Ruki padhai apne aap aage chali.')


async def _finish(st):
    """The whole database is read: once, "AI wale level aur tags students ko" goes On (the owner's later Off is never undone)."""
    if st.get('stage') != 'done':
        await _put(stage='done', finished_at=now(), note='Poora database padh liya gaya.')
    if st.get('passed') and not st.get('students_on_at') and not await YP.cards.count_documents(YP.TODO):   # every type read, none left aside
        await db.tejas_site_flags.update_one({'_id': 'card_ai_students'}, {'$set': {'on': True, 'at': now(), 'by': ACTOR}}, upsert=True)
        await _put(students_on_at=now())


async def _step():
    st = await state()
    on, skip = await YP.control()
    if not on:
        return                                          # the owner's "Padhai" switch is Off: nothing at all, not even the free cards
    if st.get('stage') in ('failed', 'preview'):
        v = await YP.view()
        last = v['run'] or {}
        if not v['busy'] and last.get('state') == 'stopped' and last.get('why') == 'off':
            await YP.start('resume', last.get('by') or ACTOR)   # the owner's own run, stopped by the switch: on again, it carries on
        return
    if not (await SETTINGS.find_one({'_id': 'yaad'}, {'filled_at': 1}) or {}).get('filled_at'):
        await YS.sync()
        await YF.fill()
        await _put(stage=st.get('stage') or 'start', note='Card bane (bina AI, bina paisa).')
    v = await YP.view()
    if v['busy']:
        return
    last, stage = v['run'] or {}, st.get('stage') or 'start'
    if last.get('state') == 'stopped':
        return await _again(st, last)
    if last.get('state') in ('paused', 'running'):
        return                                          # yaad_padhai.resume carries it on (daily limit, pace, AITS, a restart)
    if stage == 'start':
        owner_ok = v['sample']['state'] == 'done' and v['sample']['ok'] >= YP.NEED_OK   # the owner approved a sample by hand before
        if owner_ok and not st.get('passed'):
            await _put(passed=True, judged={'by': 'owner'}, line='Aapke "Theek" se namoona pass.')
            st = await state()
        if not v['todo']:
            if st.get('passed'):
                return await _finish(st)
            return await _put(note='Chuni hui types mein padhne ko koi card nahi.')   # nothing read yet: never "done" without a passed sample
        if owner_ok:
            await _put(stage='full' if FULL['on'] else 'preview', note='' if FULL['on'] else 'Preview: poora run sirf live site par.')
            return await _step() if FULL['on'] else None
        return await _sample(1, care=False)
    if stage == 'sample':
        if (await YP.runs.find_one({'_id': st.get('run')}, {'state': 1}) or {}).get('state') != 'done':
            return await _put(note='Sample ke beech koi aur padhai chali; woh poori hote hi sample aage chalega.')
        res = await judge(st['run'])
        if res['pass']:
            nxt = 'full' if FULL['on'] else 'preview'
            await _put(stage=nxt, passed=True, judged=res, line=res['line'],
                       note='Poora run shuru.' if FULL['on'] else 'Preview: ek sample se padhai pakki. Poora run sirf live site par.')
            return await _step() if FULL['on'] else None
        if st.get('tries', 1) < 2 and FULL['on']:
            await _put(judged=res, line=res['line'])
            return await _sample(2, care=True)
        return await _put(stage='failed' if FULL['on'] else 'preview', passed=False, judged=res, line=res['line'],
                          note='Sample do baar fail: poora run shuru nahi hua. Wajah upar ki jaanch mein.' if FULL['on'] else 'Preview: sample fail.')
    if not FULL['on']:
        return await _put(stage='preview', note='Preview: poora run sirf live site par.')   # never the whole paid run on the preview
    if not st.get('passed'):
        return await _put(stage='start')              # never the whole run without a passed sample: the next look reads one
    await _night(st)
    left = await YP.cards.count_documents(YP.todo_of(skip))
    if left:
        rid = await _start('full', pace=True, care=bool(st.get('care')))
        return await _put(stage='full', run=rid, held='', note=f'{left} card padhe ja rahe hain, {YP.TARGET:%d %b} tak ki raftaar se.')
    await _finish(st)


async def view():
    """The Yaad card's status (owner only, inside the reading's own view): where it stands, the five checks, cards, money, the finish day."""
    st = await state()
    on, skip = await YP.control()
    live = {'gone': {'$ne': True}}
    left = await YP.cards.count_documents(YP.todo_of(skip))
    by = {x['_id']: x['n'] async for x in YP.cards.aggregate([{'$match': live}, {'$group': {'_id': '$card.state', 'n': {'$sum': 1}}}])}
    stuck = await YP.cards.count_documents({**live, 'ai_read.state': {'$in': ['failed', 'held']}})
    spent = (await YP.runs.aggregate([{'$group': {'_id': None, 'c': {'$sum': '$cost'}}}]).to_list(1) or [{'c': 0}])[0]['c']
    read, share = await YP.share_today()
    a_day = await YS.a_day()
    per_day = max(1, min(share, a_day))
    rest = YP.estimate(left, await YP.rates(), a_day, CAP_X)
    finish = (datetime.now(IST).date() + timedelta(days=-(-left // per_day) - (read < per_day))).isoformat() if left else None
    return {'stage': st.get('stage') or 'start', 'on': on, 'note': st.get('note') or '', 'line': st.get('line') or '', 'passed': st.get('passed'),
            'checks': (st.get('judged') or {}).get('checks') or [], 'tries': st.get('tries') or 0, 'care': bool(st.get('care')), 'held': st.get('held') or '',
            'preview': not FULL['on'], 'target': YP.TARGET.isoformat(), 'cap_x': CAP_X, 'aits': await YP.aits_writing(), 'busy_at': YP.BUSY,
            'cards': {'total': sum(by.values()), 'full': by.get('full', 0), 'left': left, 'stuck': stuck},
            'today': {'read': read, 'share': share, 'a_day': a_day}, 'spent': round(float(spent or 0), 2), 'left_cost': rest['cost'], 'left_cap': rest['cap'],
            'finish': finish, 'students_on': bool(st.get('students_on_at'))}


async def tick():
    """One look from the 15-minute upkeep (run beside it). Never raises."""
    token = await S.take(LOCK, LEASE)
    if not token:
        return
    try:
        await _step()
    except S.StateError as e:
        await _put(note=str(e)[:300])
    except Exception:  # noqa: BLE001  the next upkeep looks again
        log.exception('Yaad no-hands reading')
    finally:
        await S.release(LOCK, token)
