"""TEST-ONLY iteration 305: makes the app sync pack's generated parts in /app/handoff/website_to_app/ — five Excel templates (header row
from the website's own column lists, one clearly marked example row each), each checked by the website's own reader (the same code
the owner's dry run uses), the column list (COLUMNS.md) and the samples (namuna/) cut from tests/namuna_*305.py's raw answers.
Reads no database. Run: cd /app/backend && python tests/sync_pack305.py
"""
import io
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / '.env')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from openpyxl import Workbook

from tejas import high_chance as HC
from tejas import matched_rubric as R
from tejas import matched_sources as MS
from tejas import question_versions as QV
from tejas import shift_papers as SP

PACK = Path('/app/handoff/website_to_app')
XL, NAMUNA, RAW = PACK / 'excel_namune', PACK / 'namuna', Path('/root/p2/namuna305/raw')
SIX = {'concept_depth': 45, 'reasoning_load': 40, 'execution_load': 35, 'recall_demand': 30, 'interpretation': 30, 'trap_risk': 25}
NOTE = ('NAMUNA (example) row: sirf dikhane ke liye. Asli sheet mein is row ki jagah apni rows likhiye. '
        'Pehli row (headers) bilkul waise hi rakhiye; column ka kram badal sakte hain, naam nahi.')


def book(sheets):
    """sheets: [(name, headers, [row dict by header])]; a last 'Padhiye' sheet says what the example row is."""
    wb = Workbook()
    wb.remove(wb.active)
    for name, heads, rows in sheets:
        ws = wb.create_sheet(name)
        ws.append(list(heads))
        for r in rows:
            ws.append([r.get(h) for h in heads])
    wb.create_sheet('Padhiye').append([NOTE])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def source_a():
    heads = [h for h, _, _ in MS.A_TAGS]
    level = R.difficulty(SIX)[0]
    row = {'AITS ID': 'AITS-M01-Q01', 'Mock': 1, 'Question': 1, 'Subject': 'Mathematics', 'Primary chapter': 'NAMUNA Inverse Trigonometric Functions',
           'Primary topic': 'NAMUNA Principal branches', 'Primary subtopic': 'NAMUNA Principal-value equations', 'Difficulty /100': level,
           'Difficulty band': R.band(level), 'Answer format': 'Single-correct MCQ', 'Question style': 'Theoretical', 'Printed answer': 'A',
           **{MS.RATING_HEADERS[k]: v for k, v in SIX.items()}}
    ev = [h for h, _, _ in MS.A_EVIDENCE]
    erow = {'AITS ID': 'AITS-M01-Q01', 'Subject': 'Mathematics', 'Decisive concept': 'NAMUNA: principal value ki range pehle dekho',
            'Traps or distractors': 'NAMUNA: range bhool kar seedha cancel karna', 'Shortcut or strategy': 'NAMUNA: graph se range',
            'Decisive step detail': 'NAMUNA: sin⁻¹(sin x) = x sirf [−π/2, π/2] mein', 'Printed answer': 'A'}
    return book([('Question Tags', heads, [row]), ('Search Evidence', ev, [erow])])


def source_b(mock=1, q=1, subject='Mathematics', answer='A'):
    heads = [h for h, _, _ in MS.B_CARDS]
    row = {'Mock': mock, 'Q': q, 'Subject': subject, 'Type': 'MCQ', 'Class': '12', 'Style': 'Theoretical', 'Skill': 'Concept',
           'Chapter': 'NAMUNA chapter', 'Topic': 'NAMUNA topic', 'Subtopic': 'NAMUNA subtopic', '12 Level /100': 45, 'Level band': 'Medium',
           'Concept gist': 'NAMUNA: ek line mein sawaal ka mool vichar', 'Answer key': answer}
    return book([('Cards', heads, [row])])


def hc_tags():
    heads = ['id', 'number', 'chapter', 'tag', 'score']   # Phase 2 (3 Dec): the download carries each question's id; the sheet goes by id
    return book([('High chance tags', heads, [{'id': 'hc-phy-a1b2c3d4e5f6', 'number': 1, 'chapter': 'NAMUNA Rotational Motion', 'tag': 'NAMUNA torque about a point', 'score': 55},
                                             {'id': 'hc-phy-0f1e2d3c4b5a', 'number': 2, 'chapter': 'NAMUNA Ray Optics', 'tag': '', 'score': None}])])


def shift_levels():
    heads = ['Question', 'Subject', 'Difficulty /100', '12 Level /100', *(MS.RATING_HEADERS[k] for k in R.INPUTS)]
    return book([('Levels', heads, [{'Question': 1, 'Subject': 'Physics', 'Difficulty /100': 45},
                                    {'Question': 2, 'Subject': 'Chemistry', **{MS.RATING_HEADERS[k]: v for k, v in SIX.items()}},
                                    {'Question': 3, 'Subject': 'Mathematics', '12 Level /100': 62}])])


