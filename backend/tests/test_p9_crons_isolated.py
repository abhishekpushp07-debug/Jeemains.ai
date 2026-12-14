"""TEST-ONLY NeetLive Phase 9: crons and IndexNow on an ISOLATED DB (in-process ASGI, real auth, TEST secret, fake IndexNow).
REQ-103 401 / no receipt; REQ-104 / Q-26 five calls -> one run; REQ-105 expired attempt + stuck PDF; REQ-106 other DBs untouched;
REQ-107 no secret in logs / receipts; REQ-108..111 key files + IndexNow; REQ-112/113 Machine + Final check; REQ-114 health path.
Run: cd /app/backend/tests && python -m pytest test_p9_crons_isolated.py -p no:asyncio -n0 -q -p no:cacheprovider
"""
import asyncio, logging, os, re, secrets
from pathlib import Path
import httpx, pytest
import iso_auth_harness_iter118 as A
import server
import tejas_storage
from tejas import jobs, seo_indexnow, book_worker, book_models, attempts as AT

H = A.H
LOOP = asyncio.new_event_loop()
asyncio.set_event_loop(LOOP)
run = LOOP.run_until_complete
CANON = list(server.origins)[0]
SECRET = 'TEST-' + secrets.token_urlsafe(40)
APP = Path('/app')
OLD_KEY = 'a32d1aaef965f4a45233cd0c11928cf1'
CANARY = 'tejas_isolated_p9_canary'


@pytest.fixture(scope='module', autouse=True)
def isolated_db():
    run(A.seed())
    yield
    run(A.drop())
    run(H.tdbmod.client.drop_database(CANARY))


@pytest.fixture(autouse=True)
def test_secret(monkeypatch):
    monkeypatch.setenv('WEBHOOK_CRON_SECRET', SECRET)


def client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url='https://api.test.example', headers={'Origin': CANON}, timeout=30)


def env_value(name):
    for line in (APP / 'backend/.env').read_text().splitlines():
        if line.startswith(name + '='):
            return line.split('=', 1)[1].strip().strip('"')
    return ''


async def cron(c, path, auth, rid):
    return await c.post(path, json={'event': 'schedule.triggered', 'run_id': rid}, headers={'Authorization': auth} if auth else {})


async def owner(c):
    r = await c.post('/api/auth/login', json={'email': A.OWNER_EMAIL, 'password': A.OWNER_PW})
    assert r.status_code == 200, r.text[:200]


def test_no_wrong_or_old_secret_is_401_and_leaves_no_receipt():
    old = Path('/root/p2/old_secrets/webhook_cron_secret_old')
    tries = [None, 'Bearer ' + secrets.token_urlsafe(48), 'Bearer ' + (old.read_text().strip() if old.exists() else 'jl-' + secrets.token_urlsafe(40))]

    async def go():
        before = await H.TDB.tejas_cron_receipts.count_documents({})
        async with client() as c:
            out = [(await cron(c, p, a, 'p9-bad-' + secrets.token_hex(4))).status_code for p in ('/api/cron/maintenance', '/api/cron/indexnow') for a in tries]
        return out, await H.TDB.tejas_cron_receipts.count_documents({}) - before
    codes, new = run(go())
    assert codes == [401] * 6 and new == 0


def test_five_calls_at_once_start_one_run(monkeypatch):
    started = []

    async def slow(*a):
        started.append(1); await asyncio.sleep(0.4)
    monkeypatch.setattr(jobs, 'maintain', slow)

    async def go():
        await H.TDB.tejas_operations.delete_one({'_id': 'maintenance-lock'})
        rids = [f'p9-five-{i}-{secrets.token_hex(3)}' for i in range(5)]
        async with client() as c:
            codes = [r.status_code for r in await asyncio.gather(*(cron(c, '/api/cron/maintenance', 'Bearer ' + SECRET, rid) for rid in rids))]
        rows = await H.TDB.tejas_cron_receipts.find({'_id': {'$in': rids}}).to_list(10)
        return codes, sorted(r.get('result') for r in rows)
    codes, results = run(go())
    print('FIVE', codes, results, 'started', len(started))
    # the control lane admits 4 at once: a 5th simultaneous call may get 503 busy (no receipt, no run) instead of a skipped receipt
    ok = codes.count(200)
    assert set(codes) <= {200, 503} and ok >= 4 and len(started) == 1 and results == ['ran'] + ['skipped'] * (ok - 1)


