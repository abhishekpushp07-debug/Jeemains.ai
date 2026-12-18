"""TEST-ONLY Phase 107 F (REQ-690): the three staging TEST accounts on the PREVIEW (never production), made through the preview's own API.
- new:      9000107001 / PIN 1071: signed up, marked Test account, no attempts;
- partway:  9000107002 / PIN 1072: one NEET paper started and partly answered (TEST_NEET_FIXTURE_MOCK_1). An attempt ends when its time
            runs out, so run this again before handing over: it starts a fresh one when none is open;
- finished: 9000054055 / PIN 5455 (existing "TEST G5 Student Done"): completed attempts with results, nothing in progress.
Idempotent. The preview owner password is read from memory/test_credentials.md and never printed.
Run: python scripts/neetlive/seed_staging107.py"""
import json, re, sys, uuid
from pathlib import Path
import httpx

API = next(l.split('=', 1)[1].strip() for l in Path('/app/frontend/.env').read_text().splitlines() if l.startswith('REACT_APP_BACKEND_URL='))
assert 'preview.emergentagent.com' in API, 'staging only'
H = {'User-Agent': 'curl/8.5 staging-seed107', 'Origin': API}
NEW, PART, DONE = ('9000107001', '1071'), ('9000107002', '1072'), ('9000054055', '5455')
PAPER = 'TEST_NEET_FIXTURE_MOCK_1'


def data(r):
    b = r.json(); return b.get('data') if isinstance(b, dict) and 'meta' in b else b


def student(phone, pin):
    c = httpx.Client(base_url=API, headers=H, timeout=60)
    r = c.post('/api/auth/phone', json={'phone': phone, 'pin': pin})
    if r.status_code != 200:
        r = c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': pin, 'confirm_pin': pin})
    assert r.status_code == 200, (phone[-4:], r.status_code, r.text[:160])
    return c, data(c.get('/api/auth/me'))['id']


def main():
    pw = re.search(r'preview-owner@neetlive\.ai` / `([^`]+)`', Path('/app/memory/test_credentials.md').read_text()).group(1)
    own = httpx.Client(base_url=API, headers=H, timeout=60)
    assert own.post('/api/auth/login', json={'email': 'preview-owner@neetlive.ai', 'password': pw}).status_code == 200
    out = {}
    for name, (phone, pin) in (('new', NEW), ('partway', PART), ('finished', DONE)):
        c, sid = student(phone, pin)
        own.post(f'/api/admin/students/{sid}/test-account')
        mine = data(c.get('/api/attempts')) or {}
        items = mine.get('items') if isinstance(mine, dict) else mine
        out[name] = {'phone': phone, 'pin': pin, 'id': sid, 'attempts': {s: sum(1 for a in items or [] if a.get('status') == s) for s in ('active', 'completed')}}
        if name == 'partway' and not out[name]['attempts']['active']:
            r = c.post(f'/api/sets/{PAPER}/start', json={'start_key': 'staging107-' + uuid.uuid4().hex[:10], 'device_checked': True})
            a = data(r); aid = (a.get('attempt') or a).get('id')
            c.post(f'/api/attempts/{aid}/begin', json={})
            q = (data(c.get(f'/api/attempts/{aid}')) or {}).get('questions') or []
            for n, qq in enumerate(q[:5]):
                c.put(f'/api/attempts/{aid}/answers/{qq["id"]}', json={'value': 'ABCD'[n % 4], 'revision': 1, 'request_id': 'stg107-' + uuid.uuid4().hex[:10]})
            out[name]['attempts']['active'] = 1; out[name]['started'] = aid
    print(json.dumps({k: {**v, 'pin': '****'} for k, v in out.items()}, indent=1))
    ok = out['new']['attempts'] == {'active': 0, 'completed': 0} and out['partway']['attempts']['active'] == 1 and out['finished']['attempts']['completed'] > 0 and not out['finished']['attempts']['active']
    print('STAGING107', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
