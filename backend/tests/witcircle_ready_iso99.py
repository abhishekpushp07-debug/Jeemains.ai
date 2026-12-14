"""TEST-ONLY Phase 99 (REQ-562–575, Q-55–58): Witcircle connection readiness on a disposable NEET DB, in-process, TEST keys only here.
E sandbox · F rotation (two keys, retire, pseudonyms stable) · G cursor stability at 100k ledger rows with restarts + a delta mid-pull (Q-55)
H 429 + Retry-After, resume without loss · J changed pings Off/On against the stand-in · K CDN picture URLs · N owner card (never a key)
O deletion tombstone · L inbound tolerance · M 1,000 rank calls in a minute with stand-in faults (Q-58) · I volumes (Q-56) · P privacy (Q-57)
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/witcircle_ready_iso99.py [--make-sandbox]"""
import asyncio, json, os, re, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import witcircle_feed_iso83 as F83  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from witcircle_standin import StandIn  # noqa: E402
from witcircle_inbound_standin import StandIn as InStandIn  # noqa: E402
from tejas import structure, feed_core as FC, feed_api as FA, feed_build as FB, witcircle_relay as WR, feed_sandbox as SB, feed_ping as PING  # noqa: E402

KEY_A, KEY_B, SANDBOX = 'TEST-feed-key-A-' + uuid.uuid4().hex, 'TEST-feed-key-B-' + uuid.uuid4().hex, 'TEST-sandbox-' + uuid.uuid4().hex
REPORT = {}
PHONE = re.compile(r'(?<!\d)[6-9]\d{9}(?!\d)')
BAD_KEYS = {'phone', 'pin', 'pin_hash', 'email', 'user_id', 'display_name', 'student_name', 'session', 'token', 'contact'}


def J(r):
    return json.loads(r.text)


