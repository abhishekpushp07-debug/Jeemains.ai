# Load run `r3_storm_3000` (storm)

Disposable DB `tejas_isolated_book170_l101fa37e4` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 6.47 GB · 4 uvicorn workers, 2 generator processes, window 180 s (a 180-minute paper compressed ×60.0). Infra: none. Chaos: none. Students: 3000 (sign-up 15.5 s before t0). Run: 267.5 s.

**Answers lost: 0** of 486036 · **score differences: 0** of 3000 attempts (on the phone's result: 0) · student-visible errors 0 · calm states 665

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| live_status | 6999 | 10150.2 | 55337.7 | 82672.5 | 122811.8 |
| pack | 3001 | 7626.7 | 59228.1 | 94541.9 | 132061.6 |
| paper_open | 3313 | 9834.2 | 61162.3 | 96602.8 | 150222.9 |
| preflight | 3002 | 4730.8 | 29777.3 | 61309.7 | 144758.7 |
| result | 3891 | 13172.5 | 55130.9 | 72590.9 | 91625.7 |
| save | 5205 | 15129.3 | 69696.3 | 95119.9 | 151767.5 |
| signup | 3000 | 398.8 | 593.4 | 602.4 | 681.5 |
| start | 3000 | 6044.1 | 41662.8 | 85176.1 | 152231.8 |
| status | 6392 | 9347.8 | 52208.5 | 80822.4 | 138185.1 |
| submit | 3000 | 19743.9 | 70522.1 | 80610.1 | 93108.1 |

DB ops (mongod `top`, this DB only): {'queries': 112675, 'getmore': 0, 'insert': 13748, 'update': 26115, 'remove': 0, 'commands': 32707, 'read_ms': 32378, 'write_ms': 83889, 'per_student': 61.7}
DB ops per student by collection: {'tejas_attempts': 15.82, 'tejas_jobs': 9.83, 'tejas_phone_profiles': 8.15, 'tejas_sessions': 7.15, 'tejas_ledgers': 4.08, 'tejas_class_entries': 2.72, 'tejas_sets': 2.09, 'tejas_audits': 2.0, 'tejas_preflight': 1.0, 'tejas_reviews': 1.0, 'tejas_score_versions': 1.0, 'tejas_feed_meta': 0.73, 'tejas_attempt_timeline': 0.68, 'tejas_board_counts': 0.68, 'tejas_board_meta': 0.68, 'tejas_class_stats': 0.68, 'tejas_users': 0.68, 'tejas_catalog_sections': 0.53, 'tejas_catalog_exams': 0.48, 'tejas_series': 0.4, 'tejas_feed_log': 0.25, 'tejas_feed_nonces': 0.25, 'tejas_feed_rate': 0.25, 'tejas_site_flags': 0.22, 'tejas_series_schedule': 0.09, 'tejas_live_day': 0.08, 'tejas_operations': 0.07, 'tejas_feed_items': 0.05, 'tejas_live_minutes': 0.04, 'tejas_guides': 0.02, 'tejas_hc_settings': 0.01, 'tejas_choice_papers': 0.0, 'tejas_choice_settings': 0.0, 'tejas_hc_items': 0.0, 'tejas_matched_mocks': 0.0, 'tejas_matched_shifts': 0.0, 'tejas_matched_students': 0.0, 'tejas_yaad_cards': 0.0, 'tejas_packs': 0.0, 'tejas_profiles': 0.0, 'tejas_student_packs': 0.0}
Worker CPU: {'worker_cpu_s': 405.1, 'ms_per_student': 135.0, 'worker_util': 0.379, 'rss_peak_mb': [250, 244, 248, 245]}
Generator CPU share (1.0 = one core busy): [0.78, 0.785]
Events: {'batches re-sent': 255, 'calm 503 live_status': 5, 'calm 503 pack retried': 1, 'calm 503 paper_open retried': 4, 'calm 503 preflight retried': 2, 'calm 503 result': 653, 'reloads': 309, 'save batches': 4950, 'started': 3000, 'submitted': 3000}
Codes: {'live_status 200': 6994, 'live_status 503': 5, 'pack 200': 3000, 'pack 503': 1, 'paper_open 200': 3309, 'paper_open 503': 4, 'preflight 200': 3000, 'preflight 503': 2, 'result 200': 3000, 'result 202': 238, 'result 503': 653, 'save 200': 5205, 'signup 200': 3000, 'start 200': 3000, 'status 200': 6392, 'submit 202': 3000}
Devices: {'total': 3000, 'slow_4g': 750, 'reload': 309, 'offline_blip': 305, 'failed': Counter()}
Timeline: [[182.2, 'window closed: boards open']]
Live day vs tool: {'dashboard': {'starts': 3000, 'saves': 5205, 'submits': 3000}, 'tool': {'starts': 3000, 'saves': 5205, 'submits': 3000}, 'off_pct': {'starts': 0.0, 'saves': 0.0, 'submits': 0.0}, 'minutes_covered': 5}
Puller: {'rounds': 47, 'calls': 756, 'errors': {'RuntimeError(\'catalogue: 503 {"data":null,"error":{"code":"capacity_busy","messa': 1}, 'mismatches': 0, 'items': 4}
Crawler: {'requests': 3512, 'codes': {200: 3501, 503: 11}, 'p50': 6.4, 'p95': 112.9}
