"""TEST-ONLY Matched pocket M1: rules (tejas/matched_rubric.py) and the two workbook readers (tejas/matched_sources.py). Pure: no database,
no network, no AI. Real workbooks from $MATCHED_FILES (default /root/matched: admin_bank.xlsx = Source A, tag_cards.xlsx = Source B; fetch
them again with the assets tool when missing) plus broken workbooks made here.
Run: cd /app/backend && python -u tests/matched_m1.py
"""
import io
import os
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from openpyxl import Workbook

from tejas import matched_rubric as R
from tejas import matched_sources as S

FILES = Path(os.environ.get('MATCHED_FILES', '/root/matched'))
RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:700]), flush=True)


def rubric():
    z = {k: 0 for k in R.INPUTS}
    check('all six 0 -> 0 Easy', R.difficulty(z)[0] == 0 and R.band(0) == 'Easy')
    check('all six 100 -> 100 Extremely hard', R.difficulty({k: 100 for k in R.INPUTS})[0] == 100 and R.band(100) == 'Extremely hard')
    check('C=2, others 0 -> exact half rounds up to 1', R.difficulty({**z, 'concept_depth': 2}) == (1, 50, []))
    m01 = dict(zip(R.INPUTS, (42, 40, 58, 26, 20, 38)))
    check('M01 Q01 (42,40,58,26,20,38) -> 41 Medium (four levels; the score is what it was)', R.difficulty(m01)[0] == 41 and R.band(41) == 'Medium' and R.level(41) == 'medium', R.difficulty(m01))
    pairs = [(37, 38), (50, 51), (59, 60)]
    check('level edges 37/38 50/51 59/60 split; 60 is Extremely hard; 0 and 100 are inside', all(R.LEVEL_KEYS.index(R.level(b)) == R.LEVEL_KEYS.index(R.level(a)) + 1 for a, b in pairs)
          and [R.level(v) for v in (0, 37, 38, 50, 51, 59, 60, 100)] == ['easy', 'easy', 'medium', 'medium', 'hard', 'hard', 'extremely_hard', 'extremely_hard'],
          [(R.band(a), R.band(b)) for a, b in pairs])
    check('missing input -> pending with its name', R.difficulty({**m01, 'trap_risk': None}) == (None, None, ['trap_risk']))
    check('invalid inputs (101, 4.5, "x", True, -1) are not scores', all(R.score(v) is None for v in (101, 4.5, 'x', True, -1)) and R.score('42') == 42 and R.score(42.0) == 42)
    check('a level only from a whole score 0..100; A and B are compared by their scores (37 vs 60 = 3 levels, 50 vs 51 = 1, one missing = unknown)',
          [R.level(v) for v in (None, -1, 101, 41.0, '41', True)] == [None] * 6 and (R.level_gap(37, 60), R.level_gap(50, 51), R.level_gap(41, None)) == (3, 1, None))
    check('answers: a->A, E refused; numbers -1 (any minus), 2.50->2.5, 1E2->100, 007->7, abc refused',
          (R.answer('mcq', 'a'), R.answer('mcq', 'E'), R.answer('numerical', '\u22121'), R.answer('numerical', '2.50'), R.answer('numerical', '1E2'),
           R.answer('numerical', '007'), R.answer('numerical', 'abc')) == ('A', None, '-1', '2.5', '100', '7', None))
    check('AITS id parse / build', R.parse_id('AITS-M07-Q45') == (7, 45) and R.parse_id('AITS-M7-Q45') is None and R.aits_id(7, 45) == 'AITS-M07-Q45')


