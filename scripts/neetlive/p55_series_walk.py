"""TEST-ONLY (NeetLive Phase 55c, JRN-346): the All India NEET series journey on the NEET bridge (disposable DB, TEST copy; the preview series
stays hidden with its placeholders). Set-up as owner: the date editor saves 3 future days (TBC cleared), the TEST 180-question paper takes
day 1, the series is Live on the TEST DB; then the TEST DB is moved one day (day 1 = today) — a time travel only on this TEST copy.
A TEST student opens the hub, uses the start pop-up, takes day 1 (180 minutes), submits; the TEST DB then moves the day into the past so the
day is released. At 340, 390 and laptop, light and dark: hub (streak, rank journey), result (out of 720), series analysis (insights, leaderboard,
rank join), /rank, Profile (display name), share and the test pass page. Every screen: no JEE word, no sideways scroll, no console error.
Run: cd /app/backend && bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/p55_series_walk.py"""
import asyncio, os, re, sys
from datetime import datetime, timedelta, time as dtime
from zoneinfo import ZoneInfo
from pymongo import MongoClient
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p55_eye/'; os.makedirs(EYE, exist_ok=True)
JEE = re.compile(r'\b(JEE|BITSAT|COMEDK|JoSAA|AITS|Rapid Fire|High Chance|JeeLive|J[ -]?Live)\b', re.I)
IST = ZoneInfo('Asia/Kolkata')
MONGO = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/backend/.env') if l.startswith('MONGO_URL')][0]
DB = MongoClient(MONGO)[os.environ['BRIDGE_DB']]
SERIES = 'all-india-neet-2026-27'
SID = 'TEST_P55_SERIES_DAY1'
if not DB.tejas_sets.find_one({'id': SID}):   # a fresh TEST copy of the bridge's 180-question paper (no student attempts on it)
    _p = DB.tejas_sets.find_one({'id': B['n180']}, {'_id': 0})
    for k in ('series_id', 'series_date', 'series_window'):
        _p.pop(k, None)
    DB.tejas_sets.insert_one({**_p, 'id': SID, 'title': 'TEST All India NEET · Test 01', 'series_import': True, 'status': 'published'})
BRIDGE = f"http://127.0.0.1:{os.environ.get('BRIDGE_PORT', '8792')}"
BAD, OUT = [], {}


def flag(where, what, info=None):
    BAD.append((where, what, info)); print('BAD', where, what, str(info)[:300], flush=True)


def window(day):
    d = datetime.fromisoformat(day).date()
    at = lambda dd, hh, mm: datetime.combine(dd, dtime(hh, mm), IST).timestamp()   # noqa: E731
    return {'opens_at': at(d, 0, 1), 'last_start_at': at(d, 20, 59), 'closes_at': at(d, 23, 59), 'archive_at': at(d + timedelta(days=1), 0, 0)}


def move(days, paper_day, attempt=None):
    """TEST copy only: the schedule's days, the paper's day and (after the start) the attempt, as if the calendar had moved."""
    DB.tejas_series_schedule.update_one({'_id': SERIES}, {'$set': {'dates': days}})
    w = window(paper_day)
    DB.tejas_sets.update_one({'id': SID}, {'$set': {'series_date': paper_day, 'series_window': w, 'start_at': w['opens_at'], 'end_at': w['closes_at']}, '$inc': {'revision': 1}})
    if attempt:
        at = w['opens_at'] + 3600
        DB.tejas_attempts.update_one({'id': attempt}, {'$set': {'series_date': paper_day, 'started_at': at - 900, 'submitted_at': at, 'competition_end': w['closes_at'],
                                                                 'deadline': at - 900 + 10800}, '$unset': {'class_indexed': '', 'cohort_indexed': ''}})


