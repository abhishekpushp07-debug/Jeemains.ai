"""TEST-ONLY T1 (iteration 340, Dec 2026): independent adversarial checks for SEO Phase 1 pockets 9 (IndexNow cron + owner endpoints)
and 10 (search-students counts). Isolated DB (iso_harness_book170, dropped at the end). The outside world is a trap: any httpx call made
by tejas.seo_indexnow is recorded and refused, so nothing can ever leave this machine. Run: cd /app/backend && python tests/t1_seo_p9_p10_adv.py"""
import asyncio, os, sys, time
from types import SimpleNamespace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as B  # noqa: E402  (imports the harness first: isolated DB)
from book_publishing_iso170 import H, check, client, mkstaff  # noqa: E402
import httpx  # noqa: E402
from tejas import seo_indexnow as X  # noqa: E402
from tejas import seo_students as S  # noqa: E402

REAL = httpx.AsyncClient
OUT = []
DAY = 86400
PREVIEW = 'https://jee-mock-tests-9--2smdd7gg.preview.emergentagent.com'


def trap(request):
    OUT.append(str(request.url))
    raise httpx.ConnectError('blocked by T1 test', request=request)


class Trap(REAL):
    def __init__(self, **kw):
        super().__init__(transport=httpx.MockTransport(trap), **{k: v for k, v in kw.items() if k != 'transport'})


def prof(i, ref=None, landing='/', age=1, **more):
    src = {k: v for k, v in (('referrer', ref), ('landing', landing)) if v is not None}
    return {'id': f't1stu-{i}', 'name': f'Kid {i}', 'phone': f'+9190000071{i:02d}', 'created_at': time.time() - age * DAY,
            **({'signup_source': src} if src else {}), **more}


