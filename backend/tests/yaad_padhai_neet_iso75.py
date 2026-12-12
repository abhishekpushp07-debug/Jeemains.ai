"""TEST-ONLY NeetLive Phase 75c (twin of yaad_padhai_iso1208 on the NEET pack, plus the money guards root asked for): the database's AI reading (Yaad › "Database ki padhai"). Throw-away isolated DB (dropped
at the end); the model is a script (no paid call; any real call fails the run). Proves: the price and time come first and need a "haan";
a mixed sample; "Poora" only after the sample and 10 "Theek"; a reading fills only empty fields; a card whose picture cannot come is never
sent; 3 useless replies in a row stop the run; a card failing twice is put aside and can be sent again alone or all together; the money
cap at 1.5x stops it; the owner's "Roko"; Yaad's daily limit pauses and the upkeep never spends past it; a card that comes later waits
for the owner's press; only the owner can see or press any of it.
Also: a server crash mid-read resumes with no double spend (the card whose call was out is put aside); a low Universal Key balance
stops with the owner's plain words; the three automatic switches Off; the models as the code names them; Matched's calls counted apart
from students'; the real spend counter 0.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/yaad_padhai_neet_iso75.py
"""
import asyncio
import os
import sys
import time
from pathlib import Path

os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, client, staff, student  # noqa: E402

from tejas import astra  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas import yaad_padhai as YP  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

REAL = []
astra._call = lambda *a, **k: REAL.append(1) or (_ for _ in ()).throw(RuntimeError('TEST: no real model call allowed'))
OPTS = {'A': '1', 'B': '2', 'C': '3', 'D': '4'}
FP = {'F1': 'TEST concept', 'F2': 'TEST situation', 'F3': 'NUMBERS', 'F4': 'TEST asked', 'F5': 'VALUE', 'F6': 'TEST route', 'F7': 'TEST step',
      'F8': 'TEST relation', 'F9': 'none', 'F10': 'STANDARD'}
GOOD = {'stem': 'TEST stem from the picture', 'options': ['1', '2', '3', '4'], 'visual': {'type': 'Diagram', 'description': 'TEST figure'},
        'paths': [{'family': 'TEST AI chapter', 'topic': 'TEST AI topic', 'subtopic_family': 'TEST AI sub'}], 'alt_families': [], 'fingerprint': FP,
        'ratings': {'concept_depth': 60, 'reasoning_load': 60, 'execution_load': 60, 'recall_demand': 60, 'interpretation': 60, 'trap_risk': 60},
        'key_agrees': True, 'problems': []}
MODE = {'kind': 'good', 'bad_ids': set(), 'cost': 0.1, 'sleep': 0.0, 'big': set()}
SEEN = []
NO_PIC = set()


def script(system, text, images):
    import json
    d = json.loads(text)
    SEEN.append(d['question_text'])
    if MODE['sleep']:
        time.sleep(MODE['sleep'])
    YP.SPENT[0] += 50.0 if d['question_text'] in MODE['big'] else MODE['cost']
    if MODE['kind'] == 'bad' or d['question_text'] in MODE['bad_ids']:
        return {'nonsense': True}, {'model': 'TEST-astra'}
    return GOOD, {'model': 'TEST-astra'}


async def fake_images(q):
    return [] if not q or not q.get('q_refs') or q['id'] in NO_PIC else ['data:image/png;base64,VEVTVA==']


YR.CALLS['db'] = script
A._images = fake_images


def q(qid, n, subject, pic=False):
    return {'id': qid, 'number': n, 'subject': subject, 'type': 'mcq', 'text': f'QA {qid} words', 'options': OPTS, 'answer': 'B', 'disposition': 'standard',
            **({'q_refs': [{'file_id': 'TEST_f', 'page': 1, 'x': n, 'y': 1, 'w': 10, 'h': 10}]} if pic else {})}


def tset(sid, title, kind, qs):
    return {'id': sid, 'title': title, 'display_title': title, 'exam': 'NEET UG', 'status': 'published', 'test_kind': kind, 'published_at': time.time() - 3600,
            'questions': qs}


