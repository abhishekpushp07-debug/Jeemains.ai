"""TEST-ONLY T1 (iteration 292): Misfire 'intezaar' line on the c11 bridge. Inserts ONE queued attempt into the bridge's throw-away
tejas_isolated_* DB for the bridge student, checks the line on /misfire, marks it failed (line must go), then deletes that one attempt by id.
Run: BRIDGE_OUT=/root/p2/uibridge291 BRIDGE_PORT=8801 BRIDGE_DB=tejas_isolated_... python -u tests/t1_ui_misfire_wait292.py
"""
import asyncio, base64, json, os, sys, time
sys.path.insert(0, '/app/backend/tests')
from dotenv import dotenv_values  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, B  # noqa: E402

DBN = os.environ['BRIDGE_DB']
assert DBN.startswith('tejas_isolated_')
AID = 'TEST_T1_QUEUED_292'


def sub(tok):
    p = tok.split('.')[1]
    return json.loads(base64.urlsafe_b64decode(p + '=' * (-len(p) % 4)))['sub']


async def main():
    db = AsyncIOMotorClient(dotenv_values('/app/backend/.env')['MONGO_URL'])[DBN]
    uid = sub(B['student']['access_token'])
    await db.tejas_attempts.insert_one({'id': AID, 'user_id': uid, 'set_id': 'TEST_P2', 'title': 'TEST queued', 'status': 'completed', 'mode': 'practice',
                                        'test_kind': 'matched', 'grading_status': 'queued', 'submitted_at': time.time(), 'rules': {}})
    try:
        async with async_playwright() as pw:
            br, page, bad, logs = await open_as(pw, 'student', 'mob')
            await page.goto(BASE + '/misfire')
            w = page.get_by_test_id('misfire-waiting')
            await w.wait_for(timeout=20000)
            t = await w.inner_text()
            print(('PASS' if 'jud rahe hain (intezaar mein)' in t and '1 paper' in t else 'FAIL') + ' waiting line text :: ' + t)
            await db.tejas_attempts.update_one({'id': AID}, {'$set': {'grading_status': 'failed'}})
            await page.reload()
            await page.get_by_test_id('misfire-list').wait_for(timeout=20000)
            await page.wait_for_timeout(1500)
            n = await page.get_by_test_id('misfire-waiting').count()
            print(('PASS' if n == 0 else 'FAIL') + f' failed grading -> no waiting line ({n})')
            await page.screenshot(path='/root/p2/uibridge291/t1_misfire_mob.png', quality=40, type='jpeg')
            await br.close()
    finally:
        await db.tejas_attempts.delete_one({'id': AID})

asyncio.run(main())