def dry_runs(files):
    """What the website's own reader says of each template: (file, ok, words)."""
    out = []
    for name in ('Source_A_namuna.xlsx', 'Source_B_namuna.xlsx'):
        rep = MS.read('A' if '_A_' in name else 'B', files[name])
        ok = not rep['paused'] and rep['counts']['rejected'] == 0 and rep['counts']['ok'] == 1
        out.append((name, ok, (f"paused {rep['paused']}; rows {rep['counts']['rows']}, ok {rep['counts']['ok']}, review {rep['counts']['review']}, "
                               f"rejected {rep['counts']['rejected']}; extra sheets skipped: {', '.join(rep['skipped_sheets']) or '-'}")))
    cards, bad = QV.cards_from(QV.read(files['Badle_150_namuna.xlsx']))
    out.append(('Badle_150_namuna.xlsx', not bad and len(cards) == 1, (f"{len(cards)} row ready ({cards[0]['_id'] if cards else '-'}, level "
                                                                        f"{cards[0]['difficulty']['level'] if cards else '-'}); problems: {bad or '-'}")))
    rows = HC.sheet_rows(HC.read_sheet(files['High_chance_tags_namuna.xlsx']), {'hc-phy-a1b2c3d4e5f6': 'hc-1', 'hc-phy-0f1e2d3c4b5a': 'hc-2'}, {1: 'hc-9', 2: 'hc-8'})
    out.append(('High_chance_tags_namuna.xlsx', [r[0] for r in rows] == ['hc-1', 'hc-2'], f'{len(rows)} rows ready by id: ' + '; '.join(f'#{n} tag "{t}" score {s}' for n, (_, _, t, s) in enumerate(rows, 1))))
    name, rows = SP.read(files['Shift_level_namuna.xlsx'])
    got = SP.rows_of(rows, [{'id': f'q{n}', 'number': n, 'subject': s} for n, s in ((1, 'Physics'), (2, 'Chemistry'), (3, 'Mathematics'))])
    out.append(('Shift_level_namuna.xlsx', len(got) == 3, f'sheet "{name}"; ' + '; '.join(f"Q{v['n']} score {v['score']} -> {v['level']}" for v in got.values())))
    return out


def columns_md(results):
    req_a = set(MS.SHEETS['A']['Question Tags'][1])
    lines = ['# Excel namune: columns aur website ki apni jaanch', '',
             'Yeh file `backend/tests/sync_pack305.py` ne website ke code ki column list se banayi hai. Har namuna website ke usi reader se jaancha gaya',
             'jo Owner ka "dry run" chalata hai. Column ka naam bilkul aisa hi likhiye (bade-chhote akshar aur extra space se farak nahi padta).', '',
             '## Website ki jaanch (dry run) ka nateeja', '', '| File | Theek? | Website ne kya kaha |', '| --- | --- | --- |']
    lines += [f'| `{f}` | {"haan" if ok else "NAHI"} | {w} |' for f, ok, w in results]
    lines += ['', '## 1. Source A (`Source_A_namuna.xlsx`) — sheet "Question Tags"', '', 'Zaroori (*): ' + ', '.join(sorted(req_a)), '',
              '| Column | Field | Kis tarah ka |', '| --- | --- | --- |']
    lines += [f"| {h}{' *' if h in req_a else ''} | `{f}` | {k} |" for h, f, k in MS.A_TAGS]
    lines += ['', 'Sheet "Search Evidence" (zaroori: AITS ID). Har "Question Tags" row ki ek hi evidence row, AITS ID se judi:', '',
              '| Column | Field | Kis tarah ka |', '| --- | --- | --- |']
    lines += [f"| {h}{' *' if h == 'AITS ID' else ''} | `{f}` | {k} |" for h, f, k in MS.A_EVIDENCE]
    req_b = set(MS.SHEETS['B']['Cards'][1])
    lines += ['', '## 2. Source B (`Source_B_namuna.xlsx`) — sheet "Cards"', '', 'Zaroori (*): ' + ', '.join(sorted(req_b)), '',
              '| Column | Field | Kis tarah ka |', '| --- | --- | --- |']
    lines += [f"| {h}{' *' if h in req_b else ''} | `{f}` | {k} |" for h, f, k in MS.B_CARDS]
    lines += ['', '## 3. Badle hue 150 sawaal (`Badle_150_namuna.xlsx`)', '',
              'Wahi AITS card workbook: Source A ("Question Tags" + "Search Evidence") ya Source B ("Cards"). Sirf badle hue pate (Mock, Q) ki rows,',
              f'{QV.MAX_ROWS} tak. Ek bhi galat row ho to koi row nahi lagti (sab ya kuch nahi). Namuna Source B roop mein hai.', '',
              '## 4. High chance tags (`High_chance_tags_namuna.xlsx`) — pehli sheet', '',
              '| Column | Zaroori | Kya |', '| --- | --- | --- |',
              '| id | haan (ya number) | sawaal ka pakka id; Super Admin › High chance › "Sheet download (id ke saath)" se aata hai. Sheet id se lagti hai, number se nahi |',
              '| number (ya q, q no, question no, no) | id na ho to | list mein sawaal ka number; list badalne par khisak sakta hai, isliye sirf number wali sheet par chetavni |',
              '| chapter (ya chapter name) | haan | 120 akshar tak |', '| tag | nahi | 120 akshar tak; app ko `concept` naam se, 40 akshar tak |',
              '| score (ya difficulty) | column haan, cell khaali chal sakta | 0–100 poora number; level isi se (0–37 Easy, 38–50 Medium, 51–59 Hard, 60+ Extremely hard) |',
              '', 'Chhodi jaane wali rows (ginti dry run mein): jiska chapter, tag aur score teeno khaali hon; jiska sawaal list se hat chuka ho.',
              '', '## 5. 2027 Jan Attempt / NTA level sheet (`Shift_level_namuna.xlsx`)', '',
              'Sheet "Question Tags" ya "Cards" ho to woh, warna pehli sheet. Ek row = paper ka ek sawaal (printed number se).', '',
              '| Column | Zaroori | Kya |', '| --- | --- | --- |',
              '| Question (ya Q, Q no, Question number, Number, No) | haan | sawaal ka number; ek hi aisa column |',
              '| Subject | nahi | likha ho to sawaal ke subject se milna chahiye, warna us sawaal ka level nahi lagta |',
              '| Difficulty /100 | ek score chahiye | 0–100 |', '| 12 Level /100 | ek score chahiye | 0–100 (Difficulty /100 na ho to) |']
    lines += [f'| {MS.RATING_HEADERS[k]} | chhe ke chhe, ya ek bhi nahi | 0–100; chhe hon to score website ka formula banata hai |' for k in R.INPUTS]
    lines += ['', 'Formula (chhe score): floor((25·C + 24·R + 21·E + 10·F + 10·I + 10·T + 50) / 100). Band ka likha naam kabhi nahi padha jaata; level hamesha score se.']
    return '\n'.join(lines) + '\n'