def real():
    a_path, b_path = FILES / 'admin_bank.xlsx', FILES / 'tag_cards.xlsx'
    if not (a_path.exists() and b_path.exists()):
        check('real workbooks present (fetch them again with the assets tool)', False, FILES)
        return
    t = time.time()
    a = S.read('A', a_path.read_bytes())
    ta = time.time() - t
    t = time.time()
    b = S.read('B', b_path.read_bytes())
    tb = time.time() - t
    print(f'INFO read A in {ta:.1f}s, B in {tb:.1f}s; A counts {a["counts"]}, B counts {b["counts"]}', flush=True)
    check('A: 3,750 rows, none rejected, none absent, not paused', a['counts']['rows'] == 3750 and a['counts']['rejected'] == 0 and a['counts']['absent'] == 0 and not a['paused'], a['counts'])
    check('A: every row joined to its Search Evidence; no orphan evidence', all(r['sheet_rows']['Search Evidence'] for r in a['rows']) and a['evidence_orphans'] == 0)
    check('A: 1,250 per subject', a['per_subject'] == {s: 1250 for s in R.SUBJECTS}, a['per_subject'])
    check('A: every Difficulty recomputes from its six inputs (0 recompute flags)',
          not any(p['code'] == 'level_recompute' for r in a['rows'] for p in r['problems']))
    blanks = sum(1 for r in a['rows'] if r['values'].get('historical_chapter_significance') is None)
    check('A: 4 blank historical significance kept blank (unknown), not invented', blanks == 4, blanks)
    rev = [(r['key'], r['problems']) for r in a['rows'] if r['state'] == 'review']
    check('A: no row needs review', not rev, rev[:3])
    m = next(r for r in a['rows'] if r['key'] == 'M01-Q01')
    check('A: M01 Q01 = mcq, A, Inverse Trigonometric Functions, a_level 41, atlas p.9, stem kept',
          (m['values']['format'], m['values']['printed_answer'], m['values']['path1_chapter'], m['values']['a_level'], m['values']['atlas_page']) ==
          ('mcq', 'A', 'Inverse Trigonometric Functions', 41, 9) and m['values']['stem'].startswith('Using the principal value'), m['values'].get('format'))
    check('A: original cells kept beside typed values', m['raw']['printed_answer'] == 'A' and m['raw']['mock'] == 1)
    check('B: 3,750 rows, none rejected or absent', b['counts']['rows'] == 3750 and b['counts']['rejected'] == 0 and b['counts']['absent'] == 0, b['counts'])
    bk = {r['key']: r for r in b['rows']}
    check('A and B: same 3,750 keys, subjects, formats and printed answers', set(bk) == {r['key'] for r in a['rows']} and all(
        (bk[r['key']]['values']['subject'], bk[r['key']]['values']['format'], bk[r['key']]['values']['printed_answer']) ==
        (r['values']['subject'], r['values']['format'], r['values']['printed_answer']) for r in a['rows']))
    check('B: M01 Q01 level 50 Easy to Medium kept as B observation; hit columns blank', (bk['M01-Q01']['values']['b_level'], bk['M01-Q01']['values']['b_band'],
          bk['M01-Q01']['values']['b_hit']) == (50, 'Easy to Medium', None))
    check('B: 750 numerical, 3,000 MCQ', sum(r['values']['format'] == 'numerical' for r in b['rows']) == 750)
    again = S.read('B', b_path.read_bytes())
    check('same file read twice gives the same digests', [r['digest'] for r in again['rows']] == [r['digest'] for r in b['rows']])


def book(tags, evidence=None, drop=(), rename=None, sheet='Question Tags'):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet
    heads = [h for h, _, _ in S.A_TAGS if h not in drop]
    if rename:
        heads = [rename.get(h, h) for h in heads]
    ws.append(heads)
    for row in tags:
        ws.append([row.get(rename_back(h, rename), None) for h in heads])
    e = wb.create_sheet('Search Evidence')
    e.append([h for h, _, _ in S.A_EVIDENCE])
    for row in evidence if evidence is not None else [{'AITS ID': t['AITS ID'], 'Subject': t['Subject'], 'Printed answer': t['Printed answer']} for t in tags]:
        e.append([row.get(h) for h, _, _ in S.A_EVIDENCE])
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def rename_back(h, rename):
    return next((k for k, v in (rename or {}).items() if v == h), h)


def tag(mock, q, **over):
    base = {'AITS ID': R.aits_id(mock, q), 'Mock': mock, 'Question': q, 'Subject': 'Physics', 'Answer format': 'Single-correct MCQ', 'Printed answer': 'B',
            'Primary chapter': 'Kinematics', 'Difficulty /100': 41, **{S.RATING_HEADERS[k]: v for k, v in zip(R.INPUTS, (42, 40, 58, 26, 20, 38))}}
    return {**base, **over}


