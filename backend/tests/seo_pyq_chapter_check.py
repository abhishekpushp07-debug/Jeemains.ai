"""TEST-ONLY check (7 Dec 2026), SEO Phase 1 pocket 7: chapter-wise PYQ pages. Fixture tests/seo_pyq_bridge.py: Maths 'TEST Chapter A'
has 4 public questions (q1 q2 q3 q21: its page), 'TEST Chapter B' 2 (no page), the 2026 paper is read and tagged in full but held, so it is
the one paper counted for "how often" (Chapter A 5 of its 25 Maths questions = 20%, 'TEST Mathematics Other' 20 = 80%).
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/seo_pyq_chapter_check.py http://127.0.0.1:8792 /root/p2/rffe/build"""
import asyncio
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

from playwright.async_api import async_playwright

BASE, BUILD = sys.argv[1].rstrip('/'), Path(sys.argv[2])
SUBJ, CH = '/jee-main/pyq/mathematics', '/jee-main/pyq/mathematics/test-chapter-a'
R = []


def check(name, ok, detail=''):
    R.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


def get(path):
    try:
        r = urllib.request.urlopen(BASE + path, timeout=30)
        return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, ''


st, raw = get('/api/public/pyq/subject/mathematics')
s = json.loads(raw)['data'] if st == 200 else {}
ch = {c['name']: c for c in s.get('chapters', [])}
check('API subject: 200, one paper counted (2026, read and tagged in full)', st == 200 and s.get('papers_counted') == 1, (st, s.get('papers_counted')))
check('API subject: Chapter A has its page, 4 public, 5.0 per paper, 20%', ch.get('TEST Chapter A', {}).get('slug') == 'test-chapter-a'
      and ch['TEST Chapter A']['count'] == 4 and ch['TEST Chapter A']['weight'] == {'questions': 5, 'per_paper': 5.0, 'share': 20}, ch.get('TEST Chapter A'))
check('API subject: a chapter only in the counted paper is listed without a page (20 per paper, 80%)', ch.get('TEST Mathematics Other', {}).get('slug') is None
      and ch['TEST Mathematics Other']['weight']['share'] == 80 and ch['TEST Mathematics Other']['count'] == 0, ch.get('TEST Mathematics Other'))
check('API subject: Chapter B (2 public) has no page', ch.get('TEST Chapter B', {}).get('slug') is None and ch['TEST Chapter B']['count'] == 2, ch.get('TEST Chapter B'))
check('API subject: most frequent first', [c['name'] for c in s.get('chapters', [])][:2] == ['TEST Mathematics Other', 'TEST Chapter A'], [c['name'] for c in s.get('chapters', [])])
check('API subject: no question lists in the subject reply', all('questions' not in c for c in s.get('chapters', [])))
st, raw = get('/api/public/pyq/subject/mathematics/test-chapter-a')
c = next((x for x in json.loads(raw)['data']['chapters'] if x.get('questions')), {}) if st == 200 else {}
check('API chapter: 200 with its 4 questions in order', st == 200 and [q['n'] for q in c.get('questions', [])] == [1, 2, 3, 21], (st, c.get('questions')))
check('API chapter: no ids, answers or held reads leak', 'qid' not in raw and '_set' not in raw and 'TEST held 2026' not in raw and 'answer' not in raw, raw[:200])
for path, want in [('/api/public/pyq/subject/physics', 404), ('/api/public/pyq/subject/mathematics/test-chapter-b', 404),
                   ('/api/public/pyq/subject/mathematics/nothing-here', 404), ('/api/public/pyq/subject/biology', 422),
                   ('/api/public/pyq/subject/mathematics/Bad_Slug', 422)]:
    check(f'API {path} -> {want}', get(path)[0] == want, get(path)[0])

page = lambda p: (BUILD / (p.strip('/') + '.html')).read_text()
sp, cp = page(SUBJ), page(CH)
check('built subject page: H1, the chapter table with "per paper" and share, the counting note', 'JEE Main Mathematics PYQ, chapter-wise, with solutions</h1>' in sp
      and '<td>5.0</td><td>20%</td>' in sp and 'Counted from 1 JEE Main paper whose every question is read and tagged.' in sp)
check('built subject page: only Chapter A is a link', sp.count('href="/jee-main/pyq/mathematics/') == 1 + sp.count('"url":"https://jeelive.ai/jee-main/pyq/mathematics/') * 0
      and 'href="/jee-main/pyq/mathematics/test-chapter-a"' in sp and 'test-chapter-b' not in sp)