async def seed():
    subs = ('Physics', 'Chemistry', 'Botany')
    await T.tejas_sets.insert_many([
        tset('TEST_P1', 'QA PYQ one', 'pyq', [q(f'TEST_P1-q{i}', i, subs[i % 3]) for i in range(1, 10)]),
        tset('TEST_P2', 'QA PYQ two', 'pyq', [q(f'TEST_P2-q{i}', i, subs[i % 3], pic=True) for i in range(1, 7)]),
        tset('TEST_C1', 'QA chapter one', 'chapter', [q(f'TEST_C1-q{i}', i, subs[i % 3]) for i in range(1, 7)])])
    await T.tejas_hc_settings.update_one({'_id': 'neet-ug'}, {'$set': {'open': {'Physics': True, 'Chemistry': False, 'Botany': False, 'Zoology': False}}}, upsert=True)
    await T.tejas_hc_items.insert_one({'_id': 'TEST_hc1', 'id': 'TEST_hc1', 'subject': 'Physics', 'removed': False, 'chapter': 'TEST Optics', 'score': 55,
                                       'level': 'hard', 'source_number': 1, 'added_at': time.time(), 'question': q('x1', 1, 'Physics')})


async def settle(limit=60):
    for _ in range(limit * 10):
        v = await YP.view()
        if not v['busy'] and (v['run'] or {}).get('state') != 'running':
            return v
        await asyncio.sleep(0.1)
    return await YP.view()


async def card(qid):
    return await T.tejas_yaad_cards.find_one({'locations.question_id': qid}) or {}


