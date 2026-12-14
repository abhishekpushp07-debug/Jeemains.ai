"""BITS real-PDF check in an isolated DB (mocked storage and AI): the supplied '1 to 20 bits mocks.pdf' (3,626 pages, 20 BITSAT
mocks x 142) is uploaded under BITSAT > Mock Tests and read end to end. Every mock must read its printed BITSAT rules (130 + 12
extra, 180 min, +3/-1), every question must get the subject its own solutions print (extras: the instructions' printed order), its
answer must equal the printed solution's, no page may carry the old border / subject / section-type warnings, and Mock 1 must
publish with the 12 extra questions as BITSAT bonus questions.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/bits_real_iso303.py"""
import asyncio, collections, re, sys, time
from pathlib import Path
sys.path.insert(0, '/app/backend/tests')
import book_publishing_iso170 as T  # noqa: E402  (harness: isolated DB, mocked storage/AI)
from book_publishing_iso170 import H, J, check, drain, mkstaff, upload  # noqa: E402
import fitz  # noqa: E402

PDF = Path('/root/p2/bits/bits.pdf')
HEAD = {'Physics': 'Physics', 'Chemistry': 'Chemistry', 'English Proficiency': 'English', 'Logical Reasoning': 'Logical Reasoning',
        'Mathematics': 'Mathematics', 'Extra questions': ''}


