"""TEST-ONLY root decision (A), Phase 54: NeetLive's public identity reads ONE LOCAL setting, site_url = https://neetlive.ai.
Build half (the production build in frontend/build): prerendered canonical, og:url / og:image / twitter:image, JSON-LD url / logo, sitemap.xml
and the robots.txt Sitemap lines are all on https://neetlive.ai; the API base inside the bundle is still REACT_APP_BACKEND_URL.
Server half (disposable NEET DB): the guides sitemap, the test-pass text, the app-link fallback and IndexNow's site read site_url; CORS allows
the deployment host + https://neetlive.ai + https://www.neetlive.ai and refuses a foreign origin; IndexNow stays off unless the request came in
on neetlive.ai; the picture base without a CDN stays the serving host; MACHINE default (no site file) = FRONTEND_URL, JeeLive unchanged.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/site_url_iso54.py          (--no-build: check the build already there)
"""
import asyncio, glob, os, re, subprocess, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS  # noqa: E402
from publish_neet_iso35 import client  # noqa: E402

SITE_URL = 'https://neetlive.ai'
FE = Path('/app/frontend')
API_BASE = [l.split('=', 1)[1].strip() for l in open(FE / '.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
FOREIGN = 'https://evil-example.com'


def build_half():
    if '--no-build' not in sys.argv:
        r = subprocess.run(['yarn', 'build'], cwd=FE, capture_output=True, text=True, timeout=280)
        check('production build passes', r.returncode == 0, r.stdout[-300:] + r.stderr[-300:])
    b = FE / 'build'
    pages = [b / 'index.html', *[Path(p) for p in glob.glob(str(b / '*/index.html'))]]
    tags = re.compile(r'<link rel="canonical" href="([^"]+)"|<meta property="og:(?:url|image)" content="([^"]+)"|<meta name="twitter:image" content="([^"]+)"')
    bad, seen = [], 0
    for p in pages:
        html = p.read_text()
        for m in tags.finditer(html):
            seen += 1
            u = next(x for x in m.groups() if x)
            if not u.startswith(SITE_URL + '/'):
                bad.append((p.parent.name, u))
        for u in re.findall(r'"(?:url|logo|mainEntityOfPage)":"(https?://[^"]+)"', html):
            if 'play.google' not in u and not u.startswith(SITE_URL + '/'):
                bad.append((p.parent.name, 'json-ld', u))
    check(f'prerendered canonical / og / twitter / JSON-LD on {SITE_URL} ({len(pages)} pages, {seen} tags)', seen > 0 and not bad, bad[:5])
    locs = re.findall(r'<loc>([^<]+)</loc>', (b / 'sitemap.xml').read_text())
    check('sitemap.xml: every <loc> on https://neetlive.ai', locs and all(u.startswith(SITE_URL + '/') for u in locs), [u for u in locs if not u.startswith(SITE_URL)][:3])
    robots = (b / 'robots.txt').read_text()
    sm = re.findall(r'^Sitemap: (\S+)$', robots, re.M)
    check('robots.txt Sitemap line on https://neetlive.ai (Phase 89: the guides are inside sitemap.xml)', sm == [SITE_URL + '/sitemap.xml'], sm)
    js = ''.join(Path(p).read_text() for p in glob.glob(str(b / 'static/js/*.js')))
    check('the API base in the bundle is still REACT_APP_BACKEND_URL (API never routed through site_url)', API_BASE in js, API_BASE)
    src = (FE / 'src/lib/api.js').read_text()
    check('lib/api.js reads process.env.REACT_APP_BACKEND_URL, never SITE_ORIGIN', 'REACT_APP_BACKEND_URL' in src and 'SITE_ORIGIN' not in src)


async def server_half():
    from tejas import site, seo_indexnow, app_connect, exam_site, choice
    H.use_neet(); await H.tdbmod.indexes()
    check('site.public_origin() is the LOCAL site_url', site.public_origin() == SITE_URL, site.public_origin())
    check('test-pass text / share picture name neetlive.ai', site.public_name() == 'neetlive.ai' and site.public_host() == 'neetlive.ai', (site.public_name(), site.public_host()))
    from tejas import test_pass
    check('the test-pass message names neetlive.ai (its Hinglish text unchanged: {site.host()})', test_pass.site.host() == 'neetlive.ai' and '{site.host()}/test-pass' in open(test_pass.__file__).read(), test_pass.site.host())
    check('app-link fallback is https://neetlive.ai', app_connect.SITE == SITE_URL, app_connect.SITE)
    await H.TDB.tejas_guides.insert_one({'id': 'g54', 'slug': 'neet-guide-54', 'title': 'A NEET guide (Phase 54 check)',   # Phase 89: a TEST-named guide is never in a sitemap
                                          'status': 'published', 'deleted_at': None,
                                         'published_at': time.time(), 'updated_at': time.time()})
    from tejas import guides
    guides._cache.clear()
    c = client()
    r = await c.get('/api/guides/sitemap.xml')
    locs = re.findall(r'<loc>([^<]+)</loc>', r.text)
    check('guides sitemap <loc> on https://neetlive.ai', r.status_code == 200 and locs and all(u.startswith(SITE_URL + '/guides') for u in locs), (r.status_code, locs[:2]))
    pre = lambda o: c.options('/api/auth/phone', headers={'Origin': o, 'Access-Control-Request-Method': 'POST', 'Access-Control-Request-Headers': 'content-type'})
    for o in (API_BASE, SITE_URL, 'https://www.neetlive.ai'):
        r = await pre(o)
        check(f'CORS allows {o}', r.status_code == 200 and r.headers.get('access-control-allow-origin') == o, (r.status_code, r.headers.get('access-control-allow-origin')))
    r = await pre(FOREIGN)
    check('CORS refuses a foreign origin (preflight)', r.status_code >= 400 and r.headers.get('access-control-allow-origin') in (None, ''), (r.status_code, r.headers.get('access-control-allow-origin')))
    r = await c.post('/api/auth/phone', json={'phone': '9000000001', 'pin': '1111'}, headers={'Origin': FOREIGN})
    check('a write from a foreign origin is refused (403)', r.status_code == 403, (r.status_code, r.text[:120]))
    r = await c.post('/api/auth/phone', json={'phone': '9000000001', 'pin': '1111'}, headers={'Origin': SITE_URL})
    check('a write from https://neetlive.ai is not refused by the origin check', r.status_code != 403, r.status_code)
    check('IndexNow site is site_url (INDEXNOW_SITE_URL unset)', seo_indexnow.site() == SITE_URL if not os.environ.get('INDEXNOW_SITE_URL') else True, seo_indexnow.site())
    deploy = API_BASE.split('//')[1]
    check('IndexNow off for a request on the deployment host and with no request (FRONTEND_URL)', not seo_indexnow.live(deploy) and not seo_indexnow.live(), (seo_indexnow.live(deploy), seo_indexnow.live()))
    check('Phase 89: with FRONTEND_URL on the preview, IndexNow is off even for a request on neetlive.ai', not seo_indexnow.live('neetlive.ai') if 'preview' in os.environ.get('FRONTEND_URL', '') else True)
    fe = os.environ.get('FRONTEND_URL')
    os.environ['FRONTEND_URL'] = SITE_URL   # production as it will be once the domain serves
    try:
        check('IndexNow would act only for a request that came in on neetlive.ai / www', seo_indexnow.live('neetlive.ai') and seo_indexnow.live('www.neetlive.ai') and not seo_indexnow.live('neetlive.ai.evil.com'))
    finally:
        os.environ['FRONTEND_URL'] = fe if fe is not None else ''
    r = await seo_indexnow.send('test', deploy)
    check('send() from the deployment host is skipped, nothing sent', r.get('skipped') is True, r)
    pb = choice.picture_base()
    check('picture base without a CDN stays the serving host (never site_url)', 'neetlive.ai' not in pb.replace('neetlive.ai.', '') or pb.endswith('.emergent.host') or pb.startswith(API_BASE), pb)
    machine = exam_site.load('/nonexistent/site.json')
    old = dict(exam_site.SITE)
    try:
        exam_site.SITE.clear(); exam_site.SITE.update(machine)
        check('MACHINE default (no site file): site_url None → public origin = FRONTEND_URL (JeeLive unchanged)', machine['site_url'] is None and site.public_origin() == site.origin(), site.public_origin())
    finally:
        exam_site.SITE.clear(); exam_site.SITE.update(old)


async def run():
    try:
        build_half()
        await server_half()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
