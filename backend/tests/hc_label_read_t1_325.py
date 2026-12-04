"""TEST-ONLY T1 iteration 325: pure (no DB, no AI) probes of tejas/hc_label_read.py robustness.
Run: cd /app/backend && MONGO_URL=mongodb://127.0.0.1:1 DB_NAME=dev_dummy python -u tests/hc_label_read_t1_325.py
Each probe prints PASS/FAIL; FAIL = defect found (expected behaviour is in the probe's name)."""
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('MONGO_URL', 'mongodb://127.0.0.1:1')
os.environ.setdefault('DB_NAME', 'dev_dummy')
from tejas.hc_label_read import understand  # noqa: E402

R = {'pass': 0, 'fail': 0}


def L(t, x, y, w=.1, h=.012):
    return {'text': t, 'rect': [x, y, x + w, y + h]}


def head(t='TEJAS 200 / HIGH CHANCE'):
    return [L(t, .08, .027), L('Physics / JEE Main 2027', .08, .969)]


def mcq(label, y, text, opts=('1 m', '2 m', '3 m', '4 m')):
    return [L(label, .1, y), L('Single-correct MCQ', .77, y), L(text, .1, y + .02, .7),
            L('A', .11, y + .05, .012), L(opts[0], .13, y + .05), L('B', .51, y + .05, .012), L(opts[1], .53, y + .05),
            L('C', .11, y + .07, .012), L(opts[2], .13, y + .07), L('D', .51, y + .07, .012), L(opts[3], .53, y + .07)]


def key_page(rows):
    out = head() + [L('QUESTION', .1, .1), L('KEY', .3, .1), L('RESULT', .45, .1), L('PAGE', .8, .1)]
    for i, (lab, key, page) in enumerate(rows):
        y = .12 + i * .02
        out += [L(lab, .1, y), L(key, .3, y, .03), L('ok', .45, y), L(str(page), .8, y, .03)]
    return out


def sol(label, ans):
    return head() + [L('Concept', .064, .064), L(label, .064, .09), L('Some working', .064, .12, .6), L(f'Answer  ({ans})', .064, .46)]


def book(qpage_extra=None, n=6):
    """n MCQs on one page (PHY-001..), key, one solution page each."""
    q = head()
    for i in range(n):
        q += mcq(f'PHY-{i + 1:03d}', .15 + i * .13, f'Question {i + 1} text')
    if qpage_extra:
        q += qpage_extra
    pages = [q]
    pages.append(key_page([(f'PHY-{i + 1:03d}', 'B', 3 + i) for i in range(n)]))
    pages += [sol(f'PHY-{i + 1:03d}', 'B') for i in range(n)]
    return pages


def check(name, fn):
    try:
        ok, info = fn()
    except Exception as exc:  # noqa: BLE001
        ok, info = False, f'CRASH {type(exc).__name__}: {exc}\n{traceback.format_exc()[-400:]}'
    R['pass' if ok else 'fail'] += 1
    print(('PASS ' if ok else 'FAIL ') + name + (f' :: {info}' if info else ''))


def baseline():
    card, qs = understand(book(), 'Physics')
    return card['questions'] == 6 and card['ready'] == 6, f"card={ {k: card[k] for k in ('questions', 'keys', 'solutions', 'ready', 'ok')} }"


def answer_word_on_question_page():
    # a question whose text line begins with "Answer" ("Answer in SI units ...") must not turn the question page into a solution page
    pages = book()
    pages[0] = pages[0] + [L('Answer in SI units.', .1, .945 - .02, .3)]
    card, qs = understand(pages, 'Physics')
    return card['questions'] == 6, f"questions={card['questions']} where={card['where']} (6 questions silently gone if 0)"


def answer_then_letter_on_question_page():
    # "Answer" in a question followed within 160 chars by "(A)" style option
    pages = book()
    pages[0] = head() + mcq('PHY-001', .15, 'Answer the following: which is right?') + [L('(A) is the plain', .1, .3, .3)] + sum(
        (mcq(f'PHY-{i + 1:03d}', .15 + i * .13, f'Question {i + 1}') for i in range(1, 6)), [])
    card, qs = understand(pages, 'Physics')
    return card['questions'] == 6, f"questions={card['questions']} where={card['where']}"


def answer_page_drop_is_reported():
    # 2 question pages (PHY-001..006, PHY-007..012); page 2 has a line 'Answer each part in SI units.' -> its 6 questions must be
    # counted/held (Theek karo), not silently missing while the card still says ok
    p1 = head() + sum((mcq(f'PHY-{i + 1:03d}', .15 + i * .13, f'Question {i + 1}') for i in range(6)), [])
    p2 = head() + [L('Answer each part in SI units.', .1, .07, .4)] + sum((mcq(f'PHY-{i + 7:03d}', .15 + i * .13, f'Question {i + 7}') for i in range(6)), [])
    pages = [p1, p2, key_page([(f'PHY-{i + 1:03d}', 'B', 4 + i) for i in range(12)])] + [sol(f'PHY-{i + 1:03d}', 'B') for i in range(12)]
    card, qs = understand(pages, 'Physics')
    labels = {q['label'] for q in qs}
    return card['questions'] == 12, (f"card ok={card['ok']} questions={card['questions']} keys={card['keys']} ready={card['ready']}; "
                                     f"missing labels (not held anywhere)={sorted({f'PHY-{i:03d}' for i in range(1, 13)} - labels)}")


