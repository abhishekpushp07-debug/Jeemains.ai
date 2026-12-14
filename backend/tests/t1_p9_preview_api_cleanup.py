"""TEST-ONLY Phase 9: health, owner openapi counts, then delete only the TEST-t1-* cron receipts this run created (by exact ids). Prints statuses only."""
import asyncio, requests
from motor.motor_asyncio import AsyncIOMotorClient
E = dict(l.split('=', 1) for l in open('/app/backend/.env').read().splitlines() if '=' in l and not l.startswith('#'))
F = dict(l.split('=', 1) for l in open('/app/frontend/.env').read().splitlines() if '=' in l)
g = lambda d, k: d[k].strip().strip('"')
BASE = g(F, 'REACT_APP_BACKEND_URL').rstrip('/')
s = requests.Session()
print('health', s.get(BASE + '/api/health', timeout=20).status_code)
print('openapi signed out', s.get(BASE + '/api/openapi.json', timeout=20).status_code)
r = s.post(BASE + '/api/auth/login', json={'email': g(E, 'ADMIN_EMAIL'), 'password': g(E, 'ADMIN_PASSWORD')}, headers={'Origin': BASE}, timeout=20)
print('login', r.status_code)
o = s.get(BASE + '/api/openapi.json', timeout=30).json()
print('openapi paths', len(o['paths']), 'ops', sum(len([m for m in v if m in ('get', 'post', 'put', 'patch', 'delete')]) for v in o['paths'].values()))


async def clean():
    db = AsyncIOMotorClient(g(E, 'MONGO_URL'))[g(E, 'DB_NAME')]
    ids = [d['_id'] async for d in db.tejas_cron_receipts.find({'_id': {'$regex': r'^(indexnow:)?TEST-t1-'}}, {'_id': 1})]
    r = await db.tejas_cron_receipts.delete_many({'_id': {'$in': ids}}) if ids else None
    print('TEST receipts found', len(ids), 'deleted', r.deleted_count if r else 0)
    names = await db.client.list_database_names()
    print('tejas_isolated_* dbs now', sum(n.startswith('tejas_isolated_') for n in names))
asyncio.run(clean())
