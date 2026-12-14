"""TEST-ONLY T1 independent probe for Phase 23 (pure functions, no DB writes): profile, choice minutes, chapter_time, High Chance caps,
NEET upload rules, Score 650 engine rules under the NEET profile, worst-case submit body size. Run: cd /app/backend && python -u tests/p23_probe_t1.py"""
import json, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = []


def check(name, ok, info=''):
    R.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name, '' if ok else info, flush=True)


from tejas import exam_profile as EP, choice, high_chance, chapter_time, structure, t200_read, t200_engine  # noqa: E402
from fastapi import HTTPException  # noqa: E402
SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']
p = EP.profile()
check('profile NEET subjects/paper/per/score', (list(p['subjects']), p['paper'], p['per_subject'], p['score_name'], p['score_target'], p['score_max']) == (SUBJ, 180, 45, 'Score 650', 650, 720), p)
check('choice.MINUTES P1.4 C1.0 B0.8 Z0.8', dict(choice.MINUTES) == {'Physics': 1.4, 'Chemistry': 1.0, 'Botany': 0.8, 'Zoology': 0.8}, dict(choice.MINUTES))
check('chapter_minutes(s,10) 14/10/8/8', [chapter_time.chapter_minutes(s, 10) for s in SUBJ] == [14, 10, 8, 8], [chapter_time.chapter_minutes(s, 10) for s in SUBJ])
check('chapter_minutes Mathematics -> None under NEET', chapter_time.chapter_minutes('Mathematics', 10) is None)


def refused(fn, arg):
    try:
        fn(arg); return None
    except HTTPException as e:
        return e.status_code


check('asked_counts 50 each (200) -> 422', refused(high_chance.asked_counts, {s: 50 for s in SUBJ}) == 422)
check('asked_counts 45 each (180) accepted', refused(high_chance.asked_counts, {s: 45 for s in SUBJ}) is None, refused(high_chance.asked_counts, {s: 45 for s in SUBJ}))
check('asked_counts 46 Physics + 44 others (=178, one over 45) -> 422', refused(high_chance.asked_counts, {'Physics': 46, 'Chemistry': 44, 'Botany': 44, 'Zoology': 44}) == 422)
check('asked_counts 1 Botany accepted', refused(high_chance.asked_counts, {'Physics': 0, 'Chemistry': 0, 'Botany': 1, 'Zoology': 0}) is None)
check('asked_counts all zero -> 422', refused(high_chance.asked_counts, {s: 0 for s in SUBJ}) == 422)
print('cap_counts 50 each ->', high_chance.cap_counts({s: 50 for s in SUBJ}))
check('RULE_EXAMS has NEET UG, PARSER_EXAMS does not', 'NEET UG' in structure.RULE_EXAMS and 'NEET UG' not in structure.PARSER_EXAMS, (structure.RULE_EXAMS, structure.PARSER_EXAMS))
check('EXAM_RULES NEET UG (180,4,-1)', structure.EXAM_RULES.get('NEET UG') == (180, 4, -1))
check('JEE rules intact', structure.EXAM_RULES.get('JEE Main') == (180, 4, -1), structure.EXAM_RULES.get('JEE Main'))
check('t200_read map 45/subject', [t200_read.subject_of(n) for n in (1, 45, 46, 90, 91, 135, 136, 180, 181, 0)] == ['Physics', 'Physics', 'Chemistry', 'Chemistry', 'Botany', 'Botany', 'Zoology', 'Zoology', None, None])
# Score 650 engine hard-rule check on a perfect NEET-shaped paper (180 single-correct MCQs, 45 a subject)
rows = [{'qid': f'X-{n}', 'subject': SUBJ[n // 45], 'format': 'mcq', 'credited': False, 'alloc': 'a', 'bin': 'b', 'route': None} for n in range(180)]
recipe = {s: {'cells': [('a', 'b', 45)]} for s in SUBJ}
try:
    issues = t200_engine.check_paper(recipe, rows)
except Exception as e:  # noqa: BLE001
    issues = [repr(e)]
print('t200_engine.check_paper issues on a NEET-shaped paper:', issues[:8])
check('Score 650 engine: a NEET-shaped 180 MCQ paper passes the hard-rule check (no 20 MCQ + 5 numerical rule)', not any('numerical' in x or 'figure' in x for x in issues), issues[:8])
# worst realistic submit body: 200 events, 36-char ids, full-precision floats, 30-char v on answer events
t = 1796876032.123456
ev = [{'n': 99000 + i, 'k': 'v', 'q': str(uuid.uuid4()), 'a': t + i * 3.3333333, 'b': t + i * 3.3333333 + 2.7777777} for i in range(140)]
ev += [{'n': 99140 + i, 'k': 'a', 'q': str(uuid.uuid4()), 'a': t + 900 + i * 1.123456789, 'v': '-12345678901234567890.12345678'} for i in range(60)]
size = len(json.dumps({'timeline': {'sid': 'dev-' + 'x' * 36, 'events': ev}, 'manual': True}).encode())
print('worst-realistic submit body bytes', size, 'limit', 48 * 1024)
check('worst-realistic 200-event submit fits 48 KB', size <= 48 * 1024, size)
print(f'TOTAL {len(R)} PASS {sum(o for _, o in R)} FAIL {sum(not o for _, o in R)}')
