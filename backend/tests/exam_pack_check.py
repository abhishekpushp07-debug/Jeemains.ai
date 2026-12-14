"""TEST-ONLY (8 Dec 2026), Matched engine pocket 1: the exam pack. Proves (1) the JEE Main pack gives exactly today's answers: every
grade over the whole verdict space, every Difficulty / level, tags, printed keys and the pair check, against the live rule code
(matched_grade, matched_rubric, matched_ai.fingerprint) and against the 3,750 AITS cards of the preview DB (read only); (2) a made-up
TEST exam runs the whole pack path with its own subjects, formats, tags, scale, levels and grades; (3) a broken pack is refused;
(4) the engine names no exam; (5) nothing live uses the pack yet. Writes nothing anywhere. No AI.
Run: cd /app/backend && python3 tests/exam_pack_check.py   (add --no-db to skip the read-only preview-DB part)"""
import copy
import itertools
import json
import os
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
HAD_DB = 'MONGO_URL' in os.environ
os.environ.setdefault('MONGO_URL', 'mongodb://127.0.0.1:1')
os.environ.setdefault('DB_NAME', 'tejas_isolated_pack_check')
from tejas import exam_pack as E  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas import matched_grade as G  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:1200]), flush=True)


def same_outcome(f, g, *args):
    """Both give the same value, or both refuse (the same exception type)."""
    try:
        a = ('ok', f(*args))
    except Exception as e:  # noqa: BLE001
        a = ('err', type(e).__name__)
    try:
        b = ('ok', g(*args))
    except Exception as e:  # noqa: BLE001
        b = ('err', type(e).__name__)
    return a == b, (a, b)


P = E.load('jee-main')
check('1. the JEE Main pack loads and is listed', 'jee-main' in E.ids() and P.name and P.version == 1)

# ---------- 2. grades: the whole verdict space ----------
fields = list(G.WEIGHTS)
spaces = [('SAME', 'CLOSE', 'SWAPPED', 'DIFFERENT') if f == 'asked' else ('SAME', 'CLOSE', 'DIFFERENT') for f in fields]
n, bad = 0, []
for combo in itertools.product(*spaces):
    v = dict(zip(fields, combo))
    for sd, tr, mem in itertools.product((True, False), G.TRANSFER, (False, True)):
        n += 1
        if P.grade(v, sd, tr, mem) != G.grade(v, sd, tr, mem):
            bad.append((v, sd, tr, mem, P.grade(v, sd, tr, mem), G.grade(v, sd, tr, mem)))
check(f'2. grade: all {n:,} cases (every verdict set x same data x transfer x memory) give today\'s score and grade', not bad, bad[:3])
check('2. memory paper: never "Same question" in any case', all(P.grade(dict(zip(fields, c)), True, 'DIRECT', True)[1] != 'A' for c in itertools.product(*spaces)))
ok = all(same_outcome(P.pair_score, G.score, {**dict.fromkeys(fields, 'SAME'), f: 'SWAPPED'})[0] for f in fields)
check('2. SWAPPED outside "asked" refused exactly as today', ok)
check('2. two models: CONFIRMED / DISPUTED at the lower grade, as today', all(P.combine(a, b) == G.combine(a, b) for a in G.GRADES for b in G.GRADES))
rnd = random.Random(1208)
pay, diff = 0, []
for _ in range(4000):
    p = {'verdicts': {f: rnd.choice([rnd.choice(E.VERDICTS), {'v': rnd.choice(E.VERDICTS), 'why': 'TEST ' * rnd.randint(0, 80)}, 'MAYBE', None]) for f in fields if rnd.random() > 0.03},
         'transfer': rnd.choice(['DIRECT', 'ONE_STEP', 'NO', 'SOMETIMES', {'answer': 'DIRECT'}, None]), 'same_data': rnd.choice([True, False, 'yes', None]),
         'visual_checked': rnd.choice([True, False, None]), 'differences': ['TEST diff'] * rnd.randint(0, 15)}
    good, d = same_outcome(P.check_pair, G.check_pair, p)
    pay += 1
    if not good:
        diff.append(d)
