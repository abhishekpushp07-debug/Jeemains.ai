"""TEST-ONLY guard (Phase 107 P0): boots the REAL app (uvicorn + server:app, real lifespan) on a disposable tejas_isolated_* DB and proves the
effective value of every site flag in that process — never by setting a flag in the test. NeetLive profile = the real assets/exams/site.json;
JeeLive profile = exam_site.JEELIVE defaults. End to end over HTTP on the NeetLive server:
- owner_sync (Phase 106): a restart with a new ADMIN_PASSWORD makes the old password fail and the new one work;
- content_check (Phase 102): a broken NEET UG paper is refused by bulk-publish, and an edited-broken paper is refused Off → Live.
ADMIN_* here are random TEST values in the child's environment only (never printed, never written). Run: cd /app/backend && python tests/site_flags_real_iso107.py"""
import asyncio, json, os, secrets, socket, subprocess, sys, tempfile, time, uuid
from pathlib import Path

import httpx
from dotenv import dotenv_values
from motor.motor_asyncio import AsyncIOMotorClient

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from tejas import exam_site as ES  # noqa: E402

RESULTS = []
ENV = {**{k: v for k, v in dotenv_values(os.environ.get('FLAGS_DOTENV') or BACKEND / '.env').items() if v is not None}, **{k: v for k, v in os.environ.items() if k in ('PATH', 'HOME', 'LANG')}}
DB_NAME = 'tejas_isolated_flags107_' + uuid.uuid4().hex[:8]
LAUNCH = r'''
import asyncio, json, os, sys
sys.path.insert(0, os.getcwd())
import uvicorn
from tejas import exam_site as ES
if os.environ['FLAG_PROFILE'] == 'jee':
    ES.SITE.clear(); ES.SITE.update(ES.JEELIVE)
import server
async def main():
    s = uvicorn.Server(uvicorn.Config(server.app, host='127.0.0.1', port=int(os.environ['FLAG_PORT']), log_level='warning', lifespan='on'))
    t = asyncio.create_task(s.serve())
    while not s.started:
        await asyncio.sleep(0.1)
    from tejas.exam_site import SITE   # the dict every module reads, inside the running server
    open(os.environ['FLAG_DUMP'], 'w').write(json.dumps(SITE, default=str))
    await t
asyncio.run(main())
'''


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok), detail)); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {str(detail)[:300]}'), flush=True)


def port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0)); return s.getsockname()[1]


