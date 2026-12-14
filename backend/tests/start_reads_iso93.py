"""TEST-ONLY Phase 93 pocket H: the DB reads of one WARM start (the paper already opened by others), listed by collection. Isolated NEET DB.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/start_reads_iso93.py [--lite]"""
import asyncio, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, client  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import paper, RULES  # noqa: E402
from tejas import structure, exam_site  # noqa: E402
from datetime import datetime, timezone  # noqa: E402

PK = {'X-NL-Pack': '1'} if '--lite' in sys.argv else {}


async def one(sid, profile=False):
    c = client()
    await c.post('/api/auth/phone/signup', json={'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    await c.post(f'/api/sets/{sid}/preflight', json={})
    t0 = datetime.now(timezone.utc)
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'h93-' + uuid.uuid4().hex[:10], 'device_checked': True}, headers=PK)
    t1 = datetime.now(timezone.utc)
    assert r.status_code == 200, r.text
    return t0, t1, len(r.content)


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    exam_site.SITE['split_pack'] = True
    await mkstaff('owner', 'own93h')
    sid = await mkset('P93 H mock', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                      rules=dict(RULES), live_enabled=True, catalog_order=1)
    for _ in range(3):
        await one(sid)   # warm: the paper, the pack, the caches
    db = H.TDB
    await db.command('profile', 0); await db.drop_collection('system.profile')
    await db.create_collection('system.profile', capped=True, size=64 * 1024 * 1024)
    await db.command('profile', 2)
    rows = []
    for _ in range(5):
        t0, t1, n = await one(sid)
        await asyncio.sleep(0.3)
        ops = [d async for d in db.system.profile.find({'ts': {'$gte': t0, '$lte': t1}})]
        reads = [f"{d['ns'].split('.', 1)[1]}:{d['op']}" for d in ops if d['op'] in ('query', 'command') and d.get('command', {}).get('find') or d['op'] == 'query'
                 or (d['op'] == 'command' and any(k in d.get('command', {}) for k in ('aggregate', 'count', 'distinct')))]
        writes = [f"{d['ns'].split('.', 1)[1]}:{d['op']}" for d in ops if d['op'] in ('insert', 'update', 'remove') or (d['op'] == 'command' and 'findAndModify' in d.get('command', {}))]
        rows.append((len(reads), len(writes), n, reads, writes))
    await db.command('profile', 0)
    for r in rows:
        print('WARM START reads', r[0], 'writes', r[1], 'bytes', r[2], '| reads', r[3], '| writes', r[4])
    med = sorted(r[0] for r in rows)[2]
    print('MEDIAN reads', med, 'writes', sorted(r[1] for r in rows)[2])
    ok = med <= 2   # REQ-R: ≤ 2 DB reads per warm start
    print(('PASS' if ok else 'FAIL'), 'R: median warm start reads ≤ 2')
    print(f'TOTAL 1 PASS {int(ok)} FAIL {int(not ok)}')

asyncio.run(main())
