"""TEST-ONLY (T1 iteration 252): adversarial probes for the BITS reader pocket (card crop, per-mock subject reset, Extra heading,
extra_subjects, infer_rules, name_subjects). Pure functions + read-only PDF text; no database, no AI.
Run: cd /app/backend && python -u tests/bits_reader_adv_t1_303.py
"""
import re, sys, json, types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tejas.book_reader import read_page, extra_subjects, infer_rules, scan_headers  # noqa: E402
from tejas.book_models import Region  # noqa: E402

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  -> {detail}'))


def L(text, x0, y0, x1=None, y1=None):
    return {'text': text, 'rect': [x0, y0, x1 if x1 is not None else min(.95, x0 + .01 * max(3, len(text)) * .6), y1 if y1 is not None else y0 + .018]}


def head(label='MOCK 02 / Physics'):
    return [L(label, .081, .006, .4, .023)]


def q_page(n1, n2, geometry, ctx=None, crumb='MOCK 02 / Physics'):
    lines = head(crumb) + [L(f'Question {n1}', .10, .12, .25, .14), L('A block slides on a rough incline. Find the friction.', .10, .16, .80, .18),
                           L('(A) 1 N', .12, .20, .3, .22), L('(B) 2 N', .12, .23, .3, .25), L('(C) 3 N', .12, .26, .3, .28), L('(D) 4 N', .12, .29, .3, .31)]
    if n2:
        lines += [L(f'Question {n2}', .10, .42, .25, .44), L('A charge moves in a magnetic field. Find radius.', .10, .46, .80, .48),
                  L('(A) 1 m', .12, .50, .3, .52), L('(B) 2 m', .12, .53, .3, .55), L('(C) 3 m', .12, .56, .3, .58), L('(D) 4 m', .12, .59, .3, .61)]
    base = {'mock': 'Mock 02', 'role': 'question', 'subject': 'Physics', 'last': {'question': n1 - 1}}
    return read_page(lines, dict(ctx or base), geometry)


def qs(m):
    return {r.number: r for r in m.regions if r.role == 'question'}


# (a) card crop
def card_probes():
    plain, _ = q_page(5, 6, [])
    one, _ = q_page(5, 6, [[.08, .10, .92, .33]])
    p0, o0 = qs(plain), qs(one)
    check('control: own card pulls Q5 crop up to just above the border', 5 in o0 and abs(o0[5].rect[1] - .099) < .003, (o0.get(5) and o0[5].rect, p0.get(5) and p0[5].rect))
    two, _ = q_page(5, 6, [[.08, .10, .92, .64]])
    t = qs(two)
    check('box enclosing TWO questions does not pull Q6 up over Q5', 6 in t and 5 in t and t[6].rect[1] >= t[5].rect[1] + .2 and t[6].rect[1] > .31,
          {k: v.rect for k, v in t.items()})
    check('box enclosing TWO questions: Q6 crop same as without geometry', 6 in t and 6 in p0 and abs(t[6].rect[1] - p0[6].rect[1]) < .003, (t.get(6) and t[6].rect, p0.get(6) and p0[6].rect))
    tall, _ = q_page(5, None, [[.08, .10, .92, .55]])
    tl, pl = qs(tall), qs(q_page(5, None, [])[0])
    check('box taller than .4 page is not used as a card', 5 in tl and abs(tl[5].rect[1] - pl[5].rect[1]) < .003, (tl.get(5) and tl[5].rect, pl.get(5) and pl[5].rect))
    narrow, _ = q_page(5, None, [[.20, .10, .92, .33]])
    check('box not enclosing the heading horizontally is not a card', abs(qs(narrow)[5].rect[1] - pl[5].rect[1]) < .003, qs(narrow)[5].rect)
    above_header, _ = q_page(5, None, [[.08, .005, .92, .33]])
    check('box starting in the running header band is not a card', qs(above_header)[5].rect[1] > .03, qs(above_header)[5].rect)


