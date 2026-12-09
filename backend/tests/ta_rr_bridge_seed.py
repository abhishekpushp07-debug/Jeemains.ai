"""TEST-ONLY seed (testing agent, iteration 349) for tests/institute_bridge.py (BRIDGE_EXTRA=ta_rr_bridge_seed BRIDGE_PHONES=7):
the reports seed, plus "More staff roles" and follow-ups On, a counsellor (phone 6) and a front desk (phone 7). Disposable DB only."""
import reports_bridge_seed as R
from tejas.institute import inst_store as S


async def seed(F, H):
    await R.seed(F, H)
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.roles': True, 'parts.followup': True}}, upsert=True)


async def after(clients, phones, F, H):
    out = await R.after(clients, phones, F, H)
    own, co, fd = clients[0], clients[5], clients[6]
    pe = f"/api/institutes/{out['iid']}/people"
    for c, ph, role, n in ((co, phones[5], 'counsellor', 'TEST Neha Counsellor'), (fd, phones[6], 'front_desk', 'TEST Desk Ravi')):
        await c.put('/api/profile/display-name', json={'name': n})
        R._data(await own.post(pe + '/staff', json={'phone': ph, 'role': role}))
        await c.get('/api/institutes/mine')
    return out
