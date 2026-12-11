"""TEST-ONLY Phase 37a (REQ-325..327, 329, 330; JRN-300, 301, 303 (draft), 304): the TEST PYQ "NEET UG PYQ · 2025" pasted with its printed key,
the answer-key import (A–D per row, others refused with a reason), the key-mismatch report decided by the owner (never auto-picked), the PYQ kind,
the one-paper-a-year and duplicate warnings (saving still works), a mock written one question at a time with a picture (stored under the site's
neetlive/ root, never cached), and a pasted paper split without AI (10 clear questions, 1 ambiguous block held with its reason).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/pyq_write_iso37.py   (drops only its own disposable database)
"""
import asyncio, io, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from tejas import structure  # noqa: E402
import tejas_storage as S  # noqa: E402

DB, SUBJ = H.TDB, ['Physics', 'Chemistry', 'Botany', 'Zoology']
NO_KEY = 100          # printed key leaves this one out: the import fills it
DIFF = {5: 'imported', 77: 'printed'}   # the two printed keys the imported key disagrees with, and the owner's choice


def printed(n):
    return 'ABCD'[(n * 7) % 4]


def pyq_text():
    out = []
    for i, s in enumerate(SUBJ):
        out.append(s)
        for n in range(i * 45 + 1, i * 45 + 46):
            out += [f'{n}. TEST NEET 2025 {s} question {n}: choose the keyed option.', '(1) first', '(2) second', '(3) third', '(4) fourth']
    out.append('Answer Key')
    out.append('  '.join(f"{n}. ({'ABCD'.index(printed(n)) + 1})" for n in range(1, 181) if n != NO_KEY))
    return '\n'.join(out)


def imported_key():
    rows = []
    for n in range(1, 181):
        k = printed(n)
        if n in DIFF:
            k = 'ABCD'[('ABCD'.index(k) + 1) % 4]
        rows.append(f'{n}, {"E" if n == 9 else k}')
    return '\n'.join(rows)


def png():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (320, 160), 'white'); d = ImageDraw.Draw(im); d.rectangle((20, 20, 300, 140), outline='black', width=3); d.text((40, 70), 'TEST figure', fill='black')
    b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()


PASTE = '\n'.join(sum(([f'{n}. TEST pasted Botany question {n}?', '(A) one', '(B) two', '(C) three', '(D) four', f"Answer: {'ABCD'[n % 4]}"] for n in range(1, 11)), [])
                  + ['11. TEST two questions run together: which is right?', '(A) one', '(B) two', '(C) three', '(D) four', '(A) again one', '(B) again two', 'Answer: A'])


async def written(own, sid, **body):
    r = await own.post(f'/api/admin/master/types/{sid}/written', json=body); return r.status_code, r.json()