def oracle():
    """Independent of the reader: {mock: {number: (subject, answer)}} from the printed solution headings and 'N. Answer (X)' lines."""
    doc = fitz.open(PDF); out = collections.defaultdict(dict); mock = None; subject = None; extras = {}
    for page in doc:
        t = page.get_text()
        m = re.search(r'^Mock (\d{2}) \u2013 Solutions$', t, re.M) or (re.search(r'^Mock (\d{2})$', t, re.M) if mock else None)
        if re.search(r'^Mock (\d{2}) \u2013 Solutions$', t, re.M):
            mock = int(m[1]); subject = None
        elif re.search(r'^MOCK (\d{2})$', t, re.M) and 'QUESTION PAPER' in t or 'MOCK COVER' in t:
            mock = None
            e = re.search(r'The 12 extra\s+questions \(3 each from ([^)]+)\)', t)
            if e: extras = [x.strip() for x in re.split(r',|\band\b', e[1]) if x.strip()]
        if not mock:
            continue
        for line in t.split('\n'):
            if line.strip() in HEAD:
                subject = HEAD[line.strip()]
            a = re.match(r'^(\d{1,3})\. Answer \(([A-D])\)$', line.strip())
            if a:
                n = int(a[1])
                s = subject if n <= 130 else extras[(n - 131) // 3]
                out[mock].setdefault(n, (s, a[2]))
    return out


async def settle(bid, limit=1800):
    start = time.time()
    while time.time() - start < limit:
        ran = await drain(400)
        if not ran and not J._continuing:
            b = await H.TDB.tejas_books.find_one({'_id': bid}, {'state': 1, 'payload.message': 1, 'payload.read_pages': 1})
            print('SETTLED', round(time.time() - start), b.get('state'), (b.get('payload') or {}).get('read_pages'), flush=True)
            return
        b = await H.TDB.tejas_books.find_one({'_id': bid}, {'payload.read_pages': 1, 'payload.message': 1})
        print('..', round(time.time() - start), (b.get('payload') or {}).get('read_pages'), ((b.get('payload') or {}).get('message') or '')[:80], flush=True)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    if not PDF.exists():
        check('BITS source PDF present', False, str(PDF)); return
    await T.structure.seed()
    want = oracle()
    check('oracle: 20 mocks x 142 printed solutions', len(want) == 20 and all(len(v) == 142 for v in want.values()), {k: len(v) for k, v in want.items()})
    own, _ = await mkstaff('owner', 'owner')
    raw = PDF.read_bytes()
    b = await upload(own, raw, 'TEST_BITS303 1 to 20 bits mocks', section_id='bitsat:mocks'); bid = b['id']
    r = await own.post(f'/api/admin/books/{bid}/complete'); check('upload complete accepted', r.status_code == 200, r.text[:200])
    await settle(bid)
    v = (await own.get(f'/api/admin/books/{bid}')).json()
    mocks = sorted(v['mocks'], key=lambda m: m['order'])
    check('20 mocks found', [m['label'] for m in mocks] == [f'Mock {i}' for i in range(1, 21)], [m['label'] for m in mocks])
    pages = await H.TDB.tejas_book_pages.find({'book_id': bid}, {'number': 1, 'issues': 1}).to_list(5000)
    old = collections.Counter(k for p in pages for i in p.get('issues') or [] for k in ('crop boundary', 'Mock heading follows', 'Subject/section identity') if k in i)
    check('no page warns about card borders or section type', not old.get('crop boundary') and not old.get('Mock heading follows'), dict(old))
    states = collections.Counter(); left = collections.Counter(); bad_rules = []; bad_subject = []; bad_answer = []
    for m in mocks:
        doc = await H.TDB.tejas_book_mocks.find_one({'_id': m['id']})
        rules = doc.get('rules') or {}
        if (rules.get('mechanic'), rules.get('bonus_count'), rules.get('expected_questions'), rules.get('minutes'), rules.get('correct'), rules.get('wrong')) != ('bitsat_bonus', 12, 142, 180, 3, -1):
            bad_rules.append((m['label'], {k: rules.get(k) for k in ('mechanic', 'bonus_count', 'expected_questions', 'minutes', 'correct', 'wrong', 'note')}))
        mock_no = int(m['label'].split()[-1])
        for q in doc.get('questions') or []:
            s, a = want[mock_no].get(q['original_number'], (None, None))
            if q['subject'] != s: bad_subject.append((m['label'], q['original_number'], q['subject'], s))
            if q['answer'] != a: bad_answer.append((m['label'], q['original_number'], q['answer'], a))
        states[doc['state']] += 1
        for i in doc.get('issues') or []:
            left[re.sub(r'Q\d+', 'Qn', re.sub(r'Page \d+', 'Page n', i))[:110]] += 1
        if len(doc.get('questions') or []) != 142: bad_rules.append((m['label'], 'questions', len(doc.get('questions') or [])))
    print('STATES', dict(states)); print('LEFT ISSUES', left.most_common(12))
    check('every mock reads its printed BITSAT rules (130 + 12 extra, 180 min, +3/-1) and has 142 questions', not bad_rules, bad_rules[:4])
    check('every question has the subject its own solutions print (extras in the printed order)', not bad_subject, (len(bad_subject), bad_subject[:6]))
    check('every answer equals the printed solution', not bad_answer, (len(bad_answer), bad_answer[:6]))
    check('no subject / border / section-type issue left on any mock', not any(k for k in left if 'Subject' in k or 'subject' in k or 'crop boundary' in k or 'section type' in k), left.most_common(5))
    check('no option-cut issue on any mock', not sum(v for k, v in left.items() if 'options saaf nahi kate' in k), sum(v for k, v in left.items() if 'options saaf nahi kate' in k))
    m1 = mocks[0]
    if m1['state'] != 'ready':
        check('Mock 1 is a clean Draft', False, (m1['state'], m1['issues'][:4])); return
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': 'book_mock', 'id': m1['id']}], 'to': 'live'}); await settle(bid, 600)
    d = await H.TDB.tejas_book_mocks.find_one({'_id': m1['id']}, {'state': 1, 'payload': 1, 'set_id': 1})
    s = await H.TDB.tejas_sets.find_one({'book_import_id': bid, 'status': 'published'})
    check('Mock 1 goes Live', r.status_code == 200 and s is not None, (r.status_code, d.get('state')))
    if not s: return
    check('the 12 extra questions are its BITSAT bonus questions', [q['original_number'] for q in s['questions'] if q.get('bonus')] == list(range(131, 143)) and s['rules'].get('bonus_rule') == 'answer_all_main_then_lock',
          ([q['original_number'] for q in s['questions'] if q.get('bonus')], s['rules'].get('bonus_rule')))
    check('published subjects in BITSAT order', [q['subject'] for q in s['questions']][:1] == ['Physics'] and collections.Counter(q['subject'] for q in s['questions']) == collections.Counter(x[0] for x in want[1].values()),
          collections.Counter(q['subject'] for q in s['questions']))


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)   # the asserted disposable test DB only
        f = [r for r in T.RESULTS if not r[1]]
        print(f'TOTAL {len(T.RESULTS)} PASS {len(T.RESULTS) - len(f)} FAIL {len(f)}')

if __name__ == '__main__':
    asyncio.run(run())
