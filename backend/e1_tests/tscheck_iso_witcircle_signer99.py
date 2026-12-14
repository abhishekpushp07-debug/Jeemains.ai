"""Tester's independent signer (from WITCIRCLE_HANDOVER.md v2 Python text) on an isolated disposable DB.
Run: cd /app/backend && bash /root/p2/solo.sh python -u e1_tests/tscheck_iso_witcircle_signer99.py
Not collected by pytest (no test_ prefix)."""
import asyncio, hashlib, hmac, json, os, secrets, sys, time, uuid
from urllib.parse import urlencode
from pathlib import Path
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tests'))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import witcircle_feed_iso83 as F83  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from tejas import structure, feed_core as FC  # noqa: E402

A, B, S = 'tscheck-A-' + uuid.uuid4().hex, 'tscheck-B-' + uuid.uuid4().hex, 'tscheck-S-' + uuid.uuid4().hex


def feed_headers(key, path, params):  # verbatim from handover v2
    ts, nonce = str(int(time.time())), secrets.token_urlsafe(18)
    text = f"{ts}\n{nonce}\nGET\n{path}\n{urlencode(sorted(params.items()))}"
    return {"X-Feed-Timestamp": ts, "X-Feed-Nonce": nonce,
            "X-Feed-Signature": hmac.new(key.encode(), text.encode(), hashlib.sha256).hexdigest()}


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    FC.REFRESH_SECONDS = 0
    for e in (FC.KEY_ENV, FC.NEXT_ENV, FC.SANDBOX_ENV):
        os.environ.pop(e, None)
    own, _ = await mkstaff('owner', 'tsc99')
    p1 = await F83.paper('FEED_P1', 'REALDB tscheck NEET Mock')
    kid = await student('TSC9')
    await F83.sit(kid, 'FEED_P1', p1, lambda q: q['answer'] if q['number'] <= 100 else None)
    await F83.drain(200)
    http = client()
    g = lambda key, p, q=None, sb=False: http.get(p, params=q or {}, headers={**feed_headers(key, p, {k: str(v) for k, v in (q or {}).items()}), **({'X-Feed-Sandbox': '1'} if sb else {})})  # noqa: E731
    r = await g(A, '/api/feed/v1'); check('no keys → 503 off', r.status_code == 503 and r.json() == {'off': True}, r.status_code)
    os.environ[FC.KEY_ENV], os.environ[FC.NEXT_ENV], os.environ[FC.SANDBOX_ENV] = A, B, S
    await own.put('/api/admin/witcircle-feed', json={'on': True}); FC.forget()
    q = {'cursor': 0, 'limit': 500}
    ra, rb = await g(A, '/api/feed/v1/papers', q), await g(B, '/api/feed/v1/papers', q)
    real_titles = [it.get('title') for it in ra.json().get('items', ra.json().get('records', []))] if ra.status_code == 200 else []
    check('rotation: both keys 200 with own signer', ra.status_code == 200 and rb.status_code == 200, (ra.status_code, rb.status_code, ra.text[:200]))
    rs = await g(S, '/api/feed/v1/papers', q, sb=True)
    body = rs.text
    check('sandbox: 200, sandbox flag, TEST data only, no real-DB title', rs.status_code == 200 and rs.json().get('sandbox') is True and 'REALDB' not in body and 'TEST' in body, (rs.status_code, body[:300]))
    x1, x2 = await g(S, '/api/feed/v1/papers', q), await g(A, '/api/feed/v1/papers', q, sb=True)
    check('cross: sandbox key on real feed refused, real key on sandbox refused', x1.status_code in (401, 403) and x2.status_code in (401, 403), (x1.status_code, x2.status_code))
    rr = await own.put('/api/admin/witcircle-feed/keys', json={'retire': 'current'}); FC.forget()
    ra, rb = await g(A, '/api/feed/v1'), await g(B, '/api/feed/v1')
    last = await own.put('/api/admin/witcircle-feed/keys', json={'retire': 'next'})
    check('retire current → A 401, B 200; last key retire refused', rr.status_code == 200 and ra.status_code == 401 and rb.status_code == 200 and last.status_code == 409, (rr.status_code, ra.status_code, rb.status_code, last.status_code))
    card = (await own.get('/api/admin/witcircle-feed')).json()
    check('card has no key values', A not in json.dumps(card) and B not in json.dumps(card) and S not in json.dumps(card), '')
    print('real titles', real_titles[:3])


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        for e in (FC.KEY_ENV, FC.NEXT_ENV, FC.SANDBOX_ENV):
            os.environ.pop(e, None)
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)

if __name__ == '__main__':
    asyncio.run(run())
