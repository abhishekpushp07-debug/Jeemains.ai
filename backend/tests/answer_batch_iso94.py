"""TEST-ONLY Phase 94 (REQ-496–500, 504, 506, 508, 509; JRN-446–448, 452, 456): the batched answer save. Isolated NEET database only.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/answer_batch_iso94.py"""
import asyncio, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import paper, RULES  # noqa: E402
from tejas import structure, exam_site, answer_batch as AB  # noqa: E402

BH = {'X-NL-Batch': '1'}


async def student():
    c = client()
    r = await c.post('/api/auth/phone/signup', json={'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    assert r.status_code == 200, r.text
    return c


def body(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) and 'meta' in j else j


async def start(c, sid):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'p94-' + uuid.uuid4().hex[:10], 'device_checked': True})
    assert r.status_code == 200, r.text
    return body(r)


def item(qid, value, rev, marked=False):
    return {'question_id': qid, 'value': value, 'marked': marked, 'revision': rev, 'request_id': str(uuid.uuid4())}


async def batch(c, aid, items, bid=None, headers=BH):
    return await c.post(f'/api/attempts/{aid}/answers/batch', json={'batch_id': bid or str(uuid.uuid4()), 'answers': items}, headers=headers)


async def ops(since, coll='tejas_attempts'):
    rd = wr = 0
    async for d in H.TDB['system.profile'].find({'ns': f'{H.TEST_DB}.{coll}', 'ts': {'$gte': since}}, {'op': 1, 'command': 1}):
        c = d.get('command') or {}
        if d.get('op') in ('query', 'getmore') or any(k in c for k in ('find', 'aggregate', 'count')):
            rd += 1
        elif d.get('op') in ('update', 'insert') or any(k in c for k in ('findAndModify', 'update', 'insert')):
            wr += 1
    return rd, wr


