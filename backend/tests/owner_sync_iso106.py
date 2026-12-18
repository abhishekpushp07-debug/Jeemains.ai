"""TEST-ONLY Phase 106 (JRN-580…586, REQ-666…675, Q-95 / Q-96): the startup owner sync on a disposable DB, dropped at the end.
"Restart" = calling auth.seed_owner(), the startup hook, with ADMIN_EMAIL / ADMIN_PASSWORD set inside this process to TEST values (never printed,
never written to a file). Run: cd /app/backend && python tests/owner_sync_iso106.py"""
import asyncio, hashlib, json, logging, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, client, mkstaff  # noqa: E402
from tejas import auth, structure  # noqa: E402
from tejas.exam_site import SITE  # noqa: E402

DB = H.TDB
LOGS = []


class Grab(logging.Handler):
    def emit(self, rec):
        LOGS.append(rec.getMessage())


def secret(tag):
    return f'Qa106-{tag}-' + uuid.uuid4().hex[:12]


A, B = f'qa106-a-{uuid.uuid4().hex[:6]}@example.com', f'qa106-b-{uuid.uuid4().hex[:6]}@example.com'
P1, P2, P3, P4 = secret('p1'), secret('p2'), secret('p3'), secret('p4')


async def restart(email, pw, workers=1):
    os.environ['ADMIN_EMAIL'], os.environ['ADMIN_PASSWORD'] = email, pw
    await asyncio.gather(*[auth.seed_owner() for _ in range(workers)])


async def login(email, pw):
    c = client(); r = await c.post('/api/auth/login', json={'email': email, 'password': pw}); return c, r


async def owner_ok(c):
    return (await c.get('/api/admin/next-steps')).status_code == 200


async def snapshot(owner_ids):
    out = {}
    for name in sorted(await DB.list_collection_names()):
        q = {}
        if name == 'tejas_users':
            q = {'role': {'$ne': 'owner'}}
        if name == 'tejas_sessions':
            q = {'user_id': {'$nin': owner_ids}}
        docs = [d async for d in DB[name].find(q).sort('_id', 1)]
        out[name] = (len(docs), hashlib.sha256(json.dumps(docs, default=str, sort_keys=True).encode()).hexdigest()[:16])
    return out