async def doc(i):
    return await DB.tejas_sets.find_one({'id': i})


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own37'); rev, _ = await mkstaff('reviewer', 'rev37')
    # ---- B / E: the TEST PYQ with its printed key
    st, p1 = await written(own, 'neet-ug:pyq', title='TEST NEET UG PYQ 2025', year=2025, exam_date='2025-05-04')
    s1 = await doc(p1['id'])
    check('B/E the TEST PYQ is made under NEET UG › PYQ as the PYQ kind, titled "NEET UG PYQ · 2025", Draft, no warning yet', st == 200 and s1['test_kind'] == 'pyq' and s1['master_pyq'] is True
          and s1['pyq_year'] == 2025 and s1.get('display_title') == 'NEET UG PYQ · 2025' and s1['status'] == 'draft' and p1['warnings'] == [], (st, s1.get('display_title'), p1.get('warnings')))
    r = await own.post(f"/api/admin/master/written/{p1['id']}/paste", json={'text': pyq_text()})
    s1 = await doc(p1['id']); qs = s1['questions']
    check('B the pasted paper: 180 questions, 45 a subject, printed (1)–(4) keys as A–D', r.status_code == 200 and len(qs) == 180 and [sum(q['subject'] == s for q in qs) for s in SUBJ] == [45] * 4
          and all(q['answer'] == printed(q['number']) for q in qs if q['number'] != NO_KEY), (r.status_code, r.text[:160], len(qs)))
    check(f'B Q{NO_KEY} has no printed key: marked to fix', qs[NO_KEY - 1]['flag'] == 'No answer was found for it.', qs[NO_KEY - 1]['flag'])
    # ---- C / D: key import, rows checked, the mismatch report
    bad = await rev.post(f"/api/admin/master/written/{p1['id']}/key-import", json={'text': imported_key()})
    check('C only the owner imports a key (reviewer 403)', bad.status_code == 403, bad.status_code)
    r = await own.post(f"/api/admin/master/written/{p1['id']}/key-import", json={'text': imported_key() + '\n181, A\n12, B\nhello'}); rep = r.json()
    rej = {x.get('number', x['row']): x['reason'] for x in rep.get('rejected', [])}
    check("C/JRN-300 'E' is refused with its reason", rej.get(9) == "Key 'E' is not A–D. NEET UG answer keys are A, B, C or D.", rej.get(9))
    check('C a number outside the paper, a second row for a question, and a line with no key are refused with reasons', rej.get(181, '').startswith('Question 181 is not in this paper')
          and rej.get(12, '').startswith('A row for question 12 is already') and any('like "12, B"' in v for v in rej.values()), rej)
    check('C the 176 agreeing rows change nothing; the missing key is filled from the import', r.status_code == 200 and rep['same'] == 176 and rep['filled'] == [NO_KEY], (rep.get('same'), rep.get('filled')))
    check('D/JRN-300 the mismatch report lists both differences: number, printed key, imported key', [(m['number'], m['printed'], m['imported']) for m in rep['mismatches']] ==
          [(n, printed(n), 'ABCD'[('ABCD'.index(printed(n)) + 1) % 4]) for n in sorted(DIFF)], rep['mismatches'])
    s1 = await doc(p1['id']); qs = s1['questions']
    check('D never auto-picked: both questions keep the printed key until the owner decides', all(qs[n - 1]['answer'] == printed(n) for n in DIFF), [qs[n - 1]['answer'] for n in DIFF])
    check(f'C Q{NO_KEY} now has its key and is no longer marked', qs[NO_KEY - 1]['answer'] == printed(NO_KEY) and not qs[NO_KEY - 1]['flag'], (qs[NO_KEY - 1]['answer'], qs[NO_KEY - 1]['flag']))
    bad = await own.post(f"/api/admin/master/written/{p1['id']}/key-import/decide", json={'choices': [{'number': 6, 'use': 'imported'}]})
    check('D a question not in the report cannot be decided (422)', bad.status_code == 422, (bad.status_code, bad.text[:100]))
    dup = await own.post(f"/api/admin/master/written/{p1['id']}/key-import/decide", json={'choices': [{'number': 5, 'use': 'printed'}, {'number': 5, 'use': 'imported'}]})
    check('D the same question twice in one decision is refused (422, nothing saved)', dup.status_code == 422 and (await doc(p1['id']))['key_import']['mismatches'] != [], (dup.status_code, dup.text[:100]))
    r = await own.post(f"/api/admin/master/written/{p1['id']}/key-import/decide", json={'choices': [{'number': n, 'use': u} for n, u in DIFF.items()]}); rep = r.json()
    s1 = await doc(p1['id']); qs = s1['questions']
    check("D/JRN-300 the owner's choice is saved: Q5 takes the imported key, Q77 keeps the printed one; nothing left to decide",
          r.status_code == 200 and qs[4]['answer'] == rep['decided'][0]['imported'] and qs[76]['answer'] == printed(77) and rep['mismatches'] == []
          and [(d['number'], d['use']) for d in rep['decided']] == list(DIFF.items()) and s1['key_import']['decided'][0]['by'], (r.status_code, rep.get('decided')))
    check("D an answer-key-only solution follows the chosen key", qs[4]['solution'] == f"Answer: {qs[4]['answer']}.", qs[4]['solution'])
    check('D the decision is in the audit log', await H.tdbmod.audits.count_documents({'resource': p1['id'], 'action': 'Key report decided'}) == 1)
    # ---- F / T: a second 2025 PYQ warns, still saves
    st, p2 = await written(own, 'neet-ug:pyq', title='TEST NEET UG PYQ 2025 copy', year=2025)
    kinds = {w['kind']: w for w in p2.get('warnings', [])}
    check('F/JRN-301 a second 2025 PYQ: the one-paper-a-year warning shows and the save works', st == 200 and 'one_a_year' in kinds and 'one paper a year' in kinds['one_a_year']['message']
          and await doc(p2['id']), p2)
    check('T/JRN-301 …and the duplicate warning (same title "NEET UG PYQ · 2025") names the first paper', 'duplicate' in kinds and kinds['duplicate']['ids'] == [p1['id']], kinds.get('duplicate'))
    s2 = await doc(p2['id'])
    check('E/JRN-301 the second paper is the PYQ kind too', s2['test_kind'] == 'pyq' and s2['master_pyq'] is True and s2['catalog_section_id'] == 'neet-ug:pyq', s2.get('test_kind'))
    st, p3 = await written(own, 'neet-ug:pyq', title='TEST NEET UG PYQ 2024', year=2024)
    check('F a 2024 paper gets no warning', st == 200 and p3['warnings'] == [], p3.get('warnings'))
    # ---- G / H / N: a mock written one question at a time, one with a picture
    st, w = await written(own, 'neet-ug:mocks', title='TEST NEET written mock')
    wid = w['id']
    up = await own.post(f'/api/admin/master/written/{wid}/images', files={'file': ('fig.png', png(), 'image/png')}); fid = up.json().get('id')
    f = await DB.tejas_files.find_one({'id': fid}) or {}
    check('H the picture is saved as a PNG file of this mock with its hash', up.status_code == 200 and f.get('set_id') == wid and len(f.get('sha256', '')) == 64, (up.status_code, up.text[:120]))
    check('H/JRN-303 it is stored under the site root neetlive/', S._rooted(f.get('path', '')).startswith('neetlive/'), S._rooted(f.get('path', '')))
    img = await own.get(f'/api/admin/master/written/{wid}/images/{fid}')
    check('H the owner sees the private picture, never cached (private, no-store)', img.status_code == 200 and img.headers.get('cache-control') == 'private, no-store', img.headers.get('cache-control'))
    saved = []
    for n, (subj, extra) in enumerate([('Physics', {'image': fid}), ('Botany', {}), ('Zoology', {})], 1):
        body = {'subject': subj, 'type': 'mcq', 'text': f'TEST written {subj} question {n}', 'options': [{'text': t} for t in ('one', 'two', 'three', 'four')], 'answer': 'ABCD'[n], **extra}
        r = await own.put(f'/api/admin/master/written/{wid}/questions', json=body); saved.append((r.status_code, r.json().get('number')))
    ws = await doc(wid)
    check('G/JRN-303 each question saves on its own (Q1, Q2, Q3)', saved == [(200, 1), (200, 2), (200, 3)] and len(ws['questions']) == 3, saved)
    check('H the written question carries its picture', [r['file_id'] for r in ws['questions'][0]['q_refs']] == [fid] and ws['file_ids'] == [fid], ws['questions'][0]['q_refs'])
    r = await own.put(f'/api/admin/master/written/{wid}/questions', json={'subject': 'Mathematics', 'type': 'mcq', 'text': 'x', 'options': [{'text': t} for t in 'abcd'], 'answer': 'A'})
    check('G a subject outside NEET UG is refused', r.status_code == 422, r.status_code)
    r = await own.put(f'/api/admin/master/written/{wid}/questions', json={'subject': 'Physics', 'type': 'integer', 'text': 'x', 'answer': '4'})
    check('G NEET UG is MCQ only: a numerical question is refused', r.status_code == 422, (r.status_code, r.text[:100]))
    check('N the written mock is a Draft under Mock Tests', ws['status'] == 'draft' and ws['catalog_section_id'] == 'neet-ug:mocks' and ws['written'] is True, ws['status'])
    # ---- I: pasted paper split without AI
    st, pp = await written(own, 'neet-ug:mocks', title='TEST NEET pasted paper')
    r = await own.post(f"/api/admin/master/written/{pp['id']}/paste", json={'text': PASTE, 'subject': 'Botany'}); ps = (await doc(pp['id']))['questions']
    clear = ps[:10]
    check('I/JRN-304 10 clear questions split correctly (text, four options, key)', r.status_code == 200 and len(ps) == 11 and all(not q['flag'] and len(q['options']) == 4 and q['answer'] == 'ABCD'[q['number'] % 4]
          and q['text'] == f"TEST pasted Botany question {q['number']}?" for q in clear), [(q['number'], q['flag'], q['answer']) for q in ps])
    check('I/JRN-304 the ambiguous block is held with its reason (two option sets in one block)', ps[10]['flag'].startswith('Two sets of options are in one block'), ps[10]['flag'])
    r = await own.post(f"/api/admin/master/written/{pp['id']}/paste", json={'text': '1. TEST three options only?\n(A) a\n(B) b\n(C) c\nAnswer: A', 'subject': 'Botany'})
    ps = (await doc(pp['id']))['questions']
    check('I a NEET block with three options is held: four are needed', ps[-1]['flag'] == 'NEET UG questions have four options (A)–(D); this block has 3.', ps[-1]['flag'])
    check('I/JRN-304 no AI call in import, key report, writing or splitting', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
