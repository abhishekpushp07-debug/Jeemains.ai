# T1 iteration 323: code-review probes of Phase 5A (hc_ai_read / astra path). Pure functions + a fake chat: no DB writes, no paid AI.
import asyncio
import os

import pytest

from tejas import astra
from tejas import hc_ai_read as R
from tejas.hc_chapters import key_of
from tejas.hc_gaps import unit_of


# --- real-AI path: what a schema-invalid AI reply becomes (the stand-in path validates OUTSIDE astra._call) ---
class _FakeChat:
    def __init__(self, reply):
        self.reply, self.reported_model, self.token_usage = reply, astra.MODEL, {}

    def with_model(self, *a):
        return self

    def with_params(self, **k):
        return self

    async def send_message(self, m):
        return self.reply


def _real_path(reply, monkeypatch):
    monkeypatch.setenv('EMERGENT_LLM_KEY', 'TEST_fake_key')
    monkeypatch.setattr(astra, '_ObservedChat', lambda *a, **k: _FakeChat(reply))
    R.ASK[0] = None
    return asyncio.run(R.read_page(b'png', 'Physics'))


def test_real_path_extra_field_is_tidied_not_an_outage(monkeypatch):
    bad = '{"kind": "questions", "heading": "", "continued_box": null, "questions": [], "keys": [], "solutions": [], "page_no": 5}'
    got = _real_path(bad, monkeypatch)
    assert got['kind'] == 'questions' and 'page_no' not in got and got['dropped'] == 0


def test_real_path_too_long_text_is_cut_and_kept(monkeypatch):
    bad = '{"kind": "questions", "questions": [{"number": 1, "type": "mcq", "text": "' + 'x' * 4100 + '", "options": ["a","b","c","d"], "box": [0,0,1,1]}]}'
    got = _real_path(bad, monkeypatch)
    assert len(got['questions']) == 1 and len(got['questions'][0]['text']) == 4000


def test_real_path_numerical_word_and_broken_item_counted(monkeypatch):
    bad = ('{"kind": "mixed", "questions": [{"number": 2, "type": "numerical", "text": "t", "box": [0,0,1,0.5,9]},'
           ' {"number": 0, "type": "mcq", "text": "bad", "box": [0,0,1,1]}], "keys": [{"number": 2, "answer": "7", "extra": 1}]}')
    got = _real_path(bad, monkeypatch)
    assert [q['type'] for q in got['questions']] == ['integer'] and got['questions'][0]['box'] == [0, 0, 1, .5]
    assert got['dropped'] == 1 and got['keys'] == [{'number': 2, 'answer': '7'}]


def test_real_path_not_json_is_still_reported(monkeypatch):
    with pytest.raises(astra.AstraUnavailable) as e:
        _real_path('not json', monkeypatch)
    assert str(e.value).startswith('AI could not return a validated response')  # hc_whole keeps this page as not read and goes on


# --- assemble(): an open (continues=true) question is never closed ---
def _q(n, box=(0, .1, 1, .3), cont=False, ans=''):
    return {'number': n, 'type': 'mcq', 'text': f'Q{n}', 'options': ['a', 'b', 'c', 'd'], 'box': list(box), 'continues': cont, 'answer': ans}


def _page(qs=(), keys=(), sols=(), cb=None, heading='', kind='questions'):
    return {'kind': kind, 'heading': heading, 'continued_box': cb, 'questions': list(qs), 'keys': list(keys), 'solutions': list(sols)}


