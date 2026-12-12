"""TEST-ONLY Phase 89 (REQ-463, REQ-469–471, JRN-425/426, Q-22): IndexNow's live-only rule with a stub receiver, the key file door, the
guides sitemap without TEST guides, and the sitemap split rule. Isolated NEET database; no request leaves the pod (httpx is a MockTransport).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/seo_indexnow_iso89.py
"""
import asyncio, json, os, subprocess, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from tejas import structure  # noqa: E402
import httpx  # noqa: E402
from tejas import seo_indexnow as IX  # noqa: E402

KEY = '0123456789abcdef0123456789abcdef'
SITE = 'https://neetlive.ai'
STATE = {'sitemap': [], 'key_file': True}
POSTS, OUTSIDE = [], []
RealClient = httpx.AsyncClient


def handler(req):
    u = str(req.url)
    if req.method == 'POST' and req.url.host == 'api.indexnow.org':
        POSTS.append(json.loads(req.content)); return httpx.Response(200)
    if u == f'{SITE}/{KEY}.txt':
        return httpx.Response(200, text=KEY) if STATE['key_file'] else httpx.Response(404)
    if u == f'{SITE}/sitemap.xml':
        body = ''.join(f'<url><loc>{l}</loc><lastmod>{m}</lastmod></url>' for l, m in STATE['sitemap'])
        return httpx.Response(200, text=f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>')
    OUTSIDE.append(u); return httpx.Response(599)


class Stub(RealClient):
    def __init__(self, *a, **k):
        k.pop('transport', None)
        super().__init__(*a, transport=httpx.MockTransport(handler), **k)


def env(**kv):
    for k, v in kv.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own89')
    anon = client()
    IX.httpx.AsyncClient = Stub
    await H.TDB.tejas_site_flags.delete_many({'_id': 'indexnow'})
    STATE['sitemap'] = [(f'{SITE}/', '2026-12-01'), (f'{SITE}/neet-ug/pyq', '2026-12-01'), (f'{SITE}/guides/a-real-guide', '2026-12-02'),
                        ('https://elsewhere.example/x', '2026-12-01')]

    # JRN-426: production with the key and the host neetlive.ai
    env(INDEXNOW_KEY=KEY, FRONTEND_URL=SITE, INDEXNOW_SITE_URL=None)
    r = await IX.send(came_in_on='neetlive.ai')
    check('JRN-426 / REQ-471: live (key set, host neetlive.ai) sends the sitemap\'s neetlive.ai addresses to the stub, once', len(POSTS) == 1
          and POSTS[0]['host'] == 'neetlive.ai' and POSTS[0]['key'] == KEY and POSTS[0]['keyLocation'] == f'{SITE}/{KEY}.txt'
          and sorted(POSTS[0]['urlList']) == sorted([f'{SITE}/', f'{SITE}/neet-ug/pyq', f'{SITE}/guides/a-real-guide']) and r['last_sent'] == 3, (r, POSTS))
    r = await IX.send(came_in_on='neetlive.ai')
    check('nothing changed -> nothing sent (still 1 POST)', len(POSTS) == 1 and r['last_sent'] == 0, r)
    STATE['sitemap'][2] = (f'{SITE}/guides/a-real-guide', '2026-12-12'); STATE['sitemap'].append((f'{SITE}/neet-ug/pyq/2024', '2026-12-12'))
    r = await IX.send(came_in_on='www.neetlive.ai')
    check('only the changed / new addresses are sent next time', len(POSTS) == 2 and sorted(POSTS[1]['urlList']) == sorted([f'{SITE}/guides/a-real-guide', f'{SITE}/neet-ug/pyq/2024']), POSTS[-1:])
    n = len(POSTS)

    # JRN-426 second half / REQ-470: every other case sends nothing
    STATE['sitemap'].append((f'{SITE}/neet-ug/2027', '2026-12-12'))
    cases = {'host = the emergent.host deployment': dict(came_in_on='neet-mock-live.emergent.host', e={}),
             'preview (FRONTEND_URL on the preview host)': dict(came_in_on='neetlive.ai', e={'FRONTEND_URL': 'https://neet-mock-live--064ec8ar.preview.emergentagent.com'}),
             'preview (the request came in on the preview host)': dict(came_in_on='neet-mock-live--064ec8ar.preview.emergentagent.com', e={}),
             'key missing': dict(came_in_on='neetlive.ai', e={'INDEXNOW_KEY': None}),
             'INDEXNOW_SITE_URL not neetlive.ai': dict(came_in_on='example.com', e={'INDEXNOW_SITE_URL': 'https://example.com'}),
             'localhost': dict(came_in_on='localhost', e={'FRONTEND_URL': 'http://localhost:3000'})}
    for name, c in cases.items():
        env(INDEXNOW_KEY=KEY, FRONTEND_URL=SITE, INDEXNOW_SITE_URL=None); env(**c['e'])
        r = await IX.send(came_in_on=c['came_in_on'])
        check(f'REQ-470: {name} -> nothing sent', len(POSTS) == n and r.get('skipped'), r)
    env(INDEXNOW_KEY=KEY, FRONTEND_URL=SITE, INDEXNOW_SITE_URL=None)
    STATE['key_file'] = False
    r = await IX.send(came_in_on='neetlive.ai')
    check('live but the key file is not on the site -> nothing sent, a plain status', len(POSTS) == n and r['status'].startswith('Key file nahi mila'), r)
    STATE['key_file'] = True

    # JRN-425: the preview's own doors
    env(FRONTEND_URL='https://neet-mock-live--064ec8ar.preview.emergentagent.com')
    ix = await own.post('/api/admin/seo/indexnow')
    j = ix.json(); j = j.get('data', j)
    check('JRN-425: "Abhi bhejo" on preview -> refused "preview never sends", nothing sent', j.get('refused') == 'preview never sends' and len(POSTS) == n, j)
    os.environ['WEBHOOK_CRON_SECRET'] = 'TEST-p89-cron'
    cr = await anon.post('/api/cron/indexnow', headers={'Authorization': 'Bearer TEST-p89-cron', 'X-Webhook-Id': 'p89-run-1'}, json={'event': 'schedule.triggered', 'run_id': 'p89-run-1'})
    await asyncio.sleep(0.3)
    rc = await H.TDB.tejas_cron_receipts.find_one({'_id': 'indexnow:p89-run-1'})
    check('JRN-425 / REQ-471: the hourly cron on preview runs and records "skipped"; nothing sent', cr.status_code == 200 and rc and rc.get('result') == 'skipped' and len(POSTS) == n, (cr.status_code, rc))
    check('the cron without its secret -> 401', (await anon.post('/api/cron/indexnow', json={'event': 'schedule.triggered', 'run_id': 'x'})).status_code == 401)
    env(INDEXNOW_KEY=None)
    k = await anon.get('/api/public/indexnow-key')
    check('REQ-469: key unset -> the key door answers 404 (so the build writes no key file)', k.status_code == 404)
    env(INDEXNOW_KEY=KEY)
    k = await anon.get('/api/public/indexnow-key')
    kj = k.json(); kj = kj.get('data', kj)
    check('REQ-469: key set -> the build learns the key and its root file name', k.status_code == 200 and kj == {'key': KEY, 'file': f'/{KEY}.txt'}, kj)
    check('Q-22: no request left the pod (every outbound call went to the stub)', not OUTSIDE, OUTSIDE)

    # guides sitemap: never a TEST guide
    for slug, h1 in (('test-p89-fixture', 'TEST P89 guide that must stay out'), ('neet-real-89', 'A real NEET guide for the sitemap check')):
        r = await own.post('/api/admin/guides', json={'text': f'slug: {slug}\n# {h1}\nA paragraph long enough to be a real NEET UG guide for this check.', 'publish': True})
        check(f'guide {slug} published', r.status_code == 200, r.text[:120])
    sm = (await anon.get('/api/guides/sitemap.xml')).text
    check('the guides sitemap lists the real guide, never a TEST one', 'neet-real-89' in sm and 'test-p89' not in sm, sm[:300])
    th = await anon.get('/api/pages/guides/test-p89-fixture')
    rh = await anon.get('/api/pages/guides/neet-real-89')
    check('a TEST guide\'s HTML is noindex; a real one is not', 'noindex' in th.text and 'noindex' in th.headers.get('x-robots-tag', '') and 'noindex' not in rh.text)

    # REQ-463: the split rule (scripts/sitemap-split.js)
    js = r"""const {split} = require('/app/frontend/scripts/sitemap-split.js');
const mk = n => Array.from({length: n}, (_, i) => ({loc: 'https://neetlive.ai/p/' + i}));
const a = split('https://neetlive.ai', '2026-12-12', mk(50000)), b = split('https://neetlive.ai', '2026-12-12', mk(120001));
const c = split('https://neetlive.ai', '2026-12-12', mk(300), {urls: 50000, bytes: 10000});
const n = x => (x.match(/<url>/g) || []).length;
console.log(JSON.stringify({a: Object.keys(a), b: Object.keys(b), bn: Object.keys(b).filter(k => k !== 'sitemap.xml').map(k => n(b[k])),
  bi: (b['sitemap.xml'].match(/<sitemap>/g) || []).length, bidx: b['sitemap.xml'].includes('<sitemapindex'),
  c: Object.keys(c).length - 1, cmax: Math.max(...Object.keys(c).filter(k => k !== 'sitemap.xml').map(k => Buffer.byteLength(c[k]))), cn: Object.keys(c).filter(k => k !== 'sitemap.xml').reduce((s, k) => s + n(c[k]), 0)}));"""
    out = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60).stdout)
    check('REQ-463: 50,000 URLs -> one sitemap.xml', out['a'] == ['sitemap.xml'], out['a'])
    check('REQ-463: 120,001 URLs -> a sitemap index over 3 parts (50,000 / 50,000 / 20,001)', out['bidx'] and out['bi'] == 3 and out['bn'] == [50000, 50000, 20001], out)
    check('REQ-463: the byte limit splits too (each part within it, no URL lost)', out['c'] > 1 and out['cmax'] <= 10000 and out['cn'] == 300, out)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        IX.httpx.AsyncClient = RealClient
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