check(f'2. the pair check: {pay:,} random AI replies accepted / refused exactly as today', not diff, diff[:2])
check('2. ladder, names, defaults, pool and weights are today\'s', P.ladder == G.LADDER and P.rung_names == G.NAMES and P.defaults == G.DEFAULTS
      and P.pool == G.POOL and list(P.fields.items()) == list(G.WEIGHTS.items()) and P.credit == G.CREDIT and P.rule == G.RULE and P.grade_order == G.GRADES)

# ---------- 3. Difficulty and level ----------
odd = [None, True, False, '', ' 7 ', '07', '100', '0100', '101', '-1', '5.0', 5.0, 5.5, 100.0, -0.0, 101, -1, 'abc', '१२', [], {}]
bad = []
for value in list(range(-3, 104)) + odd:
    if not same_outcome(P.level, R.level, value)[0] or P.level_name(value) != R.band(value):
        bad.append(value)
check('3. level: every value -3..103 and odd inputs give today\'s level and name', not bad, bad[:5])
bad = []
for i in range(60000):
    vals = {k: rnd.choice([rnd.randint(0, 100), rnd.randint(0, 100), str(rnd.randint(0, 100)), rnd.choice(odd)]) for k in R.INPUTS if rnd.random() > 0.01}
    if P.difficulty(vals) != R.difficulty(vals):
        bad.append(vals)
edges = [dict.fromkeys(R.INPUTS, x) for x in (0, 100, 50)] + [{**dict.fromkeys(R.INPUTS, 37), 'concept_depth': y} for y in range(0, 101)]
bad += [e for e in edges if P.difficulty(e) != R.difficulty(e)]
check('3. Difficulty: 60,000 random score sets + every edge give today\'s value, numerator and missing list', not bad, bad[:3])
check('3. the score fields are the AITS card\'s (Difficulty + 21)', P.score_fields == R.RATINGS and len(P.score_fields) == 22 and P.weights == R.WEIGHTS
      and P.bands == R.LEVELS and P.rubric == R.RUBRIC and P.levels_rule == R.LEVELS_RULE)

# ---------- 4. tags and printed keys ----------
bad = []
for _ in range(20000):
    raw = {f'F{i}': rnd.choice(['', None, ' TEST words ', 'x' * rnd.randint(390, 410), rnd.choice(['numbers', 'Text only', 'MATCH LIST', 'match_list', 'GRAPH', 'nope']), 42])
           for i in range(1, 11) if rnd.random() > 0.05}
    if rnd.random() < 0.02:
        raw = rnd.choice([None, 'TEST', [], 5])
    good, d = same_outcome(P.tags, A.fingerprint, raw)
    if not good:
        bad.append(d)
check('4. tags: 20,000 random tag sets cleaned / refused exactly like today\'s fingerprint', not bad, bad[:2])
check('4. tag fields, choices, required and the word-matching fields are today\'s', P.tag_fields == [f'F{i}' for i in range(1, 11)]
      and (P.tag_choices['F3'], P.tag_choices['F5'], P.tag_choices['F10']) == (A.F3, A.F5, A.F10) and P.tag_required == ['F1', 'F7']
      and [f'F{i}' for i in (1, 2, 4, 6, 7, 8, 9)] == list(P.tag_words))
fp = P.tags({f'F{i}': f'TEST concept words {i}' for i in range(1, 11)})
check('4. the words a card is matched on are today\'s', G.words(*P.tag_text(fp)) == A.fp_words(fp))
keys = ['A', 'b', ' c ', 'D', 'E', 'AB', 'Ａ', 'ß', '1', '-2.50', '−3', '1e2', '0.0', 'nan', 'inf', '', None, True, 7, 7.5, '٣', '12.000', '−0.0']
check('4. printed keys: MCQ letters and numbers normalised exactly as today', all(P.answer(f, k) == R.answer(f, k) for f in R.FORMATS for k in keys),
      [(f, k, P.answer(f, k), R.answer(f, k)) for f in R.FORMATS for k in keys if P.answer(f, k) != R.answer(f, k)][:4])
check('4. subjects and formats are today\'s', P.subjects == R.SUBJECTS and tuple(P.formats) == R.FORMATS and P.formats['mcq'] == 'ABCD')

