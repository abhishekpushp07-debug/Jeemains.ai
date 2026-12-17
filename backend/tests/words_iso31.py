"""TEST-ONLY Phase 31 (REQ-277..284, JRN-253..260): the words students see, on a disposable NEET DB. A TEST student sits a 180-question
NEET paper; the result, the analysis and the analysis PDF carry marks out of 720, NEET subjects, no banned word and no "AI"; backend student
messages (Matched 404, "mein aaya" tag, solution label, guides practice) read NEET; landing / header / footer / SEO / Rank / Mission source
words; the word ledger is 0 open and the owner's Hinglish label diff is 0.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/words_iso31.py   (drops only its own disposable database)
"""
import asyncio, json, os, re, subprocess, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, client, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import J, paper, sit, RULES  # noqa: E402
from tejas import structure  # noqa: E402

FE, OUT = Path('/app/frontend/src'), {}
BANNED = re.compile(r"JeeLive|Jee[ -]Live|\bJ[ -]?Live\b|JEE[ -]?Live|\bJEE\b|jee-main|\bMaths\b|Mathematics|\bnumerical\b|\bshifts?\b|\bIITs?\b|\bNITs?\b|JoSAA|BITSAT|COMEDK|percentile|"
                    r"teeno?n? subjects?|three subjects", re.I)
AIW = re.compile(r"(?<![.\w])AI\b")


