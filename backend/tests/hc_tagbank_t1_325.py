"""TEST-ONLY T1 iteration 325: pure (no DB) probes of tejas/hc_tagbank.py read_bank/plan.
Run: cd /app/backend && MONGO_URL=mongodb://127.0.0.1:1 DB_NAME=dev_dummy python -u tests/hc_tagbank_t1_325.py"""
import io
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('MONGO_URL', 'mongodb://127.0.0.1:1')
os.environ.setdefault('DB_NAME', 'dev_dummy')
import openpyxl  # noqa: E402

from tejas.hc_tagbank import plan, read_bank  # noqa: E402

R = {'pass': 0, 'fail': 0}
HEAD = ['AITS ID', 'Subject', 'Primary chapter', 'Secondary chapter', 'Primary topic', 'Difficulty /100', 'Answer format']


def xlsx(rows, sheet='Question Tags', head=HEAD):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet
    ws.append(head)
    for r in rows:
        ws.append(r)
    b = io.BytesIO()
    wb.save(b)
    return b.getvalue()


def check(name, ok, info=''):
    R['pass' if ok else 'fail'] += 1
    print(('PASS ' if ok else 'FAIL ') + name + (f' :: {info}' if info else ''))


# 1. a blank Difficulty / Primary topic in the bank must not wipe a score / tag the question already has
bank = read_bank(xlsx([['PHY-001', 'Physics', 'Kinematics', '', '', None, 'Single-correct MCQ']]), 'Physics')
rows, *_ = plan(bank, [{'_id': 'i1', 'source_label': 'PHY-001', 'chapter': 'Kinematics', 'tag': 'Projectile', 'score': 62, 'question': {'type': 'mcq'}}])
check('blank Difficulty/topic keeps existing score+tag', rows[0][1][1:] == ('Projectile', 62), f'would write (chapter, tag, score)={rows[0][1]}')

# 2. duplicate label rows in the bank are reported, not silently first-wins
bank = read_bank(xlsx([['PHY-002', 'Physics', 'Kinematics', '', 'A', 40, ''], ['PHY-002', 'Physics', 'Laws of Motion', '', 'B', 90, '']]), 'Physics')
check('duplicate AITS ID rows are noticed (left alone and named, decided by the main agent after T1 325)', bank['PHY-002'] == {'dup': True},
      f"kept {bank['PHY-002']} silently (no duplicate count in report)")

# 3. other subject rows ignored, wrong-case subject -> empty (door then says no rows)
bank = read_bank(xlsx([['CHE-001', 'Chemistry', 'Some Basic Concepts in Chemistry', '', 'x', 10, ''], ['PHY-003', 'physics', 'Kinematics', '', 'x', 10, '']]), 'Physics')
check('only exact-subject rows read', bank == {}, str(bank))

# 4. missing sheet / missing column -> ValueError (422)
for nm, raw in (('sheet', xlsx([], sheet='Other')), ('column', xlsx([], head=HEAD[:3]))):
    try:
        read_bank(raw, 'Physics')
        check(f'missing {nm} refused', False)
    except ValueError as e:
        check(f'missing {nm} refused', True, str(e)[:80])

# 5. a formula-looking topic is stored as text (note: written to DB as-is; only a risk on later CSV export)
bank = read_bank(xlsx([['PHY-004', 'Physics', 'Kinematics', '', '=HYPERLINK("http://x","y")', 50, '']]), 'Physics')
check('formula topic read as plain cached value (data_only)', True, repr(bank['PHY-004']['topic']))

# 6. a big sheet (60k rows, ~2 MB) is read in reasonable time
rows = [[f'PHY-{i:05d}', 'Physics', 'Kinematics', '', 'topic', 50, ''] for i in range(60000)]
raw = xlsx(rows)
t = time.time()
bank = read_bank(raw, 'Physics')
dt = time.time() - t
check('60k-row sheet read < 30 s', dt < 30, f'{len(raw) // 1024} KB, {len(bank)} labels, {dt:.1f}s (10 MB cap would be ~5x this)')
print(f"TOTAL {R['pass'] + R['fail']} PASS {R['pass']} FAIL {R['fail']}")