def cut(name, f):
    d = json.loads((RAW / f'{name}.json').read_text())
    return f(d)


def namune():
    about = json.loads((RAW / 'about.json').read_text())
    first = lambda d: {'updated_at': d['updated_at'], 'questions': d['questions'][:1], **({'cards': d['cards']} if d.get('cards') else {})}
    keep = ('id', 'number', 'subject', 'topic', 'type', 'difficulty', 'difficulty_source', 'band', 'level')
    level = lambda d: {'questions': [{k: q[k] for k in keep if k in q} for q in d['questions'][:3]],
                       'difficulty': {k: d['difficulty'][k] for k in ('medium', 'unlock', 'sources') if k in d['difficulty']},
                       'compare_by_level': (d.get('compare') or {}).get('by_level')}
    out = {'01_tags_chapter_test': cut('door_chapter_test', first), '02_tags_student_choice': cut('door_student_choice', first),
           '03_tags_misfire_mock': cut('door_misfire_mock', first), '04_tags_high_chance': cut('door_high_chance', lambda d: d),
           '05_level_chapter_test_analysis': cut('analysis_chapter_test', level), '06_level_pyq_analysis_medium': cut('analysis_pyq', level),
           '07_matched_shift': cut('matched_shift', lambda d: {**d, 'items': d['items'][:1]})}
    NAMUNA.mkdir(parents=True, exist_ok=True)
    for k, v in out.items():
        (NAMUNA / f'{k}.json').write_text(json.dumps(v, indent=2, ensure_ascii=False) + '\n')
    return about


def main():
    XL.mkdir(parents=True, exist_ok=True)
    files = {'Source_A_namuna.xlsx': source_a(), 'Source_B_namuna.xlsx': source_b(), 'Badle_150_namuna.xlsx': source_b(1, 51, 'Chemistry', 'B'),
             'High_chance_tags_namuna.xlsx': hc_tags(), 'Shift_level_namuna.xlsx': shift_levels()}
    for name, raw in files.items():
        (XL / name).write_bytes(raw)
    results = dry_runs(files)
    (XL / 'COLUMNS.md').write_text(columns_md(results))
    about = namune()
    for f, ok, w in results:
        print(('PASS ' if ok else 'FAIL ') + f + ' :: ' + w)
    print('namuna from real card', about['real_card'], 'on', about['on_card'])


if __name__ == '__main__':
    main()
