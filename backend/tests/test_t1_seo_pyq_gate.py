"""TEST-ONLY (T1, Dec 2026): pure unit checks of tejas.seo_pyq.gate() and paper_of() (no DB read or write; DB_NAME is pointed at an unused name).
Run: cd /app/backend && python -m pytest tests/test_t1_seo_pyq_gate.py -q -p no:cacheprovider"""
import os, sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / '.env')
os.environ['DB_NAME'] = 't1_gate_unit_never_written'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tejas.seo_pyq import gate, paper_of  # noqa: E402

Q = {'number': 5, 'id': 'x', 'type': 'mcq', 'subject': 'Physics', 'answer': 'B', 'disposition': 'standard', 'q_refs': [{}], 's_refs': []}


def R(**k):
    r = {'stem': 'A ball is thrown up with speed u; find the max height.', 'options': ['a', 'b', 'c', 'd'], 'key_agrees': True, 'problems': [],
         'solution': {'steps': [{'title': 'T', 'work': 'h = u^2/2g'}]}, 'paths': [{'family': 'Kinematics', 'topic': 'Projectile'}]}
    r.update(k)
    return r


def why(q=Q, r=None):
    return gate(q, r)[1]


def test_pass():
    pub, w = gate(Q, R())
    assert w is None and pub['answer'] == ['B'] and pub['pictures'] == {'q': True, 's': False} and 'id' not in pub


def test_bonus_first():
    assert why({**Q, 'disposition': 'bonus_all'}, R()) == 'bonus'


def test_unread():
    assert why(Q, None) == 'unread' and why(Q, {}) == 'unread'


def test_stem_short():
    assert why(Q, R(stem='  short stem   ')) == 'stem'
    assert why(Q, R(stem=None)) == 'stem'


def test_options():
    assert why(Q, R(options=['a', 'b', 'c'])) == 'options'
    assert why(Q, R(options=['a', '  ', 'c', 'd'])) == 'options'
    assert why(Q, R(options=['a', None, 'c', 'd'])) == 'options'


def test_solution():
    assert why(Q, R(solution={'steps': []})) == 'solution'
    assert why(Q, R(solution={'steps': [{'title': 'only title', 'work': '  '}]})) == 'solution'
    assert why(Q, R(solution='text')) == 'solution'


def test_key_must_be_true_bool():
    assert why(Q, R(key_agrees='true')) == 'key'
    assert why(Q, R(key_agrees=None)) == 'key'


def test_problems():
    assert why(Q, R(problems=['blurry'])) == 'problems'


def test_numerical_no_options():
    pub, w = gate({**Q, 'type': 'integer', 'answer': '34'}, R(options=[]))
    assert w is None and pub['options'] == [] and pub['type'] == 'numerical' and pub['answer'] == ['34']


def test_multiple_accepted():
    pub, _ = gate({**Q, 'disposition': 'multiple_accepted', 'accepted_answers': ['A', 'B', 'D']}, R())
    assert pub['answer'] == ['A', 'B', 'D']


def test_empty_official_key_should_hold():
    # adversarial: a standard question whose official key is blank must not go public with 'Answer: ' empty
    pub, w = gate({**Q, 'answer': ''}, R())
    assert pub is None, f'published with empty answer: {pub and pub["answer"]}'


def test_paper_of():
    p = paper_of({'title': 'JEE Main PYQ · 2 Apr 2025 · Shift 2'})
    assert p['slug'] == '2025-apr-02-shift-2' and p['session'] == 'April'
    assert paper_of({'title': 'JEE Main PYQ · 22 Jan 2025 · Shift 3'}) is None
    assert paper_of({'title': None}) is None
