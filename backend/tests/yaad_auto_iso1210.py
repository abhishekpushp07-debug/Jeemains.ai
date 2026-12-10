"""TEST-ONLY 10 Dec 2026, plan Phase 1 pockets 1-2: the database's card reading with no hand on it (yaad_auto) and its money / balance
guards. Throw-away isolated DB (dropped at the end); the model is a script (no paid call; any real call fails the run). Proves: the free
"Card banao" first; a sample of mixed cards; the machine's five checks; a failed sample read once more with more care, failing again
stops with the reason (no third sample, no full run); a passed sample starts the full run by itself (paced, 1.2x money stop); the
preview reads one sample only; AITS students writing go first; each day's share to 20 Dec; stuck cards back in line once a night (three
nights at most); new questions read by themselves; the money stop and the owner's "Roko" are never undone; the AI's balance and 3 useless
replies carry on after an hour; at the end "AI wale level aur tags" goes On once, and the owner's later Off stays Off; key and subject
never change; the owner's own reading (yaad_padhai) still works as before.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/yaad_auto_iso1210.py
"""
import asyncio
import json
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, staff, student  # noqa: E402

from tejas import astra  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas import yaad_auto as YA  # noqa: E402
from tejas import yaad_padhai as YP  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

REAL = []
astra._call = lambda *a, **k: REAL.append(1) or (_ for _ in ()).throw(RuntimeError('TEST: no real model call allowed'))
OPTS = {'A': '1', 'B': '2', 'C': '3', 'D': '4'}
FP = {'F1': 'TEST concept', 'F2': 'TEST situation', 'F3': 'NUMBERS', 'F4': 'TEST asked', 'F5': 'VALUE', 'F6': 'TEST route', 'F7': 'TEST step',
      'F8': 'TEST relation', 'F9': 'none', 'F10': 'STANDARD'}
CH = 'TEST AI chapter'
MODE = {'chapter': CH, 'rating': 60, 'cost': 0.1, 'bad': False, 'broke': False, 'big': set(), 'sleep': 0.0}
SEEN, SYSTEMS = [], []


def reply():
    return {'stem': 'TEST stem', 'options': ['1', '2', '3', '4'], 'visual': {'type': 'None', 'description': ''},
            'paths': [{'family': MODE['chapter'], 'topic': 'TEST AI topic', 'subtopic_family': 'TEST AI sub'}], 'alt_families': [], 'fingerprint': FP,
            'ratings': {k: MODE['rating'] for k in ('concept_depth', 'reasoning_load', 'execution_load', 'recall_demand', 'interpretation', 'trap_risk')},
            'key_agrees': True, 'problems': []}


def script(system, text, images):
    d = json.loads(text)
    SEEN.append(d['question_text'])
    SYSTEMS.append(system)
    if MODE['sleep']:
        time.sleep(MODE['sleep'])
    if MODE['broke']:
        raise astra.AstraUnavailable('AI provider balance or spending allowance is unavailable. Add balance and try again.')
    YP.SPENT[0] += 50.0 if d['question_text'] in MODE['big'] else MODE['cost']
    return ({'nonsense': True} if MODE['bad'] else reply()), {'model': 'TEST-astra'}


async def no_images(q):
    return []


YR.CALLS['db'] = script
A._images = no_images


def q(qid, n, subject, chapter=None):
    return {'id': qid, 'number': n, 'subject': subject, 'type': 'mcq', 'text': f'QA {qid} words', 'options': OPTS, 'answer': 'B', 'disposition': 'standard',
            **({'topic': chapter} if chapter else {})}


def tset(sid, kind, qs, **extra):
    return {'id': sid, 'title': f'QA {sid}', 'display_title': f'QA {sid}', 'exam': 'JEE Main', 'status': 'published', 'test_kind': kind,
            'published_at': time.time() - 3600, 'questions': qs, **extra}


SUBS = ('Physics', 'Chemistry', 'Mathematics')


