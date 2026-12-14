# Load run `t200_check` (full)

Disposable DB `tejas_isolated_book170_l1012db918` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 6.95 GB · 4 uvicorn workers, 2 generator processes, window 360 s (a 180-minute paper compressed ×30.0). Infra: none. Chaos: none. Students: 200 (sign-up 1.4 s before t0). Run: 448.5 s.

**Answers lost: 0** of 32362 · **score differences: 0** of 200 attempts (on the phone's result: 0) · student-visible errors 0 · calm states 0

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| board | 600 | 17.7 | 23.7 | 44.7 | 110.5 |
| live_status | 4176 | 2.0 | 3.0 | 5.3 | 320.1 |
| pack | 200 | 3.5 | 5.3 | 7.9 | 9.4 |
| paper_open | 224 | 11.9 | 16.4 | 20.3 | 115.4 |
| preflight | 200 | 10.5 | 15.6 | 21.3 | 25.3 |
| result | 357 | 39.7 | 119.5 | 502.0 | 809.2 |
| save | 6526 | 9.5 | 12.0 | 19.3 | 614.6 |
| signup | 200 | 395.8 | 471.3 | 476.8 | 479.6 |
| start | 200 | 14.9 | 21.7 | 29.1 | 67.1 |
| status | 4175 | 3.6 | 4.7 | 6.8 | 306.9 |
| submit | 200 | 10.9 | 94.8 | 505.3 | 528.8 |

DB ops (mongod `top`, this DB only): {'queries': 33209, 'getmore': 111, 'insert': 3802, 'update': 4321, 'remove': 0, 'commands': 15212, 'read_ms': 10792, 'write_ms': 12664, 'per_student': 283.3}
DB ops per student by collection: {'tejas_attempts': 73.68, 'tejas_phone_profiles': 22.24, 'tejas_feed_meta': 20.43, 'tejas_jobs': 20.0, 'tejas_sessions': 18.18, 'tejas_class_entries': 16.5, 'tejas_catalog_sections': 14.21, 'tejas_catalog_exams': 14.02, 'tejas_series': 13.54, 'tejas_ledgers': 9.57, 'tejas_site_flags': 7.97, 'tejas_feed_log': 7.04, 'tejas_feed_nonces': 7.04, 'tejas_feed_rate': 7.04, 'tejas_class_stats': 4.87, 'tejas_score_versions': 4.0, 'tejas_sets': 3.39, 'tejas_series_schedule': 2.5, 'tejas_board_counts': 2.03, 'tejas_audits': 2.02, 'tejas_attempt_timeline': 1.82, 'tejas_users': 1.82, 'tejas_live_day': 1.69, 'tejas_board_meta': 1.52, 'tejas_feed_items': 1.25, 'tejas_live_minutes': 1.03, 'tejas_preflight': 1.0, 'tejas_reviews': 1.0, 'tejas_guides': 0.59, 'tejas_operations': 0.52, 'tejas_hc_settings': 0.15, 'tejas_choice_settings': 0.08, 'tejas_choice_papers': 0.07, 'tejas_hc_items': 0.07, 'tejas_matched_mocks': 0.07, 'tejas_matched_shifts': 0.07, 'tejas_matched_students': 0.07, 'tejas_yaad_cards': 0.07, 'tejas_packs': 0.04, 'tejas_profiles': 0.02, 'tejas_student_packs': 0.02}
Worker CPU: {'worker_cpu_s': 98.5, 'ms_per_student': 492.6, 'worker_util': 0.055, 'rss_peak_mb': [198, 202, 200, 197]}
Pod CPU (cgroup): {'used_core_s': 268.4, 'avg_cores_busy': 0.6, 'quota_cores': 4.0, 'throttled_periods_pct': 0.9, 'throttled_s': 32.7, 'mongod_core_s': 49.5, 'generators_core_s': 27.3, 'workers_core_s': 98.5}
Generator CPU share (1.0 = one core busy): [0.03, 0.031]
Events: {'batches re-sent': 308, 'reloads': 24, 'save batches': 6218, 'started': 200, 'submitted': 200}
Codes: {'board 200': 600, 'live_status 200': 4176, 'pack 200': 200, 'paper_open 200': 224, 'preflight 200': 200, 'result 200': 200, 'result 202': 157, 'save 200': 6526, 'signup 200': 200, 'start 200': 200, 'status 200': 4175, 'submit 202': 200}
Devices: {'total': 200, 'slow_4g': 44, 'reload': 24, 'offline_blip': 18, 'failed': Counter()}
Timeline: [[362.0, 'window closed: boards open']]
Live day vs tool: {'dashboard': {'starts': 200, 'saves': 6526, 'submits': 200}, 'tool': {'starts': 200, 'saves': 6526, 'submits': 200}, 'off_pct': {'starts': 0.0, 'saves': 0.0, 'submits': 0.0}, 'minutes_covered': 9}
Puller: {'rounds': 88, 'calls': 1408, 'errors': {}, 'mismatches': 0, 'items': 4}
Crawler: {'requests': 8116, 'codes': {200: 8116}, 'p50': 4.4, 'p95': 8.2}