async def cron_step():
    # the Final check page needs a real exam catalogue; its cron step is built from the same two functions
    from tejas import final_check as FC, machine
    from tejas.db import now
    c = await machine.cron_runs(now())
    return {'state': 'done' if c['last_run'] and not c['late'] and not c['failed'] else 'todo', 'line': FC.cron_line(c)}


def test_failed_run_shows_on_machine_and_final_check(monkeypatch):
    async def boom(*a):
        raise RuntimeError('TEST failure')

    async def go():
        async with client() as c:
            await owner(c)
            monkeypatch.setattr(jobs, 'maintain', boom)
            await cron(c, '/api/cron/maintenance', 'Bearer ' + SECRET, 'p9-fail-' + secrets.token_hex(3))
            r = await c.get('/api/admin/machine/status'); assert r.status_code == 200, r.text[:300]
            m = r.json()['data']['cron']
            f = await cron_step()
            monkeypatch.undo(); monkeypatch.setenv('WEBHOOK_CRON_SECRET', SECRET)
            async def ok(*a):  # a finished run stamps last_run, as maintain() does
                from tejas.db import now
                await H.TDB.tejas_operations.update_one({'id': 'maintenance'}, {'$set': {'last_run': now()}}, upsert=True)
            monkeypatch.setattr(jobs, 'maintain', ok)
            await cron(c, '/api/cron/maintenance', 'Bearer ' + SECRET, 'p9-ok-' + secrets.token_hex(3))
            m2 = (await c.get('/api/admin/machine/status')).json()['data']['cron']
            f2 = await cron_step()
            return m, f, m2, f2
    m, f, m2, f2 = run(go())
    print('MACHINE', m, '| FINAL', f and f['line'], '| AFTER', m2.get('failed'), f2 and f2['state'])
    assert m['failed'] and m['error'] == 'RuntimeError' and 'indexnow' in m
    assert f and f['state'] == 'todo' and 'aakhri baar fail 0 min pehle (RuntimeError)' in f['line']
    assert m2['failed'] is False and f2['state'] == 'done'
    src = (APP / 'backend/tejas/final_check.py').read_text()
    assert "step('cron', " in src and "cron['last_run'] and not cron['late'] and not cron['failed'], cron_line(cron)" in src


def test_expired_attempt_finished_stuck_pdf_recovered_other_db_untouched(monkeypatch):
    done, queued = [], []

    async def fin(aid, why, projection=None):
        done.append((aid, why)); await H.TDB.tejas_attempts.update_one({'id': aid}, {'$set': {'status': 'completed', 'grading_status': 'ready'}})

    async def enq(book):
        queued.append(book['_id'])
    monkeypatch.setattr(AT, 'finalize', fin)
    monkeypatch.setattr(book_worker, 'enqueue_book', enq)
    monkeypatch.setattr(book_models.Book, 'from_mongo', classmethod(lambda cls, row: row))

    async def go():
        other = H.tdbmod.client[CANARY]
        await other.canary.insert_one({'_id': 'TEST', 'n': 1})
        snap = (await other.list_collection_names(), await other.canary.find().to_list(5))
        await H.TDB.tejas_operations.delete_one({'_id': 'maintenance-lock'})
        await H.TDB.tejas_attempts.insert_one({'id': 'TEST-p9-att', 'status': 'active', 'deadline': 1, 'user_id': 'TEST-u', 'set_id': 'TEST-s'})
        await H.TDB.tejas_books.insert_one({'_id': 'TEST-p9-book', 'removed': False, 'paused': False, 'state': 'reading', 'payload': {}})
        await jobs.maintenance()
        att = await H.TDB.tejas_attempts.find_one({'id': 'TEST-p9-att'})
        return att['status'], snap == (await other.list_collection_names(), await other.canary.find().to_list(5))
    status, same = run(go())
    assert ('TEST-p9-att', 'time_limit') in done and status == 'completed' and 'TEST-p9-book' in queued and same
    src = '\n'.join(p.read_text() for p in (APP / 'backend/tejas').rglob('*.py'))
    assert not re.search(r'drop_database|list_database_names|client\[', src)


