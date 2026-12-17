"""READ-ONLY Phase 104 production check (REQ-657 / REQ-658, Q-91 / Q-92).
Sends only GET requests to public routes: no sign-in, no cookies, no writes, at most 1 request per second, 10 s timeout, about 20 requests in total.
It never tries to fix anything: every failing check names its plain next step (redeploy / owner setting / Emergent Support).
Run:  python scripts/neetlive/prod_check104.py                 (production: https://neetlive.ai + https://www.neetlive.ai)
      python scripts/neetlive/prod_check104.py --base <url>    (self-test on the preview; www checks are skipped)
Writes memory/neetlive/PROD_CHECK104_<host>.json (results + the full request log)."""
import argparse, json, re, socket, ssl, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

LOG, RESULTS = [], []
UA = 'NeetLive-prod-check104/1.0 (read-only, GET only)'
_last = [0.0]


def get(url, binary=False):
    """The only network call in this file: a cookie-less GET, at most 1 per second."""
    wait = 1.0 - (time.monotonic() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.monotonic()
    req = urllib.request.Request(url, method='GET', headers={'User-Agent': UA, 'Accept': '*/*'})
    assert req.get_method() == 'GET' and 'Cookie' not in req.headers and 'Authorization' not in req.headers
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            body, status, final = r.read(), r.status, r.geturl()
    except urllib.error.HTTPError as e:
        body, status, final = e.read(), e.code, url
    except Exception as e:   # noqa: BLE001
        LOG.append({'method': 'GET', 'url': url, 'status': None, 'error': repr(e)[:160]})
        return None, b'' if binary else '', url
    LOG.append({'method': 'GET', 'url': url, 'status': status, 'bytes': len(body)})
    return status, (body if binary else body.decode('utf-8', 'replace')), final


def check(name, ok, detail, nxt):
    RESULTS.append({'check': name, 'ok': bool(ok), 'detail': detail, 'next_step': None if ok else nxt})
    print(('PASS ' if ok else 'TODO ') + name + ' :: ' + str(detail)[:200] + ('' if ok else '  →  ' + nxt), flush=True)


def tls_days(host):
    ctx = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=10) as s, ctx.wrap_socket(s, server_hostname=host) as t:
        exp = datetime.strptime(t.getpeercert()['notAfter'], '%b %d %H:%M:%S %Y %Z').replace(tzinfo=timezone.utc)
    return (exp - datetime.now(timezone.utc)).days


def jbody(t):
    try:
        return json.loads(t)
    except Exception:   # noqa: BLE001
        return {}