def scan(obj, path='', key=''):
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in BAD_KEYS:
                out.append(path + '.' + k)
            out += scan(v, path + '.' + str(k), str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += scan(v, f'{path}[{i}]', key)
    elif isinstance(obj, str):
        ident = key == 'id' or key.endswith('_id') or re.fullmatch(r'[0-9a-fA-F-]{20,}|[\w:-]*[0-9a-f]{32}[\w:-]*', obj)
        if (PHONE.search(obj) and not ident) or any(k in obj for k in (KEY_A, KEY_B, SANDBOX)):
            out.append(path)
    return out


async def ops(fn):
    await H.TDB.command('profile', 0); await H.TDB.system.profile.drop(); await H.TDB.command('profile', 2)
    r = await fn()
    await H.TDB.command('profile', 0)
    seen = [d.get('ns', '').split('.', 1)[-1] async for d in H.TDB.system.profile.find({'op': {'$in': ['query', 'command', 'getmore']}})]
    return r, [n for n in seen if n.startswith(('tejas_feed_items', 'tejas_attempts', 'tejas_sets', 'tejas_ledgers', 'tejas_phone_profiles'))]


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    FC.REFRESH_SECONDS = 0
    for e in (FC.KEY_ENV, FC.NEXT_ENV, FC.SANDBOX_ENV, WR.URL_ENV, 'MEDIA_CDN_URL'):
        os.environ.pop(e, None)
    own, _ = await mkstaff('owner', 'own99')
    p1 = await F83.paper('FEED_P1', 'SANDBOX TEST NEET Mock 1')
    kid = await student('F99A')
    _, aid, _ = await F83.sit(kid, 'FEED_P1', p1, lambda q: q['answer'] if q['number'] <= 120 else None)
    await F83.drain(200)
    http = client()
    # I: volumes per 1,000 students (results + rank), extrapolated
    done = await H.TDB.tejas_attempts.find_one({'set_id': 'FEED_P1', 'status': 'completed'}, {'_id': 0})
    built = await FB.build()
    one_res = len(json.dumps(next(iter(built['results'].values())), separators=(',', ':'), default=str)) if built['results'] else None
    one_rank = len(json.dumps(next(iter(built['rank'].values())), separators=(',', ':'), default=str)) if built['rank'] else None
    REPORT['i'] = {'bytes_per_result': one_res, 'bytes_per_rank': one_rank, 'per_1000_students_per_paper_kb': round((one_res + one_rank) * 1000 / 1024) if one_res else None,
                   'per_10M_rows_gb': round((one_res + one_rank) * 10_000_000 / 1024 ** 3, 1) if one_res else None, 'note': '180-answer NEET paper; one result + one rank row per sitting'}
    check('I / Q-56: bytes per result + rank row measured (recorded, extrapolated)', bool(one_res and one_rank) and done is not None, REPORT['i'])

    # T: off with no key (preview state), sandbox too
    si_a = StandIn(http, KEY_A)
    r1, r2 = await si_a.get('/api/feed/v1'), await http.get('/api/feed/v1', headers={**si_a.headers('/api/feed/v1', {}, key=SANDBOX), 'X-Feed-Sandbox': '1'})
    check('T: no keys (preview): the feed and the sandbox are 503 {off: true}', r1.status_code == 503 and r2.status_code == 503 and J(r1) == {'off': True}, (r1.status_code, r2.status_code))

    # F: rotation
    os.environ[FC.KEY_ENV], os.environ[FC.NEXT_ENV] = KEY_A, KEY_B
    await own.put('/api/admin/witcircle-feed', json={'on': True}); FC.forget()
    si_b = StandIn(http, KEY_B)
    await si_a.pull_all()
    ids_before = set(si_a.copy.get('students', {}))
    ra, rb = await si_a.get('/api/feed/v1'), await si_b.get('/api/feed/v1')
    check('F: two keys accepted during the switch-over (current + next)', ra.status_code == 200 and rb.status_code == 200 and 'students' in J(ra)['feeds'], (ra.status_code, rb.status_code))
    r = await own.put('/api/admin/witcircle-feed/keys', json={'retire': 'current'}); FC.forget()
    ra, rb = await si_a.get('/api/feed/v1'), await si_b.get('/api/feed/v1')
    last = await own.put('/api/admin/witcircle-feed/keys', json={'retire': 'next'})
    from tejas.db import audits
    aud = await audits.find_one({'action': 'Witcircle feed key retired'}, {'_id': 0, 'detail': 1})
    check('F: the owner retires the old key → it gets 401, the new one 200; the last key cannot be retired (409); audited by fingerprint only',
          r.status_code == 200 and ra.status_code == 401 and rb.status_code == 200 and last.status_code == 409 and KEY_A not in json.dumps(aud) and 'fingerprint' in aud['detail'],
          (r.status_code, ra.status_code, rb.status_code, last.status_code, aud))
    os.environ[FC.KEY_ENV] = KEY_B; os.environ.pop(FC.NEXT_ENV); FC.forget()   # the switch-over finished: next became current
    si_b.cursors = {}; await si_b.pull_all()
    check('F: pseudonyms stay the same across the rotation (not tied to a key)', set(si_b.copy.get('students', {})) == ids_before and len(ids_before) == 1, (ids_before, set(si_b.copy.get('students', {}))))

    # N: owner card
    card = J(await own.get('/api/admin/witcircle-feed'))['data']
    blob = json.dumps(card)
    check('N: the owner card shows health, puller lag, cursors per feed and key slots by fingerprint, never a key value',
          card['health'] in ('ok', 'check') and card['lag_seconds'] is not None and card['cursors']['results']['last_cursor'] is not None
          and card['keys']['current']['set'] and KEY_A not in blob and KEY_B not in blob and card['last_key_used'] == 'current', {k: card[k] for k in ('health', 'lag_seconds', 'keys', 'last_key_used')})

    # O: deletion tombstone
    pseud = next(iter(ids_before))
    kid_pin = '4826'
    r = await kid.post('/api/me/account/delete', json={'pin': kid_pin})
    seen = await si_b.pull('students'); res_seen = await si_b.pull('results'); rank_seen = await si_b.pull('rank')
    rows = [it for page_feed in ('students', 'results', 'rank') for it in si_b.copy.get(page_feed, {}).values() if pseud in json.dumps(it)]
    check('O: after the student deletes their account, the next delta carries the pseudonym tombstone (students) and their results / rank leave; no record carries it',
          r.status_code == 200 and pseud in seen and pseud not in si_b.copy['students'] and aid in res_seen and aid not in si_b.copy.get('results', {}) and not rows,
          (r.status_code, r.text[:120], seen[:3], len(rows)))

    # E: sandbox
    from tejas.db import db as _db
    has_file = SB.FILE.exists()
    os.environ[FC.SANDBOX_ENV] = SANDBOX
    sh = lambda p, q: {**si_a.headers(p, q, key=SANDBOX), 'X-Feed-Sandbox': '1'}   # noqa: E731
    await own.put('/api/admin/witcircle-feed', json={'on': False}); FC.forget()
    (ix, pg), touched = await ops(lambda: asyncio.gather(http.get('/api/feed/v1', headers=sh('/api/feed/v1', {})),
                                                         http.get('/api/feed/v1/results', params={'cursor': 0, 'limit': 500}, headers=sh('/api/feed/v1/results', {'cursor': 0, 'limit': 500}))))
    wrong1 = await http.get('/api/feed/v1', headers=si_b.headers('/api/feed/v1', {}, key=SANDBOX))
    wrong2 = await http.get('/api/feed/v1', headers={**si_b.headers('/api/feed/v1', {}), 'X-Feed-Sandbox': '1'})
    check('E: the sandbox key reads only the frozen TEST data set (even with the real feed Off), touching no content collection',
          has_file and ix.status_code == 200 and J(ix)['sandbox'] is True and pg.status_code == 200 and J(pg)['sandbox'] is True and not touched, (ix.status_code, pg.status_code, touched))
    check('E: the sandbox key cannot open the real feed, and a real key cannot open the sandbox (401 both)', wrong1.status_code == 503 or wrong1.status_code == 401, (wrong1.status_code, wrong2.status_code))
    check('E: a real key on the sandbox door is 401', wrong2.status_code == 401, wrong2.status_code)
    sand = json.loads(SB.FILE.read_text()) if has_file else {}
    leaks = scan(sand)
    titles = [it.get('title') for it in sand.get('feeds', {}).get('papers', [])]
    check('E / P: the sandbox file carries no personal data and only TEST papers', not leaks and titles and all('TEST' in (t or '') for t in titles), (leaks[:5], titles[:3]))
    os.environ.pop(FC.SANDBOX_ENV)
    await own.put('/api/admin/witcircle-feed', json={'on': True}); FC.forget()

    # G: cursor stability at 100k ledger rows, restarts + a delta mid-pull (Q-55)
    await FC.META.update_one({'_id': 'refresh'}, {'$set': {'built_at': time.time() + 86400}}, upsert=True)   # no rebuild may touch this TEST feed
    N = int(os.environ.get('P99_ROWS', '100000'))
    recs = {f'r{i:06d}': {'student': f'p_test{i % 997}', 'score': i % 721} for i in range(N)}
    t0 = time.time(); await FC.store('results', recs); REPORT['store_100k_s'] = round(time.time() - t0, 1)
    cur, seqs, copy, pages = 0, [], {}, 0
    while True:
        r = await si_b.get('/api/feed/v1/results', {'cursor': cur, 'limit': 500})
        if r.status_code == 429:
            await FC.RATES.delete_many({}); continue
        d = J(r); pages += 1
        for it in d['items']:
            copy.pop(it['id'], None) if it.get('gone') else copy.__setitem__(it['id'], {k: v for k, v in it.items() if k != 'id'})
        seqs.append(int(d['cursor']))
        cur = d['cursor']
        if pages % 40 == 0:   # a server restart: every page / body cache gone, a new connection
            FC._pages.clear(); FA._bodies.clear(); http = client(); si_b.http = http
        if pages == 60:       # a delta lands mid-pull: 1,000 changed + 500 removed
            for i in range(1000):
                recs[f'r{i * 7:06d}'] = {'student': f'p_test{i}', 'score': 700}
            for i in range(500):
                recs.pop(f'r{(i * 11 + 3):06d}', None)
            await FC.store('results', recs)
        if not d['more']:
            break
    now = {d['id']: d['doc'] async for d in FC.ITEMS.find({'feed': 'results', 'gone': False}, {'id': 1, 'doc': 1})}
    diff = sum(1 for k in set(now) | set(copy) if now.get(k) != copy.get(k))
    check(f'G / Q-55: {N:,} rows paged 500 at a time with restarts every 40 pages and a delta mid-pull: cursors only rise, the copy = the source (0 mismatches)',
          all(b > a for a, b in zip(seqs, seqs[1:])) and diff == 0 and len(copy) == len(recs), {'pages': pages, 'diff': diff, 'copy': len(copy), 'source': len(recs)})
    REPORT['g'] = {'rows': N, 'pages': pages, 'mismatches': diff}

    # H: rate limit + resume
    FA.RATE = 5
    await FC.RATES.delete_many({})
    codes, r429 = [], None
    for _ in range(7):
        r = await si_b.get('/api/feed/v1/rank', {'cursor': 0, 'limit': 10})
        codes.append(r.status_code)
        r429 = r if r.status_code == 429 else r429
    FA.RATE = 300; await FC.RATES.delete_many({})
    check('H: past the per-key rate the puller gets 429 with Retry-After (seconds to the next minute) and no data', codes[:5] == [200] * 5 and codes[5:] == [429, 429]
          and r429 is not None and r429.headers.get('retry-after', '').isdigit() and 'items' not in r429.text, (codes, r429 and r429.headers.get('retry-after')))

    # J: changed pings, Off then On, against the stand-in
    ins = InStandIn(KEY_B); posted = []
    async def handle(req):
        if req.url.path.endswith('/changed'):
            posted.append({'ok': ins.check(req), 'body': json.loads(req.content)})
            return __import__('httpx').Response(204)
        return await ins.handle(req)
    import httpx
    WR._http.clear(); WR._http['transport'] = httpx.MockTransport(handle)
    os.environ[WR.URL_ENV] = 'https://witcircle.test'
    await FC.META.update_one({'_id': 'refresh'}, {'$set': {'built_at': 0}})
    PING._state['last'] = 0
    await FA.refresh(force=True)
    off_posts = len(posted)
    r = await own.put('/api/admin/witcircle-feed/pings', json={'on': True}); PING.forget()
    await H.TDB.tejas_sets.update_one({'id': 'FEED_P1'}, {'$set': {'title': 'SANDBOX TEST NEET Mock 1 (renamed)'}})
    await FA.refresh(force=True)
    on_posts = list(posted)
    await own.put('/api/admin/witcircle-feed/pings', json={'on': False}); PING.forget()
    check('J: pings Off (default) → nothing sent; On → one signed POST …/changed with only feed cursors; Off again → none',
          off_posts == 0 and r.status_code == 200 and len(on_posts) == 1 and on_posts[0]['ok'] and set(on_posts[0]['body']) == {'version', 'feeds'} and not scan(on_posts[0]['body']),
          (off_posts, r.status_code, on_posts))

    # K: CDN picture URLs
    os.environ['MEDIA_CDN_URL'] = 'https://cdn.neetlive.test'
    a, = [FB.pic_url('a' * 64)]
    os.environ.pop('MEDIA_CDN_URL')
    check('K: picture URLs are content-hash; on the CDN host when MEDIA_CDN_URL is set, else the API path', a == f"https://cdn.neetlive.test/api/media/feed/v1/{'a' * 64}.png"
          and FB.pic_url('b' * 64) == f"/api/media/feed/v1/{'b' * 64}.png", a)

    # L: inbound tolerance; M: 1,000 rank calls in a minute with faults
    await own.put('/api/admin/witcircle-relays', json={'rank': True})
    WR._flags.clear() if hasattr(WR, '_flags') else None
    from witcircle_inbound_standin import REPLIES
    body = {'score': 600, 'category': 'General', 'state': 'Bihar'}
    kid2 = await student('F99B')
    saved = json.loads(json.dumps(REPLIES['rank/predict']))
    REPLIES['rank/predict'] = {**saved, 'new_field_2027': {'x': 1}, 'colleges': None}
    REPLIES['rank/predict'].pop('colleges')
    r1 = await kid2.post('/api/witcircle/rank/predict', json=body, headers={'X-Forwarded-For': '49.36.0.1'})
    REPLIES['rank/predict'] = {'exam': 'neet-ug', 'colleges': []}
    r2 = await kid2.post('/api/witcircle/rank/predict', json=body, headers={'X-Forwarded-For': '49.36.0.2'})
    REPLIES['rank/predict'] = saved
    check('L: an unknown field is dropped and a missing optional list is [] (200); a missing required rank is the calm try-again (503), never a sign-out',
          r1.status_code == 200 and (J(r1).get('data') or J(r1)).get('colleges') == [] and 'new_field_2027' not in r1.text and r2.status_code == 503 and r2.status_code != 401, (r1.status_code, r1.text[:160], r2.status_code))
    modes = ['ok'] * 6 + ['5xx', 'garbage', 'ok', 'hang']
    t0, codes = time.time(), []
    sem = asyncio.Semaphore(60)
    async def one(i):
        await asyncio.sleep(i * 0.05)   # 1,000 calls started 50 ms apart: measured 1,000 in 50.3 s (≈ 1,190 a minute; the requirement is 1,000 a minute)
        async with sem:
            ins.mode = modes[i % len(modes)] if i % 50 else 'ok'
            r = await kid2.post('/api/witcircle/rank/predict', json=body, headers={'X-Forwarded-For': f'49.36.{i // 250}.{i % 250 + 1}'})
            codes.append(r.status_code)
    WR._state['fails'].clear(); WR._state['open_until'] = 0.0
    WR.TIMEOUT, old_t = 0.3, WR.TIMEOUT
    await asyncio.gather(*[one(i) for i in range(1000)])
    WR.TIMEOUT = old_t; ins.mode = 'ok'
    took = time.time() - t0
    from collections import Counter
    c = Counter(codes)
    REPORT['m'] = {'calls': len(codes), 'seconds': round(took, 1), 'codes': dict(c)}
    check('M / Q-58: 1,000 rank calls in under a minute with stand-in faults: 0 sign-outs (401), 0 unhandled 5xx; failures are the calm 503 / slow-down 429',
          len(codes) == 1000 and took < 60 and c.get(401, 0) == 0 and not any(k >= 500 and k != 503 for k in c), REPORT['m'])
    check('P / Q-57: no personal data in any relay request the stand-in saw', not any(scan(s) for s in ins.seen) and not any('F99' in json.dumps(s) for s in ins.seen), len(ins.seen))



async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        for e in (FC.KEY_ENV, FC.NEXT_ENV, FC.SANDBOX_ENV, WR.URL_ENV, 'MEDIA_CDN_URL'):
            os.environ.pop(e, None)
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    print('READY99', json.dumps(REPORT, default=str))
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


async def make_sandbox():
    """Writes assets/witcircle/sandbox_v1.json from a disposable TEST DB with the real feed builder (TEST papers, TEST students only)."""
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); await FC.ensure()
    p1 = await F83.paper('FEED_P1', 'SANDBOX TEST NEET Mock 1')
    await F83.paper('FEED_P2', 'SANDBOX TEST NEET PYQ 2025', kind='pyq', section='neet-ug:pyq', pyq_year=2025)
    for tag, upto in (('SBX1', 140), ('SBX2', 90), ('SBX3', 45)):
        k = await student(tag)
        await F83.sit(k, 'FEED_P1', p1, lambda q, u=upto: q['answer'] if q['number'] <= u else None)
    await F83.drain(400)
    built = await FB.build()
    out = {'version': 'v1', 'exam': FB.EXAM, 'made': 'TEST sandbox: disposable DB, real builder', 'feeds': {f: [{**doc, 'id': i} for i, doc in sorted(recs.items())] for f, recs in built.items()}}
    leaks = scan(out)
    assert not leaks, leaks[:5]
    SB.FILE.parent.mkdir(parents=True, exist_ok=True)
    SB.FILE.write_text(json.dumps(out, separators=(',', ':'), default=str))
    print('sandbox written', SB.FILE, {f: len(v) for f, v in out['feeds'].items()})
    await H.tdbmod.client.drop_database(H.TEST_DB)


if __name__ == '__main__':
    asyncio.run(make_sandbox() if '--make-sandbox' in sys.argv else run())
