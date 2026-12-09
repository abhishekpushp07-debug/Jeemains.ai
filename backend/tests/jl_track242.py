"""TEST-ONLY iteration 242: JLive Command tracking (server events, opt-out, marketing consent, invite link, CEO consent field and
paging), on a throw-away isolated DB (dropped at the end). The collector is MOCKED: nothing leaves this process.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/jl_track242.py
"""
import asyncio, json, os, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, staff, client, err, check, RESULTS, results  # noqa: E402
from misfire_iso240 import reseed  # noqa: E402
from tejas import jl_track, me_prefs  # noqa: E402

os.environ['JLIVE_TRACKING_SECRET_KEY'] = 'TEST_sk_' + uuid.uuid4().hex
os.environ['JLIVE_COLLECTOR_URL'] = 'https://collector.test.example/api/collect/v1'  # NeetLive Phase 6: collector is configuration
os.environ['CEO_DASHBOARD_KEY'] = 'TEST' + uuid.uuid4().hex
os.environ['CEO_EXCLUDE_PHONES'] = ''
SENT, MODE = [], {'events': 'ok', 'referral': 'ok', 'delay': 0}


class Fake:
    def __init__(self, code, body):
        self.status_code, self._body = code, body

    def json(self):
        return self._body


async def fake_post(path, body, secret, timeout=2):
    SENT.append({'path': path, 'body': body, 'secret': secret, 'timeout': timeout})
    if MODE['delay']:
        await asyncio.sleep(MODE['delay'])
    if path == '/server':
        if MODE['events'] == 'raise':
            raise jl_track.httpx.ConnectError('TEST down')
        return Fake(200, {'results': [{'event_id': e['event_id'], 'status': 'accepted'} for e in body['events']]})
    if MODE['referral'] == 'raise':
        raise jl_track.httpx.ConnectError('TEST down')
    if MODE['referral'] == 'evil':
        return Fake(200, {'code': 'AB12CD34', 'link': 'https://evil.example/?ref=AB12CD34'})
    return Fake(200, {'code': 'AB12CD34', 'link': 'https://jeelive.ai/?ref=AB12CD34'})

jl_track.post = fake_post


async def settle():
    for _ in range(10):
        await asyncio.sleep(0.05)
        if not jl_track._tasks:
            return
    await asyncio.sleep(1.2)


def events(name=None):
    out = [e for s in SENT if s['path'] == '/server' for e in s['body']['events']]
    return [e for e in out if name is None or e['event_name'] == name]


async def signup(phone, **extra):
    c = client()
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261', **extra})
    return c, r


