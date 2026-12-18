"""TEST-ONLY Phase 107 D (JRN-591 / 592, REQ-683…687, Q-99): Super Admin › App connection keys on a disposable DB (dropped).
Make → shown once (≥ 32 characters), only a SHA-256 stored; accepted by the relay check next to the env APP_SERVER_KEY; max 2 working;
retire the older → refused; the last can't be retired; owner-only (student 403, signed-out 401); JeeLive: no screen, no stored keys, env only.
The key value is then searched for in every DB document, every captured log line, every later API answer and the files under /app/memory,
/app/backend and the supervisor logs. Run: cd /app/backend && python tests/app_key_iso107.py"""
import asyncio, logging, os, secrets, subprocess, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, client, mkstaff, _oj  # noqa: E402
from g5_accounts_iso43 import signup, num  # noqa: E402
from starlette.requests import Request  # noqa: E402
from tejas import app_keys as K, phone, structure  # noqa: E402
from tejas.exam_site import SITE  # noqa: E402

LOGS, SEEN = [], []


class Grab(logging.Handler):
    def emit(self, rec):
        LOGS.append(rec.getMessage())


def req(key, ip='49.36.107.21', header='x-jl-relay'):
    return Request({'type': 'http', 'method': 'POST', 'path': '/', 'headers': [(header.encode(), key.encode()), (b'x-jeelive-student-ip', ip.encode())], 'client': ('127.0.0.1', 5)})


async def api(c, method, path, **kw):
    r = await c.request(method, path, **kw); SEEN.append(r.text); return r.status_code, (_oj(r) or {}).get('data') or {}


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    logging.getLogger().addHandler(Grab()); logging.getLogger().setLevel(logging.DEBUG)
    os.environ['APP_SERVER_KEY'] = 'TEST-env-' + secrets.token_urlsafe(24)
    own, _ = await mkstaff('owner', 'own107k')
    stu, _ = await signup(num())
    anon = client()
    check('REQ-687 flag from site.json: app_keys is on for NeetLive', SITE.get('app_keys') is True)
    s1, _ = await api(stu, 'GET', '/api/admin/app-keys'); s2, _ = await api(anon, 'GET', '/api/admin/app-keys')
    s3, _ = await api(stu, 'POST', '/api/admin/app-keys', json={})
    check('owner-only: student 403, signed-out 401, student cannot make a key', (s1, s2, s3) == (403, 401, 403), (s1, s2, s3))
    st, d = await api(own, 'GET', '/api/admin/app-keys')
    check('no keys yet: the env door still works, a random key does not', st == 200 and d['active'] == 0 and phone.app_server(req(os.environ['APP_SERVER_KEY']))[0]
          and not phone.app_server(req('x' * 43))[0])
    st, k1 = await api(own, 'POST', '/api/admin/app-keys', json={})
    key1 = k1.get('key', '')
    check('REQ-683 "Naya app key banao": a random key of ≥ 32 characters, shown once, with a fingerprint', st == 200 and len(key1) >= 32 and k1.get('shown_once') and k1.get('fingerprint'), (st, len(key1)))
    doc = await H.TDB.tejas_app_keys.find_one({'id': k1['id']}, {'_id': 0})
    check('only the SHA-256 is stored (no key field, no key value)', doc and 'key' not in doc and key1 not in str(doc) and len(doc['hash']) == 64)
    ok, ip = phone.app_server(req(key1))
    check('REQ-683 the new key is accepted by the relay check, with the student IP', ok and ip == '49.36.107.21', (ok, ip))
    check('the same key works in X-JeeLive-App-Key too', phone.app_server(req(key1, header='x-jeelive-app-key'))[0])
    check('REQ-681 a wrong key = an ordinary public request (no student IP trusted)', phone.app_server(req(key1[:-2] + 'zz')) == (False, None))
    K._CACHE.update(at=0.0, active={}); await K.refresh()
    check('another worker (fresh cache) learns the key on its refresh', phone.app_server(req(key1))[0])
    await K.refresh(force=True)
    st, d = await api(own, 'GET', '/api/admin/app-keys')
    row = next(r for r in d['keys'] if r['id'] == k1['id'])
    check('REQ-686 the screen shows only fingerprint / created / last used (last used set after use)', set(row) == {'id', 'fingerprint', 'created_at', 'last_used_at', 'retired_at', 'active'}
          and row['last_used_at'] and key1 not in str(d), row)
    st, k2 = await api(own, 'POST', '/api/admin/app-keys', json={}); key2 = k2.get('key', '')
    check('REQ-684 a second key: both work', st == 200 and phone.app_server(req(key1))[0] and phone.app_server(req(key2))[0])
    st3, _ = await api(own, 'POST', '/api/admin/app-keys', json={})
    check('at most 2 working keys: a third is refused (409, Hinglish)', st3 == 409, st3)
    st, _ = await api(own, 'POST', f"/api/admin/app-keys/{k1['id']}/retire", json={})
    check('Q-99 retire the older: it is refused at once on this worker, the newer still works', st == 200 and not phone.app_server(req(key1))[0] and phone.app_server(req(key2))[0], st)
    st, _ = await api(own, 'POST', f"/api/admin/app-keys/{k2['id']}/retire", json={})
    check('REQ-685 retiring the last working key is refused (409); it keeps working', st == 409 and phone.app_server(req(key2))[0], st)
    check('the env APP_SERVER_KEY door still works next to the stored key', phone.app_server(req(os.environ['APP_SERVER_KEY']))[0])
    # REQ-686 / Q-99 scan
    dbtext = ''
    for name in await H.TDB.list_collection_names():
        dbtext += str([d async for d in H.TDB[name].find({})])
    later = SEEN[SEEN.index(next(t for t in SEEN if key1 in t)) + 1:]
    check('Q-99 neither key value is in any DB document (audits included)', key1 not in dbtext and key2 not in dbtext)
    check('Q-99 neither key value is in any log line', not any(key1 in m or key2 in m for m in LOGS), len(LOGS))
    check('Q-99 the first key is in no later API answer (only in its own create answer)', not any(key1 in t for t in later))
    hits = subprocess.run(['grep', '-rlF', '-e', key1, '-e', key2, '/app/memory', '/app/backend', '/var/log/supervisor', '--exclude-dir=__pycache__'], capture_output=True, text=True).stdout.strip()
    check('Q-99 neither key value is in any file under /app/memory, /app/backend or the supervisor logs', not hits, hits[:200])
    # JeeLive profile: no screen, no stored keys, env only
    SITE['app_keys'] = False
    st, _ = await api(own, 'GET', '/api/admin/app-keys'); st2, _ = await api(own, 'POST', '/api/admin/app-keys', json={})
    check('REQ-687 JeeLive (flag off): no App connection routes (404), a stored key is not accepted, the env door works as today',
          st == 404 and st2 == 404 and not phone.app_server(req(key2))[0] and phone.app_server(req(os.environ['APP_SERVER_KEY']))[0], (st, st2))
    SITE['app_keys'] = True
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e)[:200])
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        for r in bad:
            print('FAIL', r[0], r[2:] if len(r) > 2 else '', flush=True)
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