async def look(pg, where, shot=None):
    await pg.wait_for_timeout(900)
    body = await pg.inner_text('body')
    if JEE.findall(body):
        flag(where, 'JEE word', JEE.findall(body)[:3])
    if await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1'):
        flag(where, 'sideways scroll', await pg.evaluate('document.documentElement.scrollWidth'))
    errs = [e for e in pg.errs if 'favicon' not in e]
    if errs:
        flag(where, 'console error', errs[:3])
    pg.errs.clear()
    if shot:
        await pg.screenshot(path=f'{EYE}{shot}.jpeg', quality=30)
    return body


async def page(pw, width, theme, who):
    br, ctx, pg = await context(pw, width, theme == 'dark')
    pg.errs = []
    pg.on('console', lambda m: pg.errs.append(m.text[:160]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: pg.errs.append('pageerror ' + str(e)[:160]))
    pg.on('requestfailed', lambda q: pg.errs.append(f'requestfailed {q.failure} {q.url[-90:]}') if 'ERR_ABORTED' not in (q.failure or '') else None)   # a fetch the page cancels (leaving / re-render) is not an error; anything else names its address
    await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})
    return br, pg


async def take_day1(pw):
    br, pg = await page(pw, 1440, 'light', 0)
    await pg.goto(BASE + '/series/all-india-neet', wait_until='networkidle'); await look(pg, 'hub before start', 'hub_before_start')
    await pg.click('[data-testid=today-marks-button]')
    await pg.wait_for_selector('[data-testid=series-start-confirm-yes]', timeout=20000)
    pop = await look(pg, 'start pop-up', 'start_popup')
    if '180' not in pop:
        flag('start pop-up', 'no 180 minutes on the pop-up')
    await pg.click('[data-testid=series-start-confirm-yes]')
    await pg.wait_for_url(re.compile(r'/(attempts|sets)/'), timeout=30000)
    if '/sets/' in pg.url:   # the instructions (the same path the website takes, then the start through its API like p46)
        await pg.wait_for_selector('[data-testid=set-before-start-heading]', timeout=30000); await look(pg, 'instructions', 'instructions')
        await api(pg, f'/api/sets/{SID}/preflight', {}, 'POST')
        aid = unwrap(await api(pg, f'/api/sets/{SID}/start', {'start_key': 'p55-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')).get('id')
        await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
    aid = pg.url.rstrip('/').split('/attempts/')[1].split('?')[0]
    if await pg.locator('[data-testid=get-ready-begin]').count():
        await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=70000); await pg.click('[data-testid=get-ready-begin]')
    await pg.wait_for_selector('[data-testid=player-next]', timeout=30000)
    for k in ('a', 'b', 'c'):
        await pg.keyboard.press(k); await pg.click('[data-testid=player-next]'); await pg.wait_for_timeout(250)
    await look(pg, 'player', 'player')
    doc = DB.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'mode': 1, 'deadline': 1, 'started_at': 1, 'ready_until': 1})
    OUT['attempt'] = {'mode': doc.get('mode'), 'minutes': round((doc['deadline'] - doc.get('ready_until', doc['started_at'])) / 60)}
    if OUT['attempt'] != {'mode': 'series_live', 'minutes': 180}:
        flag('day 1', 'not a live 180-minute attempt', OUT['attempt'])
    await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
    await br.close()
    return aid


