"""TEST-ONLY iteration 305: raw samples for the app sync pack, made by the website's own code in an isolated test DB (kept, its name written
to /root/p2/kept_test_dbs.txt). One real preview AITS card (a read-only copy exported first to /root/p2/namuna305/real_card.json, Chemistry
M01-Q58 with printed key B, as TEST_C2 Q1) sits on TEST_C2 Q1's card; one published Matched shift points at it. Storage in memory; no AI. Writes /root/p2/namuna305/raw/.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/namuna_tags305.py
"""
import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter_iso275 import seed_aits, seed_rows
from levels_iso271 import FIRST, MOCK, RESULTS, SET, H, analysis, build, check, flip
from tags_made_iso304 import door, high_chance, keep_db

from tejas import matched_rubric as R
from tejas import matched_store as S

RAW = Path('/root/p2/namuna305/raw')
REAL = Path('/root/p2/namuna305/real_card.json')
SHIFT = '2026-01-21-s1'
COPY = ('aits_id', 'brief', 'difficulty', 'family', 'flags', 'paths', 'sources', 'where', 'words')


def save(name, d):
    (RAW / f'{name}.json').write_text(json.dumps(d, indent=2, ensure_ascii=False, default=str))


async def real_card():
    """The real card's words and level on TEST_C2 Q1's card (its TEST record and paper stay), its two real sheet rows alongside."""
    real = json.loads(REAL.read_text())
    key = R.card_key(MOCK, FIRST)
    await S.col('rows').insert_many(real['rows'])
    await S.col('cards').update_one({'_id': key}, {'$set': {**{k: real['card'][k] for k in COPY if k in real['card']}, 'updated_at': int(time.time())},
                                                   '$unset': {'overrides': ''}})
    await S.col('shifts').insert_one({'_id': SHIFT, 'published': True, 'updated_at': int(time.time()), 'mine': [{'card': key, 'n': 12, 'tag': 'Same concept'}]})
    return real['card']['_id']


async def main():
    assert not H.leftover_real_handles()
    RAW.mkdir(parents=True, exist_ok=True)
    x = await build()
    await seed_rows()
    await seed_aits()
    src = await real_card()
    own, riya = x['own'], x['riya']
    for home in ('chapters', 'tags'):
        r = await flip(own, home, True)
        assert r.status_code == 200, r.text[:200]
    await high_chance(x, riya)
    for name, sid in (('door_chapter_test', SET), ('door_student_choice', x['cset']), ('door_misfire_mock', x['mset']), ('door_high_chance', x['hp'])):
        code, d, r = await door(sid)
        check(f'{name}: 200', code == 200, r.text[:200])
        save(name, d)
    r, an = await analysis(riya, x['aid'])
    check('analysis of the chapter test: ready', bool(an), r.text[:200])
    save('analysis_chapter_test', an)
    r, an = await analysis(riya, x['pyq'], ready=False)
    check('analysis of the PYQ paper: 200', bool(an), r.text[:200])
    save('analysis_pyq', an)
    save('about', {'real_card': src, 'on_card': R.card_key(MOCK, FIRST), 'paper': SET, 'shift': SHIFT, 'made_at': int(time.time())})
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
