"""TEST-ONLY T1 adversarial checks for JLive Command tracking (iteration 243), on a throw-away isolated DB (dropped at the end).
The collector is MOCKED (tejas.jl_track.post replaced): nothing leaves this process. Real preview DB is only READ (counts before/after).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/jl_adv_t1_243.py
"""
import asyncio, json, os, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, staff, client, err, check, RESULTS  # noqa: E402
from misfire_iso240 import reseed  # noqa: E402
from tejas import jl_track, me_prefs  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

os.environ['JLIVE_TRACKING_SECRET_KEY'] = 'TEST_sk_' + uuid.uuid4().hex
os.environ['JLIVE_COLLECTOR_URL'] = 'https://collector.test.example/api/collect/v1'  # NeetLive Phase 6: collector is configuration
os.environ['CEO_DASHBOARD_KEY'] = 'TEST' + uuid.uuid4().hex
os.environ['CEO_EXCLUDE_PHONES'] = ''
SENT, MODE = [], {'events': 'ok', 'referral': 'per_uid', 'delay': 0}


class Fake:
    def __init__(self, code, body):
        self.status_code, self._body = code, body

    def json(self):
        return self._body


async def fake_post(path, body, secret, timeout=2):
    SENT.append({'path': path, 'body': body, 'timeout': timeout})
    if MODE['delay']:
        await asyncio.sleep(MODE['delay'])
    if path == '/server':
        if MODE['events'] == '500':
            return Fake(500, {})
        if MODE['events'] == '400':
            return Fake(400, {})
        return Fake(200, {'results': []})
    m = MODE['referral']
    if m == 'per_uid':
        code = 'C' + body['uid'].replace('-', '')[:10]
        return Fake(200, {'code': code, 'link': f'https://jeelive.ai/?ref={code}'})
    if m == 'wrapped':
        return Fake(200, {'data': {'code': 'WRAP1234', 'link': 'https://jeelive.ai/?ref=WRAP1234'}})
    if m == 'long':
        c = 'A' * 17
        return Fake(200, {'code': c, 'link': f'https://jeelive.ai/?ref={c}'})
    if m == 'mismatch_inject':
        return Fake(200, {'code': 'GOOD1234', 'link': 'https://jeelive.ai/?ref=GOOD1234&x=<script>'})
    if m == '500':
        return Fake(500, {'code': 'X', 'link': 'y'})
    if m == 'notjson':
        class Bad(Fake):
            def json(self):
                raise ValueError('not json')
        return Bad(200, None)
    return Fake(200, {})

jl_track.post = fake_post


async def settle(extra=0):
    for _ in range(20):
        await asyncio.sleep(0.05)
        if not jl_track._tasks:
            break
    if extra:
        await asyncio.sleep(extra)


def events(name=None, uid=None):
    out = [e for s in SENT if s['path'] == '/server' for e in s['body']['events']]
    return [e for e in out if (name is None or e['event_name'] == name) and (uid is None or e['uid'] == uid)]


async def signup(phone, **extra):
    c = client()
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '7395', 'confirm_pin': '7395', **extra})
    return c, r


async def real_counts():
    cl = AsyncIOMotorClient(os.environ['MONGO_URL'])
    d = cl[H.REAL_DB]
    out = {n: await d[n].estimated_document_count() for n in ('tejas_phone_profiles', 'tejas_attempts', 'tejas_events', 'tejas_sessions')}
    cl.close()
    return out


