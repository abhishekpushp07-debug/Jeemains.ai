"""TEST-ONLY: Run Your Institute pocket 1 (switch, start, profile, logo, delete/restore, Super Admin tab) in a disposable DB.
Run: cd /app/backend && python tests/institute_p1_iso.py   (MONGO_URL/DB_NAME untouched; storage in memory; the test DB is dropped at the end)."""
import asyncio, io, sys, time, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import iso_harness_book170 as H  # noqa: E402  (must import first: rebinds DB + mocks storage)
import bcrypt, httpx  # noqa: E402
from PIL import Image  # noqa: E402
from tejas import test_accounts  # noqa: E402
from tejas.institute import inst_store as S  # noqa: E402

RESULTS = []
BASE = [l.split('=', 1)[1].strip() for l in open(Path(__file__).resolve().parents[2] / 'frontend' / '.env') if l.startswith('REACT_APP_BACKEND_URL=')][0]


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  -> {detail}'))


def client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=BASE, timeout=60, headers={'Origin': BASE})


async def phone_user(tag):
    c = client(); phone = '97' + str(uuid.uuid4().int)[:8]
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '4826', 'confirm_pin': '4826'})
    assert r.status_code == 200, r.text
    me = (await c.get('/api/auth/me')).json()
    me = me.get('data', me)
    return c, (me.get('user') or me)['id']


async def staff(role, tag):
    email = f'qa-inst-{tag}-{uuid.uuid4().hex[:6]}@example.com'; pw = 'QaInst!' + uuid.uuid4().hex[:10]
    await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'QA ' + tag, 'email': email, 'role': role, 'credential_generation': 0,
                                        'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
    c = client(); r = await c.post('/api/auth/login', json={'email': email, 'password': pw})
    assert r.status_code == 200, r.text
    return c