async def result(c, aid):
    for _ in range(100):
        r = await c.get(f'/api/attempts/{aid}/results')
        if r.status_code == 200 and (body(r) or {}).get('summary'):
            sm = body(r)['summary']
            return {**sm, 'attempted': (sm.get('correct') or 0) + (sm.get('incorrect') or 0)}
        await asyncio.sleep(0.1)
    raise AssertionError('no result')


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    exam_site.SITE['start_limit'] = None
    oc, _ = await mkstaff('owner', 'own94')
    sid = await mkset('P94 TEST mock', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                      rules=dict(RULES), live_enabled=True, catalog_order=1)

    # JRN-446 / REQ-496: flag Off (JeeLive) or no header -> 404, and the one-answer save is unchanged
    old, new = await student(), await student()
    ao, an = await start(old, sid), await start(new, sid)
    q = [x['id'] for x in ao['questions']]
    exam_site.SITE['batch_save'] = False
    r = await batch(new, an['id'], [item(q[0], 'A', 1)])
    check('REQ-496: flag Off (JeeLive) -> 404, nothing saved', r.status_code == 404, r.status_code)
    exam_site.SITE['batch_save'] = True
    r = await batch(new, an['id'], [item(q[0], 'A', 1)], headers={})
    check('REQ-496: no opt-in header -> 404', r.status_code == 404, r.status_code)
    r = await old.put(f"/api/attempts/{ao['id']}/answers/{q[0]}", json={'value': 'A', 'revision': 1, 'request_id': str(uuid.uuid4())})
    v = body(r)
    check('REQ-496: the one-answer save, flag On, answers in its old shape', r.status_code == 200 and set(v) == {'accepted', 'server_now', 'current_revision', 'duplicate', 'command_state', 'deadline'}
          and list(v['accepted']) == ['value', 'marked', 'confidence', 'revision', 'request_id', 'normalized_value', 'accepted_at', 'server_seq'], (list(v), list(v.get('accepted', {}))))

    # same answers by both paths -> the stored answer is the same shape, field for field
    r = await batch(new, an['id'], [item(q[0], 'A', 1)])
    d = body(r)
    so = (await H.TDB.tejas_attempts.find_one({'id': ao['id']}))['answers'][q[0]]
    sn = (await H.TDB.tejas_attempts.find_one({'id': an['id']}))['answers'][q[0]]
    check('stored answer: same fields in the same order as the one-answer save', list(so) == list(sn) and so['normalized_value'] == sn['normalized_value'] == 'A', (list(so), list(sn)))
    check('batch reply: the server answer per question + applied list', r.status_code == 200 and d['applied'] == [q[0]] and d['answers'][q[0]]['request_id'] == sn['request_id'] and d['duplicate'] is False, d)

    # JRN-447 / REQ-497: 10 answers, two changed, sent as 3 batches -> the final choices; one write per batch, no attempt read
    await H.TDB.command('profile', 0); await H.TDB.drop_collection('system.profile')
    await H.TDB.create_collection('system.profile', capped=True, size=64 * 1024 * 1024); await H.TDB.command('profile', 2)
    t0 = datetime.now(timezone.utc)
    final = {}
    r1 = await batch(new, an['id'], [item(q[i], 'ABCD'[i % 4], 1) for i in range(1, 5)])
    r2 = await batch(new, an['id'], [item(q[i], 'ABCD'[i % 4], 1) for i in range(5, 11)] + [item(q[2], 'D', 2)])
    r3 = await batch(new, an['id'], [item(q[7], 'A', 2, marked=True)])
    rd, wr = await ops(t0)
    await H.TDB.command('profile', 0)
    for i in range(1, 11):
        final[q[i]] = 'ABCD'[i % 4]
    final[q[2]], final[q[7]] = 'D', 'A'
    st = (await H.TDB.tejas_attempts.find_one({'id': an['id']}))['answers']
    check('JRN-447: 3 batches carry 10 answers + 2 changes; the server holds every final choice', all(x.status_code == 200 for x in (r1, r2, r3))
          and all(st[k]['normalized_value'] == v for k, v in final.items()) and st[q[7]]['marked'] is True, {k[:4]: st.get(k, {}).get('normalized_value') for k in final})
    check('REQ-500: one update per batch, no read of the attempt first (warm)', (rd, wr) == (0, 3), (rd, wr))

    # JRN-448 / REQ-498: the same batch twice -> applied once
    bid = str(uuid.uuid4()); its = [item(q[20], 'B', 1)]
    x1, x2 = await batch(new, an['id'], its, bid), await batch(new, an['id'], its, bid)
    doc = await H.TDB.tejas_attempts.find_one({'id': an['id']})
    check('REQ-498: the same batch twice -> applied once (one command counted)', x1.status_code == x2.status_code == 200 and body(x2)['duplicate'] is True
          and body(x2)['applied'] == [q[20]] and doc['answers'][q[20]]['revision'] == 1, (body(x2), doc['answers'][q[20]]))
    cc = doc['command_count']
    x3 = await batch(new, an['id'], [item(q[20], 'C', 1)], bid)
    check('the same batch id with different content -> 409 (as the one-answer save)', x3.status_code == 409, x3.status_code)
    # REQ-499: an older batch after a newer one -> the newer answer stays
    n1 = await batch(new, an['id'], [item(q[21], 'C', 3)])
    n0 = await batch(new, an['id'], [item(q[21], 'A', 2)])
    doc = await H.TDB.tejas_attempts.find_one({'id': an['id']})
    check('REQ-499: an older batch (rev 2) after a newer one (rev 3) -> the newer answer is kept, nothing counted', n1.status_code == n0.status_code == 200
          and body(n0)['applied'] == [] and doc['answers'][q[21]]['normalized_value'] == 'C' and doc['answers'][q[21]]['revision'] == 3 and doc['command_count'] == cc + 1,
          (body(n0)['applied'], doc['answers'][q[21]]))
    check('REQ-499: the reply shows the newer server answer, so the device sees it lost', body(n0)['answers'][q[21]]['normalized_value'] == 'C')
    # two answers for one question in a batch -> its newest
    await batch(new, an['id'], [item(q[22], 'A', 1), item(q[22], 'D', 2)])
    check('one batch with two changes to a question -> the newest is stored', (await H.TDB.tejas_attempts.find_one({'id': an['id']}))['answers'][q[22]]['normalized_value'] == 'D')
    # validation: an unknown option / question
    bad = await batch(new, an['id'], [item(q[23], 'E', 1)])
    alien = await batch(new, an['id'], [item(str(uuid.uuid4()), 'A', 1)])
    check('a choice outside A–D -> 400; a question not in the paper -> 404 (the one-answer save\'s words)', bad.status_code == 400 and alien.status_code == 404, (bad.status_code, alien.status_code))
    other = await student()
    r = await batch(other, an['id'], [item(q[24], 'A', 1)])
    check('another student\'s attempt -> 404', r.status_code == 404, r.status_code)

    # first_answers / visited / server_seq / command_count as the one-answer save keeps them
    pairs = [('A', 1), ('', 2), ('C', 3)]
    for v_, rv in pairs:
        await old.put(f"/api/attempts/{ao['id']}/answers/{q[30]}", json={'value': v_, 'revision': rv, 'request_id': str(uuid.uuid4())})
        await batch(new, an['id'], [item(q[30], v_, rv)])
    do, dn = await H.TDB.tejas_attempts.find_one({'id': ao['id']}), await H.TDB.tejas_attempts.find_one({'id': an['id']})
    check('first_answers, visited kept the same way by both paths', do['first_answers'][q[30]]['normalized_value'] == dn['first_answers'][q[30]]['normalized_value'] == 'A'
          and q[30] in do['visited'] and q[30] in dn['visited'], (do['first_answers'][q[30]], dn['first_answers'][q[30]]))
    check('no batch field leaks into the attempt read', '_nlb0' not in dn and all('_nlb' not in k for k in dn) and 'command_receipts' not in body(await new.get(f"/api/attempts/{an['id']}")))

    # REQ-509: a submitted attempt refuses with the existing words; JRN-452: a batch right before submit is graded
    s3 = await student(); a3 = await start(s3, sid); q3 = [x['id'] for x in a3['questions']]
    keys = {x['id']: x for x in paper()}
    await batch(s3, a3['id'], [item(q3[i], 'ABCD'[i % 4], 1) for i in range(0, 12)])
    last = batch(s3, a3['id'], [item(q3[12], 'A', 1), item(q3[0], 'B', 2)])
    lr = await last
    sub = await s3.post(f"/api/attempts/{a3['id']}/submit", json={'manual': True})
    res = await result(s3, a3['id'])
    after = await batch(s3, a3['id'], [item(q3[13], 'A', 1)])
    check('REQ-509: a batch after submit -> 409 with the existing words', after.status_code == 409 and 'Late drafts are not accepted' in after.text, after.text[:160])
    check('JRN-452 / REQ-504: the last batch (sent just before Submit) is graded', lr.status_code == 200 and sub.status_code < 300 and res.get('attempted') == 13, {k: res.get(k) for k in ('score', 'attempted', 'correct')})
    # the same answers through the one-answer save grade the same
    s4 = await student(); a4 = await start(s4, sid)
    for i in range(0, 13):
        v_ = 'B' if i == 0 else 'ABCD'[i % 4] if i < 12 else 'A'
        await s4.put(f"/api/attempts/{a4['id']}/answers/{a4['questions'][i]['id']}", json={'value': v_, 'revision': 1, 'request_id': str(uuid.uuid4())})
    await s4.post(f"/api/attempts/{a4['id']}/submit", json={'manual': True})
    res4 = await result(s4, a4['id'])
    check('the same final answers grade the same by both paths', all(res.get(k) == res4.get(k) for k in ('score', 'maximum', 'correct', 'incorrect', 'attempted')), ({k: res.get(k) for k in ('score', 'correct')}, {k: res4.get(k) for k in ('score', 'correct')}))

    # REQ-506: device gone -> the server grades what it has at the deadline (unchanged rule)
    s5 = await student(); a5 = await start(s5, sid); q5 = [x['id'] for x in a5['questions']]
    await batch(s5, a5['id'], [item(q5[i], 'ABCD'[i % 4], 1) for i in range(5)])
    await H.TDB.tejas_attempts.update_one({'id': a5['id']}, {'$set': {'deadline': 1.0}})
    late = await batch(s5, a5['id'], [item(q5[6], 'A', 1)])
    r5 = await result(s5, a5['id'])
    check('REQ-506: after the deadline a batch is refused (existing words) and the 5 saved answers are graded', late.status_code == 409 and 'Late drafts' in late.text and r5.get('attempted') == 5, (late.status_code, r5.get('attempted')))
    # paper not open yet (ready_until) -> 409 + Retry-After 2 (the client waits, as the one-answer save)
    s6 = await student(); a6 = await start(s6, sid)
    await H.TDB.tejas_attempts.update_one({'id': a6['id']}, {'$set': {'ready_until': 9e9}})
    r6 = await batch(s6, a6['id'], [item(a6['questions'][0]['id'], 'A', 1)])
    check('paper opening -> 409 with Retry-After 2, as the one-answer save', r6.status_code == 409 and r6.headers.get('retry-after') == '2', (r6.status_code, r6.headers.get('retry-after')))
    # an open Solution -> 409 "one by one": the client uses the one-answer save, whose rule refuses with its own words
    await H.TDB.tejas_attempts.update_one({'id': a6['id']}, {'$set': {'ready_until': 0, 'live_solution': {'locked': [a6['questions'][1]['id']]}}})
    r7 = await batch(s6, a6['id'], [item(a6['questions'][1]['id'], 'A', 1)])
    check('a locked (seen) answer -> 409, no change', r7.status_code == 409 and 'one by one' in r7.text and a6['questions'][1]['id'] not in (((await H.TDB.tejas_attempts.find_one({'id': a6['id']})) or {}).get('answers') or {}), r7.text[:120])

    # J: the per-student budget -> 429 + Retry-After, calm words; nothing is stored by the refused batch
    s7 = await student(); a7 = await start(s7, sid); q7 = [x['id'] for x in a7['questions']]
    exam_site.SITE['batch_limit'] = 3
    rs_ = [await batch(s7, a7['id'], [item(q7[i], 'A', 1)]) for i in range(4)]
    exam_site.SITE['batch_limit'] = 240
    d7 = (await H.TDB.tejas_attempts.find_one({'id': a7['id']}))['answers']
    check('J: over the per-student budget -> 429 with Retry-After and calm words; the refused answer is not stored (the device resends it)',
          [r.status_code for r in rs_] == [200, 200, 200, 429] and int(rs_[3].headers.get('retry-after', 0)) >= 1 and 'answers are kept' in rs_[3].text and q7[3] not in d7,
          ([r.status_code for r in rs_], rs_[3].headers.get('retry-after')))
    # K: the batch save rides the existing admission lane 'live' (503 + Retry-After under overload, as every live write)
    from tejas.admission import workload
    check('K: the batch path is admitted in the live lane (overload -> 503 + Retry-After)', workload(f"/api/attempts/{a7['id']}/answers/batch", 'POST') == 'live')
    # M: the write finds its attempt by the unique id index
    plan = await H.TDB.command('explain', {'find': 'tejas_attempts', 'filter': {'id': a7['id'], 'user_id': 'x', 'status': 'active'}}, verbosity='queryPlanner')
    check('M: the batch update finds its attempt by the unique id index (IXSCAN id_1)', 'id_1' in str(plan['queryPlanner']['winningPlan']), str(plan['queryPlanner']['winningPlan'])[:200])

    # JRN-456 / REQ-508: the owner audit; a student gets 403
    dev = {k: {'value': v, 'marked': k == q[7]} for k, v in final.items()}
    ra = await oc.post(f"/api/owner/answer-audit/{an['id']}", json={'answers': dev})
    j = body(ra)
    srv = (await H.TDB.tejas_attempts.find_one({'id': an['id']}))['answers']
    only_srv = len(set(srv) - set(dev))
    check('REQ-508: owner audit lists device vs server; matching questions -> no row', ra.status_code == 200 and j['differences'] == only_srv
          and all(x['kind'] == 'only_on_server' for x in j['rows']), (ra.status_code, j.get('differences'), only_srv))
    dev[q[1]] = {'value': 'D', 'marked': False}
    j = body(await oc.post(f"/api/owner/answer-audit/{an['id']}", json={'answers': dev}))
    check('REQ-508: a changed device answer shows as "different"', any(x['question_id'] == q[1] and x['kind'] == 'different' for x in j['rows']))
    rs = await new.post(f"/api/owner/answer-audit/{an['id']}", json={'answers': dev})
    check('JRN-456: a student opening the audit -> 403', rs.status_code == 403, rs.status_code)
    check('the fixed facts are read once per attempt per process', AB.STATS['meta_reads'] <= 8, AB.STATS)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('suite ran to the end', False, repr(e))
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
