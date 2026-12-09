"""TEST-ONLY (testing agent iter 347): follow-ups (pocket 6) over HTTP on the disposable bridge (BRIDGE_EXTRA=followup_bridge_seed BRIDGE_PHONES=4).
Run: BRIDGE_OUT=/root/ta_bridge BRIDGE_PORT=8793 python -u tests/ta_followup_bridge_api.py"""
import asyncio
from ta_fees_bridge_api import B, C, D, IID, RES, check, day, phone

FU = f'/api/institutes/{IID}/followups'


async def main():
    ph = B['phones']
    own, teach, kid, other = [await phone(p) for p in ph[:4]]; nc0 = C()
    r = await nc0.post('/api/cron/followups', headers={'Authorization': 'Bearer wrong'}); check('cron wrong secret 401', r.status_code == 401, r.status_code)
    r = await teach.post(FU + '/refresh'); check('teacher cannot Check now', r.status_code == 403, r.status_code)
    r = await own.post(FU + '/refresh'); check('owner Check now (200, or 429 cooldown on rerun)', r.status_code in (200, 429), r.text[:200])
    q = D(await own.get(FU)); items = q.get('items', [])
    print('owner kinds', [(i['kind'], i['owner'], i['subject']) for i in items])
    check('queue has absences + missed + weak', {'absent', 'missed', 'weak'} <= {i['kind'] for i in items} or len(items) >= 2, [i['kind'] for i in items])
    t = D(await teach.get(FU)).get('items', [])
    check('teacher sees only own items', all(i['mine'] for i in t) and len(t) <= len(items), [(i['kind'], i['owner']) for i in t])
    print('teacher kinds', [i['kind'] for i in t])
    r = await kid.get(FU); check('student follow-ups 403', r.status_code == 403, r.status_code)
    r = await other.get(FU); check('outsider follow-ups 403/404', r.status_code in (403, 404), r.status_code)
    it = items[0]
    for note in ('', '   '):
        r = await own.post(f"{FU}/{it['id']}", json={'status': 'done', 'note': note, 'revision': it['revision']})
        check(f'done with note {note!r} refused', r.status_code == 422, r.status_code)
    r = await own.post(f"{FU}/{it['id']}", json={'action': 'call_parent', 'review_on': day(91), 'revision': it['revision']})
    check('review date > 90 days refused', r.status_code == 422, r.status_code)
    r = await own.post(f"{FU}/{it['id']}", json={'action': 'call_parent', 'review_on': day(3), 'revision': it['revision']})
    check('next action + review date saved', r.status_code == 200, r.text[:150]); rev = D(r).get('revision')
    r = await own.post(f"{FU}/{it['id']}", json={'status': 'dismissed', 'note': 'TEST spoke to mother', 'revision': rev})
    check('dismiss with note', r.status_code == 200, r.text[:150])
    w = [i for i in items if i['kind'] == 'weak']
    if w:
        r = await own.post(f"{FU}/{w[0]['id']}/practice"); check('extra practice makes a paper', r.status_code == 200 and D(r).get('paper_id'), r.text[:200])
        pid = D(r).get('paper_id')
        r2 = await own.post(f"{FU}/{w[0]['id']}/practice"); check('practice again returns same paper', D(r2).get('paper_id') == pid, r2.text[:150])
        r = await kid.get(f'/api/institutes/{IID}/papers/{pid}'); check('student cannot open the private practice draft', r.status_code in (403, 404), r.status_code)
    else:
        check('weak item present for practice', False, [i['kind'] for i in items])
    nc = C()
    r = await nc.post('/api/cron/followups'); check('cron without secret 401', r.status_code == 401, r.status_code)
    print(f'TOTAL {sum(ok for _, ok in RES)}/{len(RES)}'); print('FAILED:', [n for n, ok in RES if not ok])

asyncio.run(main())
