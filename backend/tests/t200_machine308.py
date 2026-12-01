"""TEST-ONLY iteration 308: the main machine's second cut for Score 200 (t200_machine). No database.
A real Bloodline page agrees; a cut that leaves part of the question out, a missing option picture, a picture outside its box,
missing boxes and a held machine cut are each caught. Run: cd /app/backend && python -u tests/t200_machine308.py
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fitz  # noqa: E402

from tejas.book_pdf import run  # noqa: E402
from tejas.t200_machine import _request, machine_cuts, verdict  # noqa: E402
from tejas.t200_read import read_question  # noqa: E402

SRC = Path('/root/p2/t200src/Bloodline_Question_Bank.pdf')
RESULTS = []


def check(name, ok, info=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {info}'))


def main():
    raw = SRC.read_bytes()
    doc = fitz.open(stream=raw, filetype='pdf')
    items, p = {}, 1
    while len(items) < 6 and p <= len(doc):
        it = read_question(doc[p - 1], p)
        if it.get('id') and not it['problems'] and (it['format'] == 'mcq' or not any(x['format'] == 'integer' for x in items.values())):
            items[it['id']] = it
        p += 1
    got = machine_cuts(raw, items)
    check(f'{len(items)} real questions (MCQ and numerical): both cuts agree', len(got) == len(items) and not any(got.values()), got)
    it = next(x for x in items.values() if x['format'] == 'mcq')
    page = doc[it['page'] - 1]
    path = '/tmp/t200_machine308.pdf'
    Path(path).write_bytes(raw)
    cut = run(path, [_request(page, it)])[0]['cut']
    check('the machine cut itself agrees', verdict(it, cut, page) == '', verdict(it, cut, page))
    half = copy.deepcopy(cut)
    r = half['pieces']['q']['rect']
    r[3] = r[1] + (r[3] - r[1]) * 0.4
    check('a question picture that leaves printed lines out is caught', 'sawaal ka kuch chhapa hissa' in verdict(it, half, page), verdict(it, half, page))
    gone = copy.deepcopy(cut)
    gone['pieces'].pop('C')
    check('a missing option picture is caught', verdict(it, gone, page) == 'option C ki picture machine ne nahi banayi', verdict(it, gone, page))
    wide = copy.deepcopy(cut)
    wide['pieces']['A']['rect'][3] += 0.08
    check('an option picture spilling outside its box is caught', verdict(it, wide, page) == 'option A ki picture apne box se bahar', verdict(it, wide, page))
    few = copy.deepcopy(cut)
    few['frames'] = few['frames'][:2]
    check('the machine finding fewer boxes is caught', verdict(it, few, page).startswith('machine ko 2 box mile'), verdict(it, few, page))
    check('a held machine cut is caught', verdict(it, {'status': 'held', 'reason': 'TEST'}, page).startswith('machine ne nahi kaata'))
    Path(path).unlink()


if __name__ == '__main__':
    main()
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