async def main():
    assert not H.leftover_real_handles()
    before = await real_counts()
    await reseed()

    # clean(): unit level
    big = {f'k{i}': i for i in range(40)}
    c = jl_track.clean(big)
    check('clean: >30 props trimmed to 30', len(c) == 30, len(c))
    c = jl_track.clean({'s': 'x' * 500, 'n': None, 'd': {'a': 1}, 'l': [1, 2], 'b': True, 'f': 1.5})
    check('clean: long string cut to 200, None/dict/list dropped, scalars kept', c == {'s': 'x' * 200, 'b': True, 'f': 1.5}, c)
    check('clean: None props -> {}', jl_track.clean(None) == {})
    check('event_id: stable and differs per name', jl_track.event_id('a', 'k') == jl_track.event_id('a', 'k') != jl_track.event_id('b', 'k'))

    # signup ref edge cases
    _, r = await signup('9822243101', ref='A' * 65)
    check('signup: ref of 65 chars -> 422', r.status_code == 422, (r.status_code, r.text[:150]))
    _, r = await signup('9822243101', ref='B' * 64)
    check('signup: ref of 64 chars accepted', r.status_code == 200, (r.status_code, r.text[:150]))
    p64 = r.json().get('id')
    await settle()
    p = await T.tejas_phone_profiles.find_one({'id': p64})
    ev = events('account_created', p64)
    check('... 64-char ref dropped (not stored, not in event)', p and 'signup_ref' not in p and ev and 'ref' not in ev[0]['props'], (p and p.get('signup_ref'), ev))
    for i, weird in enumerate(['../../etc', '<script>', 'a b', "x' OR 1=1", 'ä日本', '$where']):
        _, r = await signup(f'98222432{10 + i}', ref=weird)
        ok = r.status_code == 200
        if ok:
            await settle()
            pr = await T.tejas_phone_profiles.find_one({'id': r.json()['id']})
            ok = 'signup_ref' not in pr
        check(f'signup: weird ref {weird!r} accepted and dropped', ok, (r.status_code, r.text[:120]))
    _, r = await signup('9822243120', ref='')
    check('signup: empty ref accepted', r.status_code == 200, r.text[:150])
    _, r = await signup('9822243121', ref=None, marketing_consent=None)
    check('signup: null ref/consent accepted, nothing stored', r.status_code == 200 and
          not {'signup_ref', 'marketing_consent'} & set(await T.tejas_phone_profiles.find_one({'id': r.json()['id']})))
    _, r = await signup('9822243122', ref=12345)
    check('signup: non-string ref -> 422', r.status_code == 422, r.status_code)
    _, r = await signup('9822243123', marketing_consent={'whatsapp': True, 'sms': True, 'call': True, 'email': True})
    mc = (await T.tejas_phone_profiles.find_one({'id': r.json()['id']}))['marketing_consent']
    check('signup: all four ticked -> all granted', all(mc[c]['status'] == 'granted' and mc[c]['at'] for c in me_prefs.CHANNELS), mc)
    _, r = await signup('9822243124', marketing_consent={})
    mc = (await T.tejas_phone_profiles.find_one({'id': r.json()['id']})).get('marketing_consent')
    check('signup: empty consent object -> all unknown (never granted)', r.status_code == 200 and mc and all(v['status'] == 'unknown' for v in mc.values()), mc)

    # the main student, with a name set; PII must never show in props
    SENT.clear()
    MODE['delay'] = 4
    t0 = time.perf_counter()
    ana, r = await signup('9822243130', ref='ZZ99YY88', marketing_consent={'whatsapp': False, 'sms': True, 'call': False, 'email': False})
    took = time.perf_counter() - t0
    aid = r.json()['id']
    check('signup with a hanging collector (4 s) still fast', r.status_code == 200 and took < 2.0, round(took, 2))
    await T.tejas_phone_profiles.update_one({'id': aid}, {'$set': {'name': 'Ananyaqz', 'display_name': 'Ananyaqz'}})
    t0 = time.perf_counter()
    r = await client().post('/api/auth/phone', json={'phone': '9822243130', 'pin': '7395'})
    took = time.perf_counter() - t0
    check('sign-in with a hanging collector still fast', r.status_code == 200 and took < 2.0, round(took, 2))
    r = await ana.post('/api/sets/TEST_P1/start', json={'start_key': 'TEST' + uuid.uuid4().hex, 'get_ready': True})
    att = r.json()
    t0 = time.perf_counter()
    r = await ana.post(f"/api/attempts/{att['id']}/submit")
    took = time.perf_counter() - t0
    check('submit with a hanging collector still fast', r.status_code in (200, 202) and took < 2.5, (r.status_code, round(took, 2)))
    MODE['delay'] = 0
    await settle(4.5)
    blob = json.dumps([e for s in SENT if s['path'] == '/server' for e in s['body']['events']])
    check('no phone / PIN / name / token in any event body', '9822243130' not in blob and '7395' not in blob and 'Ananyaqz' not in blob
          and 'session' not in blob.lower(), blob[:300])
    allowed = {'account_created': {'method', 'exam', 'ref'}, 'login_succeeded': {'method'}, 'attempt_started': {'set_id', 'exam', 'mode'},
               'attempt_submitted': {'set_id', 'exam', 'mode'}, 'preflight_failed': {'set_id', 'reason'}}
    bad = [e for e in events() if not set(e['props']) <= allowed.get(e['event_name'], set())]
    check('props only carry the documented keys', not bad, bad[:2])
    check('each event has event_id/event_name/occurred_at/uid/props only', all(set(e) == {'event_id', 'event_name', 'occurred_at', 'uid', 'props'} for e in events()))
    check('hanging-collector events still all arrived (account/login/start/submit)',
          all(events(n, aid) for n in ('account_created', 'login_succeeded', 'attempt_started', 'attempt_submitted')),
          [e['event_name'] for e in events(uid=aid)])

    # retry policy: 500 -> one retry, 400 -> no retry
    SENT.clear(); MODE['events'] = '500'
    await client().post('/api/auth/phone', json={'phone': '9822243130', 'pin': '7395'})
    await settle(1.5)
    n500 = len([s for s in SENT if s['path'] == '/server'])
    SENT.clear(); MODE['events'] = '400'
    await client().post('/api/auth/phone', json={'phone': '9822243130', 'pin': '7395'})
    await settle(1.5)
    n400 = len([s for s in SENT if s['path'] == '/server'])
    MODE['events'] = 'ok'
    check('collector 500 -> exactly one retry; 400 -> no retry', n500 == 2 and n400 == 1, (n500, n400))

    # opted-out student: no attempt events at all
    opt, r = await signup('9822243140')
    oid = r.json()['id']
    r = await opt.put('/api/me/analytics', json={'share': False})
    await settle()
    SENT.clear()
    r = await opt.post('/api/sets/TEST_P1/start', json={'start_key': 'TEST' + uuid.uuid4().hex, 'get_ready': True})
    oa = r.json()
    await opt.post(f"/api/attempts/{oa['id']}/begin", json={})
    r2 = await opt.post(f"/api/attempts/{oa['id']}/submit")
    await opt.post('/api/sets/TEST_NOPE/preflight', json={'test_response': 'ok'})
    await settle(0.3)
    check('opted out: start/begin/submit/preflight work but send nothing', r.status_code == 200 and r2.status_code in (200, 202) and not events(uid=oid), events(uid=oid))
    check('opted out: preferences show analytics false', (await opt.get('/api/me/preferences')).json()['analytics'] is False)

    # a profile with no analytics field still gets events
    nf, r = await signup('9822243150')
    nid = r.json()['id']
    await T.tejas_phone_profiles.update_one({'id': nid}, {'$unset': {'analytics_opt_out': '', 'analytics_choice_at': ''}})
    SENT.clear()
    r = await nf.post('/api/sets/TEST_P1/start', json={'start_key': 'TEST' + uuid.uuid4().hex, 'get_ready': True})
    await settle()
    check('no analytics field on profile: attempt_started still sent', r.status_code == 200 and events('attempt_started', nid), events(uid=nid))
    check('no analytics field: preferences say analytics true', (await nf.get('/api/me/preferences')).json()['analytics'] is True)

    # staff: marketing consent / analytics / referral 403; staff preflight sends nothing
    owner = await staff('owner')
    for m, path, body in (('put', '/api/me/marketing-consent', {'channel': 'sms', 'status': 'granted'}), ('put', '/api/me/analytics', {'share': False}),
                          ('get', '/api/me/referral', None)):
        r = await getattr(owner, m)(path, **({'json': body} if body else {}))
        check(f'staff {m.upper()} {path} -> 403', r.status_code == 403, (r.status_code, r.text[:120]))
    SENT.clear()
    await owner.post('/api/sets/TEST_NOPE/preflight', json={'test_response': 'ok'})
    await settle(0.2)
    check('staff refused preflight: no event sent', not events(), events())
    check('no session: marketing-consent 401', (await client().put('/api/me/marketing-consent', json={'channel': 'sms', 'status': 'granted'})).status_code == 401)
    r = await ana.put('/api/me/marketing-consent', json={'channel': 'sms', 'status': 'granted', 'extra': 1})
    check('marketing consent: unknown key refused 422', r.status_code == 422, r.status_code)
    r = await ana.put('/api/me/analytics', json={'share': True, 'uid': 'other'})
    check('analytics: unknown key refused 422', r.status_code == 422, r.status_code)

    # referral: per student, cached separately; bad collector answers never cached
    SENT.clear()
    r1 = await ana.get('/api/me/referral'); r2 = await opt.get('/api/me/referral')
    c1, c2 = r1.json().get('code'), r2.json().get('code')
    check('referral: two students get their own codes', r1.status_code == r2.status_code == 200 and c1 and c2 and c1 != c2, (r1.text, r2.text))
    await ana.get('/api/me/referral'); await opt.get('/api/me/referral')
    check('referral: each cached on its own profile (2 collector calls total)', len([s for s in SENT if s['path'] == '/referral/code']) == 2)
    check('referral: profile stores own code', (await T.tejas_phone_profiles.find_one({'id': aid}))['referral']['code'] == c1 and
          (await T.tejas_phone_profiles.find_one({'id': oid}))['referral']['code'] == c2)
    for mode in ('long', 'mismatch_inject', '500', 'notjson'):
        MODE['referral'] = mode
        r = await nf.get('/api/me/referral')
        check(f'referral collector answer {mode!r} -> 503 sentence, nothing cached', r.status_code == 503 and err(r) == me_prefs.NO_LINK and
              'referral' not in await T.tejas_phone_profiles.find_one({'id': nid}), (r.status_code, r.text[:120]))
    MODE['referral'] = 'wrapped'
    r = await nf.get('/api/me/referral')
    check('referral: {data:{code,link}} wrapper accepted', r.status_code == 200 and r.json()['code'] == 'WRAP1234', r.text[:150])
    MODE['referral'] = 'per_uid'

    # CEO: consent present, the old fields unchanged
    hdr = {'X-CEO-Key': os.environ['CEO_DASHBOARD_KEY']}
    old = {'id', 'phone', 'name', 'exam', 'signed_up_at', 'signup_channel', 'signup_device', 'signup_source', 'last_signin_at', 'last_active_at',
           'blocked', 'attempts', 'completed', 'last_attempt_at', 'contacts_shared'}
    r = await client().get('/api/ceo/v1/students', headers=hdr)
    items = r.json().get('items', [])
    check('CEO students: keys = old keys + consent exactly', r.status_code == 200 and items and all(set(x) == old | {'consent'} for x in items),
          items and sorted(set(items[0]) ^ (old | {'consent'})))
    me = next((x for x in items if x['id'] == aid), None) or (await client().get(f'/api/ceo/v1/students/{aid}', headers=hdr)).json()
    check('CEO: consent for ana = sms granted, others unknown; no referral/opt-out leaked', me and me['consent']['sms']['status'] == 'granted' and
          me['consent']['whatsapp']['status'] == 'unknown' and 'referral' not in me and 'analytics_opt_out' not in me, me)
    r = await client().get('/api/ceo/v1/students', headers={'X-CEO-Key': 'wrong'})
    check('CEO students: wrong key 401', r.status_code == 401, r.status_code)
    pages = []
    for pg in (1, 2):
        rr = await client().get('/api/ceo/v1/students', params={'page': pg}, headers=hdr)
        pages += [x['id'] for x in rr.json().get('items', [])]
    check('CEO students: no duplicates across pages', len(pages) == len(set(pages)))

    check('no real DB handle touched', not H.leftover_real_handles())
    after = await real_counts()
    check('real preview DB counts unchanged (profiles/attempts/events/sessions)', before == after, (before, after))
    check('nothing went anywhere but the mock (post replaced)', jl_track.post is fake_post)


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