# (b) per-mock subject reset
def reset_probes():
    ctx = {'mock': 'Mock 01', 'role': 'solution', 'subject': 'Mathematics', 'last': {}}
    m, out = q_page(1, None, [], ctx, crumb='MOCK 02 / Physics / Single-correct MCQ')
    q = qs(m)
    check("crumb 'MOCK 02 / Physics / ...' keeps Physics after the reset", 1 in q and q[1].subject == 'Physics' and q[1].mock == 'Mock 2', (q.get(1) and (q[1].mock, q[1].subject)))
    check('context after crumb page: Mock 2 / Physics', out.get('subject') == 'Physics' and out.get('mock') == 'Mock 2', (out.get('mock'), out.get('subject')))
    m2, out2 = q_page(1, None, [], ctx, crumb='MOCK 02')
    check('new mock with no printed subject does not inherit Mathematics', qs(m2)[1].subject == '', qs(m2)[1].subject)
    # Layout risk: a subject heading printed ABOVE the new mock's title on the same page (or as a subject-only running crumb).
    body = [L('Question 1', .10, .16, .25, .18), L('A block slides on a rough incline. Find the friction.', .10, .20, .80, .22),
            L('(A) 1 N', .12, .24, .3, .26), L('(B) 2 N', .12, .27, .3, .29), L('(C) 3 N', .12, .30, .3, .32), L('(D) 4 N', .12, .33, .3, .35)]
    m5, _ = read_page([L('Physics', .10, .07, .25, .09), L('Mock Test 2', .10, .11, .3, .13)] + body, dict(ctx))
    check('subject heading printed above the new mock title on the same page is kept', qs(m5).get(1) is not None and qs(m5)[1].subject == 'Physics',
          [(r.role, r.mock, r.subject, r.number) for r in m5.regions])
    m6, _ = read_page([L('PHYSICS', .081, .006, .2, .023), L('Mock Test 2', .10, .08, .3, .10)] + body, dict(ctx))
    # (old reader carried the previous mock's 'Mathematics' here; a single-part crumb is not read as a subject by either reader)
    check('subject-only running crumb + body mock title does not inherit the previous mock subject', qs(m6).get(1) is not None and qs(m6)[1].subject != 'Mathematics',
          [(r.role, r.mock, r.subject, r.number) for r in m6.regions])
    same = {'mock': 'Mock 2', 'role': 'question', 'subject': 'Chemistry', 'last': {'question': 40}}
    sol = {'mock': 'Mock 1', 'role': 'solution', 'subject': 'Physics', 'last': {'solution': 10}}
    warn = 'Mock heading follows keys/solutions without question instructions: confirm the section type.'
    pa, _ = read_page([L('Mock 01', .10, .08, .2, .10), L('Some text follows here.', .10, .14, .5, .16)], dict(sol))
    check("bare 'Mock 01' after its own solutions still warns about section type", warn in pa.issues, pa.issues)
    pb, _ = read_page([L('Mock 01 \u2013 Solutions', .10, .08, .4, .10), L('Physics', .10, .12, .2, .14), L('1. Answer (B)', .10, .16, .3, .18), L('Because the net force is zero.', .10, .19, .5, .21)], dict(sol))
    check("'Mock 01 \u2013 Solutions' heading does not warn", warn not in pb.issues, pb.issues)
    m3, out3 = q_page(41, None, [], same, crumb='MOCK 02')
    check('same mock continuing keeps its subject', qs(m3)[41].subject == 'Chemistry', qs(m3)[41].subject)


# (c) Extra heading
def extra_heading_probes():
    lines = [L('Extra questions', .10, .08, .3, .10), L('Question 131', .10, .12, .25, .14), L('Text of the question.', .10, .16, .6, .18),
             L('(A) 1', .12, .20, .2, .22), L('(B) 2', .12, .23, .2, .25), L('(C) 3', .12, .26, .2, .28), L('(D) 4', .12, .29, .2, .31)]
    m, out = read_page(head('MOCK 02') + lines, {'mock': 'Mock 2', 'role': 'question', 'subject': 'Mathematics', 'last': {'question': 130}})
    check("mock book: 'Extra questions' heading clears subject", qs(m).get(131) is not None and qs(m)[131].subject == '', [(r.role, r.number, r.subject) for r in m.regions])
    try:
        hs = scan_headers(lines, '\n'.join(x['text'] for x in lines), {'chapters': True, 'mock': 'Chapter 1', 'subject': 'Questions'}, [])[0]
        check("chapter book: 'Extra questions' emits no subject header", not any(k == 'subject' and v == '' for _, k, v in hs), hs)
    except Exception as e:
        check("chapter book: 'Extra questions' emits no subject header", False, repr(e))
    m4, _ = read_page(head('MOCK 02') + [L('Extra questions are given at the end.', .10, .08, .6, .10)] + lines[1:], {'mock': 'Mock 2', 'role': 'question', 'subject': 'Mathematics', 'last': {'question': 130}})
    check("a sentence mentioning extra questions (not a heading) keeps subject", qs(m4)[131].subject == 'Mathematics', qs(m4)[131].subject)