async def main():
    await seed()
    own, riya, anon = await staff('owner'), await student('9' + str(int(time.time() * 1000))[-9:]), client()
    P = '/api/admin/matched/yaad/padhai'
    check('door: anonymous 401, student 403 (view, start, stop, retry, review)', (await anon.get(P)).status_code == 401 and (await riya.get(P)).status_code == 403
          and (await riya.post(P + '/start', json={'kind': 'sample', 'confirm': True})).status_code == 403 and (await riya.post(P + '/stop', json={})).status_code == 403
          and (await riya.post(P + '/retry', json={'ids': []})).status_code == 403
          and (await riya.post('/api/admin/matched/yaad/cards/Y' + '0' * 20 + '/review', json={'ok': True})).status_code == 403)
    assert not await T.tejas_yaad_settings.find_one({'_id': 'yaad', 'synced_at': {'$exists': True}})
    r = await own.get('/api/admin/matched/yaad')
    v = r.json()
    check('Yaad never brought in: the first view takes the cards in, so the cost line is true on load (cards left > 0, not "kuch baaki nahi")',
          r.status_code == 200 and v['cost']['left'] > 0 and v['cards'] == v['cost']['left'] and v.get('synced_at'), (v.get('cost'), v.get('cards')))
    r = await own.post(P + '/start', json={'kind': 'sample', 'confirm': True})
    check('before "Card banao": no reading (409, says why)', r.status_code == 409 and 'Card banao' in r.text, r.text[:200])
    await own.post('/api/admin/matched/yaad/cards/build', json={})
    v = (await own.get(P)).json()
    check('price first: 22 cards to read (the High Chance card has a sheet level but no tags), estimate from the one-question check',
          v['todo'] == 22 and v['rate'] == {'cost': 0.12, 'seconds': 20, 'from': 'preflight', 'read': 0} and v['estimate']['sample'] ==
          {'cards': 22, 'cost': 2.64, 'cap': 3.96, 'minutes': 7, 'days': 1, 'from': 'preflight'}, v)
    SW = '/api/admin/matched/yaad/switch'
    r = await own.put(SW, json={'on': True})
    check('"Padhai chalao" with a price: it asks first (shows the cost), nothing switched On', r.status_code == 200 and r.json().get('need_confirm') and r.json()['estimate']['cost'] > 0
          and '$' in r.json()['message'] and not (await T.tejas_yaad_settings.find_one({'_id': 'yaad'}) or {}).get('on'), r.text[:300])
    check('"Poora" waits for the sample', v['can'] == {'sample': True, 'full': False} and 'namoona' in v['why_not_full'], v['can'])
    check('start needs the "haan"', (await own.post(P + '/start', json={'kind': 'sample', 'confirm': False})).status_code == 422)
    check('full refused before the sample (409)', (await own.post(P + '/start', json={'kind': 'full', 'confirm': True})).status_code == 409)

    YP.SAMPLE = 12
    picks = await YP.sample_ids()
    groups = set()
    for i in picks:
        c = await T.tejas_yaad_cards.find_one({'_id': i})
        groups.add((c['sections'][0], c['subject'], bool(c.get('pictures'))))
    check('sample: mixed, every group of section x subject x picture there', len(picks) == 12 and len(groups) == 10, (len(picks), groups))
    pic = await T.tejas_yaad_cards.find_one({'_id': {'$in': picks}, 'pictures': True}, sort=[('_id', 1)])
    pic_q = pic['locations'][0]['question_id']
    NO_PIC.add(pic_q)
    r = await own.post(P + '/start', json={'kind': 'sample', 'confirm': True})
    check('sample starts', r.status_code == 200 and r.json()['run']['kind'] == 'sample' and r.json()['run']['cards'] == 12, r.text[:300])
    v = await settle()
    run = v['run']
    check('sample done: 11 read, 1 put aside for its missing picture (no call), 11 calls, $1.10, times saved',
          run['state'] == 'done' and run['read'] == 11 and run['held'] == 1 and run['calls'] == 11 and run['cost'] == 1.1 and len(SEEN) == 11, run)
    held = await card(pic_q)
    check('picture missing: never sent, kept aside with the reason', (held.get('ai_read') or {}).get('state') == 'held' and held['ai_read']['why'] == 'picture'
          and f'QA {pic_q} words' not in SEEN, held.get('ai_read'))
    one = await T.tejas_yaad_cards.find_one({'_id': {'$in': picks}, 'ai_read.state': 'done', 'pictures': True})
    cf = one.get('card') or {}
    check('a read card: tags, path and level (formula on the reading\'s six ratings) filled; picture words kept; the old reading slot filled',
          cf.get('tags', {}).get('from') == 'ai:Yaad' and cf.get('level') == {'value': 'extremely_hard', 'from': 'formula'} and cf.get('state') == 'full'
          and one.get('figure', {}).get('text') == 'TEST stem from the picture' and one.get('read', {}).get('by') == 'db', (cf, one.get('read')))
    v = (await own.get(P)).json()
    check('price now from what was measured', v['rate']['from'] == 'measured' and v['rate']['cost'] == 0.1 and v['rate']['read'] == 11, v['rate'])
    check('"Poora" still waits for 10 "Theek"', not v['can']['full'] and '10' in v['why_not_full'], v['why_not_full'])
    r = await own.post(f"/api/admin/matched/yaad/cards/{held['_id']}/review", json={'ok': True})
    check('review: only on a read card (409 on the held one)', r.status_code == 409, r.text[:200])
    done = [c['_id'] async for c in T.tejas_yaad_cards.find({'_id': {'$in': picks}, 'ai_read.state': 'done'}, {'_id': 1})]
    for i in done[:10]:
        await own.post(f'/api/admin/matched/yaad/cards/{i}/review', json={'ok': True})
    await own.post(f'/api/admin/matched/yaad/cards/{done[10]}/review', json={'ok': False, 'note': 'TEST wrong chapter'})
    v = (await own.get(P)).json()
    check('after 10 "Theek" and 1 "Galat": "Poora" opens', v['sample']['ok'] == 10 and v['sample']['bad'] == 1 and v['can']['full'], v['sample'])
    r = await own.get('/api/admin/matched/yaad/cards/list', params={'only': 'sample'})
    check('Card dekho: "Namoona" lists the 12', r.json()['total'] == 12, r.json()['total'])

    # 3 useless replies stop the run
    MODE['kind'], n0 = 'bad', len(SEEN)
    r = await own.post(P + '/start', json={'kind': 'full', 'confirm': True})
    v = await settle()
    check('3 useless replies in a row: the run stops itself with the reason; nothing failed for good (each had one try)',
          v['run']['state'] == 'stopped' and '3 jawab' in v['run']['note'] and len(SEEN) - n0 == 3 and v['run']['failed'] == 0
          and await T.tejas_yaad_cards.count_documents({'ai_try': 1}) == 3, v['run'])
    # resume: a card failing twice is put aside; the rest are read
    MODE['kind'] = 'good'
    rest = await T.tejas_yaad_cards.find_one({'_id': {'$nin': picks}, 'ai_read': {'$exists': False}, 'card.state': 'needs_ai'}, sort=[('_id', 1)])
    bad_q = rest['locations'][0]['question_id']
    MODE['bad_ids'] = {f'QA {bad_q} words'}
    r = await own.post(P + '/start', json={'kind': 'resume', 'confirm': True})
    v = await settle()
    bad = await card(bad_q)
    check('resume: the rest read; the card failing twice put aside as failed', v['run']['state'] == 'done' and v['todo'] == 0
          and (bad.get('ai_read') or {}).get('state') == 'failed' and v['failed'] == 1 and v['held'] == 1, (v['run'], bad.get('ai_read')))
    check('sheet first: the High Chance level stays the sheet\'s; the reading only gave its tags', (await card('TEST_hc1'))['card']['level'] ==
          {'value': 'hard', 'from': 'sheet:High Chance'} and (await card('TEST_hc1'))['card']['tags']['from'] == 'ai:Yaad')
    # retry one, then all
    MODE['bad_ids'] = set()
    r = await own.post(P + '/retry', json={'ids': [bad['_id']]})
    v = await settle()
    check('retry one: only that card read again', v['run']['kind'] == 'retry' and v['run']['cards'] == 1 and (await card(bad_q))['ai_read']['state'] == 'done', v['run'])
    NO_PIC.clear()
    r = await own.post(P + '/retry', json={'ids': []})
    v = await settle()
    check('retry all: the held picture card read now that its picture comes', v['run']['cards'] == 1 and (await card(pic_q))['ai_read']['state'] == 'done'
          and v['failed'] == 0 and v['held'] == 0, v['run'])

    # a card that comes later waits for the owner
    await T.tejas_sets.insert_one(tset('TEST_P3', 'QA PYQ three', 'pyq', [q('TEST_P3-q1', 1, 'Physics'), q('TEST_P3-q2', 2, 'Chemistry')]))
    await own.post('/api/admin/matched/yaad/cards/build', json={})
    n0 = len(SEEN)
    await YP.resume()
    await asyncio.sleep(0.5)
    v = (await own.get(P)).json()
    check('new cards wait: counted as still to read, the upkeep starts nothing, no call', v['todo'] == 2 and len(SEEN) == n0 and v['run']['state'] == 'done', v['todo'])

    # money cap 1.5x
    MODE['big'] = {'QA TEST_P3-q1 words', 'QA TEST_P3-q2 words'}
    r = await own.post(P + '/start', json={'kind': 'full', 'confirm': True})
    v = await settle()
    check('money cap: a reply costing far past 1.5x the estimate stops the run before the next card', v['run']['state'] == 'stopped' and 'Kharcha' in v['run']['note']
          and v['run']['read'] == 1 and v['todo'] == 1, v['run'])
    MODE['big'] = set()

    # the owner's Roko
    await T.tejas_sets.insert_one(tset('TEST_P4', 'QA PYQ four', 'pyq', [q(f'TEST_P4-q{i}', i, 'Physics') for i in range(1, 6)]))
    await own.post('/api/admin/matched/yaad/cards/build', json={})
    MODE['sleep'] = 0.4
    r = await own.post(P + '/start', json={'kind': 'full', 'confirm': True})
    check('one run at a time (409 while running)', (await own.post(P + '/retry', json={'ids': []})).status_code == 409)
    await asyncio.sleep(0.6)
    await own.post(P + '/stop', json={})
    v = await settle()
    check('Roko: stops after the card in hand; what was read is kept', v['run']['state'] == 'stopped' and 'roka' in v['run']['note'] and 0 < v['run']['read'] < 6, v['run'])
    MODE['sleep'] = 0.0

    # Yaad's daily limit pauses; the upkeep carries on only within it
    await T.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'calls_a_day': 1}})
    n0 = len(SEEN)
    r = await own.post(P + '/start', json={'kind': 'resume', 'confirm': True})
    v = await settle()
    check('daily limit: the run pauses with the reason, no call past the limit', v['run']['state'] == 'paused' and 'seema' in v['run']['note'] and len(SEEN) == n0, v['run'])
    await YP.resume()
    v = await settle()
    check('upkeep: tries again, still within the limit (no call), still paused', v['run']['state'] == 'paused' and len(SEEN) == n0, v['run'])
    await T.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'calls_a_day': 600}})
    await YP.resume()
    v = await settle()
    check('upkeep after the limit is raised: the owner\'s run carries on to the end', v['run']['state'] == 'done' and v['todo'] == 0, v['run'])
    # --- NeetLive money guards ---
    from tejas import astra as AS, matched_store as MSt, yaad_read as YRd
    st = await MSt.settings()
    check('the three automatic switches are Off: "AI apne aap padhe", "Kam wale mock ki extra jaanch", "Doosra AI checker (Claude)"',
          st['ai_on'] is False and st['extra_on'] is False and st['second_on'] is False and not (await T.tejas_yaad_settings.find_one({'_id': 'yaad'}) or {}).get('on'),
          {k: st[k] for k in ('ai_on', 'extra_on', 'second_on')})
    check('models exactly as the code names them (no swap): reader gpt-6-astra, Yaad Opus claude-opus-5-5',
          (await own.get(P)).json()['model'] == AS.MODEL == 'gpt-6-astra' and YRd.OPUS == ('anthropic', 'claude-opus-5-5'), (AS.MODEL, YRd.OPUS))
    # crash mid-read: the card whose call was out is put aside, never paid for twice
    await T.tejas_sets.insert_one(tset('TEST_P5', 'QA PYQ five', 'pyq', [q(f'TEST_P5-q{i}', i, 'Botany') for i in range(1, 4)]))
    await own.post('/api/admin/matched/yaad/cards/build', json={})
    c1 = await card('TEST_P5-q1')
    await T.tejas_yaad_cards.update_one({'_id': c1['_id']}, {'$set': {'ai_inflight': {'run': 'TEST_crashed', 'at': time.time()}}})   # as a crash leaves it
    n0 = len(SEEN)
    r = await own.post(P + '/start', json={'kind': 'full', 'confirm': True})
    v = await settle()
    c1 = await card('TEST_P5-q1')
    check('crash mid-read: the next press puts the in-flight card aside (no second paid call) and reads the rest once',
          r.status_code == 200 and c1['ai_read']['state'] == 'held' and c1['ai_read']['why'] == 'crash' and 'ai_inflight' not in c1 and len(SEEN) == n0 + 2
          and 'QA TEST_P5-q1 words' not in SEEN[n0:], (c1.get('ai_read'), SEEN[n0:]))
    check('no card is left marked in flight after a run', not await T.tejas_yaad_cards.count_documents({'ai_inflight': {'$exists': True}}))
    # low Universal Key balance: plain words for the owner
    await T.tejas_sets.insert_one(tset('TEST_P6', 'QA PYQ six', 'pyq', [q(f'TEST_P6-q{i}', i, 'Chemistry') for i in range(1, 3)]))
    await own.post('/api/admin/matched/yaad/cards/build', json={})
    keep = YR.CALLS['db']
    YR.CALLS['db'] = lambda *a: (_ for _ in ()).throw(AS.AstraUnavailable('AI provider balance or spending allowance is unavailable.'))
    await own.post(P + '/start', json={'kind': 'full', 'confirm': True})
    v = await settle()
    YR.CALLS['db'] = keep
    check('low key balance: the run stops with "Profile → Manage plan → Universal Key → Add Balance"', v['run']['state'] == 'stopped'
          and 'Profile → Manage plan → Universal Key → Add Balance' in v['run']['note'] and v['todo'] == 2, v['run'])
    day = await YRd.today()
    check("Matched's own calls are counted apart from students' (the students' AI budget untouched)", day.get('taken', 0) > 0
          and not await T.tejas_ai_settings.count_documents({}) and 'tejas_astra_budget' not in await T.list_collection_names(), day)
    pv = (await own.get(P)).json()
    check('price per card: measured from the finished reads, and the price of what is left is cards x that', pv['rate']['from'] == 'measured' and pv['rate']['cost'] > 0
          and pv['estimate']['full']['cost'] == round(pv['todo'] * pv['rate']['cost'], 2), (pv['rate'], pv['estimate']['full'], pv['todo']))
    real_rates = YP.rates
    async def free():
        return {'cost': 0.0, 'seconds': 1, 'from': 'measured', 'read': 9}
    YP.rates = free
    try:
        r = await own.put(SW, json={'on': True})
    finally:
        YP.rates = real_rates
    check('"Padhai chalao" when it costs 0: no confirm needed, it switches On', r.status_code == 200 and r.json().get('on') is True and not r.json().get('need_confirm'), r.text[:200])
    await own.put(SW, json={'on': False})
    YP.rates = lambda: real_rates() if False else _paid()
    async def _paid():
        return {'cost': 0.5, 'seconds': 1, 'from': 'measured', 'read': 9}
    from tejas import yaad_sync as YSy
    real_cost = YSy.cost
    async def left5(used):
        return {**(await real_cost(used)), 'left': 5}   # cards left to read: it costs money again
    YSy.cost = left5
    try:
        r1 = await own.put(SW, json={'on': True})
        r2 = await own.put(SW, json={'on': True, 'confirm': True})
    finally:
        YP.rates, YSy.cost = real_rates, real_cost
        await own.put(SW, json={'on': False})
    check('with a price, "Haan, padho" (confirm) switches it On; the press is audited as confirmed', r1.json().get('need_confirm') and r2.json().get('on') is True
          and await T.tejas_audits.count_documents({'action': 'Matched Yaad switch', 'detail': 'on (confirmed)'}) == 1, (r1.text[:150], r2.text[:150]))
    check('a student cannot press it', (await riya.put(SW, json={'on': True, 'confirm': True})).status_code == 403)
    check('no real model call at all: the real spend counter stays 0', not REAL, len(REAL))
    au = await T.tejas_audits.count_documents({'action': {'$regex': '^Matched Yaad (reading|card review)'}})
    check('audit: every press written', au >= 15, au)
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
