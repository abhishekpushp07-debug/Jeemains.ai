"""TEST-ONLY: engine cost of score() for a 180-question NEET paper (check_policies overhead). No DB."""
import os, sys, time, statistics, uuid
sys.path.insert(0, '/app/backend')
from tejas.scoring import score, check_policies
qs = [{'id': str(uuid.uuid4()), 'number': n + 1, 'type': 'mcq', 'subject': 'S%d' % (n // 45), 'answer': 'ABCD'[n % 4]} for n in range(180)]
a = {'rules': {'correct': 4, 'wrong': -1, 'skipped': 0}, 'questions': qs, 'answers': {q['id']: {'value': 'A'} for q in qs}, 'started_at': 0, 'submitted_at': 100}
t = []
for _ in range(50):
    s = time.perf_counter(); score(a); t.append((time.perf_counter() - s) * 1000)
c = []
for _ in range(200):
    s = time.perf_counter(); check_policies(qs); c.append((time.perf_counter() - s) * 1000)
print('score() median ms', round(statistics.median(t), 2), 'check_policies median ms', round(statistics.median(c), 4))