# (e) extra_subjects
BITS_TXT = '130 questions + 12 extra questions\nThe 12 extra questions (3 each from Physics, Chemistry, Mathematics and Logical Reasoning) may be attempted only after all 130 are answered.'


def extra_probes():
    got = extra_subjects(BITS_TXT, set(range(1, 143)))
    check('extra_subjects BITS: 131-133 Physics .. 140-142 Logical Reasoning',
          got.get(131) == 'Physics' and got.get(134) == 'Chemistry' and got.get(137) == 'Mathematics' and got.get(142) == 'Logical Reasoning' and len(got) == 12, got)
    check('extra_subjects wrong counts (12, 4 each from 2 subjects) -> {}', extra_subjects('12 extra questions (4 each from Physics and Chemistry)', set(range(1, 143))) == {})
    check('extra_subjects unknown subject name -> {}', extra_subjects('12 extra questions (3 each from Physics, Chemistry, Maths and Art)', set(range(1, 143))) == {})
    check('extra_subjects not enough numbers -> {}', extra_subjects(BITS_TXT, set(range(1, 12))) == {})
    gap = extra_subjects(BITS_TXT, set(range(1, 143)) - {135})
    # Q130 is a main (Mathematics) question; a missed Q135 must not relabel it as an extra Physics question.
    check('extra_subjects with one question unread (135) does not label main Q130 as an extra', 130 not in gap, {k: gap[k] for k in sorted(gap)[:4]})


# (f) infer_rules: old vs new on every instructions page of AITS / BITS / chapter books, and synthetic texts
def old_infer():
    src = open('/tmp/old_book_reader_src.py').read()
    body = src[src.index('def infer_rules(text):'):]
    ns = {'re': re}
    exec(body, ns)
    return ns['infer_rules']


def pdf_texts(pdf, pages):
    import fitz
    doc = fitz.open(pdf)
    return [doc[p - 1].get_text() for p in pages if p <= len(doc)]


def infer_probes():
    old = old_infer()
    aits = json.load(open('/root/p2/base_aits.json'))
    ins = [int(k) for k, v in aits.items() if v['c'] in ('instructions', 'mixed')][:60]
    texts = pdf_texts('/root/p2/revised.pdf', ins)
    same = [old(t) == infer_rules(t) for t in texts]
    check(f'AITS instruction pages ({len(texts)}): infer_rules identical to old reader', texts and all(same), sum(not s for s in same))
    check('AITS instruction text: infer_rules still {} (as before)', all(infer_rules(t) == old(t) for t in texts) and any(old(t) == {} for t in texts), [bool(old(t)) for t in texts][:5])
    for pdf in ('/app/data/chapter50/physics.pdf', '/app/data/chapter50/chemistry.pdf', '/app/data/chapter50/mathematics.pdf'):
        t = pdf_texts(pdf, range(1, 6))
        check(f'{Path(pdf).name} first 5 pages: infer_rules identical to old', all(old(x) == infer_rules(x) for x in t))
    jee = 'JEE Main Mock 3. Duration: 180 minutes. 75 questions. Correct answer: +4; incorrect answer: -1; unattempted: 0. The 5 extra questions are for practice.'
    check('non-BITSAT text with N extra questions: same as before', old(jee) == infer_rules(jee), (old(jee), infer_rules(jee)))
    jee2 = 'JEE Main. Duration: 180 minutes. 90 questions. Correct: +4, wrong: -1, unanswered: 0. 12 extra questions at the end.'
    check('JEE text with 12 extra questions + unanswered: same as before', old(jee2) == infer_rules(jee2), (old(jee2), infer_rules(jee2)))
    b11 = 'BITSAT Mock. Duration: 180 minutes. 130 questions + 11 extra questions. Correct answer: +3; incorrect answer: -1; unattempted: 0.'
    check('BITSAT with 11 extra questions: same as before (not bonus)', old(b11) == infer_rules(b11), (old(b11), infer_rules(b11)))
    bits = 'BITSAT Mock 01. Duration: 180 minutes. 130 questions + 12 extra questions. Correct answer: +3; incorrect answer: \u22121; unattempted: 0. ' + BITS_TXT
    r = infer_rules(bits)
    check('BITS printed instructions -> bitsat_bonus 142/12/180/+3/-1', r.get('mechanic') == 'bitsat_bonus' and r.get('expected_questions') == 142 and r.get('bonus_count') == 12
          and r.get('minutes') == 180 and r.get('correct') == 3 and r.get('wrong') == -1, r)
    real = pdf_texts('/root/p2/bits/bits.pdf', [4])[0]
    rr = infer_rules(real)
    check('real BITS page 4 instructions -> bitsat_bonus 142', rr.get('mechanic') == 'bitsat_bonus' and rr.get('expected_questions') == 142, rr or real[:300])
    check('real BITS page 4 extra_subjects -> 12 entries', len(extra_subjects(real, set(range(1, 143)))) == 12, extra_subjects(real, set(range(1, 143))))


