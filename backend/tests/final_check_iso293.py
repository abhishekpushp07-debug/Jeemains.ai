"""TEST-ONLY iteration 293 (Phase 3, charan 12, pocket 1): Super Admin "Final check" (GET /api/admin/final-check). Owner only, read only,
14 steps in the owner's order (NeetLive Phase 9 added the cron step), never a secret value, numbers taken from the same places as the Matched and Level aur Tags pages.
Throw-away isolated DB (dropped at the end); storage mocked; no AI call. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/final_check_iso293.py
"""
import asyncio
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, RESULTS, check, client, staff, student  # noqa: E402
from tejas import structure, test_accounts  # noqa: E402

KEYS = ['excel', 'levels', 'gap', 'jod', 'names', 'switch_chapters', 'switch_aits', 'test_account', 'test_paper', 'shift', 'matched', 'cron', 'secrets', 'deploy']
PATH = '/api/admin/final-check'


async def counts():
    return {n: await T[n].count_documents({}) for n in await T.list_collection_names()}


async def main():
    await structure.seed()
    anon, own, kid = client(), await staff('owner'), await student('98123' + str(uuid.uuid4().int)[:5])
    reviewer = await staff('reviewer')
    check('F1 no sign-in -> 401, student -> 403, reviewer -> 403', [(await anon.get(PATH)).status_code, (await kid.get(PATH)).status_code,
                                                                  (await reviewer.get(PATH)).status_code] == [401, 403, 403])
    secret = 'TEST_' + uuid.uuid4().hex
    os.environ['WEBSITE_CEO_TOKEN'] = secret
    os.environ.pop('APP_SERVER_KEY', None)
    await own.get(PATH)   # the pages it reads may write their own one-time markers on a first read
    before = await counts()
    r = await own.get(PATH)
    d = r.json()
    after = await counts()
    by = {s['key']: s for s in d.get('steps', [])}
    check('F2 200: the 14 steps in the owner\'s order', r.status_code == 200 and [s['key'] for s in d['steps']] == KEYS, [s.get('key') for s in d.get('steps', [])])
    check('F3 every step: title, state, line', all(s['title'] and s['state'] in ('done', 'todo', 'info', 'wait') and s['line'] for s in d['steps']), d['steps'][:2])
    check('F4 read only: no collection grows or shrinks on a read', before == after, {k: (before.get(k), after.get(k)) for k in set(before) | set(after) if before.get(k) != after.get(k)})
    check('F5 a secret is never shown, only set / nahi', secret not in r.text and 'CEO signups export: set' in by['secrets']['line']
          and 'App server ki gupt pehchaan: nahi' in by['secrets']['line'] and by['secrets']['state'] == 'todo', by['secrets'])
    check('F6 empty preview: Excel todo with 0 / 3,750, levels wait for the Excel', by['excel']['state'] == 'todo' and '0 / 3,750' in by['excel']['line']
          and by['levels']['state'] == 'todo', (by['excel'], by['levels']))
    check('F7 deploy is the owner\'s word, never "done"; support\'s written confirmation named', by['deploy']['state'] == 'wait' and 'support' in by['deploy']['line'], by['deploy'])
    check('F8 the "asli Excel par nahi dekha gaya" line rides on the answer', 'nahi dekha gaya' in d.get('note', ''), d.get('note'))
    check('F9 counted steps exclude info/wait; done is a number', d['total'] == sum(1 for s in d['steps'] if s['state'] in ('done', 'todo')) and d['done'] <= d['total'], (d['done'], d['total']))
    check('F10 links point to Super Admin pages', all((s['go'] or '/super-admin').startswith('/super-admin') for s in d['steps']))
    pid = (await T.tejas_phone_profiles.find_one({}, {'id': 1}, sort=[('created_at', -1)]))['id']
    await T.tejas_phone_profiles.update_one({'id': pid}, {'$set': {'test_account': True}})
    test_accounts.forget()
    await T.tejas_attempts.insert_one({'id': 'TEST_FC_A1', 'user_id': pid, 'set_id': 'TEST_X', 'status': 'completed', 'mode': 'practice', 'submitted_at': time.time()})
    by = {s['key']: s for s in (await own.get(PATH)).json()['steps']}
    check('F11 a marked TEST account and its finished paper turn those steps done', by['test_account']['state'] == 'done' and by['test_paper']['state'] == 'done'
          and 'Test account: 1' in by['test_account']['line'], (by['test_account'], by['test_paper']))
    os.environ['APP_SERVER_KEY'] = 'x' * 23
    by = {s['key']: s for s in (await own.get(PATH)).json()['steps']}
    check('F12 a 23-character secret counts as not set', 'App server ki gupt pehchaan: nahi' in by['secrets']['line'], by['secrets'])
    os.environ['APP_SERVER_KEY'] = 'y' * 24
    os.environ['CEO_DASHBOARD_KEY'] = 'z' * 30
    by = {s['key']: s for s in (await own.get(PATH)).json()['steps']}
    check('F13 all three secrets set -> secrets done', by['secrets']['state'] == 'done', by['secrets'])
    check('F14 no write door', (await own.post(PATH, json={})).status_code in (404, 405))
    for k in ('WEBSITE_CEO_TOKEN', 'APP_SERVER_KEY', 'CEO_DASHBOARD_KEY'):
        os.environ.pop(k, None)
    check('Z. no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