async def main():
    assert not H.leftover_real_handles()
    await reseed()
    SENT.clear()
    t0 = time.perf_counter()
    MODE['delay'] = 3
    riya, r = await signup('9811124201', ref='AB12CD34', marketing_consent={'whatsapp': True, 'sms': False, 'call': False, 'email': False},
                           source={'utm_source': 'mission', 'utm_campaign': 'mission-AB12'})
    took = time.perf_counter() - t0
    MODE['delay'] = 0
    rid = r.json().get('id')
    check('signup ok and not slowed by a slow collector (3 s)', r.status_code == 200 and took < 2.5, (r.status_code, round(took, 2)))
    await asyncio.sleep(3.3); await settle()
    ac = events('account_created')
    check('account_created: one, uid = profile id, props method/exam/ref', len(ac) == 1 and ac[0]['uid'] == rid and
          ac[0]['props'] == {'method': 'phone', 'exam': 'jee', 'ref': 'AB12CD34'}, ac)
    check('account_created: event_id is stable for the profile', ac and ac[0]['event_id'] == jl_track.event_id('account_created', rid))
    check('server events: bearer secret, /server, 2 s timeout, ISO UTC time', SENT and SENT[0]['secret'] == os.environ['JLIVE_TRACKING_SECRET_KEY'] and
          SENT[0]['path'] == '/server' and SENT[0]['timeout'] == 2 and ac[0]['occurred_at'].endswith('Z'), SENT[:1])
    p = await T.tejas_phone_profiles.find_one({'id': rid})
    mc = p.get('marketing_consent') or {}
    check('signup consent: ticked = granted with time, unticked = unknown, source website', mc.get('whatsapp', {}).get('status') == 'granted' and
          mc['whatsapp']['at'] and mc['whatsapp']['source'] == 'website' and mc['sms'] == {'status': 'unknown', 'at': None, 'source': 'website'} and
          set(mc) == {'whatsapp', 'sms', 'call', 'email'}, mc)
    check('signup: ref kept on the profile, source untouched', p.get('signup_ref') == 'AB12CD34' and p['signup_source']['utm_campaign'] == 'mission-AB12')
    c2, r = await signup('9811124202', ref='bad ref!! <x>')
    check('signup: a ref that does not look right never blocks sign-up', r.status_code == 200)
    await settle()
    e2 = [e for e in events('account_created') if e['uid'] == r.json()['id']]
    check('... and is left out of the event', e2 and 'ref' not in e2[0]['props'], e2)
    check('signup: no marketing boxes sent (the app) -> nothing stored', 'marketing_consent' not in await T.tejas_phone_profiles.find_one({'id': r.json()['id']}))
    _, r = await signup('9811124203', marketing_consent={'whatsapp': True, 'fax': True})
    check('signup: unknown consent channel refused 422', r.status_code == 422)
    _, r = await signup('9811124203', marketing_consent={'whatsapp': 'yes'})
    check('signup: consent must be true/false 422', r.status_code == 422)

    SENT.clear()
    c = client()
    r = await c.post('/api/auth/phone', json={'phone': '9811124201', 'pin': '0000'})
    await settle()
    check('wrong PIN: no event', r.status_code == 401 and not events())
    r = await c.post('/api/auth/phone', json={'phone': '9811124201', 'pin': '8261'})
    await settle()
    ls = events('login_succeeded')
    check('login_succeeded {method: phone}', r.status_code == 200 and len(ls) == 1 and ls[0]['uid'] == rid and ls[0]['props'] == {'method': 'phone'}, ls)

    SENT.clear()
    r = await riya.post('/api/sets/TEST_NOPE/preflight', json={'test_response': 'ok'})
    await settle()
    pf = events('preflight_failed')
    check('preflight_failed {set_id, reason} on a refused preflight', r.status_code == 404 and len(pf) == 1 and
          pf[0]['props'] == {'set_id': 'TEST_NOPE', 'reason': 'not_available'}, pf)
    r = await riya.post('/api/sets/TEST_P1/preflight', json={'test_response': 'ok'})
    await settle()
    check('preflight ok: no event', r.status_code == 200 and len(events('preflight_failed')) == 1)
    r = await riya.post('/api/sets/TEST_P1/start', json={'start_key': 'TEST' + uuid.uuid4().hex, 'get_ready': True})
    a = r.json()
    await settle()
    st = events('attempt_started')
    check('attempt_started {set_id, exam, mode} when the attempt is saved', r.status_code == 200 and len(st) == 1 and
          st[0]['props'] == {'set_id': 'TEST_P1', 'exam': 'JEE Main', 'mode': 'practice'} and st[0]['event_id'] == jl_track.event_id('attempt_started', a['id']), st)
    r = await riya.post(f"/api/attempts/{a['id']}/begin", json={})
    await settle()
    st = events('attempt_started')
    check('Begin now: the same event_id again (one attempt = one event)', r.status_code == 200 and len(st) == 2 and len({e['event_id'] for e in st}) == 1, st)
    await riya.post(f"/api/attempts/{a['id']}/begin", json={})
    await settle()
    check('a second Begin sends nothing', len(events('attempt_started')) == 2)
    r = await riya.post('/api/sets/TEST_P1/start', json={'start_key': 'TEST' + uuid.uuid4().hex, 'get_ready': True})
    await settle()
    check('Start again (same running paper) sends nothing new', r.status_code == 200 and r.json()['id'] == a['id'] and len(events('attempt_started')) == 2)
    r = await riya.post(f"/api/attempts/{a['id']}/submit")
    await settle()
    sb = events('attempt_submitted')
    check('attempt_submitted {set_id, exam, mode} after the submit', r.status_code in (200, 202) and len(sb) == 1 and
          sb[0]['props'] == {'set_id': 'TEST_P1', 'exam': 'JEE Main', 'mode': 'practice'}, sb)
    await riya.post(f"/api/attempts/{a['id']}/submit")
    await settle()
    sb = events('attempt_submitted')
    check('a repeated submit reuses the same event_id (collector drops it)', len({e['event_id'] for e in sb}) == 1 and
          sb[0]['event_id'] == jl_track.event_id('attempt_submitted', a['id']), [e['event_id'] for e in sb])
    check('result still ready as before', (await results(riya, a['id'])).status_code == 200)
    blob = json.dumps(SENT)
    check('no phone number, PIN or name in any event', '9811124201' not in blob and '8261' not in blob and 'Learner' not in blob)

    r = await riya.get('/api/me/preferences')
    check('preferences: analytics on, consent per channel', r.status_code == 200 and r.json()['analytics'] is True and
          r.json()['consent']['whatsapp']['status'] == 'granted' and r.json()['consent']['call']['status'] == 'unknown', r.text[:300])
    r = await riya.put('/api/me/analytics', json={'share': False})
    check('analytics Off saved', r.status_code == 200 and r.json() == {'analytics': False} and
          (await T.tejas_phone_profiles.find_one({'id': rid}))['analytics_opt_out'] is True, r.text[:200])
    SENT.clear()
    await client().post('/api/auth/phone', json={'phone': '9811124201', 'pin': '8261'})
    r = await riya.post('/api/sets/TEST_GONE/preflight', json={'test_response': 'ok'})
    await settle()
    check('opted out: no server events at all', not events(), events())
    s = (await riya.get('/api/auth/session')).json()['user']
    check('session user carries analytics false (applied at sign-in on any device)', s.get('analytics') is False, s)
    await riya.put('/api/me/analytics', json={'share': True})
    await client().post('/api/auth/phone', json={'phone': '9811124201', 'pin': '8261'})
    await settle()
    check('back On: events again', len(events('login_succeeded')) == 1)
    check('analytics: share must be true/false', (await riya.put('/api/me/analytics', json={'share': 'no'})).status_code == 422)
    r = await riya.put('/api/me/marketing-consent', json={'channel': 'sms', 'status': 'granted'})
    r2 = await riya.put('/api/me/marketing-consent', json={'channel': 'whatsapp', 'status': 'denied'})
    cs = r2.json().get('consent', {})
    check('marketing consent: per channel, with time and source', r.status_code == 200 and r2.status_code == 200 and cs['sms']['status'] == 'granted' and
          cs['whatsapp']['status'] == 'denied' and cs['whatsapp']['at'] and cs['whatsapp']['source'] == 'website' and cs['call']['status'] == 'unknown', cs)
    for bad in ({'channel': 'fax', 'status': 'granted'}, {'channel': 'sms', 'status': 'unknown'}, {'channel': 'sms'}):
        check(f'marketing consent: {bad} refused 422', (await riya.put('/api/me/marketing-consent', json=bad)).status_code == 422)
    owner = await staff('owner')
    check('staff: no student settings (403)', (await owner.get('/api/me/preferences')).status_code == 403)
    check('no session: 401', (await client().get('/api/me/preferences')).status_code == 401)

    SENT.clear()
    r = await riya.get('/api/me/referral')
    check('invite link from JLive Command', r.status_code == 200 and r.json() == {'code': 'AB12CD34', 'link': 'https://jeelive.ai/?ref=AB12CD34'} and
          SENT and SENT[0]['path'] == '/referral/code' and SENT[0]['body'] == {'uid': rid}, (r.text[:200], SENT[:1]))
    r = await riya.get('/api/me/referral')
    check('invite link cached on the profile (no second call)', r.status_code == 200 and len(SENT) == 1)
    MODE['referral'] = 'evil'
    r = await c2.get('/api/me/referral')
    check('a link not on jeelive.ai is refused (503 sentence)', r.status_code == 503 and err(r) == me_prefs.NO_LINK, (r.status_code, err(r)))
    MODE['referral'] = 'raise'
    r = await c2.get('/api/me/referral')
    check('collector down: 503 sentence', r.status_code == 503 and err(r) == me_prefs.NO_LINK)
    MODE['referral'] = 'ok'

    MODE['events'] = 'raise'
    t0 = time.perf_counter()
    r = await client().post('/api/auth/phone', json={'phone': '9811124201', 'pin': '8261'})
    took = time.perf_counter() - t0
    await asyncio.sleep(1.5); await settle()
    check('collector down: sign-in still fine and fast; event retried once with the same id', r.status_code == 200 and took < 1.5 and
          len([s for s in SENT[-2:] if s['path'] == '/server']) == 2 and SENT[-1]['body'] == SENT[-2]['body'], round(took, 2))
    MODE['events'] = 'ok'
    os.environ.pop('JLIVE_TRACKING_SECRET_KEY')
    SENT.clear()
    await client().post('/api/auth/phone', json={'phone': '9811124201', 'pin': '8261'})
    await settle()
    check('no secret key: nothing sent', not SENT)

    hdr = {'X-CEO-Key': os.environ['CEO_DASHBOARD_KEY']}
    same = 1700000000.0
    for i in range(3):
        pid = f'00000000-0000-4000-8000-00000000000{3 - i}'
        await T.tejas_phone_profiles.insert_one({'_id': pid, 'id': pid, 'phone': f'+91981112430{i}', 'name': 'Learner', 'role': 'student', 'exam': 'JEE Main',
                                                 'access_type': 'unverified_phone', 'pin_hash': 'x', 'pin_version': 1, 'created_at': same, 'consent_at': same,
                                                 'last_seen_at': same})
    r = await client().get('/api/ceo/v1/students', params={'sort': 'new'}, headers=hdr)
    items = r.json().get('items', [])
    check('CEO students: consent on every item', r.status_code == 200 and items and all(set(x['consent']) == {'whatsapp', 'sms', 'call', 'email'} for x in items), r.text[:300])
    tie = [x['id'] for x in items if x['id'].startswith('00000000-')]
    check('CEO students: equal times ordered by id (stable pages)', tie == sorted(tie) and len(tie) == 3, tie)
    r = await client().get('/api/ceo/v1/students', params={'sort': 'active'}, headers=hdr)
    tie = [x['id'] for x in r.json()['items'] if x['id'].startswith('00000000-')]
    check('CEO students sort=active: ties by id too', tie == sorted(tie) and len(tie) == 3, tie)
    me = next(x for x in items if x['id'] == rid)
    check('CEO students: consent values as stored', me['consent']['sms']['status'] == 'granted' and me['consent']['whatsapp']['status'] == 'denied' and
          me['consent']['call'] == {'status': 'unknown', 'at': None, 'source': 'website'}, me['consent'])
    old = next(x for x in items if x['id'].startswith('00000000-'))
    check('CEO students: never chosen = unknown, source null', all(v == {'status': 'unknown', 'at': None, 'source': None} for v in old['consent'].values()))
    r = await client().get(f'/api/ceo/v1/students/{rid}', headers=hdr)
    check('CEO student detail: consent too, old fields kept', r.status_code == 200 and r.json()['consent']['sms']['status'] == 'granted' and
          {'id', 'phone', 'signup_source', 'tests', 'contacts', 'aits'} <= set(r.json()), r.text[:200])
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
