"""TEST-ONLY: 'Solution N' headings on replaced solution pages (revised AITS book, Mock 1 Q55 on page 135).
Pure function checks, no database. Run: cd /app/backend && python tests/solution_head300.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tejas.book_reader import read_page, anchor_of, solution_head  # noqa: E402

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  -> {detail}'))


def L(text, x0, y0, x1=None, y1=None):
    return {'text': text, 'rect': [x0, y0, x1 if x1 is not None else min(.95, x0 + .01 * max(3, len(text)) * .6), y1 if y1 is not None else y0 + .018]}


def head(mock):
    return [L('TEJAS / JEE MAIN', .081, .006, .226, .023), L(mock, .858, .006, .919, .023)]


def sols(m):
    return [(r.number, r.continuation) for r in m.regions if r.role == 'solution']


def chain():
    ctx = {'mock': 'Mock 1', 'role': 'solution', 'subject': 'Chemistry', 'solution_style': 'q', 'last': {'solution': 53}}
    p134 = head('Mock 1') + [L('Question 54', .081, .034, .213, .063), L('The given reaction is a nucleophilic substitution.', .081, .1, .7, .118),
                             L('1. Identify the leaving group', .081, .14, .4, .158), L('2. Compare the rates', .081, .18, .35, .198)]
    m, ctx = read_page(p134, ctx)
    check('page 134: Question 54 solution starts', sols(m) == [(54, False)], sols(m))
    p135 = head('Mock 1') + [L('Solution 55', .081, .034, .213, .063), L('Write the Lewis structure of the given species first.', .081, .1, .7, .118),
                             L('1. Mark the lone pairs', .081, .14, .35, .158), L('2. Count the bond pairs', .081, .18, .37, .198), L('Answer: (B)', .081, .22, .25, .238)]
    m, ctx = read_page(p135, ctx)
    check('page 135: Solution 55 is its own solution, not Q54 continued', sols(m) == [(55, False)], sols(m))
    check('numbered steps under Solution 55 are not new solutions', len(sols(m)) == 1, sols(m))
    check('no review issue on the Solution 55 page', not m.issues, m.issues)
    p136 = head('Mock 1') + [L('Question 56', .081, .034, .213, .063), L('Use the ideal gas equation.', .081, .1, .5, .118)]
    m, ctx = read_page(p136, ctx)
    check('page 136: Question 56 follows in sequence', sols(m) == [(56, False)], sols(m))


def continued_long_solution():
    ctx = {'mock': 'Mock 1', 'role': 'solution', 'subject': 'Chemistry', 'solution_style': 'q', 'open_s': {'mock': 'Mock 1', 'subject': 'Chemistry', 'number': 54}}
    page = head('Mock 1') + [L('so the rate doubles.', .081, .05, .3, .068), L('1. Equate the two rates', .081, .1, .33, .118)]
    m, _ = read_page(page, ctx)
    check('a page without any heading still continues the open solution', sols(m) == [(54, True)], sols(m))


def question_page_ignores_heading():
    ctx = {'mock': 'Mock 1', 'role': 'question', 'subject': 'Chemistry', 'last': {'question': 2}}
    page = head('Mock 1') + [L('Q3. Which statement is correct?', .081, .1, .6, .118), L('Solution 4', .081, .2, .2, .218),
                             L('(A) one', .1, .24, .2, .258), L('(B) two', .1, .27, .2, .288)]
    m, _ = read_page(page, ctx)
    qs = [r.number for r in m.regions if r.role == 'question']
    check("'Solution 4' on a question page does not start question 4", qs == [3], qs)


def anchors():
    check("anchor_of('Solution 55') unchanged (None)", anchor_of(L('Solution 55', .081, .5)) is None, anchor_of(L('Solution 55', .081, .5)))
    check("solution_head('Solution 55')", solution_head(L('Solution 55', .081, .5)) == (55, True, False))
    check("solution_head('SOLUTION 7:')", solution_head(L('SOLUTION 7:', .081, .5)) == (7, True, False))
    check("'Solution 55 shows that' is prose, not a heading", solution_head(L('Solution 55 shows that x = 2', .081, .5)) is None)
    check("'solution 5' lowercase prose is not a heading", solution_head(L('solution 5', .081, .5)) is None)
    check("'Solutions' book header is not a heading", solution_head(L('Solutions', .081, .5)) is None)


chain(); continued_long_solution(); question_page_ignores_heading(); anchors()
print(f'\n{sum(RESULTS)}/{len(RESULTS)} passed')
sys.exit(0 if all(RESULTS) else 1)
