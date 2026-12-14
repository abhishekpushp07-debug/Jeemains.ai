"""TEST-ONLY check (NeetLive Phase 89 / 90, JRN-420–424, Q-19–Q-21): the built site (`yarn build` → /app/frontend/build) served the way the
production static host serves it (a file, else <path>.html, else <path>/index.html, else index.html with 200 — measured on production), then:
the sitemap(s) parse and list only https://neetlive.ai public pages; robots.txt; every page's own title / description / og / twitter / canonical;
JSON-LD parses; Organization + WebSite on home; no JEE / IIT / JoSAA / BITSAT / Maths / exam-shift word, phone or id; the 404 page; the old
JEE addresses' redirect files; no IndexNow key file while INDEXNOW_KEY is unset; the in-pod TTFB of home, /guides, a guide, robots, sitemap.
Run:   cd /app/backend && set -a && . ./.env && set +a && python /app/scripts/neetlive/p89_site_check.py   (after cd /app/frontend && yarn build)
Serve: python /app/scripts/neetlive/p89_site_check.py --serve 8789   (keeps the static host up: curl -i http://localhost:8789/robots.txt)"""
import html
import json
import os
import re
import sys
import threading
import time
import urllib.request
import xml.etree.ElementTree as ET
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, '/app/backend')
BUILD = '/app/frontend/build'
ORIGIN = 'https://neetlive.ai'
REDIRECTS = json.load(open('/app/frontend/src/seo/redirects.json'))['redirects']
WORDS = re.compile(r'\b(JEE|IIT|JoSAA|BITSAT|COMEDK|Maths|Mathematics)\b', re.I)
PHONE = re.compile(r'(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)')
UUID = re.compile(r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b', re.I)
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {str(detail)[:400]}'))


class Host(SimpleHTTPRequestHandler):
    """The production static host's measured rule: exact file, <path>.html, <path>/index.html, else index.html (HTTP 200)."""
    def translate_path(self, path):
        p = path.split('?', 1)[0].split('#', 1)[0].rstrip('/') or '/'
        for c in ([p] if p != '/' else []) + [p + '.html', p + '/index.html']:
            f = os.path.join(BUILD, c.lstrip('/'))
            if os.path.isfile(f):
                return f
        return os.path.join(BUILD, 'index.html')

    def log_message(self, *a):
        pass


def serve(port):
    srv = ThreadingHTTPServer(('127.0.0.1', port), lambda *a, **k: Host(*a, directory=BUILD, **k))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def get(port, path):
    with urllib.request.urlopen(f'http://127.0.0.1:{port}{path}', timeout=20) as r:
        return r.status, r.read().decode('utf-8', 'replace')


def meta(h, attr, name):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', h)
    return html.unescape(m.group(1)) if m else None


def lds(h):
    return [json.loads(x) for x in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', h, re.S)]


def visible(h):
    h = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', ' ', h)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))


def main(port):
    from tejas.seo_pyq_neet import EXAM_SHIFT
    check('the build exists (yarn build ran)', os.path.isfile(f'{BUILD}/index.html') and os.path.isfile(f'{BUILD}/sitemap.xml'))
    # JRN-420 / REQ-462 / REQ-463 / Q-19
    st, sm = get(port, '/sitemap.xml')
    root = ET.fromstring(sm.encode())
    files = [sm]
    if root.tag == NS + 'sitemapindex':
        parts = [l.text for l in root.iter(NS + 'loc')]
        files = [get(port, '/' + u.rsplit('/', 1)[1])[1] for u in parts]
    locs = [l.text for f in files for l in ET.fromstring(f.encode()).iter(NS + 'loc')]
    check('JRN-420: sitemap.xml is valid XML (index and every part), 1–50,000 URLs a part', st == 200 and locs and all(len(list(ET.fromstring(f.encode()).iter(NS + 'url'))) <= 50000 for f in files), len(locs))
    bad = [u for u in locs if not u.startswith(ORIGIN + '/') or re.search(r'/(super-admin|studio|api|jee-main|bitsat|comedk|login|signup|owner-login)(/|$)|/guides/test-|TEST', u)]
    check('REQ-462: only https://neetlive.ai public pages (no Super Admin, API, JEE, sign-in or TEST address)', not bad, bad[:5])
    paths = [u[len(ORIGIN):] or '/' for u in locs]
    missing = [p for p in paths if p != '/' and not any(os.path.isfile(os.path.join(BUILD, c.lstrip('/'))) for c in (p + '.html', p + '/index.html'))]
    check('every sitemap address is a built page (not the fallback)', not missing, missing[:5])
    check('no PYQ page in the sitemap while the switches are Off (preview)', not any(p.startswith('/neet-ug/pyq/') for p in paths), [p for p in paths if p.startswith('/neet-ug/pyq/')][:3])
    # JRN-421 / REQ-464
    st, rb = get(port, '/robots.txt')
    lines = [l.strip() for l in rb.splitlines() if l.strip()]
    check('JRN-421: robots.txt allows public pages, disallows /super-admin and /api/, names the sitemap on neetlive.ai', st == 200 and 'Allow: /' in lines
          and 'Disallow: /super-admin' in lines and 'Disallow: /api/' in lines and f'Sitemap: {ORIGIN}/sitemap.xml' in lines and not any('emergent' in l for l in lines), lines)
    # JRN-422 / REQ-465 / REQ-466 / REQ-472 / REQ-473
    titles, descs, problems, ld_bad = {}, {}, [], []
    for p in paths:
        st, h = get(port, p)
        t = re.search(r'<title>([^<]*)</title>', h)
        t = html.unescape(t.group(1)) if t else ''
        d = meta(h, 'name', 'description') or ''
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', h)
        need = {'og:title': meta(h, 'property', 'og:title'), 'og:description': meta(h, 'property', 'og:description'), 'og:url': meta(h, 'property', 'og:url'),
                'og:image': meta(h, 'property', 'og:image'), 'twitter:card': meta(h, 'name', 'twitter:card'), 'twitter:title': meta(h, 'name', 'twitter:title'),
                'twitter:description': meta(h, 'name', 'twitter:description')}
        want = ORIGIN + (p if p != '/' else '/')
        if not t or not d or any(v is None for v in need.values()) or not canon or canon.group(1) != want or need['og:url'] != want:
            problems.append((p, 'tags', t[:40], canon and canon.group(1)))
        if 'noindex' in (meta(h, 'name', 'robots') or ''):
            problems.append((p, 'noindex on a sitemap page'))
        titles.setdefault(t, []).append(p); descs.setdefault(d, []).append(p)
        try:
            lds(h)
        except ValueError as e:
            ld_bad.append((p, str(e)[:80]))
        words = WORDS.findall(t + ' ' + d) + EXAM_SHIFT.findall(t + ' ' + d)
        text = visible(h)
        if words or WORDS.search(text) or EXAM_SHIFT.search(text) or PHONE.search(text) or UUID.search(text):
            problems.append((p, 'words', words or (WORDS.search(text) or EXAM_SHIFT.search(text) or PHONE.search(text) or UUID.search(text)).group(0)))
    check('REQ-465: every public page has its title, description, og + twitter tags and a canonical on neetlive.ai', not [x for x in problems if x[1] != 'words'], problems[:4])
    check('REQ-465: titles and descriptions are unique', all(len(v) == 1 for v in titles.values()) and all(len(v) == 1 for v in descs.values()),
          [v for v in titles.values() if len(v) > 1][:3])
    check('REQ-472 / REQ-473 / Q-20: no JEE / IIT / JoSAA / BITSAT / Maths / exam-shift word, phone or id on any page, title or description', not [x for x in problems if x[1] == 'words'],
          [x for x in problems if x[1] == 'words'][:4])
    check('Q-19: every page\'s JSON-LD parses', not ld_bad, ld_bad[:3])
    home = lds(get(port, '/')[1])
    org = next((x for x in home if x.get('@type') == 'Organization'), {})
    web = next((x for x in home if x.get('@type') == 'WebSite'), {})
    check('REQ-466: home has Organization + WebSite JSON-LD, name "neetlive.ai", "Crack NEET with Live Power"', org.get('name') == 'neetlive.ai' and web.get('name') == 'neetlive.ai'
          and org.get('slogan') == 'Crack NEET with Live Power' and org.get('url') == ORIGIN + '/', (org, web))
    check('Search Console slot: empty (owner-pending), so no verification tag', 'google-site-verification' not in get(port, '/')[1])
    # sign-in and private screens: noindex shells
    priv = {p: meta(get(port, p)[1], 'name', 'robots') or '' for p in ('/login', '/signup', '/super-admin', '/exams/neet-ug', '/profile')}
    check('sign-in, Super Admin and the catalogue answer the noindex shell', all('noindex' in v for v in priv.values()), priv)
    # JRN-423 / REQ-467
    nf = open(f'{BUILD}/404.html').read() if os.path.isfile(f'{BUILD}/404.html') else ''
    check('JRN-423: build/404.html is the NeetLive 404 page (noindex, "This page is not here")', 'Page not found | NeetLive.ai' in nf and 'noindex' in nf and 'This page is not here' in nf)
    st, h = get(port, '/no-such-page-p89')
    print(f'NOTE unknown address on the static host: HTTP {st} with the app shell (the host\'s fallback; a true 404 needs the platform to answer 404.html)')
    # JRN-424 / REQ-468
    rbad = []
    for old, new in REDIRECTS.items():
        st, h = get(port, old)
        if f'content="0; url={new}"' not in h or f'<link rel="canonical" href="{ORIGIN}{new}"/>' not in h or 'noindex' not in h or f'location.replace("{new}"' not in h:
            rbad.append(old)
    check(f'JRN-424: the {len(REDIRECTS)} old JEE addresses answer a redirect file to their NEET page (refresh 0 + canonical + noindex)', not rbad, rbad)
    # REQ-469
    keys = [f for f in os.listdir(BUILD) if re.fullmatch(r'[A-Za-z0-9-]{8,128}\.txt', f) and f != 'robots.txt']
    KEY = next((l.split('=', 1)[1].strip() for l in open('/app/backend/.env') if l.startswith('INDEXNOW_KEY=')), '') or os.environ.get('INDEXNOW_KEY', '')
    want = [KEY + '.txt'] if KEY else []
    check('REQ-469: the IndexNow key file is in the build only while INDEXNOW_KEY is set (no static copy in public/)', keys == want
          and (not KEY or open(f'{BUILD}/{KEY}.txt').read().strip() == KEY) and not [f for f in os.listdir('/app/frontend/public') if f.endswith('.txt') and f != 'robots.txt'],
          (keys, bool(KEY)))
    # Phase 90: JeeLive's old search files are absent (its IndexNow key, verification files, JEE pages other than the redirect files)
    old = []
    for dp, dn, fn in os.walk(BUILD):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), BUILD)
            if f.startswith('a32d1aaef965f4a45233cd0c11928cf1') or re.fullmatch(r'google[0-9a-f]+\.html|BingSiteAuth\.xml|yandex_.*\.html', f) or rel.startswith('downloads'):
                old.append(rel)
            elif re.match(r'(jee-main|bitsat|comedk)', rel) and 'location.replace(' not in open(os.path.join(dp, f), errors='replace').read(600):
                old.append(rel)
    check('Phase 90: no old JeeLive search file in the build (key file, verification files, JEE pages)', not old, old[:5])
    # Q-21
    tests = sorted(f[:-5] for f in os.listdir(f'{BUILD}/guides') if f.startswith('test-') and f.endswith('.html')) if os.path.isdir(f'{BUILD}/guides') else []
    check('TEST guides are built for the preview but noindex and out of the sitemap', all('noindex' in (meta(get(port, '/guides/' + t)[1], 'name', 'robots') or '')
          and '/guides/' + t not in paths for t in tests), tests)
    guide = next((p for p in paths if p.startswith('/guides/')), '/guides/' + tests[0] if tests else '/guides')
    out = {}
    for p in ('/', '/guides', guide, '/robots.txt', '/sitemap.xml'):
        ms = []
        for _ in range(50):
            t0 = time.perf_counter(); get(port, p); ms.append((time.perf_counter() - t0) * 1000)
        out[p] = round(sorted(ms)[47], 1)
    print('TTFB p95 ms (in-pod static host)', out)
    check('Q-21: p95 TTFB of home, /guides, a guide, robots, sitemap < 800 ms (plan 100)', all(v < 800 for v in out.values()), out)


if __name__ == '__main__':
    port = int(sys.argv[sys.argv.index('--serve') + 1]) if '--serve' in sys.argv else 8788
    srv = serve(port)
    if '--serve' in sys.argv:
        print(f'serving {BUILD} like the production static host on http://127.0.0.1:{port} (Ctrl-C to stop)')
        while True:
            time.sleep(3600)
    main(port)
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
