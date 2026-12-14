"""TEST-ONLY 14 Dec 2026: the PYQ import's stand-in sentence never shows as a solution on the PYQ Google pages. Isolated test DB, synthetic
paper and readings, no AI call. With "Sirf mera hal dikhao" On: a question whose only "written" solution is the stand-in shows no written
text (its solution picture stays) and its structured data has no answerExplanation; a real written solution still shows and still goes into
the structured data; a question without its own keeps the AI steps; nothing is deleted.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/pyq_standin_iso1214.py
"""
import asyncio
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402

DB = H.TDB
PAPER = 'TEST_PYQ1214'
TITLE = 'JEE Main PYQ · 22 Jan 2025 · Shift 1'


def read():
    return {'stem': 'A block of mass $m$ slides on a rough incline of angle $\\theta$. Find its acceleration.',
            'options': ['$g\\sin\\theta$', '$g\\cos\\theta$', '$g(\\sin\\theta-\\mu\\cos\\theta)$', '$0$'], 'visual': {'type': 'None', 'description': ''},
            'key_agrees': True, 'problems': [],
            'solution': {'concept': 'Newton second law', 'steps': [{'title': 'Forces', 'work': 'Along the incline: $mg\\sin\\theta-\\mu mg\\cos\\theta=ma$.'}],
                         'answer': 'C', 'insight': 'Resolve along the incline.', 'shortcut': None, 'seconds': 60},
            'paths': [{'family': 'Laws of Motion', 'topic': 'Friction', 'subtopic_family': 'Incline', 'is_new': False}]}


STAND_IN = 'The original supplied explanation or key is shown in the source regions.'
REAL = 'Apna hal: along the incline $a=g(\\sin\\theta-\\mu\\cos\\theta)$.'
PIC = [{'file_id': 'TEST_none', 'page': 1}]
QUESTIONS = [
    {'id': 'q1', 'number': 1, 'type': 'mcq', 'subject': 'Physics', 'answer': 'C', 'disposition': 'standard', 'solution': STAND_IN, 'solution_kind': 'full', 's_refs': PIC},
    {'id': 'q2', 'number': 2, 'type': 'mcq', 'subject': 'Physics', 'answer': 'C', 'disposition': 'standard', 'solution': REAL, 'solution_kind': 'written'},
    {'id': 'q3', 'number': 3, 'type': 'mcq', 'subject': 'Physics', 'answer': 'C', 'disposition': 'standard'},
    {'id': 'q4', 'number': 4, 'type': 'mcq', 'subject': 'Physics', 'answer': 'C', 'disposition': 'standard', 'solution': '  ' + STAND_IN + '\n', 'solution_kind': 'full'}]