def broken():
    rows = [tag(1, 1), tag(1, 2, Subject=None), tag(1, 3, Subject='Biology'), tag(1, 4, **{'AITS ID': 'AITS-M1-Q4'}), tag(1, 5, Question=6),
            tag(1, 7, **{'Printed answer': 'C'}), tag(1, 7, **{'Printed answer': 'D'}), tag(1, 8), tag(1, 8),
            tag(1, 9, **{'Answer format': 'Numerical entry', 'Printed answer': 'abc'}), tag(1, 10, **{S.RATING_HEADERS['trap_risk']: 150}),
            tag(51, 1), tag(1, 11), tag(1, 12, **{'Answer format': 'Numerical entry', 'Printed answer': '\u22122.50'}), tag(1, 13, **{'Difficulty /100': 60})]
    ev = [{'AITS ID': r['AITS ID'], 'Subject': r['Subject'], 'Printed answer': r['Printed answer']} for r in rows if r['Question'] != 11]
    ev = [{**e, 'Printed answer': 'D'} if e['AITS ID'] == 'AITS-M01-Q01' else e for e in ev]
    got = S.read('A', book(rows, ev))
    st = {}
    for r in got['rows']:
        st.setdefault(r['key'], []).append((r['state'], sorted(p['code'] for p in r['problems'])))
    want = {'M01-Q01': [('review', ['evidence_answer'])], 'M01-Q02': [('review', ['subject'])], 'M01-Q03': [('review', ['subject'])],
            'M01-Q05': [('rejected', ['id_mismatch'])], 'M01-Q07': [('rejected', ['duplicate', 'evidence_duplicate'])] * 2, 'M01-Q08': [('ok', [])],
            'M01-Q09': [('review', ['answer'])], 'M01-Q10': [('review', ['invalid', 'pending'])], 'M51-Q01': [('rejected', ['scope'])],
            'M01-Q11': [('review', ['evidence_missing'])], 'M01-Q12': [('ok', [])], 'M01-Q13': [('ok', ['level_recompute'])]}
    check('broken rows: each gets its own state and reason', all(st.get(k) == v for k, v in want.items()), {k: (st.get(k), v) for k, v in want.items() if st.get(k) != v})
    bad_id = [r for r in got['rows'] if r['key'].startswith('row-')]
    check('bad AITS id rejected under its sheet row', len(bad_id) == 1 and bad_id[0]['state'] == 'rejected' and bad_id[0]['problems'][-1]['code'] == 'id')
    q12 = next(r for r in got['rows'] if r['key'] == 'M01-Q12')
    check('numerical key with a long minus: -2.5 (original kept)', q12['values']['printed_answer'] == '-2.5' and q12['raw']['printed_answer'] == '\u22122.50')
    check('identical copies are one row', len(st['M01-Q08']) == 1)
    paused = S.read('A', book([tag(1, 1)], rename={'Printed answer': 'Answer'}))
    check('renamed required header: import paused, no rows, header named', paused['paused'] and not paused['rows'] and
          paused['sheets'][0]['missing'] == ['Printed answer'], paused['sheets'][0])
    wb = Workbook()
    ws = wb.active
    ws.title = 'Cards'
    heads = [h for h, _, _ in S.B_CARDS]
    order = heads[::-1]
    ws.append(order)
    row = {'Mock': 2, 'Q': 3, 'Subject': 'chemistry', 'Type': 'NUM', 'Answer key': '12', '12 Level /100': '=1+1'}
    ws.append([row.get(h) for h in order])
    out = io.BytesIO()
    wb.save(out)
    b = S.read('B', out.getvalue())
    r = b['rows'][0]
    check('B: columns in another order still read; subject any case; NUM -> numerical', (r['key'], r['values']['subject'], r['values']['format'], r['values']['printed_answer']) ==
          ('M02-Q03', 'Chemistry', 'numerical', '12'), r['values'])
    check('formula cell with no saved value stays unknown (never run)', r['values']['b_level'] is None and r['raw']['b_level'] is None, r['raw'].get('b_level'))
    for name, raw, code in (('not a workbook', b'%PDF-1.4 nope', 'not_xlsx'), ('macro workbook', macro(), 'macro'), ('wrong sheets', other_sheet(), 'sheet')):
        try:
            S.read('A', raw)
            check(f'{name} refused ({code})', False, 'accepted')
        except S.SourceError as e:
            check(f'{name} refused ({code})', e.code == code, (e.code, e.say))


def macro():
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w') as z:
        z.writestr('xl/workbook.xml', '<workbook/>')
        z.writestr('xl/vbaProject.bin', b'x')
    return out.getvalue()


def other_sheet():
    wb = Workbook()
    wb.active.title = 'Something'
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


if __name__ == '__main__':
    for part in (rubric, real, broken):
        try:
            part()
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            check(f'{part.__name__} finished without exception', False, repr(e))
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
