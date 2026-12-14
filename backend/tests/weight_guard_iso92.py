"""TEST-ONLY Phase 92 guard (static, no browser, about 5 s): the page-weight decisions stay in place.
1. CSS purge: no dead rule is back in our src CSS (scripts/neetlive/p92_css_dead.py --check against the production build in frontend/build).
2. PostHog: init only after load + idle, never on question / answer screens, events dropped there, the app reports route changes.
3. The early session answer is copied for the first render; the route-wait fallback keeps the footer below the fold.
4. No service worker is registered (considered and deferred: live-exam correctness).
5. The Emergent platform script is untouched.
Run: cd /app/backend && python tests/weight_guard_iso92.py"""
import os, re, subprocess, sys

FE = '/app/frontend'
R = []


def check(name, ok, info=''):
    R.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  {info}'))


html = open(f'{FE}/public/index.html').read()
app = open(f'{FE}/src/App.js').read()
auth = open(f'{FE}/src/lib/auth.js').read()
early = open(f'{FE}/scripts/early-reads.js').read()
src = '\n'.join(open(os.path.join(r, f), errors='replace').read() for r, _, fs in os.walk(f'{FE}/src') for f in fs if f.endswith('.js'))

if os.path.isdir(f'{FE}/build/static/js'):
    r = subprocess.run([sys.executable, '/app/scripts/neetlive/p92_css_dead.py', '--check'], env=dict(os.environ, P92_BUILD=f'{FE}/build'), capture_output=True, text=True)
    check('css purge: no dead rule back in src CSS', r.returncode == 0, r.stdout[-300:])
else:
    print('NOTE css purge check skipped: no frontend/build (run yarn build)')

init_at = html.find('posthog.init(')
check('posthog: init lives inside start(), run only by the load + 3 s + idle timer (route changes wait for it)', 0 < html.rfind('function start()', 0, init_at) < init_at
      and 'addEventListener("load", idle)' in html and 'armed = true; start();' in html and 'if (!on) { if (armed) start(); return; }' in html and '}, 3000); }' in html)
check('posthog: private screens include the player and results', re.search(r'var P = /\^\\/\(attempts\|results\|[^/]*\)', html) is not None)
check('posthog: events dropped on private screens', 'before_send: function (e) { return priv() ? null : e; }' in html)
check('posthog: recording stopped on private screens, resumed only if it ran', 'posthog.stopSessionRecording()' in html and 'if (was) posthog.startSessionRecording()' in html)
check('posthog: same project key and host', 'phc_xAvL2Iq4tFmANRE7kzbKwaSqp1HJjN7x48s3vr0CMjs' in html and 'api_host: "https://us.i.posthog.com"' in html)
check('app reports route changes to the analytics gate', 'window.__nlAnalyticsRoute?.()' in app)
check('emergent platform script untouched', '<script defer src="https://assets.emergent.sh/scripts/emergent-main.js"></script>' in html)
check('early session answer copied for the first render', 'window.__jlSession=' in early and 'window.__jlSession' in auth and "useState(early===undefined)" in auth and '__jlSession?.user' in auth)
check('route-wait fallback in App.js', '<Suspense fallback={<div className="route-wait"><Loading /></div>}>' in app)
check('no service worker registered', 'serviceWorker.register' not in src and 'serviceWorker.register' not in html)
n, p = len(R), sum(R)
print(f'TOTAL {n} PASS {p} FAIL {n - p}')
sys.exit(0 if p == n else 1)