def test_open_question_takes_later_solution_continuations():
    pages = [(1, _page([_q(1), _q(2, cont=True)], heading='Kinematics')),
             (2, _page([], cb=[0, 0, 1, .2])),                          # rest of Q2: right
             (3, _page([], keys=[{'number': 1, 'answer': 'B'}, {'number': 2, 'answer': 'C'}], kind='answer_key')),
             (4, _page([], sols=[{'number': 1, 'box': [0, .3, 1, .6]}], cb=None, kind='solutions')),
             (5, _page([], sols=[{'number': 2, 'box': [0, .3, 1, .6]}], cb=[0, 0, 1, .25], kind='solutions'))]  # rest of solution 1
    out = R.assemble(pages)
    q2 = next(q for q in out if q['number'] == 2)
    print('Q2 boxes', q2['boxes'])
    assert [p for p, _ in q2['boxes']] == [1, 2], 'a solution page continuation was glued to Q2 as part of the QUESTION picture'


def test_keys_go_to_earliest_unkeyed_and_restart():
    pages = [(1, _page([_q(1), _q(2)], heading='Kinematics')),
             (2, _page([], keys=[{'number': 1, 'answer': '(2)'}, {'number': 2, 'answer': 'd'}], kind='answer_key')),
             (3, _page([_q(1), _q(2)], heading='Laws of Motion')),
             (4, _page([], keys=[{'number': 1, 'answer': 'A'}, {'number': 2, 'answer': '3'}], kind='answer_key'))]
    out = R.assemble(pages)
    assert [(q['heading'], q['number'], q['answer']) for q in out] == [('Kinematics', 1, 'B'), ('Kinematics', 2, 'D'), ('Laws of Motion', 1, 'A'), ('Laws of Motion', 2, 'C')]
    assert all(q['why'] == '' for q in out)


@pytest.mark.parametrize('raw,kind,want', [('B', 'mcq', 'B'), ('(b)', 'mcq', 'B'), ('3', 'mcq', 'C'), ('5', 'mcq', ''), ('A,C', 'mcq', ''),
                                           ('12.5', 'integer', '12.5'), ('+4', 'integer', '4'), ('-3', 'integer', '-3'),
                                           ('nan', 'integer', ''), ('inf', 'integer', '')])
def test_answer_of(raw, kind, want):
    assert R.answer_of(raw, kind, ['a', 'b', 'c', 'd'] if kind == 'mcq' else []) == want


@pytest.mark.parametrize('heading,want', [('Chapter 3: Laws of Motion', 'Laws of Motion'), ('Ch. 03 - Laws of Motion', 'Laws of Motion'),
                                          ('03 Laws of Motion', 'Laws of Motion'), ('Units and Measurements', 'Units and Measurements'),
                                          ('Chemical Bonding', 'Chemical Bonding'), ('3D Geometry', '3D Geometry'), ('2D Motion', '2D Motion')])
def test_bare(heading, want):
    assert R.bare(heading) == want


@pytest.mark.parametrize('subject,heading', [('Physics', 'Kinematics'), ('Physics', 'Chapter 5: Laws of Motion'), ('Chemistry', 'Redox Reactions and Electrochemistry'),
                                             ('Mathematics', 'Three Dimensional Geometry'), ('Mathematics', '3D Geometry'), ('Physics', 'KINEMATICS')])
def test_heading_to_unit(subject, heading):
    subj = subject
    u = unit_of(subj, key_of(R.bare(heading)))
    print(subject, heading, '->', u, R.unit_name(subj, u) if u else '')
    assert u, f'{heading} matched no official unit'


def test_inline_answers_do_not_swallow_a_later_chapters_key():
    # chapter 1 prints the answer beside each question; chapter 2 has its own key page at its end
    pages = [(1, _page([_q(1, ans='A'), _q(2, ans='B')], heading='Kinematics')),
             (2, _page([_q(1), _q(2)], heading='Laws of Motion')),
             (3, _page([], keys=[{'number': 1, 'answer': 'C'}, {'number': 2, 'answer': 'D'}], kind='answer_key'))]
    out = R.assemble(pages)
    got = [(q['heading'], q['number'], q['answer'], q['why']) for q in out]
    print('GOT', got)
    assert got == [('Kinematics', 1, 'A', ''), ('Kinematics', 2, 'B', ''), ('Laws of Motion', 1, 'C', ''), ('Laws of Motion', 2, 'D', '')]