async def surfaces(pw, width, theme, aid):
    tag = f'{width}-{theme}'
    br, pg = await page(pw, width, theme, 0)
    for path, name in (('/series/all-india-neet', 'hub'), (f'/results/{aid}', 'result'), ('/series/all-india-neet/analysis', 'series-analysis'),
                       (f'/series/all-india-neet/analysis/{aid}', 'day-analysis'), ('/rank', 'rank'), ('/profile', 'profile')):
        await pg.goto(BASE + path, wait_until='networkidle')
        body = await look(pg, f'{name} {tag}', f'{name}_{tag}')
        if name == 'result' and '720' not in body:
            flag(f'result {tag}', 'out of 720')
        if name == 'hub' and 'Test 01' not in body:
            flag(f'hub {tag}', 'day 1 (Test 01) not on the hub')
    board = unwrap(await api(pg, '/api/series/all-india-neet/leaderboard'))
    streak = unwrap(await api(pg, '/api/series/all-india-neet/streak'))
    days = unwrap(await api(pg, '/api/series/all-india-neet/my-days'))
    ins = unwrap(await api(pg, '/api/series/all-india-neet/insights'))
    share = await api(pg, f'/api/attempts/{aid}/analysis/share.png')
    OUT.setdefault('api', {})[tag] = {'board_rows': len(board.get('rows') or []), 'streak_day1': (streak.get('days') or [{}])[0].get('state'), 'my_days': len(days.get('days') or []),
                                      'insights_days': ins.get('total_days'), 'share': share.get('s')}
    a = OUT['api'][tag]
    if not (a['streak_day1'] == 'completed' and a['my_days'] == 1 and a['insights_days'] == 3 and a['share'] == 200):
        flag(f'apis {tag}', 'streak / my-days / insights / share', a)
    await br.close()
    br, pg = await page(pw, width, theme, 1)   # the owner's TEST account with the test pass
    await pg.goto(BASE + '/test-pass', wait_until='networkidle')
    body = await look(pg, f'test-pass {tag}', f'test-pass_{tag}')
    if 'Test 0' not in body:
        flag(f'test-pass {tag}', 'no series days on the test pass page')
    await br.close()


async def main():
    async with async_playwright() as pw0:
        br, ctx, own = await context(pw0, 1440)
        await signin(own, '/api/auth/login', B['owner'])
        today = datetime.now(IST).date()
        future = [(today + timedelta(days=k)).isoformat() for k in (1, 2, 3)]
        r = await api(own, f'/api/admin/master/series/{SERIES}/dates', {'dates': future}, 'PUT')
        r2 = await api(own, f'/api/admin/master/series/{SERIES}/assign', {'kind': 'set', 'id': SID, 'date': future[0]}, 'POST')
        r3 = await api(own, f'/api/admin/master/series/{SERIES}', {'shown': True}, 'PUT')
        p1 = DB.tejas_phone_profiles.find_one({'phone': {'$regex': B['phones'][1][-10:] + '$'}}, {'_id': 0, 'id': 1})
        DB.tejas_phone_profiles.update_one({'id': p1['id']}, {'$set': {'test_account': True}})   # TEST: the owner's test account
        r4 = await api(own, f"/api/admin/students/{p1['id']}/test-pass", {}, 'POST')
        OUT['setup'] = (r['s'], str(r.get('j'))[:160], r2['s'], str(r2.get('j'))[:160], r3['s'], r4['s'])
        if r4['s'] != 200:
            flag('set-up', 'test pass mark', str(r4.get('j'))[:200])
        if (r['s'], r2['s'], r3['s']) != (200, 200, 200):
            flag('set-up', 'owner editor / assign / Live', OUT['setup'])
        await br.close()
    today = datetime.now(IST).date().isoformat()
    move([today] + future[:2], today)
    await asyncio.sleep(11)   # the shared 10 s copy of the series papers and the 3 s schedule read
    async with async_playwright() as pw:
        aid = await take_day1(pw)
        yday = (datetime.now(IST).date() - timedelta(days=1)).isoformat()
        move([yday, today, future[0]], yday, aid)
        await asyncio.sleep(11)
        for width in (340, 390, 1440):
            for theme in ('light', 'dark'):
                try:
                    await surfaces(pw, width, theme, aid)
                except Exception as e:  # noqa: BLE001
                    flag(f'{width} {theme}', 'walk broke', repr(e)[:300])
    print('OUT', OUT, flush=True)
    print('P55 SERIES WALK', 'OK' if not BAD else 'FAIL', len(BAD), flush=True)


asyncio.run(main())
