"""TEST-ONLY (7 Dec 2026) SEO Phase 1 pocket 9: IndexNow (tejas/seo_indexnow.py). Isolated DB (iso_harness_book170), a TEST owner and
reviewer; the outside world is a fake: the live sitemap and api.indexnow.org are answered by an httpx MockTransport, so nothing leaves
this machine. Drops only its own DB. Run: cd /app/backend && python tests/seo_indexnow_api.py"""
import asyncio, json, os, re, sys
from types import SimpleNamespace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as B  # noqa: E402  (imports the harness first: isolated DB)
from book_publishing_iso170 import H, check, client, mkstaff  # noqa: E402
import httpx  # noqa: E402
from tejas import seo_indexnow as X  # noqa: E402
from dotenv import dotenv_values  # noqa: E402
KEY = os.environ.get('INDEXNOW_KEY') or dotenv_values('/app/backend/.env')['INDEXNOW_KEY']  # NeetLive Phase 9: the key is configuration
os.environ['INDEXNOW_KEY'] = KEY

REAL = httpx.AsyncClient
WORLD = {'sitemap': '', 'sitemap_status': 200, 'answer': 202, 'posts': [], 'down': False}


def sitemap(rows):
    return '<?xml version="1.0"?><urlset>' + ''.join(f'<url><loc>{u}</loc><lastmod>{m}</lastmod></url>' for u, m in rows) + '</urlset>'


def fake(request):
    if WORLD['down']:
        raise httpx.ConnectError('down', request=request)
    if request.url == 'https://jeelive.ai/sitemap.xml':
        return httpx.Response(WORLD['sitemap_status'], text=WORLD['sitemap'])
    if str(request.url) == X.ENDPOINT and request.method == 'POST':
        WORLD['posts'].append(json.loads(request.content))
        return httpx.Response(WORLD['answer'])
    return httpx.Response(599)


class Fake(REAL):
    def __init__(self, **kw):
        super().__init__(transport=httpx.MockTransport(fake), **{k: v for k, v in kw.items() if k != 'transport'})