# (g) name_subjects
def name_probes():
    import os
    # An unreachable address: importing book_publish must never open the preview DB from this pure probe.
    os.environ['MONGO_URL'] = 'mongodb://127.0.0.1:1/?serverSelectionTimeoutMS=500'; os.environ['DB_NAME'] = 'tejas_isolated_probe_none'
    from tejas.book_publish import name_subjects
    P = lambda n: types.SimpleNamespace(number=n, issues=[])
    def R(role, n, subject='', text='', shared_for=None):
        r = Region(role=role, mock='Mock 1', subject=subject, section=subject, number=n, rect=[.1, .1, .9, .5], text=text or 'x', checked=True)
        if shared_for is not None:r.shared_for = shared_for
        return r
    rel = [(P(4), R('instructions', 0, text=BITS_TXT))] + [(P(10 + n), R('question', n)) for n in range(1, 143)]
    rel += [(P(200 + n), R('solution', n, 'Physics' if n <= 40 else 'Mathematics')) for n in range(1, 131)]
    filled = name_subjects(rel)
    q = {r.number: r for _, r in rel if r.role == 'question'}
    check('name_subjects: Q1 Physics, Q100 Mathematics from solutions', q[1].subject == 'Physics' and q[100].subject == 'Mathematics' and q[1].section == 'Physics')
    check('name_subjects: extras by printed order', q[131].subject == 'Physics' and q[142].subject == 'Logical Reasoning', (q[131].subject, q[142].subject))
    check('name_subjects: every question page returned as named', filled == {10 + n for n in range(1, 143)}, len(filled))
    rel2 = [(P(1), R('question', 5)), (P(1), R('question', 6)), (P(2), R('solution', 5, 'Physics')), (P(3), R('key', 5, 'Chemistry')), (P(4), R('solution', 6, 'Physics'))]
    f2 = name_subjects(rel2)
    check('name_subjects: conflicting solution/key subjects leave question unnamed and page not cleared', rel2[0][1].subject == '' and rel2[1][1].subject == 'Physics' and 1 not in f2, (rel2[0][1].subject, f2))
    rel3 = [(P(1), R('question', 5, 'Chemistry')), (P(2), R('solution', 5, 'Physics'))]
    name_subjects(rel3)
    check('name_subjects: a printed question subject is never overwritten', rel3[0][1].subject == 'Chemistry')


for fn in (card_probes, reset_probes, extra_heading_probes, extra_probes, infer_probes, name_probes):
    try:
        fn()
    except Exception as e:
        import traceback; traceback.print_exc()
        check(fn.__name__ + ' crashed', False, repr(e))
print(f'{sum(RESULTS)}/{len(RESULTS)} passed')
