"""TEST-ONLY (testing agent iter 347): JeeLive bank / builder / print (pockets 2-4) access over HTTP on the disposable bridge (BRIDGE_EXTRA=bank_bridge_seed BRIDGE_PHONES=3).
Run: BRIDGE_OUT=/root/ta_bridge BRIDGE_PORT=8793 python -u tests/ta_bank_bridge_api.py"""
import asyncio, json
from ta_fees_bridge_api import B, C, D, RES, check, phone, pdf_text


async def main():
    own, teach, kid = [await phone(p) for p in B['phones'][:3]]
    await kid.put('/api/profile/display-name', json={'name': 'TEST Kiran Rao'})
    iid = D(await own.post('/api/institutes', json={'name': 'TEST_Bank Classes', 'city': 'Pune', 'exams': ['JEE Main']}))['id']
    su = f'/api/institutes/{iid}/setup'
    course = D(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = D(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    await own.post(f'/api/institutes/{iid}/people/staff', json={'phone': B['phones'][1], 'role': 'teacher'}); await teach.get('/api/institutes/mine')
    await kid.post('/api/institutes/join', json={'code': mb['code']})
    ov = D(await own.get(f'/api/institutes/{iid}/bank'))
    check('bank overview lists sources + cap 50', ov.get('sources') and ov['today']['cap'] == 50, (ov.get('today'), [s['id'] for s in ov.get('sources', [])]))
    src = next((s for s in ov['sources'] if s['count']), None)
    check('a source has questions', src, [(s['id'], s['count']) for s in ov['sources']])
    r = await kid.get(f'/api/institutes/{iid}/bank'); check('student bank 403', r.status_code == 403, r.status_code)
    r = await teach.get(f'/api/institutes/{iid}/bank'); check('teacher bank 200', r.status_code == 200, r.status_code)
    qs = D(await own.get(f'/api/institutes/{iid}/bank/questions', params={'source': src['id']}))
    toks = [q['token'] for q in qs['items']][:3]
    before = json.dumps(qs['items'][:3], sort_keys=True)
    qsub = D(await own.get(f'/api/institutes/{iid}/bank/questions', params={'source': src['id'], 'subject': 'Physics'}))
    check('subject filter only Physics', all(q['subject'] == 'Physics' for q in qsub['items']), [q['subject'] for q in qsub['items']])
    p = D(await own.post(f'/api/institutes/{iid}/papers', json={'title': 'TEST bank paper', 'subject': ''})).get('item') or {}
    pid = p.get('id'); print('paper', pid, p.get('revision'))
    r = await own.post(f'/api/institutes/{iid}/papers/{pid}/bank', json={'tokens': toks, 'revision': p.get('revision', 1)})
    check('add JeeLive questions to paper', r.status_code == 200 and D(r).get('added') == len(toks), r.text[:200])
    r = await own.post(f'/api/institutes/{iid}/papers/{pid}/bank', json={'tokens': toks, 'revision': D(r).get('revision', 1)})
    check('adding again adds 0', D(r).get('added') == 0, r.text[:150])
    rr = await own.get(f'/api/institutes/{iid}/papers/{pid}'); pp = D(rr).get('item') or D(rr)
    qs0 = pp.get('questions') or []
    check('paper holds copies', len(qs0) == len(toks), len(qs0))
    for what in ('questions', 'key', 'solutions'):
        r = await own.get(f'/api/institutes/{iid}/papers/{pid}/print/{what}')
        ok = r.status_code == 200 and r.content[:5] == b'%PDF-'
        sz = pdf_text(r.content)[1][:1] if ok else None
        check(f'print {what} PDF A4', ok and sz and abs(sz[0][0] - 595) <= 2, (r.status_code, sz, r.text[:120] if not ok else ''))
        r = await kid.get(f'/api/institutes/{iid}/papers/{pid}/print/{what}'); check(f'student print {what} 403', r.status_code == 403, r.status_code)
    r = await teach.get(f'/api/institutes/{iid}/papers/{pid}/print/key')
    print('teacher printing owner\'s (not given) paper key ->', r.status_code)
    after = D(await own.get(f'/api/institutes/{iid}/bank/questions', params={'source': src['id']}))
    check('source questions unchanged after copy', json.dumps([{k: v for k, v in q.items() if k != 'given_to'} for q in after['items'][:3]], sort_keys=True)
          == json.dumps([{k: v for k, v in q.items() if k != 'given_to'} for q in json.loads(before)], sort_keys=True), '')
    print(f'TOTAL {sum(ok for _, ok in RES)}/{len(RES)}'); print('FAILED:', [n for n, ok in RES if not ok])

asyncio.run(main())