async def main():
    X.httpx = SimpleNamespace(AsyncClient=Fake, HTTPError=httpx.HTTPError)
    own, _ = await mkstaff('owner', 'idx')
    rev, _ = await mkstaff('reviewer', 'idx')
    anon = client()
    key_file = Path('/app/frontend/public') / f'{KEY}.txt'
    check('the key is 32 hex and its file holds exactly the key', re.fullmatch(r'[0-9a-f]{32}', KEY) and key_file.read_text() == KEY)
    check('signed out: 401', (await anon.get('/api/admin/seo/indexnow')).status_code == 401 and (await anon.post('/api/admin/seo/indexnow')).status_code == 401)
    check('reviewer: 403', (await rev.get('/api/admin/seo/indexnow')).status_code == 403 and (await rev.post('/api/admin/seo/indexnow')).status_code == 403)

    os.environ['FRONTEND_URL'] = 'https://neet-mock-live--064ec8ar.preview.emergentagent.com'
    WORLD['sitemap'] = sitemap([('https://jeelive.ai/', '2026-12-07')])
    r = (await own.post('/api/admin/seo/indexnow')).json()
    check('preview never sends', r['status'].startswith('Preview') and WORLD['posts'] == [], (r, WORLD['posts']))
    st = (await own.get('/api/admin/seo/indexnow')).json()
    check('preview: state says live False', st['live'] is False, st)
    for odd in ('', 'https://jeelive.ai.evil.com', 'http://localhost:3000', 'https://evil.example'):
        os.environ['FRONTEND_URL'] = odd
        check(f'fail closed: {odd or "no FRONTEND_URL"} never sends', X.live() is False)
    os.environ['FRONTEND_URL'] = 'https://jee-mock-tests-9.emergent.host'
    os.environ['INDEXNOW_SITE_URL'] = 'https://jee-mock-tests-9.emergent.host'  # NeetLive Phase 6: the live site is configuration
    check('the emergent.host deploy address counts as live', X.live() is True)

    os.environ['FRONTEND_URL'] = 'https://jeelive.ai'
    os.environ['INDEXNOW_SITE_URL'] = 'https://jeelive.ai'
    rows = [('https://jeelive.ai/', '2026-12-07'), ('https://jeelive.ai/jee-main/pyq/2025-jan-22-shift-1/q1', '2026-12-07'),
            ('https://jeelive.ai/guides/a&amp;b', '2026-12-01'), ('https://evil.example/x', '2026-12-07')]
    WORLD['sitemap'] = sitemap(rows)
    r = (await own.post('/api/admin/seo/indexnow')).json()
    p = WORLD['posts'][-1] if WORLD['posts'] else {}
    check('live: one POST with host, key, keyLocation', len(WORLD['posts']) == 1 and p.get('host') == 'jeelive.ai' and p.get('key') == KEY
          and p.get('keyLocation') == f'https://jeelive.ai/{KEY}.txt', p)
    check('live: only jeelive.ai addresses, &amp; unescaped', sorted(p.get('urlList', [])) == sorted(['https://jeelive.ai/', 'https://jeelive.ai/jee-main/pyq/2025-jan-22-shift-1/q1',
          'https://jeelive.ai/guides/a&b']), p.get('urlList'))
    check('live: reply says sent 3', r['last_sent'] == 3 and r['status'].startswith('Theek'), r)
    check('the send is audited', await H.TDB.tejas_audits.count_documents({'action': 'IndexNow send'}) == 2)
    st = (await own.get('/api/admin/seo/indexnow')).json()
    check('state: total 3, last 3, by owner, no address list in the reply', st['total'] == 3 and st['last_sent'] == 3 and st['by'] == 'owner' and 'sent' not in st, st)

    r = (await own.post('/api/admin/seo/indexnow')).json()
    check('nothing new: no POST', len(WORLD['posts']) == 1 and r['last_sent'] == 0 and 'koi naya' in r['status'], r)
    rows[1] = (rows[1][0], '2026-12-08')
    rows.append(('https://jeelive.ai/jee-main/pyq/mathematics', '2026-12-08'))
    WORLD['sitemap'] = sitemap(rows)
    WORLD['answer'] = 429
    r = (await own.post('/api/admin/seo/indexnow')).json()
    check('IndexNow says 429: told, not remembered', '429' in r['status'] and len(WORLD['posts']) == 2, r)
    WORLD['answer'] = 200
    r = (await own.post('/api/admin/seo/indexnow')).json()
    check('next send: exactly the changed + the new address', sorted(WORLD['posts'][-1]['urlList']) == sorted([rows[1][0], rows[-1][0]]) and r['last_sent'] == 2, WORLD['posts'][-1])
    WORLD['sitemap_status'] = 404
    r = (await own.post('/api/admin/seo/indexnow')).json()
    check('sitemap missing: told, no POST', '404' in r['status'] and len(WORLD['posts']) == 3, r)
    WORLD['sitemap_status'], WORLD['down'] = 200, True
    r = (await own.post('/api/admin/seo/indexnow')).json()
    check('network down: told', r['status'].startswith('Network'), r)
    WORLD['down'] = False

    os.environ['WEBHOOK_CRON_SECRET'] = 'test-cron-secret-0123456789abcdef-xyz'
    env = {'event': 'schedule.triggered', 'run_id': 'run-1', 'data': None}
    check('cron: no auth 401', (await anon.post('/api/cron/indexnow', json=env)).status_code == 401)
    check('cron: no auth + empty body still 401', (await anon.post('/api/cron/indexnow', json={})).status_code == 401)
    check('cron: no auth + not JSON still 401', (await anon.post('/api/cron/indexnow', content=b'x', headers={'Content-Type': 'application/json'})).status_code == 401)
    check('cron: wrong auth 401', (await anon.post('/api/cron/indexnow', json=env, headers={'Authorization': 'Bearer nope'})).status_code == 401)
    auth = {'Authorization': 'Bearer ' + os.environ['WEBHOOK_CRON_SECRET'], 'X-Webhook-Id': 'run-1'}
    check('cron: bad envelope 400', (await anon.post('/api/cron/indexnow', json={'event': 'x'}, headers={'Authorization': auth['Authorization']})).status_code in (400, 422))
    rows.append(('https://jeelive.ai/how-we-check', '2026-12-08'))
    WORLD['sitemap'] = sitemap(rows)
    r = await anon.post('/api/cron/indexnow', json=env, headers=auth)
    check('cron: accepted', r.status_code == 200 and r.json().get('accepted') is True and not r.json().get('duplicate'), r.text)
    await asyncio.sleep(0.3)
    check('cron: the background send told IndexNow the one new page', WORLD['posts'][-1]['urlList'] == ['https://jeelive.ai/how-we-check'], WORLD['posts'][-1])
    st = (await own.get('/api/admin/seo/indexnow')).json()
    check('cron: state by cron', st['by'] == 'cron' and st['last_sent'] == 1, st)
    r = await anon.post('/api/cron/indexnow', json=env, headers=auth)
    check('cron: the same run again is a duplicate, no second send', r.json().get('duplicate') is True and len(WORLD['posts']) == 4, (r.text, len(WORLD['posts'])))


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('completed without exception', False, repr(e))
    finally:
        X.httpx = httpx
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in B.RESULTS if not r[1]]
        print('dropped', H.TEST_DB)
        print(f'TOTAL {len(B.RESULTS)} PASS {len(B.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
