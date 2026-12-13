# Load run `r8_storm_2000_after` (storm)

Disposable DB `tejas_isolated_book170_l101c40386` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 6.71 GB · 4 uvicorn workers, 2 generator processes, window 180 s (a 180-minute paper compressed ×60.0). Infra: none. Chaos: none. Students: 2000 (sign-up 10.7 s before t0). Run: 229.3 s.

**Answers lost: 0** of 324040 · **score differences: 0** of 2000 attempts (on the phone's result: 0) · student-visible errors 0 · calm states 547

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| live_status | 12532 | 2.8 | 21319.0 | 43363.2 | 76363.1 |
| pack | 2000 | 3770.4 | 19679.1 | 40321.0 | 65954.5 |
| paper_open | 2210 | 3562.2 | 23155.5 | 46934.6 | 79919.6 |
| preflight | 2039 | 3015.4 | 21717.8 | 28696.0 | 59103.0 |
| result | 3268 | 6288.8 | 28728.7 | 40055.5 | 54591.2 |
| save | 4869 | 7443.6 | 36777.1 | 52195.7 | 69290.8 |
| signup | 2000 | 399.8 | 502.4 | 583.7 | 604.1 |
| start | 2000 | 3656.4 | 19398.8 | 31717.2 | 89142.0 |
| status | 12284 | 6.0 | 17553.8 | 35983.9 | 65814.2 |
| submit | 2000 | 8627.1 | 36303.2 | 42647.8 | 50855.0 |

DB ops (mongod `top`, this DB only): {'queries': 84420, 'getmore': 0, 'insert': 10084, 'update': 16190, 'remove': 0, 'commands': 23483, 'read_ms': 25499, 'write_ms': 57885, 'per_student': 67.1}
DB ops per student by collection: {'tejas_attempts': 20.74, 'tejas_jobs': 11.11, 'tejas_phone_profiles': 7.68, 'tejas_sessions': 6.67, 'tejas_ledgers': 4.38, 'tejas_class_entries': 2.16, 'tejas_sets': 2.1, 'tejas_audits': 2.0, 'tejas_preflight': 1.0, 'tejas_reviews': 1.0, 'tejas_score_versions': 1.0, 'tejas_feed_meta': 0.96, 'tejas_catalog_sections': 0.65, 'tejas_catalog_exams': 0.61, 'tejas_attempt_timeline': 0.54, 'tejas_board_counts': 0.54, 'tejas_board_meta': 0.54, 'tejas_class_stats': 0.54, 'tejas_users': 0.54, 'tejas_series': 0.54, 'tejas_feed_log': 0.33, 'tejas_feed_nonces': 0.33, 'tejas_feed_rate': 0.33, 'tejas_site_flags': 0.3, 'tejas_series_schedule': 0.12, 'tejas_live_day': 0.1, 'tejas_operations': 0.08, 'tejas_feed_items': 0.07, 'tejas_live_minutes': 0.05, 'tejas_guides': 0.03, 'tejas_hc_settings': 0.01, 'tejas_choice_papers': 0.0, 'tejas_choice_settings': 0.0, 'tejas_hc_items': 0.0, 'tejas_matched_mocks': 0.0, 'tejas_matched_shifts': 0.0, 'tejas_matched_students': 0.0, 'tejas_yaad_cards': 0.0, 'tejas_packs': 0.0, 'tejas_profiles': 0.0, 'tejas_student_packs': 0.0}
Worker CPU: {'worker_cpu_s': 300.8, 'ms_per_student': 150.4, 'worker_util': 0.328, 'rss_peak_mb': [243, 240, 236, 237]}
Pod CPU (cgroup): {'used_core_s': 726.6, 'avg_cores_busy': 3.17, 'quota_cores': 4.0, 'throttled_periods_pct': 58.1, 'throttled_s': 261.5, 'mongod_core_s': 132.8, 'generators_core_s': 272.8, 'workers_core_s': 300.8}
Generator CPU share (1.0 = one core busy): [0.606, 0.588]
Events: {'batches re-sent': 248, 'calm 503 preflight retried': 39, 'calm 503 result': 508, 'reloads': 210, 'save batches': 4621, 'started': 2000, 'submitted': 2000}
Codes: {'live_status 200': 12532, 'pack 200': 2000, 'paper_open 200': 2210, 'preflight 200': 2000, 'preflight 503': 39, 'result 200': 2000, 'result 202': 760, 'result 503': 508, 'save 200': 4869, 'signup 200': 2000, 'start 200': 2000, 'status 200': 12284, 'submit 202': 2000}
Devices: {'total': 2000, 'slow_4g': 489, 'reload': 210, 'offline_blip': 196, 'failed': Counter()}
Timeline: [[182.2, 'window closed: boards open']]
Live day vs tool: {'dashboard': {'starts': 2000, 'saves': 4869, 'submits': 2000}, 'tool': {'starts': 2000, 'saves': 4869, 'submits': 2000}, 'off_pct': {'starts': 0.0, 'saves': 0.0, 'submits': 0.0}, 'minutes_covered': 5}
Puller: {'rounds': 41, 'calls': 663, 'errors': {'RuntimeError(\'chapter-wise: 503 {"data":null,"error":{"code":"capacity_busy","me': 1}, 'mismatches': 0, 'items': 4}
Crawler: {'requests': 3097, 'codes': {200: 3093, 503: 4}, 'p50': 5.3, 'p95': 85.1}
