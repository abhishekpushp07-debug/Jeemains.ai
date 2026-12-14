"""TEST-ONLY check (7 Dec 2026), SEO Phase 1 pocket 6b: the JEELIVE students line on PYQ question pages. Needs tests/seo_pyq_bridge.py
(its TEST attempts: q1 32% of 31, q2 29 answers so no line, q21 50% of 30) behind /root/p2/pyq_static.py and a build made against it.
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/seo_pyq_stats_check.py http://127.0.0.1:8792 /root/p2/rffe/build"""
import asyncio
import json
import sys
import urllib.request
from pathlib import Path

from playwright.async_api import async_playwright

BASE, BUILD = sys.argv[1].rstrip('/'), Path(sys.argv[2])
SLUG = '2025-jan-22-shift-1'
R = []


def check(name, ok, detail=''):
    R.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


def line(st):
    return f"On JEELIVE, <b>{st['right']}%</b> of {st['answered']} students got this right in their first attempt at this paper."


raw = urllib.request.urlopen(f'{BASE}/api/public/pyq/{SLUG}', timeout=30).read().decode()
paper = json.loads(raw)['data']
qs = {q['n']: q for q in paper['questions']}
check('API: q1 counts only first completed attempts of real students (10 of 31 -> 32%)', qs[1].get('students') == {'answered': 31, 'right': 32}, qs[1].get('students'))
check('API: q2 answered by 29 (below 30) carries no students line', 'students' not in qs[2], qs[2].get('students'))
check('API: numerical q21 15 of 30 -> 50%', qs[21].get('students') == {'answered': 30, 'right': 50}, qs[21].get('students'))
check('API: questions nobody answered carry no line', all('students' not in qs[n] for n in (3, 4, 5, 6)), [qs[n].get('students') for n in (3, 4, 5, 6)])
check('API: no student id, name or phone in the public reply', 'qa-seo-' not in raw and 'TEST_seo' not in raw and '+9190000' not in raw)
full = urllib.request.urlopen(f'{BASE}/api/public/pyq?full=1', timeout=30).read().decode()
check('build list (full=1) carries the same counts', json.dumps({'answered': 31, 'right': 32}).replace(' ', '') in full.replace(' ', ''), full[:200])

page = lambda n: (BUILD / 'jee-main' / 'pyq' / SLUG / f'q{n}.html').read_text()
check('built q1 shows the line before any script', line(qs[1]['students']) in page(1) and 'data-testid="pyq-stats"' in page(1))
check('built q21 shows its line', line(qs[21]['students']) in page(21))
check('built q2 has no line', 'pyq-stats' not in page(2))
check('the line sits above the options (a student sees it before trying)', page(1).index('pyq-stats') < page(1).index('pyq-opt'))


async def browser():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        pg = await (await br.new_context(viewport={'width': 1440, 'height': 900})).new_page()
        await pg.goto(f'{BASE}/jee-main/pyq/{SLUG}/q1', wait_until='domcontentloaded')
        await pg.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
        t = (await pg.locator('[data-testid=pyq-question-page] [data-testid=pyq-stats]').inner_text()).strip()
        check("the app's copy of q1 shows the same line", t == 'On JEELIVE, 32% of 31 students got this right in their first attempt at this paper.', t)
        await pg.goto(f'{BASE}/jee-main/pyq/{SLUG}/q2', wait_until='domcontentloaded')
        await pg.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
        check("the app's copy of q2 has no line", await pg.locator('[data-testid=pyq-stats]').count() == 0)
        await br.close()

asyncio.run(browser())
print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}', flush=True)