TEST_RX = re.compile(r'\bTEST[_ \-:]|TEST_NEET_FIXTURE|tscheck-')
REDEPLOY = 'redeploy needed: owner saves and redeploys (DEPLOY_GUIDE_OWNER.md › Redeploy addendum), then runs this check again'
SUPPORT = 'Emergent Support (platform)'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--base', default='https://neetlive.ai'); a = ap.parse_args()
    base = a.base.rstrip('/'); host = urlparse(base).hostname; prod = host == 'neetlive.ai'
    hosts = [base, 'https://www.neetlive.ai'] if prod else [base]

    # D · health and version (both hosts)
    for h in hosts:
        st, t, _ = get(h + '/api/health'); d = jbody(t).get('data') or {}
        check(f'health {urlparse(h).hostname}', st == 200 and d.get('status') == 'ok' and d.get('storage_root_ok') is True,
              {'status': st, 'service': d.get('service'), 'version': d.get('version'), 'storage_root_ok': d.get('storage_root_ok')}, SUPPORT)
    # E · TLS
    for h in hosts:
        hn = urlparse(h).hostname
        try:
            days = tls_days(hn); check(f'TLS {hn}', days > 14, f'certificate valid, {days} days left', SUPPORT + ' (certificate renewal)')
        except Exception as e:   # noqa: BLE001
            check(f'TLS {hn}', False, repr(e)[:160], SUPPORT)
    # F · canonical host
    st, home, _ = get(base + '/')
    can = re.findall(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', home)
    check('canonical on the home page', st == 200 and (bool(can) and can[0].startswith('https://neetlive.ai') if prod else True),
          {'status': st, 'canonical': can[:1], **({} if prod else {'note': 'preview dev server has no prerender: informational only'})}, REDEPLOY)
    if prod:
        st, wh, final = get('https://www.neetlive.ai/')
        wc = re.findall(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', wh)
        check('www points search engines to neetlive.ai', st == 200 and bool(wc) and wc[0].startswith('https://neetlive.ai'),
              {'status': st, 'final_url': final, 'canonical': wc[:1], 'note': 'a real 301 www → apex is a platform item (PENDING_OWNER #15)'}, SUPPORT)
    # G · robots + sitemap on the real domain
    st, rb, _ = get(base + '/robots.txt')
    check('robots.txt', st == 200 and 'Sitemap:' in rb and (not prod or 'https://neetlive.ai/sitemap.xml' in rb), {'status': st, 'sitemap_line': [x for x in rb.splitlines() if x.startswith('Sitemap')][:1]}, REDEPLOY)
    st, sm, _ = get(base + '/sitemap.xml')
    locs = re.findall(r'<loc>([^<]+)</loc>', sm)
    check('sitemap.xml', st == 200 and (len(locs) > 0 and all(u.startswith('https://neetlive.ai') for u in locs) if prod else True) and not TEST_RX.search(sm),
          {'status': st, 'urls': len(locs), 'all_on_domain': all(u.startswith('https://neetlive.ai') for u in locs), 'test_hits': len(TEST_RX.findall(sm))}, REDEPLOY)
    # H · IndexNow key file (only if the owner has set the key)
    st, t, _ = get(base + '/api/public/indexnow-key'); k = jbody(t)
    if st == 200 and k.get('key'):
        st2, kt, _ = get(base + k.get('file', '/' + k['key'] + '.txt'))
        check('IndexNow key file', st2 == 200 and kt.strip() == k['key'], {'key_file': k.get('file'), 'status': st2}, REDEPLOY)
    else:
        check('IndexNow key file', True, {'status': st, 'state': 'key not set by the owner yet: nothing is sent (owner item)'}, '')
    # I · public switch states
    st, t, _ = get(base + '/api/feed/v1')
    check('partner feed is off (503 off) until connect day', st == 503 and jbody(t).get('off') is True, {'status': st, 'body': t[:60]}, 'owner setting: leave Witcircle / Wit Card feed Off until their keys arrive')
    st, t, _ = get(base + '/api/series'); items = (jbody(t).get('data') or {}).get('items')
    check('test series shows "coming soon" (no public series yet)', st == 200 and items == [], {'status': st, 'items': None if items is None else len(items)},
          'owner setting: series stays hidden until its dates and papers are ready (Handbook 03)')
    rf = [u for u in locs if 'rapid' in u.lower()]
    check('Rapid Fire hidden (no public Rapid Fire page or link)', not rf and not re.search(r'href="[^"]*rapid', home, re.I), {'sitemap_rapid_urls': len(rf)}, 'owner setting: Rapid Fire stays Off until the Witcircle contract')
    # TEST fixtures in public catalogues
    hits = {}
    for p in ('/api/public/pyq', '/api/public/neet-ug/pyq', '/neet-ug/free-mock-tests'):
        st, t, _ = get(base + p); hits[p] = (st, len(TEST_RX.findall(t)))
    hits['/api/series'] = (200, len(TEST_RX.findall(json.dumps(items or []))))
    hits['/sitemap.xml'] = (200, len(TEST_RX.findall(sm)))
    check('0 TEST fixtures visible in public catalogues', all(n == 0 for _, n in hits.values()), hits, 'owner: switch the TEST paper Off in Super Admin (or run test_cleanup103 on the preview only)')
    # P · which code runs: the Phase 103b fingerprint (Hinglish 404 words in the shipped bundle) and the unknown-URL shell
    st, nf, _ = get(base + '/xyz-unknown-104')
    js = re.findall(r'src="(/static/js/(?:main\.[0-9a-f]+|bundle)\.js)"', nf) or re.findall(r'src="(/static/js/(?:main\.[0-9a-f]+|bundle)\.js)"', home)
    st2, mj, _ = get(base + js[0]) if js else (None, '', '')
    marks = {'phase103b_404_words': 'Yeh page nahi mila' in mj, 'phase103b_error_home': 'error-home' in mj}
    check('production runs the Phase 103b code (Hinglish 404 in the shipped bundle)', all(marks.values()),
          {'unknown_url_status': st, 'bundle': js[:1], 'bundle_status': st2, **marks}, REDEPLOY)

    bad_methods = [x for x in LOG if x['method'] != 'GET']
    check('this script sent only GET requests, no cookies, no sign-in', not bad_methods, {'requests': len(LOG), 'non_get': len(bad_methods)}, 'fix the script (never production)')
    todo = [r for r in RESULTS if not r['ok']]
    out = Path(__file__).resolve().parents[2] / 'memory' / 'neetlive' / f'PROD_CHECK104_{host}.json'
    out.write_text(json.dumps({'at': datetime.now(timezone.utc).isoformat(), 'base': base, 'results': RESULTS, 'requests': LOG}, indent=1))
    print(f'PROD_CHECK104 {host} · checks {len(RESULTS)} · ok {len(RESULTS) - len(todo)} · todo {len(todo)} · requests {len(LOG)} (all GET)', flush=True)
    for r in todo:
        print('  NEXT:', r['check'], '→', r['next_step'], flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