def boot(profile, email, pw):
    p, dump = port(), tempfile.mktemp(suffix='.json')
    env = {**ENV, 'DB_NAME': DB_NAME, 'ADMIN_EMAIL': email, 'ADMIN_PASSWORD': pw, 'FLAG_PROFILE': profile, 'FLAG_PORT': str(p), 'FLAG_DUMP': dump}
    proc = subprocess.Popen([sys.executable, '-c', LAUNCH], cwd=str(BACKEND), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for _ in range(300):
        if os.path.exists(dump) and os.path.getsize(dump):
            break
        if proc.poll() is not None:
            raise RuntimeError('server exited: ' + proc.stderr.read().decode()[-400:])
        time.sleep(0.2)
    site = json.loads(Path(dump).read_text()); os.unlink(dump)
    return proc, f'http://127.0.0.1:{p}', site


def stop(proc):
    proc.terminate()
    try:
        proc.wait(15)
    except subprocess.TimeoutExpired:
        proc.kill()


SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']


def qs(tag):
    return [{'id': f'{tag}-q{n + 1}', 'number': n + 1, 'type': 'mcq', 'subject': SUBJ[n // 45], 'section': SUBJ[n // 45],
             'options': {L: f'TEST {tag} option {L} {n + 1}' for L in 'ABCD'}, 'answer': 'ABCD'[n % 4], 'text': f'TEST {tag} {SUBJ[n // 45]} question {n + 1}',
             'solution': 'TEST solution', 'approved': True} for n in range(180)]


async def login(base, email, pw):
    async with httpx.AsyncClient(base_url=base, timeout=60) as c:
        r = await c.post('/api/auth/login', json={'email': email, 'password': pw})
        return r.status_code, dict(c.cookies)


async def main():
    db = AsyncIOMotorClient(ENV['MONGO_URL'])[DB_NAME]
    assert DB_NAME.startswith('tejas_isolated_') and DB_NAME != ENV.get('DB_NAME')
    file = json.loads(Path(ES.FILE).read_text())
    email, p1, p2 = f'qa107-own-{uuid.uuid4().hex[:6]}@example.com', 'Qa107-' + secrets.token_urlsafe(12), 'Qa107-' + secrets.token_urlsafe(12)
    try:
        # NeetLive: every key in site.json is effective in the real server
        proc, base, site = boot('neet', email, p1)
        lost = {k: (file[k], site.get(k)) for k in file if site.get(k) != file[k]}
        check(f'NeetLive real server: all {len(file)} site.json keys are effective (none dropped by the loader)', not lost, lost)
        for k in ('owner_sync', 'app_keys', 'content_check', 'read_wait', 'live_day', 'board_live', 'grade_sweep', 'same_origin_writes', 'split_pack', 'batch_save', 'rank_neet', 'app_chapters', 'launch_switches'):
            check(f'NeetLive real server: {k} = {file.get(k)!r}', site.get(k) == file.get(k), site.get(k))
        s1, _ = await login(base, email, p1)
        check('NeetLive real server: the owner signs in with the first ADMIN_PASSWORD', s1 == 200, s1)
        stop(proc)
        # restart with a new password: owner_sync really runs at start
        proc, base, _ = boot('neet', email, p2)
        o1, _ = await login(base, email, p1); o2, ck = await login(base, email, p2)
        check('Phase 106 end to end: after a restart with a new ADMIN_PASSWORD the old one is refused (401) and the new one works', o1 == 401 and o2 == 200, (o1, o2))
        if o2 != 200:   # (only on a tree without the sync: sign in with whichever password still works, to test content_check on its own)
            ck = (await login(base, email, p1))[1]
        # Phase 102 end to end: a broken NEET UG paper is refused by bulk-publish
        bad = qs('b107'); bad[49]['options'].pop('D')
        sid = 'TEST-flags107-' + uuid.uuid4().hex[:6]
        await db.tejas_sets.insert_one({'id': sid, 'status': 'draft', 'audience': 'all', 'title': 'TEST NEET Check 107', 'version': 0, 'revision': 1, 'exam': 'NEET UG',
                                        'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock', 'questions': bad, 'rules': {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0},
                                        'source': 'TEST', 'created_at': 0})
        async with httpx.AsyncClient(base_url=base, timeout=60, cookies=ck) as own:
            r = await own.post('/api/admin/content-check/bulk-publish', json={'items': [sid]})
            body = r.json().get('data') or {}
            after = await db.tejas_sets.find_one({'id': sid}, {'_id': 0, 'status': 1, 'live_enabled': 1})
            check('Phase 102 end to end: bulk-publish refuses the broken paper with its reason; it stays a draft', r.status_code == 200 and any(b['id'] == sid for b in body.get('blocked', []))
                  and after['status'] == 'draft', (r.status_code, str(body)[:200], after))
            # Off → Live re-check: a paper that passed once (digest), then edited into broken, is refused
            sid2 = 'TEST-flags107-off-' + uuid.uuid4().hex[:6]
            await db.tejas_sets.insert_one({'id': sid2, 'status': 'published', 'owner_unlive': True, 'audience': 'all', 'title': 'TEST NEET Off 107', 'version': 1, 'revision': 1,
                                            'exam': 'NEET UG', 'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock', 'questions': bad,
                                            'rules': {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0}, 'source': 'TEST', 'created_at': 0, 'content_check_digest': 'TEST-old-digest'})
            r = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': sid2}], 'to': 'live'})
            d = r.json().get('data') or {}
            a2 = await db.tejas_sets.find_one({'id': sid2}, {'_id': 0, 'owner_unlive': 1})
            check('Phase 102 Z1 end to end: edited-broken paper refused Off → Live, stays Off', r.status_code == 200 and d.get('done') == 0 and a2.get('owner_unlive') is True, (r.status_code, str(d)[:200]))
        stop(proc)
        # JeeLive: the same keys are off / default
        proc, base, site = boot('jee', email, p2)
        wrong = {k: site.get(k) for k in file if k in ES.JEELIVE and site.get(k) != ES.JEELIVE[k]}
        check('JeeLive real server: every flag is the JeeLive default', not wrong, wrong)
        check('JeeLive real server: owner_sync / app_keys / content_check / rank_neet / app_chapters are off', not site.get('owner_sync') and not site.get('app_keys') and not site.get('content_check') and not site.get('rank_neet') and not site.get('app_chapters') and not site.get('launch_switches'))
        stop(proc)
    finally:
        await db.client.drop_database(DB_NAME)
        print('dropped', DB_NAME, flush=True)
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(main())