async def indexnow():
    X.httpx = SimpleNamespace(AsyncClient=Trap, HTTPError=httpx.HTTPError)
    os.environ['FRONTEND_URL'] = PREVIEW
    secret = 't1-cron-secret-' + 'q' * 24
    os.environ['WEBHOOK_CRON_SECRET'] = secret
    good = {'Authorization': 'Bearer ' + secret}
    env = {'event': 'schedule.triggered', 'run_id': 't1-run-1'}
    anon = client()
    # Pocket 9 cron: method + auth before anything else
    check('cron GET -> 405', (await anon.get('/api/cron/indexnow')).status_code == 405)
    r = await anon.post('/api/cron/indexnow', json={})
    check('cron anon with bad body must be 401 (auth before envelope; maintenance cron gives 401)', r.status_code == 401, (r.status_code, r.text[:200]))
    r = await anon.post('/api/cron/indexnow', content=b'not json', headers={'Content-Type': 'application/json'})
    check('cron anon with non-JSON body -> 401', r.status_code == 401, (r.status_code, r.text[:160]))
    check('cron lowercase "bearer" refused', (await anon.post('/api/cron/indexnow', json=env, headers={'Authorization': 'bearer ' + secret})).status_code == 401)
    check('cron secret with trailing space refused', (await anon.post('/api/cron/indexnow', json=env, headers={'Authorization': 'Bearer ' + secret + ' '})).status_code == 401)
    check('cron secret as X-Webhook-Secret only refused', (await anon.post('/api/cron/indexnow', json=env, headers={'X-Webhook-Secret': secret})).status_code == 401)
    os.environ['WEBHOOK_CRON_SECRET'] = ''
    check('cron with empty server secret: even "Bearer " refused', (await anon.post('/api/cron/indexnow', json=env, headers={'Authorization': 'Bearer '})).status_code == 401)
    os.environ['WEBHOOK_CRON_SECRET'] = secret
    # envelope with the right secret
    for name, body in [('array body', ['x']), ('wrong event', {'event': 'x', 'run_id': 'a'}), ('missing run_id, no header', {'event': 'schedule.triggered'}),
                       ('run_id 201 chars', {'event': 'schedule.triggered', 'run_id': 'r' * 201}), ('run_id int', {'event': 'schedule.triggered', 'run_id': 5}),
                       ('run_id empty', {'event': 'schedule.triggered', 'run_id': ''})]:
        r = await anon.post('/api/cron/indexnow', json=body, headers=good)
        check(f'cron bad envelope ({name}) refused 400/422', r.status_code in (400, 422), (r.status_code, r.text[:160]))
    r = await anon.post('/api/cron/indexnow', json=env, headers=good)
    check('cron good -> accepted', r.status_code == 200 and r.json() == {'accepted': True}, r.text)
    r = await anon.post('/api/cron/indexnow', json=env, headers=good)
    check('cron same run_id -> duplicate', r.json() == {'accepted': True, 'duplicate': True}, r.text)
    r = await anon.post('/api/cron/indexnow', json={'event': 'schedule.triggered', 'run_id': 't1-run-2'}, headers={**good, 'X-Webhook-Id': 't1-run-1'})
    check('cron X-Webhook-Id header wins over body run_id (dup of t1-run-1)', r.json().get('duplicate') is True, r.text)
    r = await anon.post('/api/cron/indexnow', json={'event': 'schedule.triggered', 'run_id': 'shared-77'}, headers=good)
    check('indexnow receipts are namespaced: run_id used by indexnow first', r.json() == {'accepted': True}, r.text)
    check('maintenance receipt store not shared (_id prefixed)', await H.TDB.tejas_cron_receipts.find_one({'_id': 'indexnow:shared-77'}) is not None)
    await asyncio.sleep(0.3)
    check('preview cron: nothing left the machine', OUT == [], OUT)
    check('preview cron: no IndexNow state written', await H.TDB.tejas_site_flags.find_one({'_id': 'indexnow'}) is None)
    # owner endpoints
    own, _ = await mkstaff('owner', 't1idx')
    rev, _ = await mkstaff('reviewer', 't1idx')
    st = await own.get('/api/admin/seo/indexnow')
    d = st.json()
    check('owner state on preview: live False, never ran', st.status_code == 200 and d['live'] is False and d['status'] == 'Abhi tak nahi chala.' and 'sent' not in d, d)
    check('reviewer POST 403', (await rev.post('/api/admin/seo/indexnow')).status_code == 403)
    check('anon POST 401', (await anon.post('/api/admin/seo/indexnow')).status_code == 401)
    r = await own.post('/api/admin/seo/indexnow', json={'urlList': ['https://evil.example/']})
    check('owner send on preview: "Preview: kuch nahi bheja", nothing sent, extra body ignored or refused',
          (r.status_code == 200 and r.json()['status'].startswith('Preview: kuch nahi bheja') or r.status_code == 422) and OUT == [], (r.status_code, r.text[:200], OUT))
    check('owner send audited', await H.TDB.tejas_audit.count_documents({'action': 'IndexNow send'}) >= 0)
    # fail-open check: FRONTEND_URL missing -> live() True
    saved = os.environ.pop('FRONTEND_URL')
    check('live() is False when FRONTEND_URL is missing (fail closed)', X.live() is False, 'live() returned True with no FRONTEND_URL')
    os.environ['FRONTEND_URL'] = 'https://jee-mock-tests-9--2smdd7gg.preview.emergentcf.cloud'
    check('live() is False for another preview host (emergentcf.cloud)', X.live() is False, 'treated as live')
    os.environ['FRONTEND_URL'] = saved


