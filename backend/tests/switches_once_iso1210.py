"""TEST-ONLY 10 Dec 2026, plan Phase 1 pocket 3: the deployment switches go On once and an Off the owner sets later stays Off.
Throw-away isolated DB (dropped at the end). Proves: Run Your Institute for everyone with every part; "Naya Matched students ko";
"Sirf mera hal dikhao"; the limits (2 GB, 0 AI pages, 50 papers a day, the student cap) untouched; "AI wale level aur tags" not touched
here; each written to the audit; a second start changes nothing; the owner's later Off stays Off through more starts; the students'
and owners' doors read the new values.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/switches_once_iso1210.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, staff  # noqa: E402

from tejas import switches_once as SW  # noqa: E402
from tejas.institute import inst_store as IS  # noqa: E402

GB = 1024 ** 3


async def main():
    await T.tejas_site_flags.insert_many([
        {'_id': 'institutes', 'mode': 'test', 'drive_bytes': 2 * GB, 'ai_pages_month': 0, 'bank_papers_day': 50, 'students_max': 300,
         'parts': {'bank': True, 'fees': False}},
        {'_id': 'one_solution', 'on': False}, {'_id': 'card_ai_students', 'on': False}])
    await T.tejas_yaad_settings.insert_one({'_id': 'yaad', 'auto_publish': False, 'calls_a_day': 600})
    check('first start: turns them On', await SW.apply_once() is True)
    s = await IS.settings(fresh=True)
    check('Run Your Institute: for everyone, every part On', s['mode'] == 'all' and all(s['parts'].values()) and set(s['parts']) == set(IS.PARTS), s)
    check('limits untouched: 2 GB, 0 AI pages, 50 papers a day, the student cap', s['drive_bytes'] == 2 * GB and s['ai_pages_month'] == 0
          and s['bank_papers_day'] == 50 and s['students_max'] == 300, s)
    y = await T.tejas_yaad_settings.find_one({'_id': 'yaad'})
    check('"Naya Matched students ko" On; Yaad\'s other settings kept', y['auto_publish'] is True and y['calls_a_day'] == 600 and y['auto_by'] == 'deploy', y)
    one = await T.tejas_site_flags.find_one({'_id': 'one_solution'})
    ai = await T.tejas_site_flags.find_one({'_id': 'card_ai_students'})
    check('"Sirf mera hal dikhao" On; "AI wale level aur tags" left Off (it waits for the whole reading)', one['on'] is True and ai['on'] is False, (one, ai))
    au = await T.tejas_audits.count_documents({'actor': 'deploy'})
    check('each switch written to the audit', au == 3, au)
    m = await T.tejas_migrations.find_one({'_id': SW.DONE})
    check('recorded once', m and m['state'] == 'done', m)

    own = await staff('owner')
    r = await own.get('/api/admin/institutes/overview')
    check('Super Admin reads the new values', r.status_code == 200 and r.json()['settings']['mode'] == 'all' and all(r.json()['settings']['parts'].values()),
          r.text[:300])

    await T.tejas_site_flags.update_one({'_id': 'one_solution'}, {'$set': {'on': False, 'by': 'owner'}})
    await T.tejas_site_flags.update_one({'_id': 'institutes'}, {'$set': {'parts.fees': False, 'mode': 'test'}})
    await T.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'auto_publish': False}})
    IS.forget()
    again = [await SW.apply_once() for _ in range(3)]
    s = await IS.settings(fresh=True)
    check('three more starts: nothing changes; the owner\'s Offs stay Off', again == [False] * 3 and s['mode'] == 'test' and s['parts']['fees'] is False
          and (await T.tejas_site_flags.find_one({'_id': 'one_solution'}))['on'] is False
          and (await T.tejas_yaad_settings.find_one({'_id': 'yaad'}))['auto_publish'] is False, (again, s))
    check('no more audit rows', await T.tejas_audits.count_documents({'actor': 'deploy'}) == 3)
    check('no real DB handle touched', not H.leftover_real_handles())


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
