"""TEST-ONLY pocket 1D.2 (4 Dec): the High Chance AI page count changes over at Indian midnight, like the Solution owner page. On the
changeover day the old UTC day's count carries over (no double allowance); every later Indian day starts at 0; the owner's limit stays.
A fixed clock in place of the real one. Isolated test DB (kept). Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_day1d2.py
"""
import asyncio
import sys
import time
from datetime import datetime as real_dt, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, RESULTS, check  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import hc_switch  # noqa: E402

DB = H.TDB
IST = timezone(timedelta(hours=5, minutes=30))
NOW = [None]


class Clock(real_dt):
    @classmethod
    def now(cls, tz=None):
        return NOW[0].astimezone(tz) if tz else NOW[0]


def at(day, hh, mm):
    NOW[0] = real_dt(2026, 12, day, hh, mm, tzinfo=IST)


async def row(day):
    return await DB.tejas_hc_ai_daily.find_one({'_id': f'2026-12-{day:02d}'}) or {}


async def main():
    R.datetime = Clock
    at(5, 2, 0)   # 2:00 AM India = 20:30 UTC on the 4th
    await DB.tejas_hc_ai_daily.insert_one({'_id': '2026-12-04', 'pages': 100})   # what the old UTC day had used
    check('2 AM India on the changeover: the day is the Indian date', R.today() == '2026-12-05')
    check('... a page is taken', await R.take_page(600) is True)
    r = await row(5)
    check('... the old UTC day\'s 100 pages carry over (no double allowance)', r.get('pages') == 101 and r.get('tz') == 'IST', r)
    check('... the old row is left as it was', (await row(4)).get('pages') == 100 and 'tz' not in await row(4))
    check('the owner page shows today\'s Indian count', (await hc_switch.ai_pages_view())['today'] == 101)

    at(5, 10, 0)
    await R.take_page(600)
    check('10 AM the same Indian day: the same row goes on', (await row(5)).get('pages') == 102)

    at(6, 0, 10)   # 00:10 India on the 6th = 18:40 UTC on the 5th
    check('Indian midnight passed: a new day', R.today() == '2026-12-06' and await R.take_page(600) is True)
    check('... it starts at 0 (yesterday\'s Indian row is never carried again)', (await row(6)).get('pages') == 1 and (await row(5)).get('pages') == 102)

    at(7, 15, 0)   # a changeover in the day time: the old UTC row has the same date
    await DB.tejas_hc_ai_daily.insert_one({'_id': '2026-12-07', 'pages': 50})
    check('changeover in the day time: the same-date UTC row is taken over and goes on', await R.take_page(600) is True
          and (await row(7)).get('pages') == 51 and (await row(7)).get('tz') == 'IST')

    check('the owner\'s limit still holds (52: one more, then no more today)', await R.take_page(52) is True and await R.take_page(52) is False
          and (await row(7)).get('pages') == 52)
    await R.give_page()
    check('an AI outage gives the page back to today', (await row(7)).get('pages') == 51)
    results = await asyncio.gather(*[R.take_page(600) for _ in range(10)])
    check('ten pages at once: each counted once', all(results) and (await row(7)).get('pages') == 61)
    at(8, 1, 0)
    await asyncio.gather(*[R.take_page(600) for _ in range(5)])
    check('the first pages of a new day at once: one row, all counted', (await row(8)).get('pages') == 5)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        R.datetime = real_dt
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} hc_day1d2 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