async def seed():
    await T.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$set': {'on': True}}, upsert=True)   # the owner's "Padhai" switch On
    await T.tejas_matched_reference.update_one({'_id': 'current'}, {'$set': {'aliases': [[f'{s}|test ai chapter', CH] for s in SUBS]}}, upsert=True)
    await T.tejas_sets.insert_many([
        tset('TEST_P1', 'pyq', [q(f'TEST_P1-q{i}', i, SUBS[i % 3], CH) for i in range(1, 15)]),
        tset('TEST_P0', 'pyq', [q(f'TEST_P0-q{i}', i, SUBS[i % 3], 'Previous-year paper') for i in range(1, 4)]),
        tset('TEST_C1', 'chapter', [q(f'TEST_C1-q{i}', i, SUBS[i % 3], CH) for i in range(1, 15)]),
        tset('TEST_M1', 'mock', [q(f'TEST_M1-q{i}', i, SUBS[i % 3]) for i in range(1, 15)])])
    await T.tejas_hc_settings.update_one({'_id': 'jee-main'}, {'$set': {'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}}}, upsert=True)
    await T.tejas_hc_items.insert_many([{'_id': f'TEST_hc{i}', 'id': f'TEST_hc{i}', 'subject': 'Physics', 'removed': False, 'chapter': CH, 'score': 55,
                                         'level': 'hard', 'source_number': i, 'added_at': time.time(), 'question': q(f'x{i}', i, 'Physics')}
                                        for i in range(1, 9)])


async def settle(limit=60):
    for _ in range(limit * 10):
        v = await YP.view()
        if not v['busy'] and (v['run'] or {}).get('state') != 'running':
            return v
        await asyncio.sleep(0.1)
    return await YP.view()


async def tick():
    await YA.tick()
    return await settle(), await YA.state()


async def reset():
    """Between stories: the throw-away DB back to cards built and nothing read."""
    await T.tejas_yaad_runs.delete_many({})
    await T.tejas_yaad_daily.delete_many({})
    await T.tejas_yaad_settings.delete_one({'_id': 'auto'})
    await T.tejas_yaad_settings.insert_one({'_id': 'auto', 'on': True})
    await T.tejas_yaad_cards.update_many({}, {'$unset': {'ai_read': '', 'ai_fields': '', 'ai_try': '', 'ai_nights': '', 'review': '', 'read': '', 'figure': ''}})
    from tejas import yaad_fill as YF
    await YF.fill()
    SEEN.clear()
    SYSTEMS.clear()
    MODE.update(chapter=CH, rating=60, cost=0.1, bad=False, broke=False, big=set(), sleep=0.0)


async def key_subject():
    return {c['_id']: (c.get('answer'), c.get('subject')) async for c in T.tejas_yaad_cards.find({}, {'answer': 1, 'subject': 1})}


async def main():
    await seed()
    YP.SAMPLE, YA.MIN_COMPARE, YA.NIGHT_HOUR = 12, 1, 0
    YP.TARGET = datetime.now(UTC).date()
    YA.FULL['on'] = True
    check('the live site\'s check: a local database is the preview (only one sample there)', YA._full_allowed() is False)

    # 1. a passed sample starts everything by itself
    v, st = await tick()
    run = v['run'] or {}
    check('first look: the free "Card banao" done, then a sample of 12 by "auto", with the 1.2x money stop, no extra care',
          v['todo'] > 0 and run.get('kind') == 'sample' and run.get('by') == 'auto' and run.get('cards') == 12 and run.get('cap_x') == 1.2
          and run.get('care') is False and run.get('auto') is True and st.get('stage') == 'sample' and st.get('tries') == 1, (run, st))
    before = await key_subject()
    check('sample read: 12 cards, the plain reading', run['state'] == 'done' and len(SEEN) == 12 and not any(YP.CARE in s for s in SYSTEMS), run)
    v, st = await tick()
    j = st.get('judged') or {}
    names = {c['key']: c for c in j.get('checks', [])}
    check('the machine\'s five checks, all passed: full cards, chapter matched, level within one step, none stuck, key and subject the same',
          j.get('pass') and set(names) == {'full', 'chapter', 'level', 'stuck', 'key'} and all(c['ok'] for c in names.values())
          and names['chapter']['n'] > 0 and names['chapter']['value'] == 100 and names['stuck']['value'] == 0, j)
    check('the level check compared real sheet levels (High Chance cards in the sample, one step apart)', names['level']['n'] >= 1
          and names['level']['ok'], names['level'])
    ids = (await T.tejas_yaad_runs.find_one({'kind': 'sample'}))['ids']
    real = await T.tejas_yaad_cards.count_documents({'_id': {'$in': ids}, 'chapter': CH, 'sections': {'$in': ['PYQ', 'Chapter-wise']}})
    check('a label that is no chapter ("Previous-year paper") is never compared', names['chapter']['n'] == real, (names['chapter'], real))
    full = v['run'] or {}
    check('passed: the full run started by itself, paced, 1.2x, every card still to read; "Poora" never needed 10 "Theek"',
          st.get('stage') == 'full' and st.get('passed') is True and full.get('kind') == 'full' and full.get('pace') is True and full.get('cap_x') == 1.2
          and full.get('state') == 'done' and v['todo'] == 0, (st.get('stage'), full))
    check('key and subject never changed by the reading', before == {k: x for k, x in (await key_subject()).items() if k in before})
    v, st = await tick()
    flag = await T.tejas_site_flags.find_one({'_id': 'card_ai_students'}) or {}
    check('all read: stage done, "AI wale level aur tags students ko" On once by "auto"', st.get('stage') == 'done' and flag.get('on') is True
          and flag.get('by') == 'auto' and st.get('students_on_at'), (st.get('stage'), flag))
    await T.tejas_site_flags.update_one({'_id': 'card_ai_students'}, {'$set': {'on': False, 'by': 'owner'}})
    own, riya = await staff('owner'), await student('9' + str(int(time.time() * 1000))[-9:])
    r = await own.get('/api/admin/matched/yaad/padhai')
    a = r.json().get('auto') or {}
    check('status card (owner only, inside the reading\'s view): stage, the five checks, cards, money, nothing left',
          r.status_code == 200 and a.get('stage') == 'done' and len(a.get('checks') or []) == 5 and a['cards'] == {'total': 53, 'full': 53, 'left': 0, 'stuck': 0}
          and a['spent'] == 5.3 and a['finish'] is None and a['cap_x'] == 1.2 and a['students_on'] is True and a['preview'] is False, a)
    check('status card: a student gets 403', (await riya.get('/api/admin/matched/yaad/padhai')).status_code == 403)
    v, st = await tick()
    check('the owner\'s later Off stays Off', (await T.tejas_site_flags.find_one({'_id': 'card_ai_students'}))['on'] is False)

    # new questions are read by themselves
    from tejas import yaad_fill as YF
    from tejas import yaad_sync as YS
    await T.tejas_sets.insert_one(tset('TEST_P2', 'pyq', [q('TEST_P2-q1', 1, 'Physics', CH), q('TEST_P2-q2', 2, 'Chemistry', CH)]))
    await YS.sync()
    await YF.fill()
    n0 = len(SEEN)
    v, st = await tick()
    check('new questions: read by themselves, no press', v['todo'] == 0 and len(SEEN) - n0 == 2 and v['run']['by'] == 'auto', (v['todo'], len(SEEN) - n0))

    # stuck cards back in line once a night, three nights at most
    one = await T.tejas_yaad_cards.find_one({'ai_read.state': 'done'})
    await T.tejas_yaad_cards.update_one({'_id': one['_id']}, {'$set': {'ai_read': {'state': 'failed', 'why': 'TEST'}}, '$unset': {'ai_fields': ''}})
    await T.tejas_yaad_cards.update_one({'_id': one['_id']}, {'$set': {'card.state': 'needs_ai'}})
    await T.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$set': {'night': '2000-01-01'}})
    n0 = len(SEEN)
    v, st = await tick()
    c1 = await T.tejas_yaad_cards.find_one({'_id': one['_id']})
    check('night: the stuck card read again once (night counted)', len(SEEN) - n0 == 1 and c1['ai_read']['state'] == 'done' and c1.get('ai_nights') == 1, c1.get('ai_read'))
    n0 = len(SEEN)
    v, st = await tick()
    check('same night: not again', len(SEEN) == n0)
    await T.tejas_yaad_cards.update_one({'_id': one['_id']}, {'$set': {'ai_read': {'state': 'failed', 'why': 'TEST'}, 'ai_nights': 3, 'card.state': 'needs_ai'}})
    await T.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$set': {'night': '2000-01-01'}})
    v, st = await tick()
    c1 = await T.tejas_yaad_cards.find_one({'_id': one['_id']})
    check('after three nights: stays aside with its reason (no call)', len(SEEN) == n0 and c1['ai_read'] == {'state': 'failed', 'why': 'TEST'})

    # 2. a failed sample: once more with care, then stop
    await reset()
    MODE['chapter'] = 'TEST other chapter'
    v, st = await tick()
    first = set(v['run'] and (await T.tejas_yaad_runs.find_one({'_id': v['run']['_id']}))['ids'])
    v, st = await tick()
    names = {c['key']: c for c in (st.get('judged') or {}).get('checks', [])}
    run2 = await T.tejas_yaad_runs.find_one({'_id': v['run']['_id']})
    check('sample 1 fails the chapter check: sample 2 of new cards with more care', not names['chapter']['ok'] and names['chapter']['value'] == 0
          and st.get('tries') == 2 and st.get('care') is True and run2['kind'] == 'sample' and run2['care'] is True and not first & set(run2['ids'])
          and any(YP.CARE in s for s in SYSTEMS), (names.get('chapter'), st.get('tries')))
    v, st = await tick()
    n0 = len(SEEN)
    check('sample 2 fails too: stopped, reason shown, no full run', st.get('stage') == 'failed' and st.get('passed') is False and 'fail' in st.get('line', '')
          and v['run']['kind'] == 'sample', (st.get('stage'), st.get('line')))
    v, st = await tick()
    check('failed: nothing more is read, ever by itself (no third sample)', len(SEEN) == n0 and await T.tejas_yaad_runs.count_documents({}) == 2)

    # 3. the preview: one sample only
    await reset()
    YA.FULL['on'] = False
    await tick()
    v, st = await tick()
    check('preview: one passed sample, then it stops there (no full run)', st.get('stage') == 'preview' and st.get('passed') is True
          and await T.tejas_yaad_runs.count_documents({}) == 1 and v['todo'] > 0, st.get('stage'))
    YA.FULL['on'] = True

    # 4. guards on the full run: money, balance, useless replies, the owner, AITS, the day's share
    await reset()
    await tick()
    MODE['cost'] = 50.0
    v, st = await tick()
    check('money: past 1.2x the sample-made estimate the full run stops ("cap")', v['run']['kind'] == 'full' and v['run']['state'] == 'stopped'
          and v['run']['why'] == 'cap' and '1.2' in v['run']['note'], v['run'])
    MODE['cost'] = 0.1
    await T.tejas_yaad_runs.update_one({'_id': v['run']['_id']}, {'$set': {'finished_at': time.time() - 7200}})
    n0 = len(SEEN)
    v, st = await tick()
    check('the money stop is never undone by itself (an hour later too)', len(SEEN) == n0 and v['run']['state'] == 'stopped' and st.get('held') == 'cap')

    MODE['broke'] = True
    await YP.start('resume', 'owner')
    v = await settle()
    check('balance out: stopped as "balance", where it was', v['run']['state'] == 'stopped' and v['run']['why'] == 'balance', v['run'])
    MODE['broke'] = False
    n0 = len(SEEN)
    v, st = await tick()
    check('balance: not again within the hour', len(SEEN) == n0 and v['run']['state'] == 'stopped')
    await T.tejas_yaad_runs.update_one({'_id': v['run']['_id']}, {'$set': {'finished_at': time.time() - 3700}})
    left = v['todo']
    MODE['bad'] = True
    v, st = await tick()
    check('an hour later it carries on by itself; 3 useless replies stop it ("streak")', v['run']['state'] == 'stopped' and v['run']['why'] == 'streak'
          and len(SEEN) - n0 == 3, v['run'])
    MODE['bad'] = False
    await T.tejas_yaad_runs.update_one({'_id': v['run']['_id']}, {'$set': {'finished_at': time.time() - 3700}})
    day = datetime.now(YA.IST).date().isoformat()
    await T.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$set': {'again': {day: YA.AGAIN_A_DAY}}})
    n0 = len(SEEN)
    v, st = await tick()
    check('useless replies: at most six tries a day', len(SEEN) == n0 and v['run']['state'] == 'stopped')
    await T.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$set': {'again': {}}})

    # AITS writing first
    sid = 'TEST_aits_today'
    await T.tejas_sets.insert_one(tset(sid, 'mock', [], series_id='all-india-jee-2026-27', series_date=day))
    await T.tejas_attempts.insert_many([{'id': f'TEST_a{i}', 'set_id': sid, 'version': 1, 'status': 'active', 'user_id': f'TEST_u{i}',
                                         'started_at': time.time() - 60} for i in range(YP.BUSY)])
    YP._seen['at'] = -1e9
    n0 = len(SEEN)
    v, st = await tick()
    check(f'{YP.BUSY} students writing today\'s AITS: the reading pauses before the next card, the reason says so', v['run']['state'] == 'paused'
          and 'AITS' in v['run']['note'] and len(SEEN) == n0, v['run'])
    await T.tejas_attempts.update_many({'set_id': sid}, {'$set': {'status': 'submitted'}})
    YP._seen['at'] = -1e9

    # the day's share to the target
    YP.TARGET = datetime.now(UTC).date() + timedelta(days=200)
    await YP.resume()
    v = await settle()
    check('the day\'s share read: paused until tomorrow with the reason', v['run']['state'] == 'paused' and 'Aaj ka hissa' in v['run']['note'], v['run'])
    n0 = len(SEEN)
    await YP.resume()
    v = await settle()
    check('the upkeep the same day: no call past the share', len(SEEN) == n0 and v['run']['state'] == 'paused')
    YP.TARGET = datetime.now(UTC).date()
    await YP.resume()
    v = await settle()
    check('"tomorrow" (here: the target day itself): carries on to the end', v['run']['state'] == 'done' and v['todo'] == 0 and left > 0, v['run'])

    # the owner's Roko is never undone
    await T.tejas_sets.insert_one(tset('TEST_P3', 'pyq', [q(f'TEST_P3-q{i}', i, 'Physics', CH) for i in range(1, 7)]))
    await YS.sync()
    await YF.fill()
    MODE['sleep'] = 0.4
    await YA.tick()
    await asyncio.sleep(0.6)
    await YP.stop('owner')
    v = await settle()
    MODE['sleep'] = 0.0
    await T.tejas_yaad_runs.update_one({'_id': v['run']['_id']}, {'$set': {'finished_at': time.time() - 7200}})
    n0 = len(SEEN)
    v, st = await tick()
    check('"Roko": stays stopped (an hour later too)', v['run']['state'] == 'stopped' and v['run']['why'] == 'owner' and len(SEEN) == n0, v['run'])

    # a tick while another holds the lock: nothing, no error
    token = await YA.S.take(YA.LOCK, 60)
    await YA.tick()
    await YA.S.release(YA.LOCK, token)
    check('one look at a time (a second tick does nothing)', len(SEEN) == n0)
    check('no real model call at all', not REAL, len(REAL))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
