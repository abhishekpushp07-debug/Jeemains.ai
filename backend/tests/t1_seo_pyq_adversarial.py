"""TEST-ONLY (T1, Dec 2026): adversarial HTTP checks of /api/public/pyq*, /api/media/pyq*, /api/admin/seo against the running SEO bridge
(tests/seo_pyq_bridge.py, isolated DB). Leaves both switches On at the end. Run: python tests/t1_seo_pyq_adversarial.py http://127.0.0.1:8791"""
import json, sys, time
import requests

B = sys.argv[1].rstrip('/')
ok = fail = 0
P = '2025-jan-22-shift-1'


def check(name, cond, info=''):
    global ok, fail
    ok, fail = (ok + 1, fail) if cond else (ok, fail + 1)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else f'  -> {str(info)[:400]}'))


def body(r):
    j = r.json()
    return j['data'] if isinstance(j, dict) and 'data' in j and 'meta' in j else j


anon = requests.Session()
# public list / leak checks
r = anon.get(f'{B}/api/public/pyq?full=1')
d = body(r)
check('full list 200 and on', r.status_code == 200 and d['on'] is True, r.text)
raw = json.dumps(d)
for bad in ('_qid', '_set', 'q_refs', 's_refs', '"held"', 'file_id', 'key_agrees', 'problems', '"id"', 'disposition'):
    check(f'full list does not leak {bad}', bad not in raw)
qs = d['papers'][0]['questions']
check('7 ready questions', len(qs) == 7, [q['n'] for q in qs])
check('numerical: options [] and key', all(q['options'] == [] and q['answer'] for q in qs if q['type'] == 'numerical'))
check('mcq: 4 options and letter key', all(len(q['options']) == 4 and all(k in 'ABCD' for k in q['answer']) for q in qs if q['type'] == 'mcq'))
check('2026 paper (no readings) not listed', all('2026' not in p['slug'] for p in d['papers']))
r = anon.get(f'{B}/api/public/pyq')
check('list without full: only n + subject', all(set(q) == {'n', 'subject'} for p in body(r)['papers'] for q in p['questions']))
# slug / path validation
for s, want in [('2025-jan-22-shift-1%0A', 422), ('2025-JAN-22-shift-1', 422), ('2025-jan-22-shift-3', 422), ('..%2F..%2Fetc', 404),
                ('2025-apr-02-shift-1', 404), ('2026-jan-21-shift-2', 404), ('2099-jan-01-shift-1', 404)]:
    r = anon.get(f'{B}/api/public/pyq/{s}')
    check(f'paper {s} -> {want}', r.status_code == want, r.status_code)
r = anon.get(f'{B}/api/public/pyq/{P}')
check('paper 200, no leaks', r.status_code == 200 and '_qid' not in r.text and '_set' not in r.text and 'held' not in r.text, r.text[:200])
# pictures
held_n = next(n for n in range(1, 76) if n not in [q['n'] for q in qs])
for path, want in [(f'{P}/0/q.webp', 422), (f'{P}/91/q.webp', 422), (f'{P}/1/x.webp', 422), (f'{P}/1/qs.webp', 422), (f'{P}/{held_n}/q.webp', 404),
                   (f'2026-jan-21-shift-2/1/q.webp', 404), (f'{P}/abc/q.webp', 422)]:
    r = anon.get(f'{B}/api/media/pyq/{path}')
    check(f'picture {path} -> {want}', r.status_code == want, r.status_code)
t0 = time.time()
r = anon.get(f'{B}/api/media/pyq/{P}/1/q.webp', timeout=120)
check('picture q1 webp', r.status_code == 200 and r.headers.get('content-type') == 'image/webp' and r.content[:4] == b'RIFF' and r.content[8:12] == b'WEBP', (r.status_code, r.headers))
check('picture public cache a day', 'public' in r.headers.get('cache-control', '') and 'max-age=86400' in r.headers.get('cache-control', ''), r.headers.get('cache-control'))
check('picture no X-Robots-Tag', 'x-robots-tag' not in {k.lower() for k in r.headers}, dict(r.headers))
print('  first picture took %.1fs, %d bytes' % (time.time() - t0, len(r.content)))
r = anon.get(f'{B}/api/media/pyq/{P}/1/s.webp', timeout=120)
check('solution picture q1 (200 or 404 when no s_refs)', r.status_code in (200, 404), r.status_code)
r = anon.get(f'{B}/api/public/pyq/{P}')
check('JSON answers keep private, no-store', r.headers.get('cache-control') == 'private, no-store', r.headers.get('cache-control'))
# owner endpoints
check('GET /admin/seo signed out 401', anon.get(f'{B}/api/admin/seo').status_code == 401)
check('PUT /admin/seo signed out 401/403', anon.put(f'{B}/api/admin/seo', json={'google_pages': False, 'pyq': False}).status_code in (401, 403))
cred = json.load(open('/tmp/seo_bridge.json'))
own = requests.Session()
own.headers['Origin'] = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
r = own.post(f'{B}/api/auth/login', json=cred)
check('TEST owner signs in', r.status_code == 200, r.text[:200])
tok = (body(r) or {}).get('token') if r.headers.get('content-type', '').startswith('application/json') else None
for c in r.cookies:  # Secure cookies over plain http: send them by hand
    own.headers['Cookie'] = '; '.join(f'{k.name}={k.value}' for k in r.cookies)
st = body(own.get(f'{B}/api/admin/seo'))
check('owner state: 7 ready of 150, 2 papers', st.get('ready') == 7 and st.get('total') == 150 and st.get('papers') == 2, {k: st.get(k) for k in ('ready', 'total', 'papers')})
counts = {h['reason']: h['count'] for h in st.get('held_counts', [])}
check('held counts sum = total - ready', sum(counts.values()) == 143, counts)
check('held reasons have Hinglish why', all(h['why'] and h['why'] != h['reason'] for h in st['held_counts']), st['held_counts'])
for b, want in [({'google_pages': 'yes', 'pyq': True}, 422), ({'google_pages': True}, 422), ({'google_pages': True, 'pyq': True, 'by': 'x'}, 422), ([], 422)]:
    r = own.put(f'{B}/api/admin/seo', json=b)
    check(f'PUT bad body {b} -> {want}', r.status_code == want, (r.status_code, r.text[:150]))
r = own.put(f'{B}/api/admin/seo', json={'google_pages': True, 'pyq': False})
check('pyq Off: 200', r.status_code == 200 and 'Off' in body(r)['message'], r.text[:200])
check('pyq Off: list empty at once', body(anon.get(f'{B}/api/public/pyq')) == {'on': False, 'papers': []})
check('pyq Off: paper 404', anon.get(f'{B}/api/public/pyq/{P}').status_code == 404)
check('pyq Off: picture 404', anon.get(f'{B}/api/media/pyq/{P}/1/q.webp').status_code == 404)
r = own.put(f'{B}/api/admin/seo', json={'google_pages': True, 'pyq': True})
check('both On again', r.status_code == 200 and body(anon.get(f'{B}/api/public/pyq'))['on'] is True)
print(f'TOTAL {ok + fail} PASS {ok} FAIL {fail}')