check('built chapter page: H1, its 4 questions linked, the year row 2026 1 paper 5 questions 5.0', 'TEST Chapter A: JEE Main PYQ with solutions</h1>' in cp
      and all(f'href="/jee-main/pyq/2025-jan-22-shift-1/q{n}"' in cp for n in (1, 2, 3, 21)) and '<td>2026</td><td>1</td><td>5</td><td>5.0</td>' in cp
      and '20% of the Mathematics questions in these papers.' in cp)
check('built chapter page: canonical, title and ItemList', f'<link rel="canonical" href="https://jeelive.ai{CH}"' in cp
      and '<title>TEST Chapter A JEE Main PYQ with Solutions (Mathematics) | NeetLive.ai</title>' in cp and '"@type":"ItemList"' in cp.replace(' ', ''))
check('no physics / chemistry / Chapter B pages built', not (BUILD / 'jee-main/pyq/physics.html').exists() and not (BUILD / 'jee-main/pyq/mathematics/test-chapter-b.html').exists())
q1, q4 = page('/jee-main/pyq/2025-jan-22-shift-1/q1'), page('/jee-main/pyq/2025-jan-22-shift-1/q4')
check('q1 links its chapter page (meta + Keep practising) and the subject page', q1.count(f'href="{CH}"') == 2 and f'href="{SUBJ}"' in q1)
check('q4 (Chapter B, no page) has no chapter link', 'href="/jee-main/pyq/mathematics' not in q4)
pp = page('/jee-main/pyq/2025-jan-22-shift-1')
check('paper page links Mathematics chapter-wise', f'href="{SUBJ}"' in pp)
sm = (BUILD / 'sitemap.xml').read_text()
check('sitemap lists the subject and chapter pages', f'https://jeelive.ai{SUBJ}</loc>' in sm and f'https://jeelive.ai{CH}</loc>' in sm)
check('built pages: maths drawn, no raw $', '$' not in cp.split('<div id="root">')[0].split('<body')[1].replace('$&', ''))


async def browser():
    async with async_playwright() as pw:
        for kind, launch, kw in [('chrome1440', pw.chromium, {'viewport': {'width': 1440, 'height': 900}}),
                                 ('iphone390', pw.webkit, {'viewport': {'width': 390, 'height': 844}, 'is_mobile': True, 'has_touch': True,
                                  'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'})]:
            br = await launch.launch()
            pg = await (await br.new_context(**kw)).new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(BASE + SUBJ, wait_until='domcontentloaded')
            await pg.get_by_test_id('pyq-subject-page').wait_for(timeout=30000)
            check(f'{kind}: the app draws the subject page, title follows', 'Mathematics PYQ Chapter-wise' in await pg.title())
            await pg.locator(f'[data-testid=pyq-subject-page] a[href="{CH}"]').first.click()
            await pg.get_by_test_id('pyq-chapter-page').wait_for(timeout=30000)
            canon = await pg.evaluate("() => document.querySelector('link[rel=canonical]').href")
            check(f'{kind}: in-app move to the chapter page, canonical follows', pg.url.endswith(CH) and canon.endswith(CH), (pg.url, canon))
            if kind == 'iphone390':
                sw = await pg.evaluate('() => document.documentElement.scrollWidth - window.innerWidth')
                check(f'{kind}: no sideways scroll on the chapter page', sw <= 1, sw)
                await pg.screenshot(path='/root/p2/chapter_iphone390.png', full_page=False)
            await pg.locator('[data-testid=pyq-chapter-page] a[href="/jee-main/pyq/2025-jan-22-shift-1/q21"]').click()
            await pg.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
            check(f'{kind}: from the chapter list to the question', pg.url.endswith('/q21'))
            await pg.goto(BASE + '/jee-main/pyq/physics', wait_until='domcontentloaded')
            await pg.get_by_test_id('pyq-missing').wait_for(timeout=30000)
            check(f'{kind}: a subject with no chapter page shows "not here" (noindex)', 'noindex' in (await pg.evaluate("() => (document.querySelector('meta[name=robots]') || {}).content || ''")))
            check(f'{kind}: no page errors', not errs, errs)
            await br.close()

asyncio.run(browser())
print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}', flush=True)
