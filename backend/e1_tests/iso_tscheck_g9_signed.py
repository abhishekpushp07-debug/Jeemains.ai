"""TEST-ONLY independent signed-request checks (tester, Phase 83). Run ONLY via:
cd /app/backend && EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND bash /root/p2/solo.sh python -u e1_tests/iso_tscheck_g9_signed.py
Isolated DB via the harness; HMAC is built here from WITCIRCLE_FEED_V1.md text."""
import asyncio, hashlib, hmac, os, sys, time, uuid, re, json
from urllib.parse import urlencode
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, '/app/backend/tests'); sys.path.insert(0, '/app/backend')
from book_publishing_iso170 import H, mkstaff, client  # noqa
from publish_neet_iso35 import student  # noqa
from tejas import structure, exam_site, feed_build as FB, feed_core as FC  # noqa
KEY = 'TEST-tscheck-g9-' + uuid.uuid4().hex
R = []
def ok(name, cond, info=''):
    R.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, '' if cond else str(info)[:300])
def sig(path, params, key=KEY, ts=None, nonce=None):
    ts = str(int(ts if ts is not None else time.time())); nonce = nonce or uuid.uuid4().hex
    q = urlencode(sorted((k, str(v)) for k, v in params.items()))
    m = f'{ts}\n{nonce}\nGET\n{path}\n{q}'.encode()
    return {'X-Feed-Timestamp': ts, 'X-Feed-Nonce': nonce, 'X-Feed-Signature': hmac.new(key.encode(), m, hashlib.sha256).hexdigest()}
async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); FC.REFRESH_SECONDS = 0
    own, _ = await mkstaff('owner', 'tsc83'); kid = await student('T83X'); anon = client()
    qs = [{'id': f'TQ{i}', 'number': i, 'type': 'mcq', 'subject': ['Physics','Chemistry','Botany','Zoology'][(i-1)//45], 'text': f'q{i}',
           'options': {k: k for k in 'ABCD'}, 'answer': 'ABCD'[(i-1) % 4], 'solution': 'secret-sol'} for i in range(1, 181)]
    await H.TDB.tejas_sets.insert_one({'id': 'TSC_P1', 'status': 'published', 'audience': 'all', 'title': 'NEET tscheck mock', 'version': 1, 'revision': 1,
        'created_at': time.time() - 100, 'exam': 'NEET UG', 'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock', 'questions': qs,
        'rules': {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0}, 'source': 'TEST', 'attribution': 'TEST', 'rights_confirmed': True})
    r = await own.put('/api/admin/witcircle-feed', json={'on': True}); ok('switch On without key -> 409', r.status_code == 409, r.status_code)
    os.environ[FC.KEY_ENV] = KEY
    r = await own.put('/api/admin/witcircle-feed', json={'on': True}); ok('switch On with key -> 200', r.status_code == 200, r.text)
    p = '/api/feed/v1/papers'; prm = {'cursor': '0', 'limit': '500'}
    good = await anon.get(p, params=prm, headers=sig(p, prm)); ok('own-signed papers pull 200', good.status_code == 200, good.text[:200])
    body = good.json(); items = [i for i in body.get('items', []) if i.get('id') == 'TSC_P1']
    ok('TSC_P1 fed with 180 = 45x4 MCQ A-D', items and items[0]['count'] == 180 and all(q['type'] == 'mcq' and set(q['options']) == set('ABCD') for q in items[0]['questions'])
       and [sum(q['subject'] == s for q in items[0]['questions']) for s in ['Physics','Chemistry','Botany','Zoology']] == [45]*4, items[:1] and items[0].get('count'))
    txt = json.dumps(body); ok('no answer/solution in papers feed', 'secret-sol' not in txt and '"answer"' not in txt and '"solution"' not in txt)
    h = sig(p, prm); bad = {'unsigned': {}, 'wrong key': sig(p, prm, key='nope'), 'ts 6 min old': sig(p, prm, ts=time.time() - 360)}
    for n, hh in bad.items():
        rr = await anon.get(p, params=prm, headers=hh); ok(f'{n} -> 401 no data', rr.status_code == 401 and 'items' not in rr.text, rr.status_code)
    r1 = await anon.get(p, params=prm, headers=h); r2 = await anon.get(p, params=prm, headers=h)
    ok('replayed nonce -> 401', r1.status_code == 200 and r2.status_code == 401, (r1.status_code, r2.status_code))
    ok('student session -> 401', (await kid.get(p, params=prm)).status_code == 401)
    ok('owner session -> 401', (await own.get(p, params=prm)).status_code == 401)
    rr = await anon.get('/api/feed/v1/nosuch', params=prm, headers=sig('/api/feed/v1/nosuch', prm)); ok('unknown feed On -> 404', rr.status_code == 404, rr.status_code)
    cur = str(body['cursor']); pd = {'cursor': cur, 'limit': '500'}
    d = await anon.get(p, params=pd, headers=sig(p, pd)); ok('delta after cursor has no TSC_P1', d.status_code == 200 and not [i for i in d.json()['items'] if i['id'] == 'TSC_P1'], d.text[:200])
    await H.TDB.tejas_sets.update_one({'id': 'TSC_P1'}, {'$set': {'owner_unlive': True}})
    d = await anon.get(p, params=pd, headers=sig(p, pd)); its = d.json().get('items', [])
    ok('hidden paper -> tombstone {id,gone:true}', {'id': 'TSC_P1', 'gone': True} in its, its[:3])
    c = (await own.get('/api/admin/witcircle-feed')).text
    ok('owner card/log has no key, sig or nonce', KEY not in c and h['X-Feed-Signature'] not in c and h['X-Feed-Nonce'] not in c)
    ok('student 403 on card', (await kid.get('/api/admin/witcircle-feed')).status_code == 403)
async def run():
    try: await main()
    except Exception as e:
        import traceback; traceback.print_exc(); ok('no exception', False, repr(e))
    finally: os.environ.pop(FC.KEY_ENV, None)
    f = [x for x in R if not x[1]]; print(f'TOTAL {len(R)} PASS {len(R)-len(f)} FAIL {len(f)}')
asyncio.run(run())