def body(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


def png(size=(300, 200), colour=(200, 20, 40)):
    out = io.BytesIO(); Image.new('RGB', size, colour).save(out, 'PNG'); return out.getvalue()


async def mode(own, m, **extra):
    r = await own.put('/api/admin/institutes/settings', json={'mode': m, 'drive_gb': 2.0, 'ai_pages_month': 0, 'students_max': None, **extra})
    check(f'owner sets switch {m}', r.status_code == 200, r.text)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await S.indexes()
    before = set(await H.TDB.list_collection_names())
    anon = client(); own = await staff('owner', 'own'); rev = await staff('reviewer', 'rev')
    a, a_id = await phone_user('a'); b, b_id = await phone_user('b'); c, c_id = await phone_user('c')
    S.forget()
    # ---- switch Off by default: the whole section is silent
    r = await anon.get('/api/institutes/state'); check('off: visitor sees closed', r.status_code == 200 and body(r)['open'] is False, r.text)
    r = await a.get('/api/institutes/state'); check('off: student sees closed', body(r)['open'] is False, r.text)
    check('off: mine 404', (await a.get('/api/institutes/mine')).status_code == 404)
    check('off: start 404', (await a.post('/api/institutes', json={'name': 'X Classes', 'city': 'Kota', 'exams': ['JEE Main']})).status_code == 404)
    check('off: one 404', (await a.get('/api/institutes/' + str(uuid.uuid4()))).status_code == 404)
    # ---- Super Admin gate
    check('admin overview: visitor 401', (await anon.get('/api/admin/institutes/overview')).status_code == 401)
    check('admin overview: student 403', (await a.get('/api/admin/institutes/overview')).status_code == 403)
    check('admin overview: reviewer 403', (await rev.get('/api/admin/institutes/overview')).status_code == 403)
    check('admin settings: student 403', (await a.put('/api/admin/institutes/settings', json={'mode': 'all', 'drive_gb': 2.0, 'ai_pages_month': 0})).status_code == 403)
    r = await own.get('/api/admin/institutes/overview'); o = body(r)
    check('owner overview defaults Off / 2 GB / 0 AI / no student limit', r.status_code == 200 and o['settings'] == {'mode': 'off', 'drive_gb': 2.0, 'ai_pages_month': 0, 'students_max': None, 'bank_papers_day': 50, 'parts': {k: False for k in S.PARTS}, 'part_names': S.PARTS, 'phones': []}, r.text)
    r = await own.put('/api/admin/institutes/settings', json={'mode': 'everyone', 'drive_gb': 2.0, 'ai_pages_month': 0})
    check('bad mode refused', r.status_code == 422, r.status_code)
    r = await own.put('/api/admin/institutes/settings', json={'mode': 'all', 'drive_gb': 0, 'ai_pages_month': 0})
    check('zero drive refused', r.status_code == 422, r.status_code)
    # ---- test-accounts mode
    await H.TDB.tejas_phone_profiles.update_one({'id': c_id}, {'$set': {'test_account': True}}); test_accounts.forget()
    await mode(own, 'test')
    check('test: normal student closed', body(await a.get('/api/institutes/state'))['open'] is False)
    check('test: test account open', body(await c.get('/api/institutes/state'))['open'] is True)
    check('test: visitor closed', body(await anon.get('/api/institutes/state'))['open'] is False)
    check('test: normal student mine 404', (await a.get('/api/institutes/mine')).status_code == 404)
    check('test: test account mine 200', (await c.get('/api/institutes/mine')).status_code == 200)
    # ---- everyone
    await mode(own, 'all')
    check('all: visitor open', body(await anon.get('/api/institutes/state'))['open'] is True)
    check('all: student open', body(await a.get('/api/institutes/state'))['open'] is True)
    r = await own.get('/api/institutes/mine'); check('staff login told to use phone account (403)', r.status_code == 403, r.status_code)
    check('visitor mine 401', (await anon.get('/api/institutes/mine')).status_code == 401)
    # ---- start
    for label, payload, code in (('no exams', {'name': 'Alpha Classes', 'city': 'Kota', 'exams': []}, 422),
                                 ('unknown exam', {'name': 'Alpha Classes', 'city': 'Kota', 'exams': ['GATE']}, 422),
                                 ('one-letter name', {'name': 'A', 'city': 'Kota', 'exams': ['JEE Main']}, 422),
                                 ('blank-space name', {'name': '   ', 'city': 'Kota', 'exams': ['JEE Main']}, 422),
                                 ('extra field', {'name': 'Alpha Classes', 'city': 'Kota', 'exams': ['JEE Main'], 'owner_id': b_id}, 422)):
        r = await a.post('/api/institutes', json=payload); check(f'start refused: {label}', r.status_code == code, (r.status_code, r.text[:200]))
    r = await a.post('/api/institutes', json={'name': '  Alpha   Classes ', 'city': 'Kota', 'exams': ['JEE Main', 'NEET UG', 'JEE Main']})
    inst = body(r); iid = inst.get('id')
    check('start works at once, creator is Owner', r.status_code == 200 and inst['role'] == 'owner' and inst['name'] == 'Alpha Classes', r.text)
    check('exams de-duplicated', inst.get('exams') == ['JEE Main', 'NEET UG'], inst.get('exams'))
    r = await a.post('/api/institutes', json={'name': 'alpha classes', 'city': 'Jaipur', 'exams': ['JEE Main']})
    check('same name again refused (409)', r.status_code == 409, r.status_code)
    m = body(await a.get('/api/institutes/mine'))
    check('mine lists it as Owner', [(i['id'], i['role']) for i in m['items']] == [(iid, 'owner')] and m['can_start'], m)
    r = await a.get('/api/institutes/' + iid); one = body(r)
    check('owner sees limits 2 GB / 0 AI and usage 0', one['limits'] == {'drive_bytes': 2 * S.GB, 'ai_pages_month': 0, 'students_max': None, 'bank_papers_day': 50}
          and one['usage'] == {'drive_bytes': 0, 'ai_pages_month': 0} and one['counts'] == {'staff': 1, 'students': 0}, one)
    # ---- another account never reaches it
    check('other account: one 404', (await b.get('/api/institutes/' + iid)).status_code == 404)
    check('other account: patch 404', (await b.patch('/api/institutes/' + iid, json={'city': 'Pune'})).status_code == 404)
    check('other account: delete 404', (await b.post(f'/api/institutes/{iid}/delete', json={'confirm_name': 'Alpha Classes'})).status_code == 404)
    check('other account: logo 404', (await b.post(f'/api/institutes/{iid}/logo', files={'file': ('l.png', png(), 'image/png')})).status_code == 404)
    check('other account: mine empty', body(await b.get('/api/institutes/mine'))['items'] == [])
    check('visitor: one 401', (await anon.get('/api/institutes/' + iid)).status_code == 401)
    check('bad id 422/404', (await a.get('/api/institutes/not-an-id')).status_code in (404, 422))
    # ---- profile
    r = await a.patch('/api/institutes/' + iid, json={'name': 'Alpha Academy', 'city': 'Kota', 'exams': ['JEE Advanced']})
    check('owner edits profile', r.status_code == 200 and body(r)['name'] == 'Alpha Academy', r.text)
    check('profile saved', (await S.institutes.find_one({'id': iid}))['exams'] == ['JEE Advanced'])
    # ---- logo
    r = await a.post(f'/api/institutes/{iid}/logo', files={'file': ('l.png', png(), 'image/png')}); lg = body(r).get('logo')
    check('logo upload', r.status_code == 200 and lg and lg.endswith('.webp'), r.text)
    r = await anon.get(lg); check('logo served as webp, cached forever', r.status_code == 200 and r.headers['content-type'] == 'image/webp' and 'immutable' in r.headers.get('cache-control', ''), r.status_code)
    check('logo resized within 512', max(Image.open(io.BytesIO(r.content)).size) <= 512)
    check('logo wrong hash 404', (await anon.get(f'/api/media/institute-logo/{iid}/{"0" * 20}.webp')).status_code == 404)
    r = await a.post(f'/api/institutes/{iid}/logo', files={'file': ('x.png', b'not an image at all', 'image/png')}); check('non-image logo refused 422', r.status_code == 422, r.status_code)
    r = await a.post(f'/api/institutes/{iid}/logo', files={'file': ('big.png', b'0' * (2 * 1024 * 1024 + 10), 'image/png')}); check('over 2 MB logo refused 413', r.status_code == 413, r.status_code)
    r = await a.delete(f'/api/institutes/{iid}/logo'); check('logo removed', r.status_code == 200 and body(r)['logo'] is None)
    check('removed logo no longer served', (await anon.get(lg)).status_code == 404)
    # ---- roles inside: a student member reads, never manages
    await S.members.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'user_id': b_id, 'role': 'student', 'status': 'active', 'added_at': time.time()})
    r = await b.get('/api/institutes/' + iid); bv = body(r)
    check('student member opens it, no limits shown', r.status_code == 200 and bv['role'] == 'student' and 'limits' not in bv, r.text)
    check('student member cannot edit (403)', (await b.patch('/api/institutes/' + iid, json={'city': 'Pune'})).status_code == 403)
    check('student member cannot delete (403)', (await b.post(f'/api/institutes/{iid}/delete', json={'confirm_name': 'Alpha Academy'})).status_code == 403)
    check('student member cannot change logo (403)', (await b.post(f'/api/institutes/{iid}/logo', files={'file': ('l.png', png(), 'image/png')})).status_code == 403)
    await S.members.update_one({'institute_id': iid, 'user_id': b_id}, {'$set': {'role': 'manager'}})
    r = await b.get('/api/institutes/' + iid); check('manager sees limits', 'limits' in body(r))
    check('manager cannot delete (403)', (await b.post(f'/api/institutes/{iid}/delete', json={'confirm_name': 'Alpha Academy'})).status_code == 403)
    await S.members.update_one({'institute_id': iid, 'user_id': b_id}, {'$set': {'status': 'removed'}})
    check('removed member loses access at once (404)', (await b.get('/api/institutes/' + iid)).status_code == 404)
    # ---- up to 5 per account
    for n in range(2, 6):
        await a.post('/api/institutes', json={'name': f'Branch {n}', 'city': 'Kota', 'exams': ['JEE Main']})
    m = body(await a.get('/api/institutes/mine'))
    check('five institutes, can_start false', len(m['items']) == 5 and m['can_start'] is False, (len(m['items']), m['can_start']))
    check('sixth refused (409)', (await a.post('/api/institutes', json={'name': 'Branch 6', 'city': 'Kota', 'exams': ['JEE Main']})).status_code == 409)
    # ---- Super Admin list, limits, pause
    r = await own.get('/api/admin/institutes', params={'q': 'alpha'}); L = body(r)
    row = next((i for i in L['items'] if i['id'] == iid), None)
    check('admin search finds it with owner + counts + limits', r.status_code == 200 and row and row['owner']['phone_last4'] and row['counts']['staff'] == 1
          and row['limits']['drive_bytes'] == 2 * S.GB and row['usage']['drive_bytes'] == 0, L)
    check('admin list never carries storage refs', row is not None and 'ref' not in str(row.get('logo')))
    check('admin total 5', L['total'] == 1 and body(await own.get('/api/admin/institutes'))['total'] == 5, L.get('total'))
    r = await own.put(f'/api/admin/institutes/{iid}/limits', json={'drive_gb': 5.0, 'ai_pages_month': 40, 'students_max': 300})
    check('per-institute limits saved', r.status_code == 200, r.text)
    one = body(await a.get('/api/institutes/' + iid))
    check('owner sees own limits', one['limits'] == {'drive_bytes': 5 * S.GB, 'ai_pages_month': 40, 'students_max': 300, 'bank_papers_day': 50}, one['limits'])
    r = await own.put(f'/api/admin/institutes/{iid}/limits', json={'use_default': ['drive_bytes', 'ai_pages_month', 'students_max']})
    one = body(await a.get('/api/institutes/' + iid))
    check('back to defaults', r.status_code == 200 and one['limits'] == {'drive_bytes': 2 * S.GB, 'ai_pages_month': 0, 'students_max': None, 'bank_papers_day': 50}, (r.text, one['limits']))
    check('limits: student 403', (await a.put(f'/api/admin/institutes/{iid}/limits', json={'drive_gb': 50.0})).status_code == 403)
    check('pause needs a reason', (await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'x'})).status_code == 422)
    r = await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'Checking a complaint'}); check('pause', r.status_code == 200, r.text)
    check('paused: owner gets 423', (await a.get('/api/institutes/' + iid)).status_code == 423)
    check('paused: owner cannot edit (423)', (await a.patch('/api/institutes/' + iid, json={'city': 'Pune'})).status_code == 423)
    m = body(await a.get('/api/institutes/mine')); check('paused shows in mine as suspended', any(i['id'] == iid and i['status'] == 'suspended' for i in m['items']))
    r = await own.post(f'/api/admin/institutes/{iid}/unsuspend'); check('open again', r.status_code == 200 and (await a.get('/api/institutes/' + iid)).status_code == 200, r.text)
    # ---- delete and restore (soft, 30 days)
    check('delete needs the exact name', (await a.post(f'/api/institutes/{iid}/delete', json={'confirm_name': 'Alpha'})).status_code == 422)
    r = await a.post(f'/api/institutes/{iid}/delete', json={'confirm_name': 'alpha academy'}); check('owner deletes', r.status_code == 200, r.text)
    doc = await S.institutes.find_one({'id': iid})
    check('deleted softly with a 30-day window', doc and doc['status'] == 'deleted' and abs(doc['purge_after'] - doc['deleted_at'] - 30 * 86400) < 2)
    check('deleted: owner one 404', (await a.get('/api/institutes/' + iid)).status_code == 404)
    m = body(await a.get('/api/institutes/mine'))
    check('deleted listed for restore, can start again', [d['id'] for d in m['deleted']] == [iid] and m['can_start'] is True, m)
    check('other account cannot restore', (await b.post(f'/api/institutes/{iid}/restore')).status_code == 404)
    r = await a.post(f'/api/institutes/{iid}/restore'); check('owner restores', r.status_code == 200 and (await a.get('/api/institutes/' + iid)).status_code == 200, r.text)
    await a.post(f'/api/institutes/{iid}/delete', json={'confirm_name': 'Alpha Academy'})
    r = await own.post(f'/api/admin/institutes/{iid}/restore'); check('Super Admin restores a deleted one', r.status_code == 200 and (await a.get('/api/institutes/' + iid)).status_code == 200, r.text)
    # ---- nothing of JeeLive touched
    after = set(await H.TDB.list_collection_names()); extra = after - before
    allowed = {'tejas_inst_institutes', 'tejas_inst_members', 'tejas_site_flags', 'tejas_audit_logs', 'tejas_audit', 'tejas_users', 'tejas_phone_profiles',
               'tejas_sessions', 'tejas_auth_sessions', 'tejas_login_attempts', 'tejas_phone_attempts', 'tejas_rate_limits', 'tejas_presence'}
    print('new collections:', sorted(extra))
    inst_writes = {x for x in extra if x.startswith('tejas_inst_')}
    check('institute data only in tejas_inst_* collections', inst_writes <= {'tejas_inst_institutes', 'tejas_inst_members'}, inst_writes)
    check('no JeeLive content collection written', not {x for x in extra if any(k in x for k in ('question', 'sets', 'attempt', 'card', 'rank', 'book'))}, extra)
    # ---- switch back Off hides everything again
    await mode(own, 'off')
    check('off again: mine 404', (await a.get('/api/institutes/mine')).status_code == 404)
    check('off again: one 404', (await a.get('/api/institutes/' + iid)).status_code == 404)
    check('off again: state closed', body(await anon.get('/api/institutes/state'))['open'] is False)
    check('off again: Super Admin still lists', body(await own.get('/api/admin/institutes'))['total'] == 5)
    del allowed


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:  # only this run's disposable test database
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