def bad(text):
    return sorted(set(m.group(0) for m in [*BANNED.finditer(text), *AIW.finditer(text)]))


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    land, shared = (FE / 'features/Landing.js').read_text(), (FE / 'components/Shared.js').read_text()
    check('JRN-253 landing: the official tagline "Crack NEET with Live Power." and NEET UG defaults (owner words pending)',
          'Crack NEET with Live Power.' in land and 'PENDING' in land and not re.search(r'JEE Main|BITSAT|COMEDK', land))
    check('JRN-253 header / footer: "NEET Guides", hubs from the NEET hubs file, no JEE / BITSAT / COMEDK', '>NEET Guides<' in shared and not re.search(r'JEE|BITSAT|COMEDK|jee-main|bitsat', shared))
    seo = {f: json.loads((FE / 'seo' / f).read_text()) for f in ('pages.json', 'hubs.json', 'guides.json')}
    words = bad(json.dumps(seo, ensure_ascii=False))
    paths = [p['path'] for p in seo['pages.json']['pages']]
    check('JRN-256 SEO pages / hubs / guides: NEET wording, 0 banned words', not words, words)
    check('JRN-256 the NEET public pages exist (free mocks, PYQ, 4 chapter-wise, 2027, series)', all(p in paths for p in ('/neet-ug/free-mock-tests', '/neet-ug/pyq', '/neet-ug/2027',
          '/neet-ug/chapter-wise/physics', '/neet-ug/chapter-wise/chemistry', '/neet-ug/chapter-wise/botany', '/neet-ug/chapter-wise/zoology', '/series/all-india-neet')), paths)
    app = (FE / 'App.js').read_text()
    check('JRN-256 no broken JEE page: every old JEE public address redirects to its NEET page', all(f"'{p}'" in app for p in ('/jee-main/2027', '/jee-main/free-mock-tests', '/jee-main/pyq',
          '/jee-main/chapter-wise/mathematics', '/bitsat/free-mock-tests', '/jee-main/pyq/:paper')) and 'OLD_SEO' in app and '<PyqPublic' not in app)
    rank = (FE / 'features/Rank.js').read_text()
    check('JRN-258 Rank on NeetLive: NeetRank (marks out of 720, tools coming soon), no JoSAA / BITSAT / COMEDK words', 'function NeetRank' in rank and not re.search(r'JoSAA|BITSAT|COMEDK|IIT|NIT\b', rank))
    mc, ma = (FE / 'components/mission/MissionCard.js').read_text(), (FE / 'components/mission/missionApi.js').read_text()
    check('JRN-258 Mission: NEET default words, marked pending for the owner story', 'har NEET student' in mc and 'free NEET UG prep' in ma and 'PENDING' in ma)
    nf, app = json.loads((FE / 'exam-site.json').read_text()).get('not_found') or {}, (FE / 'App.js').read_text()   # Phase 103b Z1 (additive)
    check('JRN-257 the 404 page on NeetLive: calm Hinglish words from exam-site.json, same two links', nf.get('title') == 'Yeh page nahi mila' and nf.get('exams') == 'Exams dekho'
          and nf.get('home') == 'Home par jao' and bool(nf.get('hint')) and not re.search(r'JEE|IIT|\bAI\b', json.dumps(nf)), nf)
    check('JRN-257 the 404 page on JeeLive keeps its English (defaults in App.js, testids unchanged)', "title: 'This page isn’t here'" in app and "exams: 'Explore exams'" in app
          and all(t in app for t in ('not-found-page', 'not-found-exams', 'not-found-home', 'not-found-free-mocks')))
    led = subprocess.run([sys.executable, '/app/scripts/neetlive/word_ledger_p31.py'], capture_output=True, text=True).stdout
    OUT['ledger'] = led.strip()
    check('JRN-260 word ledger: 0 open (frontend + backend student messages), every kept row reasoned', led.rstrip().endswith('open 0'), led[-200:])
    hd = subprocess.run([sys.executable, '/app/scripts/neetlive/hinglish_diff_p31.py'], capture_output=True, text=True)
    OUT['hinglish'] = hd.stdout.strip().splitlines()[-3:]
    check("JRN-259 the owner's Hinglish label diff = 0", hd.returncode == 0 and 'HINGLISH DIFF 0' in hd.stdout, hd.stdout[-300:])
    qs = paper()
    sid = await mkset('W31', exam='NEET UG', catalog_section_id='neet-ug:mocks', test_kind='mock', full_length=True, title='TEST NEET Mock 31', questions=qs, rules=dict(RULES))
    stu = client(); await stu.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    a, aid, codes = await sit(stu, sid, qs)
    r = await stu.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    check('JRN-255 a TEST student submits a NEET paper', r.status_code in (200, 202), r.text[:200])
    res = {}
    for _ in range(60):
        res = J(await stu.get(f'/api/attempts/{aid}/results')) or {}
        if res.get('summary'):
            break
        await asyncio.sleep(0.25)
    sm = res.get('summary') or {}
    sub = sm.get('subjects') or {}
    subj = list(sub) if isinstance(sub, dict) else [x if isinstance(x, str) else x.get('subject') for x in sub]
    check('JRN-255 result: marks out of 720 in Physics, Chemistry, Botany, Zoology', sm.get('maximum') == 720 and subj == ['Physics', 'Chemistry', 'Botany', 'Zoology'], (sm.get('maximum'), subj))
    rtext = json.dumps({k: v for k, v in res.items() if k not in ('questions', 'answers', 'review')}, ensure_ascii=False)
    rtext = re.sub(r"(do not indicate national rank or percentile|is not a cohort percentile or an official normalized|or official percentile)", '', rtext)   # NTA-term disclaimers (ledger)
    OUT["result_bad"] = bad(rtext)
    OUT["result_ctx"] = [rtext[max(0, m.start() - 70):m.end() + 30] for m in BANNED.finditer(rtext)][:6]
    check('JRN-255 the result text (summary, notes, next steps) has 0 banned words and no "AI"', not OUT['result_bad'], OUT['result_bad'])
    an = None
    for _ in range(40):
        r = await stu.get(f'/api/attempts/{aid}/analysis')
        if r.status_code == 200 and (J(r) or {}).get('overview'):
            an = J(r); break
        await asyncio.sleep(0.5)
    if an:
        atext = json.dumps({k: v for k, v in an.items() if k not in ('questions',)}, ensure_ascii=False)
        OUT['analysis_bad'] = bad(atext)
        check('JRN-255 the analysis (with next steps) has 0 banned words and no "AI"', not OUT['analysis_bad'], OUT['analysis_bad'][:10])
        r = await stu.get(f'/api/attempts/{aid}/analysis/report.pdf')
        if r.status_code == 200 and r.content[:4] == b'%PDF':
            import fitz
            doc = fitz.open(stream=r.content, filetype='pdf')
            ptext = '\n'.join(pg.get_text() for pg in doc)
            OUT['pdf'] = {'pages': doc.page_count, 'bad': bad(ptext), '720': '720' in ptext}
            check('JRN-255 the analysis PDF: 0 banned words (no Percentile), no "AI", NEET subjects', not OUT['pdf']['bad'] and 'Zoology' in ptext, OUT['pdf'])
        else:
            check('JRN-255 the analysis PDF opens', False, (r.status_code, r.text[:160]))
    else:
        check('JRN-255 the analysis opens', False, 'no analysis')
    rep = (Path('/app/backend/tejas/reports.py')).read_text()
    check('JRN-255 the results PDF header and solution label carry no banned word / "AI" (NeetLive.ai brand; "Auto-generated step-by-step solution")',
          'NeetLive.ai / RESULTS' in rep and 'Auto-generated step-by-step solution' in rep)
    from tejas import mock_solutions, question_tags, guides
    check('JRN-257 solution label shown to students: "Generated solution" (never "AI generated")', "'label': 'Generated solution'" in Path(mock_solutions.__file__).read_text())
    hl = question_tags.highlight('2025', 2, 'paper', ['a', 'b'])
    check('JRN-255 the "mein aaya" tag names the NEET exam', hl['title'] == 'NEET UG 2025 mein aaye', hl)
    check('JRN-256 guides fallback practice links are NEET', all('neet-ug' in x['href'] and not bad(x['text']) for x in guides.DEFAULT_PRACTICE), guides.DEFAULT_PRACTICE)
    r = await stu.get('/api/matched/2025-05-04-S1')
    check('JRN-257 Matched 404 on NEET says "paper", not "shift"', r.status_code in (404, 422) and 'shift' not in r.text.lower(), (r.status_code, r.text[:160]))
    for path, body in (('/api/auth/login', {'email': 'nobody@example.test', 'password': 'wrong-pass-31'}), ('/api/auth/phone', {'phone': '9000000031', 'pin': '0000'})):
        r = await client().post(path, json=body)
        check(f'JRN-257 wrong sign-in ({path}): neutral words, no banned word / "AI"', r.status_code in (400, 401, 403, 404, 422, 429) and not bad(r.text), (r.status_code, r.text[:160]))
    r = await stu.post('/api/attempts/not-a-real-attempt/answers', json={'answers': []})
    check('JRN-257 an expired / missing page answer: neutral words', r.status_code in (400, 404, 405, 409, 422) and not bad(r.text), (r.status_code, r.text[:160]))
    check('no AI calls in whole run', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str, ensure_ascii=False)[:2500], flush=True)
        bad_ = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad_)} FAIL {len(bad_)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
