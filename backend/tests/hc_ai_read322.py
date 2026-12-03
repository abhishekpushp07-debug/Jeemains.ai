"""TEST-ONLY iteration 322 (Phase 5A pocket 1, pure, no DB, no paid AI): joining AI-read pages into High Chance questions.
Run: cd /app/backend && python -u tests/hc_ai_read322.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import H  # noqa: E402,F401  (the isolated test DB, before any tejas module)
from pydantic import ValidationError  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {detail}'), flush=True)


def q(n, kind='mcq', answer='', box=(0.1, 0.1, 0.9, 0.3), cont=False, opts=4, text=None):
    return {'number': n, 'type': kind, 'text': text or f'Question {n}', 'options': [f'o{i}' for i in range(opts)] if kind == 'mcq' else [],
            'box': list(box), 'continues': cont, 'answer': answer}


def page(kind='questions', heading='', qs=(), keys=(), sols=(), cont=None):
    return {'kind': kind, 'heading': heading, 'continued_box': cont, 'questions': list(qs),
            'keys': [{'number': n, 'answer': a} for n, a in keys], 'solutions': [{'number': n, 'box': [0, 0, 1, .5]} for n in sols]}


def main():
    check('keys: B, (b), 2 -> B for MCQ; (1)-(4) read A-D; 5 on a 4-option MCQ is no key',
          [R.answer_of(x, 'mcq', ['a'] * 4) for x in ('B', '(b)', '2', '(4)', '5', '')] == ['B', 'B', 'B', 'D', '', ''])
    check('numerical keys: 12, +3.5, -2 kept; "4-5" or words are no key',
          [R.answer_of(x, 'integer', []) for x in ('12', '+3.5', '-2', '4-5', 'none')] == ['12', '3.5', '-2', '', ''])
    pages = [(1, page(heading='Kinematics', qs=[q(1), q(2, 'integer'), q(3, cont=True)])),
             (2, page(cont=[0, 0, 1, .2], qs=[q(4, answer='(c)')])),
             (3, page(heading='Laws of Motion', qs=[q(1), q(2)])),
             (4, page('answer_key', keys=[(1, 'A'), (2, '7'), (3, '(2)'), (4, 'C')])),
             (5, page('answer_key', keys=[(1, 'D'), (2, 'B')])),
             (6, page('solutions', sols=[1, 2]))]
    out = R.assemble(pages)
    by = {(x['heading'], x['number']): x for x in out}
    check('six questions in two runs (numbering starts again with the new chapter heading)', len(out) == 6
          and [k for k in by] == [('Kinematics', 1), ('Kinematics', 2), ('Kinematics', 3), ('Kinematics', 4), ('Laws of Motion', 1), ('Laws of Motion', 2)], list(by))
    check('a question running onto the next page keeps both pieces', by[('Kinematics', 3)]['boxes'] == [(1, [0.1, 0.1, 0.9, 0.3]), (2, [0, 0, 1, .2])])
    check('a printed answer beside the question is kept; the later key agrees', by[('Kinematics', 4)]['answer'] == 'C' and by[('Kinematics', 4)]['why'] == '')
    check('keys all at the end, in chapter order: the first set fills the first chapter, the next the second (never twice)',
          [by[('Kinematics', 1)]['answer'], by[('Kinematics', 2)]['answer'], by[('Kinematics', 3)]['answer'], by[('Laws of Motion', 1)]['answer'],
           by[('Laws of Motion', 2)]['answer']] == ['A', '7', 'B', 'D', 'B'])
    check('solutions go to the earliest question of that number still without one', by[('Kinematics', 1)]['solutions'] == [(6, [0, 0, 1, .5])]
          and by[('Laws of Motion', 1)]['solutions'] == [])
    end = R.assemble([(1, page(heading='A', qs=[q(1), q(2)])), (2, page('answer_key', keys=[(1, 'A'), (2, 'B')])), (3, page(heading='B', qs=[q(1), q(2)])),
                      (4, page('answer_key', keys=[(1, 'C'), (2, 'D')]))])
    check('keys printed after each chapter go to that chapter', [x['answer'] for x in end] == ['A', 'B', 'C', 'D'], [x['answer'] for x in end])
    bad = R.assemble([(1, page(qs=[q(1, answer='A'), q(2), q(3, opts=1, answer='A')])), (2, page('answer_key', keys=[(1, 'B')]))])
    check('nothing dropped quietly: a key that disagrees, no key, too few options each say why',
          [x['why'] for x in bad] == ['Answer key alag-alag mili', 'Jawab nahi mila', 'Options poore nahi'], [x['why'] for x in bad])
    check('no inner fields leak', all(not ({'open', 'conflict', 'keyed', 'raw'} & set(x)) for x in out))
    try:
        R.PageRead.model_validate({**page(qs=[q(1)]), 'extra': 1})
        strict = False
    except ValidationError:
        strict = True
    try:
        R.PageRead.model_validate(page(qs=[{**q(1), 'box': [0, 1]}]))
        box = False
    except ValidationError:
        box = True
    check('AI output that breaks the form is refused (an extra field, a box without 4 numbers)', strict and box)
    calls = []

    async def fake(system, text, images, schema):
        calls.append(text)
        return {'units': [5, 0, 99][:len(text.splitlines())]}

    R.ASK[0] = fake
    qs = [{'heading': 'Kinematics', 'text': 'a car'}, {'heading': 'Newton laws of motion', 'text': 'a block'}, {'heading': '', 'text': 'x'},
          {'heading': 'My Notes', 'text': 'y'}, {'heading': '', 'text': 'z'}]
    got = asyncio.run(R.chapters('Physics', qs))
    check('chapter: a printed heading that is an official unit is used without AI; the rest go to AI in one call',
          got[0]['chapter'] == 'Kinematics' and len(calls) == 1 and len(calls[0].splitlines()) == len([x for x in qs if x['heading'] in ('', 'My Notes')])
          + (0 if R.unit_of('Physics', R.key_of('Newton laws of motion')) else 1), [x['chapter'] for x in got])
    check('AI unit 5 -> its official name, 0 or a wrong number -> "" (Chapter nahi diya)',
          R.unit_name('Physics', 5) in [x['chapter'] for x in got] and '' in [x['chapter'] for x in got], [x['chapter'] for x in got])
    R.ASK[0] = None
    check('headings: "Chapter 3: Laws of Motion", "Ch. 03 - Kinematics", "03 Optics", "Unit 2 Kinematics" lose their prefix; a plain name stays',
          [R.bare(x) for x in ('Chapter 3: Laws of Motion', 'Ch. 03 - Kinematics', '03 Optics', 'Unit 2 Kinematics', 'Laws of Motion')]
          == ['Laws of Motion', 'Kinematics', 'Optics', 'Kinematics', 'Laws of Motion'])
    f = [n for n, ok in RESULTS if not ok]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    main()