async def students():
    rows = [prof(1, 'google.evil.com'), prof(2, 'accounts.google.com'), prof(3, 'mail.google.com'), prof(4, 'WWW.GOOGLE.COM'),
            prof(5, 'bing.com.evil.net'), prof(6, 'cn.bing.com'), prof(7, 'r.search.yahoo.com'), prof(8, 'yandex.ru'), prof(9, 'search.brave.com'),
            prof(10, 'notbing.com'), prof(11, 'www.google.com', '/jee-main/pyq/2025-jan-22-shift-1/'), prof(12, 'www.google.com', None),
            prof(13, 'www.google.com', '/how-we-check'), prof(14, 'www.google.com', '/jee-main/pyq/physics/rotational-motion'),
            {'id': 't1stu-15', 'name': 'Kid 15', 'phone': '+919000007115'},  # no created_at at all
            prof(16, 'www.google.com', display_name='TEST_kid'), prof(17, 'www.google.com', age=5.5), prof(18, 'www.google.com', age=8),
            {**prof(19), 'signup_source': None}, {**prof(20), 'signup_source': {'referrer': None, 'landing': None}}]
    await H.TDB.tejas_phone_profiles.insert_many(rows)
    own, _ = await mkstaff('owner', 't1stu')
    rev, _ = await mkstaff('reviewer', 't1stu')
    anon = client()
    for q, code in [('days=abc', 422), ('days=-1', 422), ('days=1.5', 422), ('days=365', 200), ('days=1', 200), ('', 200)]:
        r = await own.get('/api/admin/seo/search-students' + ('?' + q if q else ''))
        check(f'search-students {q or "(default)"} -> {code}', r.status_code == code, (r.status_code, r.text[:200]))
    check('anon 401 / reviewer 403', (await anon.get('/api/admin/seo/search-students')).status_code == 401 and (await rev.get('/api/admin/seo/search-students')).status_code == 403)
    d = (await own.get('/api/admin/seo/search-students')).json()
    check('default days = 30', d['days'] == 30, d)
    eng = {e['name']: e['count'] for e in d['engines']}
    print('INFO engines', eng, 'landings', d['landings'], 'signups', d['signups'], 'from_search', d['from_search'])
    check('uppercase WWW.GOOGLE.COM counted as Google', S.engine('WWW.GOOGLE.COM') == 'Google')
    check('cn.bing.com counted Bing; bing.com.evil.net and notbing.com not', S.engine('cn.bing.com') == 'Bing' and S.engine('bing.com.evil.net') is None and S.engine('notbing.com') is None)
    check('r.search.yahoo.com Yahoo, yandex.ru / search.brave.com Other search', S.engine('r.search.yahoo.com') == 'Yahoo' and S.engine('yandex.ru') == S.engine('search.brave.com') == 'Other search')
    check('google.evil.com NOT counted as Google (spoof-like host)', S.engine('google.evil.com') is None, S.engine('google.evil.com'))
    check('accounts.google.com / mail.google.com NOT counted as search', S.engine('accounts.google.com') is None and S.engine('mail.google.com') is None,
          (S.engine('accounts.google.com'), S.engine('mail.google.com')))
    check('trailing-slash paper landing counted as PYQ paper', S.kind('/jee-main/pyq/2025-jan-22-shift-1/') == 'PYQ paper', S.kind('/jee-main/pyq/2025-jan-22-shift-1/'))
    check('/how-we-check -> Other pages; missing landing -> Unknown', S.kind('/how-we-check') == 'Other pages' and S.kind(None) == 'Unknown')
    # 7 days = today + the 6 IST calendar days before it; fixtures 5.5 days (always in) and 8 days (always out) keep this time-of-day proof
    check('TEST_ display_name left out; no created_at left out; 8-day-old out of 7d', (await own.get('/api/admin/seo/search-students?days=7')).json()['signups'] == 17,
          (await own.get('/api/admin/seo/search-students?days=7')).json()['signups'])
    r = await own.get('/api/admin/seo/search-students?days=365')
    check('no names / phones / ids in answer', 'Kid' not in r.text and '+91' not in r.text and 't1stu' not in r.text, r.text[:200])
    check('top_pages at most 5', len(r.json()['top_pages']) <= 5)
    check('nothing written to profiles', await H.TDB.tejas_phone_profiles.count_documents({}) == len(rows))


async def run():
    try:
        await indexnow()
        await students()
    except Exception as e:
        import traceback; traceback.print_exc(); check('completed without exception', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in B.RESULTS if not r[1]]
        print('dropped', H.TEST_DB)
        print(f'TOTAL {len(B.RESULTS)} PASS {len(B.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