NODE = """const P=require('/app/frontend/src/seo/pyqMarkup.js');const papers=JSON.parse(require('fs').readFileSync(0,'utf8'));
const out={};for(const p of P.pagesOf(papers))if(p.kind==='question'){const q=p.ld[0].hasPart[0];const a=[].concat(q.acceptedAnswer);
out[p.path.split('/q').pop()]={standIn:/source regions/.test(p.inner+JSON.stringify(p.ld)),explain:a.map(x=>x.answerExplanation?x.answerExplanation.text:null),
pic:/The paper's original solution/.test(p.inner),own:/pyq-own-solution/.test(p.inner),steps:/Step-by-step solution<\\/h3>/.test(p.inner)};}
process.stdout.write(JSON.stringify(out));"""


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    await DB.tejas_sets.insert_one({'id': PAPER, 'title': TITLE, 'exam': 'JEE Main', 'test_kind': 'pyq', 'status': 'published', 'questions': QUESTIONS})
    await DB.tejas_matched_reals.insert_many([{'paper': PAPER, 'qid': f'q{n}', 'stage': 'read', 'read': read()} for n in (1, 2, 3, 4)])
    own, _ = await mkstaff('owner', 'standin1214')
    anon = client()
    r = await own.put('/api/admin/seo', json={'google_pages': True, 'pyq': True})
    check('SEO PYQ pages on for the test paper', r.status_code == 200, r.text[:200])
    r = await own.put('/api/admin/one-solution', json={'on': True})
    check('"Sirf mera hal dikhao" On', r.status_code == 200 and r.json().get('on') is True, r.text[:200])

    r = await anon.get('/api/public/pyq?full=1')
    papers = (r.json().get('papers') or []) if r.status_code == 200 else []
    qs = {x['n']: x for p in papers for x in p.get('questions', [])}
    check('the public list has the 4 test questions', sorted(qs) == [1, 2, 3, 4], (r.status_code, sorted(qs)))
    check('API: the stand-in is not given as a written solution', qs.get(1, {}).get('solution', {}).get('own') == '', qs.get(1))
    check('API: stand-in with spaces around it is also left out', qs.get(4, {}).get('solution', {}).get('own') == '', qs.get(4))
    check('API: its solution picture stays', qs.get(1, {}).get('pictures', {}).get('s') is True, qs.get(1))
    check('API: a real written solution still shows', qs.get(2, {}).get('solution', {}).get('own') == REAL, qs.get(2))
    check('API: no own solution -> AI steps stay', bool(qs.get(3, {}).get('solution', {}).get('steps')), qs.get(3))
    check('API: the stand-in text is nowhere in the answer', 'source regions' not in json.dumps(papers))
    one = await anon.get('/api/public/pyq/' + str((papers or [{}])[0].get('slug')))
    check('paper page API: the stand-in text is nowhere', one.status_code == 200 and 'source regions' not in one.text, one.status_code)

    run = subprocess.run(['node', '-e', NODE], input=json.dumps(papers), capture_output=True, text=True, timeout=60)
    pages = json.loads(run.stdout or '{}')
    check('markup: 4 question pages built', sorted(pages) == ['1', '2', '3', '4'], (run.stderr[-400:], sorted(pages)))
    p1, p2, p3 = pages.get('1', {}), pages.get('2', {}), pages.get('3', {})
    check('page: the stand-in sentence is not on the page or in its structured data', not p1.get('standIn') and not pages.get('4', {}).get('standIn'), p1)
    check('page: no empty answerExplanation in its structured data', p1.get('explain') == [None], p1)
    check("page: the paper's own solution picture is still shown", p1.get('pic') is True, p1)
    check('page: a real written solution shows and goes into the structured data', p2.get('own') is True and REAL.split(':')[0] in (p2.get('explain') or [''])[0], p2)
    check('page: AI steps page keeps its explanation', p3.get('steps') is True and bool((p3.get('explain') or [''])[0]), p3)

    old = json.loads(json.dumps(papers))   # what an older server (before this fix) answers the build with
    for p in old:
        for x in p['questions']:
            if x['n'] in (1, 4):
                x['solution']['own'] = STAND_IN if x['n'] == 1 else ' ' + STAND_IN + '\n'
    run = subprocess.run(['node', '-e', NODE], input=json.dumps(old), capture_output=True, text=True, timeout=60)
    pages = json.loads(run.stdout or '{}')
    check('build answered by an older server: still no stand-in on the page or in structured data',
          sorted(pages) == ['1', '2', '3', '4'] and not pages['1']['standIn'] and not pages['4']['standIn'] and pages['1']['explain'] == [None], (run.stderr[-300:], pages.get('1')))
    check('build answered by an older server: the solution picture stays', pages.get('1', {}).get('pic') is True, pages.get('1'))

    doc = await DB.tejas_sets.find_one({'id': PAPER})
    check('the stored solution field is not changed', doc['questions'][0].get('solution') == STAND_IN)
    rd = await DB.tejas_matched_reals.count_documents({'paper': PAPER, 'read.solution.steps.0': {'$exists': True}})
    check('the AI readings are never deleted', rd == 4, rd)
    ok = sum(1 for x in RESULTS if x[1])
    print(f'TOTAL {len(RESULTS)} PASS {ok} FAIL {len(RESULTS) - ok}')

asyncio.run(main())
