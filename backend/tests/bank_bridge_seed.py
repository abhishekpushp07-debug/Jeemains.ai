"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=bank_bridge_seed): two All India papers in the bridge's disposable DB
(yesterday's: 5 questions, shown to coaching; today's: hidden until its day passes) and Super Admin's "JeeLive's questions" switch On."""
import time
import uuid

from tejas.db import sets
from tejas.institute import inst_store as S


def _day(days):
    return time.strftime('%Y-%m-%d', time.gmtime(time.time() + 19800 + days * 86400))


async def seed(F, H):
    qs = F.paper()
    pick = [qs[0], qs[1], qs[8], qs[10], qs[11]]   # Physics Q1 (B), Q2 (C), Q9 numerical (5); Chemistry Q11 (D), Q12 (A)
    for sid, title, day, rows in (('aits-ui-past', 'TEST AITS Mock 1', _day(-1), pick), ('aits-ui-today', 'TEST AITS Mock 2', _day(0), qs[2:6])):
        await sets.insert_one({'id': sid, 'title': title, 'series_id': 'aits-test', 'series_date': day, 'status': 'published', 'test_kind': 'mock',
                               'exam': 'JEE Main', 'questions': [{**q, 'id': str(uuid.uuid4()), 'approved': True} for q in rows]})
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.bank': True, 'parts.print': True}}, upsert=True)
