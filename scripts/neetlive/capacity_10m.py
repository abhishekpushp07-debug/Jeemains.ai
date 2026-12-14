"""Phase 91 (REQ-475/476): the 10,000,000-student arithmetic from the MEASURED per-request costs in memory/neetlive/CAPACITY_91.json
(tests/capacity_iso91.py) and the ESTIMATED load shape below. Every output row says which inputs are measured and which are estimates.
Prints the markdown tables used in memory/neetlive/CAPACITY_10M.md. Run: python /app/scripts/neetlive/capacity_10m.py"""
import json

M = json.load(open('/app/memory/neetlive/CAPACITY_91.json'))
P = M['paths']
STUDENTS = 10_000_000                                         # design target (not achieved)
# ---- the load shape of a NEET live day (ESTIMATES; see CAPACITY_10M.md › load shape) ---------------------------------------------
START_WINDOW_S = 120          # every student opens the paper in the first 2 minutes (capacity.py default start_window_seconds)
PICTURE_WINDOW_S = 600        # the pictures of the whole paper arrive over the first 10 minutes
SAVES_PER_STUDENT = 270       # 180 questions, about 1.5 saves each (answer + some changes / marks)
EXAM_S = 10_800               # 180 minutes
SUBMIT_WINDOW_S = 60          # everyone submits in the last minute (auto-submit at time up)
RESULT_WINDOW_S = 300         # results and leaderboard read over the 5 minutes after the end
PACK_PART = 16                # pictures per /assets/pack part (attempts.py limit)
HEADROOM = 1.5                # cores at ~66 % busy


def cost(paths):
    return {k: sum(P[p][k] for p in paths) for k in ('bytes_out_avg', 'bytes_in_avg', 'db_reads_per_req', 'db_writes_per_req', 'cpu_ms_per_req')}


pics = M['pictures']
pic_bytes = pics['question_picture_bytes']             # measured (TEST p35 paper, real crops)
pic_requests = -(-pics['question_pictures'] // PACK_PART)
polls = M['grading']['result_polls'] / M['students']    # measured result asks per student until ready
phases = [
    # name, requests per student, window (s), measured cost per student
    ('Start minute: session + preflight + start + paper open', 4, START_WINDOW_S, cost(['session_check', 'preflight', 'start', 'paper_open'])),
    ('Answer saves (steady, 180 min)', SAVES_PER_STUDENT, EXAM_S, {k: v * SAVES_PER_STUDENT for k, v in cost(['answer_save']).items()}),
    ('Submit + grading (last minute)', 1, SUBMIT_WINDOW_S, cost(['submit_and_grade'])),
    ('Result (asks counted with the measured polls; cost of the one ready answer)', polls, RESULT_WINDOW_S, cost(['result'])),
    ('Leaderboard (once each)', 1, RESULT_WINDOW_S, cost(['leaderboard'])),
]
rows = []
for name, req, win, c in phases:
    rows.append((name, STUDENTS * req / win, STUDENTS * c['bytes_out_avg'] / win, STUDENTS * (c['db_reads_per_req'] + c['db_writes_per_req']) / win,
                 STUDENTS * c['db_writes_per_req'] / win, STUDENTS * c['cpu_ms_per_req'] / 1000 / win))
print('| Window | Requests/s | Bytes/s out | DB ops/s (of which writes) | CPU cores busy (×1.5 headroom) |')
print('|---|---|---|---|---|')
for name, rps, bps, ops, w, cores in rows:
    print(f'| {name} | {rps:,.0f} | {bps / 1e9:,.2f} GB/s | {ops:,.0f} ({w:,.0f}) | {cores:,.0f} ({cores * HEADROOM:,.0f}) |')
print(f'| Pictures over the first {PICTURE_WINDOW_S // 60} min ({pic_requests} pack parts a student) | {STUDENTS * pic_requests / PICTURE_WINDOW_S:,.0f} | '
      f'{STUDENTS * pic_bytes / PICTURE_WINDOW_S / 1e9:,.1f} GB/s | (CDN: 0 if cached) | (CDN) |')
rss = max(M['worker_rss_mb'])
peak_cores = max(r[5] for r in rows) * HEADROOM
print(f'\nPeak cores (×1.5): {peak_cores:,.0f} → workers of 1 core each: {peak_cores:,.0f}; memory at the measured {rss:.0f} MB a worker: {peak_cores * rss / 1024:,.0f} GB')
print(f'MongoDB connections at a pool of 20 a worker: {peak_cores * 20:,.0f}')
day = {'pictures': STUDENTS * (pic_bytes + 0), 'paper (start + open)': STUDENTS * (P['start']['bytes_out_avg'] + P['paper_open']['bytes_out_avg']),
       'results': STUDENTS * P['result']['bytes_out_avg'] * polls / max(polls, 1), 'saves (responses)': STUDENTS * SAVES_PER_STUDENT * P['answer_save']['bytes_out_avg']}
print('\nEgress per live day (TB):', {k: round(v / 1e12, 2) for k, v in day.items()}, 'total', round(sum(day.values()) / 1e12, 1))
print('Single-pod measured ceilings (req/s at the measured concurrency, %d workers):' % M['workers'], {k: v['rps_at_concurrency'] for k, v in P.items()})
