"""TEST-ONLY Phase 66b/66c (REQ-385..387, JRN-361..364): Score 650 on NEET UG end to end with the SYNTHETIC TEST bank
(backend/tejas/t200_sample.py, the layout of memory/neetlive/NEET_SCORE650_BANK_FORMAT.md): chunked upload, dry run (2 mocks x 180,
4 x 45 MCQ, DNA join, the original machine's double cut), Lagao, crop job, Crop Pass, five samples, Live 180 / 180 min / +4 / -1,
the student hub, a mock taken and graded, and every switch Off again. Replaces the JeeLive-PDF suites t200_dna307 / t200_machine308 on NeetLive.
Throw-away isolated DB, storage in memory, no AI. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/g7_s650_iso66.py
"""
import os
os.environ['TEJAS_SUITE_SITE'] = 'neet'
import asyncio, hashlib, sys, time, uuid  # noqa: E402
from pathlib import Path  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, err, staff, student  # noqa: E402,F401
from tejas.t200_sample import bank  # noqa: E402
from tejas import t200_papers as P, t200_store as S  # noqa: E402

A = '/api/admin/score200'
SUBJ = {'Physics': 45, 'Chemistry': 45, 'Botany': 45, 'Zoology': 45}


async def upload(c, role, name, raw):
    r = await c.post(A + '/files', json={'series': 'bloodline', 'role': role, 'filename': name, 'size': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    assert r.status_code == 200, r.text
    f = r.json()
    for n in range(f['parts']):
        part = raw[n * S.CHUNK:(n + 1) * S.CHUNK]
        assert (await c.put(f"{A}/files/{f['id']}/parts/{n}", params={'sha256': hashlib.sha256(part).hexdigest()}, content=part)).status_code == 200
    return f['id'], await c.post(f"{A}/files/{f['id']}/complete")


async def wait(fn, ok, limit, step=2):
    t = time.time()
    while time.time() - t < limit:
        v = await fn()
        if ok(v):
            return v
        await asyncio.sleep(step)
    return v


async def main():
    assert not H.leftover_real_handles()
    if hasattr(H, 'use_neet'):
        H.use_neet()
    own = await staff('owner')
    riya = await student('9' + str(uuid.uuid4().int)[:9])
    check('a student cannot open the Score 650 admin', (await riya.get(A)).status_code == 403)
    h0 = (await riya.get('/api/score200/home')).json()['series']
    check('student home: both tracks, none open', [(x['series'], x['live'], x['mocks']) for x in h0] == [('bloodline', False, 0), ('wingfire', False, 0)], h0)
    raw, xlsx, rows = bank(4)   # 4 mocks: enough of every cell for five different samples
    pdf, r = await upload(own, 'pdf', 'TEST_NEET_Bloodline_Question_Bank.pdf', raw)
    check('JRN-361 the TEST NEET bank PDF is kept', r.status_code == 200 and r.json()['state'] == 'kept', r.text[:200])
    meta, r = await upload(own, 'xlsx', 'TEST_NEET_Bloodline_DNA.xlsx', xlsx)
    check('the DNA Excel is kept', r.status_code == 200, r.text[:200])
    r = await own.post(A + '/imports', json={'series': 'bloodline', 'pdf': pdf, 'meta': meta})
    iid = r.json().get('id')
    imp = await wait(lambda: own.get(f'{A}/imports/{iid}'), lambda r: r.json()['state'] in ('ready', 'failed'), 280)
    v = imp.json(); sm = (v.get('report') or {}).get('summary') or {}
    print('checks', [(c['name'], c['ok'], c['value']) for c in sm.get('checks') or []], flush=True)
    check('JRN-361 dry run: 720 IDs, 4 mocks of 180 (from the bank, not 24), 180 a subject, MCQ only', v['state'] == 'ready' and sm.get('distinct') == 720 and sm.get('mocks') == 4
          and sm.get('by_subject') == {s: 180 for s in SUBJ} and sm.get('formats') == {'mcq': 720}, (v['state'], v.get('say'), {k: sm.get(k) for k in ('distinct', 'mocks', 'by_subject', 'formats')}))
    check('JRN-361 DNA join: every ID matched with its DNA record (keys, scores, chapters agree)', sm.get('matched') == 720 and sm.get('dna') == 'xlsx' and not sm.get('held') and not sm.get('unresolved'),
          {k: sm.get(k) for k in ('matched', 'held', 'unresolved', 'dna', 'reasons')})
    check('JRN-361 double cut: the original upload machine cut every question exactly like the Score 650 boxes; every release check passes',
          (sm.get('machine') or {}).get('differ') == 0 and (sm.get('machine') or {}).get('cut') == 720 and all(c['ok'] for c in sm.get('checks') or []), sm.get('machine'))
    check('dry run page shows one mock (180) a page; nothing students see is written', v['items_total'] == 720 and len(v['items']) == 180
          and await T.tejas_t200_items.count_documents({}) == 0 and await T.tejas_choice_papers.count_documents({}) == 0, (v['items_total'], len(v['items'])))
    r = await own.post(f'{A}/imports/{iid}/apply')
    check('Lagao: version 1; twice refused', r.status_code == 200 and r.json()['version'] == 1 and (await own.post(f'{A}/imports/{iid}/apply')).status_code == 409, r.text[:200])
    ov = await wait(lambda: own.get(A), lambda r: (r.json()['series']['bloodline']['crop'] or {}).get('state') in ('done', 'failed'), 280, 3)
    crop = ov.json()['series']['bloodline']['crop']
    if crop.get('failed'):
        print('crop error', (await T.tejas_t200_items.find_one({'crop_error': {'$exists': True}}, {'crop_error': 1}) or {}).get('crop_error'), flush=True)
    check('crop job done for all 720', crop.get('state') == 'done' and crop.get('done') == crop.get('total') == 720, {k: crop.get(k) for k in ('state', 'done', 'total')})
    ms = (await own.get(f'{A}/bloodline/mocks')).json()['mocks']
    check('JRN-362 4 mocks listed, none Live', [m['mock'] for m in ms] == [1, 2, 3, 4] and not any(m['status'] == 'live' for m in ms), [(m['mock'], m['status']) for m in ms])
    r = await own.post(f'{A}/bloodline/mocks/1/live', json={'on': True})
    check('Live refused before Crop Pass', r.status_code == 422 and 'Crop' in (err(r) or ''), (r.status_code, err(r)))
    g = (await own.get(f'{A}/bloodline/mocks/1')).json()
    check('gallery: 180 items, question + 4 option pieces + a solution picture each', len(g['items']) == 180 and all(len(x['pieces']) == 5 and x['solution'] for x in g['items']), len(g['items']))
    r = await own.post(f'{A}/bloodline/all/crop-pass', json={'note': 'TEST pass'})
    ms = (await own.get(f'{A}/bloodline/mocks')).json()['mocks']
    check('JRN-362 Crop Pass (sab ek saath): all 4 mocks passed', r.status_code == 200 and all(m.get('crop_passed') for m in ms), (r.status_code, r.text[:160]))
    r = await own.post(f'{A}/bloodline/all/samples')
    sv = (await own.get(f'{A}/bloodline/mocks/1/samples')).json()
    print('samples', r.text[:600], [(x.get('ok'), x.get('shortage', [])[:2], (x.get('check') or [])[:3]) for x in (sv.get('papers') or [])[:2]], flush=True)
    check('JRN-362 Recipe aur Samples: 5 inspection papers from the mock recipe, each re-checked clean, never issued to students', r.status_code == 200
          and len(sv.get('papers') or []) == 5 and all(x.get('ok') and not x.get('check') for x in sv['papers'])
          and await T.tejas_t200_issued.count_documents({}) == 0, (r.status_code, r.text[:160], list(sv)[:5]))
    rc = (await own.get(f'{A}/bloodline/recipes')).json()
    check('the recipe is 180 items, 45 a subject', any(sum((x.get('recipe') or x).get(s, {}).get('count', 0) for s in SUBJ) == 180 for x in (rc.get('recipes') or rc.get('mocks') or [rc])), str(rc)[:200])
    r = await own.post(f'{A}/bloodline/all/live', json={'mocks': [1, 2, 3, 4]})
    p = await T.tejas_choice_papers.find_one({'test_kind': P.KIND, 'score200.mock': 1}) or {}
    check('JRN-362 Live: 180 questions, 45 a subject, 180 min, +4 / -1 / 0, MCQ, the printed order', r.status_code == 200 and p.get('count') == 180 and p.get('counts') == SUBJ
          and p['rules']['minutes'] == 180 and (p['rules']['correct'], p['rules']['wrong'], p['rules']['skipped']) == (4, -1, 0)
          and all(q['type'] == 'mcq' for q in p['questions']) and [P.qid_of(q) for q in p['questions']] == [f'BL-01-{n:03d}' for n in range(1, 181)], (r.status_code, r.text[:160], p.get('count'), p.get('counts')))
    sp0 = (await riya.get('/api/score200/bloodline')).json()
    check('JRN-363 the student series stays shut until the series switch', sp0['live'] is False and sp0['live_mocks'] == [], sp0.get('live_mocks'))
    await own.put(f'{A}/bloodline/switches', json={'live': True})
    h = (await riya.get('/api/score200/home')).json()['series']
    check('JRN-363 home: Bloodline open with 4 mocks, NEET target 520, no "Score 200"', h[0]['live'] is True and h[0]['mocks'] == 4 and '520' in h[0]['tag'] and 'Score 200' not in str(h), h[0])
    sp = (await riya.get('/api/score200/bloodline')).json()
    grid = [(m['mock'], m['open']) for g2 in sp['phases'] for m in g2['mocks']]
    check('JRN-363 the series page lists the bank\'s 4 mocks (not 24), all open', grid == [(m, True) for m in (1, 2, 3, 4)], grid)
    pid = p['id']
    st = await riya.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex, 'device_checked': True}); a = st.json().get('data', st.json())
    key = {q['id']: q['answer'] for q in p['questions']}
    for n, q in enumerate(a.get('questions', [])):
        val = key[q['id']] if n < 100 else ('ABCD'[('ABCD'.index(key[q['id']]) + 1) % 4] if n < 140 else None)
        if val:
            await riya.put(f"/api/attempts/{a['id']}/answers/{q['id']}", json={'value': val, 'revision': 1, 'request_id': 'TEST' + uuid.uuid4().hex})
    await riya.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
    doc = await wait(lambda: T.tejas_attempts.find_one({'id': a['id']}), lambda d: (d or {}).get('status') == 'completed', 60, 1)
    s = (doc or {}).get('summary') or {}
    check('JRN-363 a mock taken: 100 right, 40 wrong, 40 blank -> 360 of 720', (s.get('score'), s.get('maximum')) == (360, 720), (st.status_code, s.get('score'), s.get('maximum')))
    for body in ({'live': False}, {'weightage_on': False}):
        await own.put(f'{A}/bloodline/switches', json=body)
    h = (await riya.get('/api/score200/home')).json()['series']
    check('every Score 650 switch Off again at the end', not any(x['live'] for x in h), h)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