async def owner_rows():
    return {u['email']: u async for u in DB.tejas_users.find({'role': 'owner'}, {'_id': 0})}


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    logging.getLogger('tejas.owner_sync').addHandler(Grab()); logging.getLogger('tejas.owner_sync').setLevel(logging.INFO)
    from tejas import exam_site as ES
    check('Phase 107 fix: the flag really comes from site.json (NeetLive load = True, JeeLive defaults = False)', ES.load().get('owner_sync') is True and ES.JEELIVE.get('owner_sync') is False)
    SITE['owner_sync'] = True
    # data that must survive: a reviewer, a student, a set
    rev_c, rev_id = await mkstaff('reviewer', 'rev106')
    from structure_iso173 import mkset
    await mkset('o106', exam='NEET UG')
    from g5_accounts_iso43 import signup, num
    _, r = await signup(num())
    check('set-up: a TEST student signs up', r.status_code in (200, 201), r.text[:120])

    # JRN-580: empty DB, the owner is created exactly as today
    await restart(A, P1)
    rows = await owner_rows()
    check('JRN-580 / REQ-666 no owner → ADMIN_EMAIL owner created (role owner, staff_password)', list(rows) == [A] and rows[A]['access_type'] == 'staff_password')
    ca, r = await login(A, P1)
    check('JRN-580 sign in with A + P1', r.status_code == 200 and await owner_ok(ca), r.text[:120])
    a_id = rows[A]['id']

    # JRN-581: same email, new password, 4 workers start at once
    before = await snapshot([a_id])
    gen0 = rows[A].get('credential_generation', 0)
    await restart(A, P2, workers=4)
    after = await snapshot([a_id])
    rows = await owner_rows()
    check('JRN-581 / REQ-667 new password → hash replaced once (4 workers, generation +1 exactly)', rows[A].get('credential_generation', 0) == gen0 + 1, rows[A].get('credential_generation'))
    check('JRN-581 / REQ-674 the old session is refused at once (staff sessions are never cached: 0 s ≤ 20 s)', not await owner_ok(ca))
    check('JRN-581 no owner session row survives', await DB.tejas_sessions.count_documents({'user_id': a_id}) == 0)
    _, r1 = await login(A, P1); ca2, r2 = await login(A, P2)
    check('JRN-581 A + P1 refused with the usual wrong-login answer, A + P2 signs in', r1.status_code == 401 and 'galat' in r1.text and r2.status_code == 200, (r1.status_code, r2.status_code))
    check('Q-96 no other document changed or removed (counts + hashes of every collection, outside owner rows / sessions)', before == after,
          [k for k in before if before[k] != after.get(k)])

    # JRN-582: same values again → nothing changes, no session ends
    h0, g0 = rows[A]['password_hash'], rows[A].get('credential_generation')
    n0 = await DB.tejas_sessions.count_documents({'user_id': a_id})
    await restart(A, P2, workers=3)
    rows = await owner_rows()
    check('JRN-582 / REQ-668 same password → hash, generation and sessions unchanged', rows[A]['password_hash'] == h0 and rows[A].get('credential_generation') == g0
          and await DB.tejas_sessions.count_documents({'user_id': a_id}) == n0 and await owner_ok(ca2))

    # JRN-583: new email B → B created, A turned off
    before = await snapshot([a_id])
    await restart(B, P3, workers=4)
    rows = await owner_rows()
    after = await snapshot([a_id, rows[B]['id']])
    check('JRN-583 B created as the owner', B in rows and rows[B]['role'] == 'owner' and not rows[B].get('password_login_off'))
    check('JRN-583 / REQ-669 A kept (not deleted, role owner) but turned off with the reason', A in rows and rows[A]['role'] == 'owner' and rows[A].get('password_login_off') == 'not_admin_email')
    check('JRN-583 A\'s session ended and refused', not await owner_ok(ca2) and await DB.tejas_sessions.count_documents({'user_id': a_id}) == 0)
    _, ra = await login(A, P2); _, rx = await login('qa106-nobody-' + uuid.uuid4().hex[:6] + '@example.com', P2); cb, rb = await login(B, P3)
    norm = lambda r: (r.status_code, __import__('re').sub(r'"request_id":"[^"]*"', '', r.text)[:160])
    check('JRN-583 / REQ-670 A + P2 refused with the same answer as an unknown email; B + P3 signs in', norm(ra) == norm(rx) and ra.status_code == 401 and rb.status_code == 200 and await owner_ok(cb),
          (norm(ra), norm(rx), rb.status_code))
    check('JRN-583 the reviewer and the student are untouched (reviewer still signs in)', (await rev_c.get('/api/auth/session')).status_code == 200
          and not (await DB.tejas_users.find_one({'id': rev_id})).get('password_login_off'))
    check('Q-96 no other document changed or removed by the email switch', before == after, [k for k in before if before[k] != after.get(k)])
    gA = rows[A].get('credential_generation')
    await restart(B, P3, workers=3)
    check('JRN-583 idempotent: restarting with B again changes nothing on A', (await owner_rows())[A].get('credential_generation') == gA)

    # JRN-584: back to A with P4 → A on again with P4, B turned off
    await restart(A, P4, workers=2)
    rows = await owner_rows()
    check('JRN-584 / REQ-671 A turned back on with the env password; B turned off', not rows[A].get('password_login_off') and rows[B].get('password_login_off') == 'not_admin_email')
    _, r_old = await login(A, P2); ca4, r4 = await login(A, P4); _, rb2 = await login(B, P3)
    check('JRN-584 A + P4 signs in; A + P2 and B + P3 refused', r4.status_code == 200 and await owner_ok(ca4) and r_old.status_code == 401 and rb2.status_code == 401,
          (r4.status_code, r_old.status_code, rb2.status_code))

    # REQ-672: ADMIN_EMAIL exists with another role → nothing changes
    rev = await DB.tejas_users.find_one({'id': rev_id}); snap = await owner_rows()
    await restart(rev['email'], secret('p5'))
    check('REQ-672 ADMIN_EMAIL is a reviewer → its role and password are unchanged, no owner changed, one plain warning',
          (await DB.tejas_users.find_one({'id': rev_id}))['password_hash'] == rev['password_hash'] and (await DB.tejas_users.find_one({'id': rev_id}))['role'] == 'reviewer'
          and await owner_rows() == snap and any('not an owner' in m for m in LOGS))

    # JRN-585: logs
    blob = '\n'.join(LOGS)
    hashes = [u['password_hash'] for u in (await owner_rows()).values()]
    check('JRN-585 / REQ-673 no password, hash or email in any log line', LOGS and not any(x in blob for x in [P1, P2, P3, P4, A, B, rev['email'], '@'] + hashes), LOGS[:4])

    # JRN-586: JeeLive profile (owner_sync off) → exactly as before
    SITE['owner_sync'] = False
    C, D = f'qa106-c-{uuid.uuid4().hex[:6]}@example.com', f'qa106-d-{uuid.uuid4().hex[:6]}@example.com'
    PC, PC2, PD = secret('c'), secret('c2'), secret('d')
    await restart(C, PC); hc = (await owner_rows())[C]['password_hash']
    await restart(C, PC2)
    check('JRN-586 / REQ-675 JeeLive: same email, new password → hash unchanged (old behaviour)', (await owner_rows())[C]['password_hash'] == hc)
    await restart(D, PD); rows = await owner_rows()
    _, rc = await login(C, PC); _, rd = await login(D, PD)
    check('JRN-586 JeeLive: a new email adds a second owner and nobody is turned off (old behaviour)', C in rows and D in rows and not rows[C].get('password_login_off')
          and rc.status_code == 200 and rd.status_code == 200, (rc.status_code, rd.status_code))
    SITE['owner_sync'] = True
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