def question_runs_onto_next_page():
    # PHY-006 continues at the top of the next page (before PHY-007): that part must be in its boxes or the question must be held
    pages = book(n=6)
    cont = head() + [L('continued: the rest of the question and its options', .1, .07, .7), L('A', .11, .1, .012), L('5 m', .13, .1),
                     L('B', .51, .1, .012), L('6 m', .53, .1)] + mcq('PHY-007', .2, 'Question 7')
    pages.insert(1, cont)
    pages[2] = key_page([(f'PHY-{i + 1:03d}', 'B', 4 + i) for i in range(7)])
    pages.append(sol('PHY-007', 'B'))
    card, qs = understand(pages, 'Physics')
    q6 = next(q for q in qs if q['label'] == 'PHY-006')
    covered = any(p == 2 for p, _ in q6['boxes'])
    return covered or bool(q6['why']), f"PHY-006 boxes={q6['boxes']} why={q6['why']!r} (cut short silently)"


def two_solutions_one_page():
    # two short solutions on the same page: each label's printed answer must be its own
    pages = book(n=5)
    pages[2] = head() + [L('PHY-001', .064, .09), L('Answer  (B)', .064, .2), L('PHY-002', .064, .5), L('Answer  (C)', .064, .6)]
    pages[1] = key_page([('PHY-001', 'B', 3), ('PHY-002', 'C', 3)] + [(f'PHY-{i + 1:03d}', 'B', 2 + i) for i in range(2, 5)])
    card, qs = understand(pages, 'Physics')
    w = {q['label']: q['why'] for q in qs}
    return not w['PHY-002'], f'why={w}'


def unicode_minus_numerical_key():
    pages = book(n=5)
    pages[0] = head() + [L('PHY-001', .1, .15), L('Numerical answer', .77, .15), L('Find the charge.', .1, .17, .5)] + sum(
        (mcq(f'PHY-{i + 1:03d}', .15 + i * .13, f'Question {i + 1}') for i in range(1, 5)), [])
    pages[1] = key_page([('PHY-001', '\u22125', 3)] + [(f'PHY-{i + 1:03d}', 'B', 3 + i) for i in range(1, 5)])
    pages[2] = head() + [L('PHY-001', .064, .09), L('Answer  q = \u22125', .064, .2)]
    card, qs = understand(pages, 'Physics')
    return qs[0]['answer'] == '-5', f"answer={qs[0]['answer']!r} why={qs[0]['why']!r}"


def odd_digit_in_page_column():
    pages = book(n=5)
    pages[1] = key_page([(f'PHY-{i + 1:03d}', 'B', 3 + i) for i in range(4)] + [('PHY-005', 'B', '\u00b2')])
    understand(pages, 'Physics')
    return True, ''


def answer_key_capital_in_solution():
    # 'Answer Key' (capital K) printed on a solution page before the real 'Answer (C)' must not be read as the answer
    pages = book(n=5)
    pages[1] = key_page([('PHY-001', 'C', 3)] + [(f'PHY-{i + 1:03d}', 'B', 3 + i) for i in range(1, 5)])
    pages[2] = head() + [L('PHY-001', .064, .09), L('See Answer Key (A) table on page 2', .064, .12, .5), L('Answer  (C)', .064, .3)]
    card, qs = understand(pages, 'Physics')
    return not qs[0]['why'], f"why={qs[0]['why']!r}"


def real_book_answer_lines():
    p = '/root/hc/physics_text.json'
    if not os.path.exists(p):
        return True, 'skipped (no real text)'
    pages = [x['lines'] if isinstance(x, dict) else x for x in json.load(open(p))['pages']]
    card, qs = understand(pages, 'Physics')
    return card['questions'] == 300 and card['ready'] == 300, f"card={ {k: card[k] for k in ('questions', 'mcq', 'integer', 'keys', 'solutions', 'chapters', 'ready')} }"


for name, fn in [('baseline 6/6', baseline), ('Answer-led line on question page keeps page a question page', answer_word_on_question_page),
                 ("'Answer ... (A)' in question keeps page a question page", answer_then_letter_on_question_page),
                 ('question page with an Answer-led line: questions not silently lost', answer_page_drop_is_reported),
                 ('question running onto next page is covered or held', question_runs_onto_next_page),
                 ('two solutions on one page read own answer', two_solutions_one_page),
                 ('unicode minus numerical key accepted', unicode_minus_numerical_key),
                 ("odd digit '²' in PAGE column does not crash", odd_digit_in_page_column),
                 ("'Answer Key' capital K on solution page ignored", answer_key_capital_in_solution),
                 ('real Physics text 300/300 ready', real_book_answer_lines)]:
    check(name, fn)
print(f"TOTAL {R['pass'] + R['fail']} PASS {R['pass']} FAIL {R['fail']}")