def test_no_secret_in_logs_or_receipts(caplog):
    caplog.set_level(logging.DEBUG)

    async def go():
        rid = 'p9-log-' + secrets.token_hex(3)
        async with client() as c:
            await cron(c, '/api/cron/indexnow', 'Bearer ' + SECRET, rid)
            await owner(c)
            ix = (await c.get('/api/admin/machine/status')).json()['data']['cron']['indexnow']
        assert (await H.TDB.tejas_cron_receipts.find_one({'_id': 'indexnow:' + rid}))['result'] == 'skipped' and ix['result'] == 'skipped' and ix['at']
        rows = await H.TDB.tejas_cron_receipts.find().to_list(500) + await H.TDB.tejas_operations.find().to_list(50)
        return str(rows) + str(await H.TDB.tejas_site_flags.find().to_list(20))
    stored = run(go())
    hits = sum(x.count(SECRET) for x in (stored, caplog.text))
    print('SECRET_HITS', hits)
    assert hits == 0


def test_indexnow_preview_sends_nothing_and_logs_skipped(monkeypatch, caplog):
    sent = []

    async def rec(self, request, *a, **k):
        sent.append(str(request.url)); raise httpx.ConnectError('blocked', request=request)
    monkeypatch.setattr(httpx.AsyncClient, 'send', rec)
    monkeypatch.setenv('INDEXNOW_SITE_URL', '')
    caplog.set_level(logging.INFO)
    r = run(seo_indexnow.send())
    assert sent == [] and r['last_sent'] == 0 and 'skipped' in caplog.text.lower()


def test_indexnow_live_sends_only_own_host_with_neetlive_key(monkeypatch):
    key = secrets.token_hex(16)
    for k, v in (('FRONTEND_URL', 'https://neetlive.test'), ('INDEXNOW_SITE_URL', 'https://neetlive.test'), ('INDEXNOW_KEY', key)):
        monkeypatch.setenv(k, v)
    posts = []
    xml = ('<urlset><url><loc>https://neetlive.test/guides/a</loc><lastmod>2026-12-01</lastmod></url>'
           '<url><loc>https://other.example/x</loc></url><url><loc>https://neetlive.test/pyq</loc></url></urlset>')

    async def fake(self, request, *a, **k):
        if request.method == 'GET':
            return httpx.Response(200, text=xml, request=request)
        import json
        posts.append((request.url.host, json.loads(request.content))); return httpx.Response(202, request=request)
    monkeypatch.setattr(httpx.AsyncClient, 'send', fake)
    run(H.TDB.tejas_site_flags.delete_one({'_id': 'indexnow'}))
    r = run(seo_indexnow.send())
    (host, body), = posts
    print('INDEXNOW', host, body['host'], len(body['urlList']), body['keyLocation'].replace(key, '<key>'))
    assert r['last_sent'] == 2 and body['key'] == key and body['host'] == 'neetlive.test'
    assert body['keyLocation'] == f'https://neetlive.test/{key}.txt' and all(u.startswith('https://neetlive.test/') for u in body['urlList'])


def test_old_key_archived_new_key_served_from_config():
    key = env_value('INDEXNOW_KEY')
    assert re.fullmatch(r'[0-9a-f]{32}', key) and key != OLD_KEY
    assert (APP / f'frontend/public/{key}.txt').read_text().strip() == key
    assert not (APP / f'frontend/public/{OLD_KEY}.txt').exists() and (APP / f'docs/jeelive_archive/{OLD_KEY}.txt').exists()
    assert f'/{OLD_KEY}.txt' in (APP / 'frontend/craco.config.js').read_text()


def test_health_path_under_neetlive():
    assert tejas_storage.HEALTH_PATH.startswith('neetlive/') and 'jeelive/health' not in Path(tejas_storage.__file__).read_text()


def test_crons_yml_says_neetlive_and_keeps_base_url():
    y = (APP / '.emergent/crons.yml').read_text()
    assert re.findall(r'endpoint: "(.*)"', y) == ['{{BASE_URL}}/api/cron/maintenance', '{{BASE_URL}}/api/cron/indexnow']
    d = re.findall(r'description: "(.*)"', y)
    assert len(d) == 2 and all('NeetLive' in x and 'jeelive' not in x.lower() for x in d)


def test_maintenance_refuses_an_indexnow_receipt_id():
    async def go():
        async with client() as c:
            r = await cron(c, '/api/cron/maintenance', 'Bearer ' + SECRET, 'indexnow:p9-clash')
        return r.status_code, await H.TDB.tejas_cron_receipts.find_one({'_id': 'indexnow:p9-clash'})
    code, row = run(go())
    assert code == 400 and row is None
