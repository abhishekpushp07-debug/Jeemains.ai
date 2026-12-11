"""TEST-ONLY (NeetLive Phase 36 S1): picture caching on the PREVIEW (real ingress + real storage under neetlive/), before or after the change.
Uses the removable TEST paper "TEST NEET p35 measure" (Library, Off): restored, set Live, sat by the TEST student 6000000933, measured, submitted,
then back to the Library. Measures: one picture part (public signed link) fetched twice — status, Cache-Control, first byte, total; the private
pack and one private question picture (headers only); and a browser loading the paper twice (Chromium disk cache, via CDP: parts fetched from
the network vs served from cache on the second load). Writes memory/neetlive/CACHE_MEASURE_P36.json under the given label.
Run: cd /app/backend && PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python ../scripts/neetlive/p36_cache_measure.py before|after"""
import asyncio, json, sys, time
from pathlib import Path
import requests
from playwright.async_api import async_playwright

LABEL = sys.argv[1]
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = BASE + '/api'
OUT = Path('/app/memory/neetlive/CACHE_MEASURE_P36.json')
env = dict(l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l and not l.startswith('#'))
P35 = 'da315cf6-9abf-51c0-86ac-d4824b00018b'   # the Library set of the TEST book 'TEST NEET p35 measure' (DECISIONS Phase 35)
STU = {'phone': '6000000933', 'pin': '4821'}
J = lambda r: (r.json() or {}).get('data', r.json()) if r.headers.get('content-type', '').startswith('application/json') else {}   # noqa: E731


def timed(s, url):
    t = time.perf_counter(); r = s.get(url, stream=True)
    first = next(r.iter_content(1), b''); fb = (time.perf_counter() - t) * 1000
    size = len(first) + sum(len(c) for c in r.iter_content(65536))
    return {'status': r.status_code, 'cache_control': r.headers.get('cache-control'), 'first_byte_ms': round(fb), 'total_ms': round((time.perf_counter() - t) * 1000), 'bytes': size}


async def browser_twice(aid):
    async with async_playwright() as pw:
        br = await pw.chromium.launch(); ctx = await br.new_context(viewport={'width': 1440, 'height': 900}); pg = await ctx.new_page()
        await pg.goto(BASE + '/about', wait_until='domcontentloaded')
        await pg.evaluate("b => fetch('/api/auth/phone', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(b), credentials: 'include'}).then(r => r.status)", STU)
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Network.enable')
        seen = []
        cdp.on('Network.responseReceived', lambda e: seen.append(('net', e['response']['url'], e['response'].get('fromDiskCache', False), e['response'].get('status'))) if '/api/media/pack/' in e['response']['url'] else None)
        cdp.on('Network.requestServedFromCache', lambda e: seen.append(('cache', e['requestId'], True, 0)))
        loads = []
        for n in (1, 2):
            seen.clear(); t = time.perf_counter()
            await pg.goto(f'{BASE}/attempts/{aid}', wait_until='domcontentloaded'); await pg.wait_for_timeout(9000)
            parts = [x for x in seen if x[0] == 'net']
            loads.append({'load': n, 'parts_seen': len(parts), 'from_disk_cache': sum(1 for x in parts if x[2]), 'from_network': sum(1 for x in parts if not x[2]),
                          'ms_to_idle': round((time.perf_counter() - t) * 1000)})
        await br.close()
    return loads


def main():
    own, stu = requests.Session(), requests.Session()
    assert own.post(API + '/auth/login', json={'email': env['ADMIN_EMAIL'].strip('"'), 'password': env['ADMIN_PASSWORD'].strip('"')}).status_code == 200
    lib = J(own.get(API + '/admin/library'))
    sid = next(i['id'] for i in lib['items'] if i['id'] == P35)
    own.post(API + '/admin/library/restore', json={'ids': [sid]}); time.sleep(3)
    r = own.post(API + '/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'live'})
    for _ in range(60):
        it = J(own.get(API + '/admin/master/types/neet-ug:mocks/mocks')).get('items', [])
        if any(i['id'] == sid and i.get('status') == 'live' for i in it):
            break
        time.sleep(2)
    assert stu.post(API + '/auth/phone', json=STU).status_code == 200
    stu.post(f'{API}/sets/{sid}/preflight', json={})
    a = J(stu.post(f'{API}/sets/{sid}/start', json={'start_key': f'p36c-{LABEL}-{int(time.time())}', 'device_checked': True}))
    aid = a['id']
    try:
        links = J(stu.get(f'{API}/attempts/{aid}/assets/links'))
        part = links['parts'][0]; url = part if part.startswith('http') else BASE + part
        pub = requests.Session()   # no cookies, as the player fetches a part
        public = [timed(pub, url) for _ in range(2)]
        at = J(stu.get(f'{API}/attempts/{aid}'))
        q0 = at['questions'][0]['id']
        private = {'pack': timed(stu, f'{API}/attempts/{aid}/assets/pack?offset=0&limit=12'),
                   'question_picture': timed(stu, f'{API}/attempts/{aid}/questions/{q0}/asset/question/0')}
        loads = asyncio.run(browser_twice(aid))
    finally:
        stu.post(f'{API}/attempts/{aid}/submit', json={'manual': True})
        back = own.post(API + '/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'library'}).status_code
    res = {'measured_at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'where': 'preview ingress + real storage', 'paper': 'TEST NEET p35 measure (180 questions, 5 pictures each)',
           'parts': len(links['parts']), 'public_part_twice': public, 'private': private, 'browser_loads': loads, 'live_status': r.status_code, 'back_to_library': back}
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    data[LABEL] = res; OUT.write_text(json.dumps(data, indent=1) + '\n')
    print(json.dumps(res))


main()
