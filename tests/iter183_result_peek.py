"""iter183: read-only — the website's result of the Wing Fire Mock 1 attempt, per answered question (GET only)."""
import json, httpx
S = json.load(open('/tmp/sc_attempt_9000004281.json'))
H = {'X-JL-Sid': S['sid']}
r = httpx.get('http://localhost:8001/api/jl/attempts/' + S['attempt'] + '/results?score_version=original', headers=H, timeout=60).json()
d = r.get('data', r)
print('top keys:', sorted(d.keys())[:40])
print('summary:', {k: d.get(k) for k in ('score', 'maximum', 'correct', 'wrong', 'incorrect', 'skipped', 'attempted')}, d.get('summary'))
for q in d.get('questions') or []:
    if q.get('response') not in (None, ''):
        print(q['number'], q['type'], 'resp', repr(q.get('response')), 'norm', repr(q.get('normalized_response')), 'answer', repr(q.get('answer')), 'accepted', q.get('accepted_answers'), 'outcome', q.get('outcome'), 'marks', q.get('marks'), 'disp', q.get('disposition'), 'reason', q.get('reason_code'))
