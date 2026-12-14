"""TEST-ONLY (NeetLive Phase 43, REQ-356): sign-in p95 on the NEET bridge (disposable DB): one TEST student, 60 sign-ins with the right PIN
(each a fresh client, as a new device), plus 20 sign-ups. Prints p50 / p95 / max and writes /app/memory/neetlive/SIGNIN_P43.json.
Run: bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/p43_signin_p95.py"""
import json, os, secrets, statistics, time
import httpx

B = json.load(open(os.environ.get('BRIDGE_OUT', '/tmp/neetbridge22') + '/bridge.json'))
URL = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"


def stat(xs):
    xs = sorted(xs)
    return {'n': len(xs), 'p50_ms': round(statistics.median(xs), 1), 'p95_ms': round(xs[int(len(xs) * 0.95) - 1], 1), 'max_ms': round(xs[-1], 1)}


def main():
    ph = '93' + f'{secrets.randbelow(10 ** 8):08d}'
    up = []
    for i in range(20):
        n = '94' + f'{secrets.randbelow(10 ** 8):08d}'
        t = time.perf_counter(); r = httpx.post(URL + '/api/auth/phone/signup', json={'phone': n, 'pin': '4826', 'confirm_pin': '4826'}); up.append((time.perf_counter() - t) * 1000)
        assert r.status_code == 200, r.text[:200]
    assert httpx.post(URL + '/api/auth/phone/signup', json={'phone': ph, 'pin': '4826', 'confirm_pin': '4826'}).status_code == 200
    ins = []
    for i in range(60):
        t = time.perf_counter(); r = httpx.post(URL + '/api/auth/phone', json={'phone': ph, 'pin': '4826'}); ins.append((time.perf_counter() - t) * 1000)
        assert r.status_code == 200, r.text[:200]
    res = {'measured_at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'where': 'NEET bridge on the preview pod (in-process app, disposable DB), bcrypt cost 8',
           'signin': stat(ins), 'signup': stat(up)}
    json.dump(res, open('/app/memory/neetlive/SIGNIN_P43.json', 'w'), indent=1)
    print('SIGNIN', json.dumps(res))


main()