# ---------- 5. preview DB samples (read only) ----------
if '--no-db' not in sys.argv and HAD_DB:
    import asyncio
    from tejas.db import db

    async def cards():
        out = []
        async for c in db.tejas_matched_cards.find({'difficulty.value': {'$type': 'int'}}, {'difficulty': 1}):
            out.append(c['difficulty'])
        return out
    ds = asyncio.run(cards())
    wrong = [d for d in ds if P.level(d['value']) != d.get('level') or (d.get('numerator') is not None and (d['numerator'] + P.weight_total // 2) // P.weight_total != d['value'])]
    check(f'5. preview DB: all {len(ds):,} AITS cards keep their Difficulty and level under the pack', ds and not wrong, wrong[:3])
else:
    print('SKIP 5. preview DB samples (no database given)')

# ---------- 6. a made-up exam runs the whole path ----------
T = E.from_data(json.loads((HERE / 'fixtures/exam_pack_test.json').read_text()))
check('6. TEST exam loads: own subjects, shift, sections, chapter list', T.subjects == ('TEST Alpha', 'TEST Beta') and T.shifts == ('TEST Morning',)
      and T.sections == {'test_bank': 'TEST bank', 'test_old': 'TEST old papers'} and T.chapters['families'][0]['family'] == 'TEST rays')
check('6. TEST exam Difficulty on its own 0-10 scale: (6*60+3*40+50)//100 = 5 -> "high"; 4 -> "low"; 11 refused',
      T.difficulty({'depth': 6, 'length': 3}) == (5, 480, []) and T.level(5) == 'high' and T.level(4) == 'low' and T.level(11) is None
      and T.difficulty({'depth': 11, 'length': 3})[2] == ['depth'] and T.score_fields == ('hardness', 'depth', 'length', 'picture_need'))
t = T.tags({'T1': ' TEST idea ', 'T2': 'picture', 'T3': 'TEST route', 'F1': 'ignored'})
check('6. TEST exam tags: its 3 fields only, its choices', t == {'T1': 'TEST idea', 'T2': 'PICTURE', 'T3': 'TEST route'} and T.tag_text(t) == ['TEST idea', 'TEST route'])
check('6. TEST exam tags: its required field empty -> refused', same_outcome(T.tags, lambda x: (_ for _ in ()).throw(ValueError()), {'T1': ''})[0])
check('6. TEST exam keys: 4-letter choices only; a number is refused (no numerical format)', T.answer('choice4', 'c') == 'C' and T.answer('choice4', 'E') is None
      and T.answer('numerical', '5') is None and T.answer('mcq', 'A') is None)
check('6. TEST exam grades: its own fields, rules, fallback and memory rule',
      T.grade({'idea': 'SAME', 'route': 'SAME'}, True, 'YES') == (100.0, 'X') and T.grade({'idea': 'SAME', 'route': 'SAME'}, True, 'YES', True) == (100.0, 'Y')
      and T.grade({'idea': 'CLOSE', 'route': 'CLOSE'}, False, 'NO') == (50.0, 'Y') and T.grade({'idea': 'DIFFERENT', 'route': 'SAME'}, True, 'YES') == (40.0, 'N')
      and T.combine('X', 'Y') == ('Y', 'DISPUTED') and T.rung_name('Z') == 'TEST family')
check('6. TEST exam: SWAPPED is not one of its verdicts', not same_outcome(T.check_pair, lambda p: None, {'verdicts': {'idea': 'SWAPPED', 'route': 'SAME'}, 'transfer': 'YES', 'same_data': True})[0])
check('6. the wall: a card of one exam is never owned by the other', T.owns({'exam': 'test-exam'}) and not T.owns({'exam': 'jee-main'})
      and P.owns({'exam': 'jee-main'}) and not P.owns({'exam': 'test-exam'}) and not P.owns({}) and not P.owns(None))

# ---------- 7. a broken pack is refused ----------
base = json.loads((HERE / 'fixtures/exam_pack_test.json').read_text())


def broken(edit):
    d = copy.deepcopy(base)
    edit(d)
    try:
        E.from_data(d)
    except E.PackError:
        return True
    return False


cases = {'no subjects': lambda d: d.update(subjects=[]), 'level bands fall': lambda d: d['levels'].update(bands=[[8, 'a', 'A'], [4, 'b', 'B']]),
         'bands stop short': lambda d: d['levels'].update(bands=[[4, 'a', 'A'], [9, 'b', 'B']]), 'weights do not fit inputs': lambda d: d['scores'].update(weights=[60]),
         'unknown verdict': lambda d: d['grading']['credit'].update(MAYBE=0.3), 'rule names unknown field': lambda d: d['grading']['grades'][1]['when'].update(close=['nope']),
         'rule word unknown': lambda d: d['grading']['grades'][1]['when'].update(often=True), 'memory grade unknown': lambda d: d['grading']['grades'][0].update(memory='Q'),
         'fallback in ladder': lambda d: d['grading'].update(ladder=['X', 'Y', 'N']), 'gate off the ladder': lambda d: d['grading']['defaults'].update(gate='Q'),
         'no required tag': lambda d: d['tags']['fields'][0].pop('required'), 'word field is a choice': lambda d: d['tags'].update(match_words=['T2']),
         'tag ids repeat': lambda d: d['tags']['fields'].append({'id': 'T1', 'name': 'x', 'kind': 'text', 'words': 3}), 'bad id': lambda d: d.update(id='TEST Exam!'),
         'swappable without SWAPPED': lambda d: d['grading'].update(swappable=['idea']), 'options lower case': lambda d: d['formats'].update(choice4={'options': 'abcd'})}
refused = {k: broken(f) for k, f in cases.items()}
check(f'7. {len(cases)} kinds of broken pack are refused with a reason', all(refused.values()), [k for k, v in refused.items() if not v])
check('7. a pack file whose id is not its name is refused; an unknown exam is refused', not (E.DIR / 'test-exam.json').exists() and broken(lambda d: None) is False
      and same_outcome(E.load, lambda x: (_ for _ in ()).throw(E.PackError()), 'neet-xyz')[0])

# ---------- 8. the engine names no exam; nothing live uses the pack yet ----------
ENGINE = [HERE.parent / 'tejas/exam_pack.py', HERE.parent / 'tejas/card_fields.py']
words = {P.name, P.id, *P.subjects, *P.sections.values(), *P.shifts, T.name, T.id, *T.subjects, *T.sections.values(),
         'JEE', 'NEET', 'BITSAT', 'Physics', 'Chemistry', 'Mathematics', 'Maths', 'Botany', 'Zoology', 'Biology', 'AITS', 'PYQ', 'High Chance',
         'Bloodline', 'Wing Fire', 'Astra', 'Matched'}
found = [(f.name, w) for f in ENGINE for w in words if re.search(r'(?<![A-Za-z])' + re.escape(w) + r'(?![A-Za-z])', f.read_text(), re.I)]
check('8. the engine files name no exam, subject, section or shift (all packs + a fixed list)', not found, found)
ALLOWED = {'yaad_fill.py', 'yaad_padhai.py', 'yaad_edit.py', 'yaad_sheet.py', 'card_student.py', 'exam_cards.py'}   # pocket 2: owner-only "Card banao"; pocket 4: owner-only database reading; Phase 2: the owner's card edit and card Excel; card_student: the student gate (Off at first, no student route of its own); Phase 3: owner-only exam packs and their databases
# Phase 103e: match the engine module by word (`exam_pack`), not the substring: syllabus.py / hc_syllabus.py only name the data folder
# `exam_packs/` (syllabus.py reads its chapter families since NeetLive Phase 27, deliberately; JeeLive's pack has none → empty; syllabus_iso27)
users = {p.name for p in (HERE.parent / 'tejas').glob('*.py') if p.name not in ('exam_pack.py', 'card_fields.py') and re.search(r'\bexam_pack\b', p.read_text())}
check('8. only the owner-only pockets read the pack (no student path)', users <= ALLOWED, users)

f = [x for x, ok in RESULTS if not ok]
print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
sys.exit(1 if f else 0)
