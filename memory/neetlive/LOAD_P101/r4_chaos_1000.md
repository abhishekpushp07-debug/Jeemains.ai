# Load run `r4_chaos_1000` (full)

Disposable DB `tejas_isolated_book170_l1018d75bf` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 6.4 GB · 4 uvicorn workers, 2 generator processes, window 360 s (a 180-minute paper compressed ×30.0). Infra: standin. Chaos: worker_kill, cache_down, slow_db. Students: 1000 (sign-up 5.4 s before t0). Run: 450.6 s.

**Answers lost: 0** of 161816 · **score differences: 0** of 1000 attempts (on the phone's result: 0) · student-visible errors 0 · calm states 0

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| board | 3000 | 21.8 | 51.2 | 126.9 | 386.8 |
| live_status | 20828 | 2.0 | 4.2 | 30.8 | 188.5 |
| pack | 1000 | 3.7 | 9.5 | 14.2 | 26.9 |
| paper_open | 1111 | 12.4 | 23.6 | 50.1 | 118.5 |
| preflight | 1000 | 10.4 | 28.9 | 47.0 | 86.7 |
| result | 1706 | 46.1 | 342.4 | 486.1 | 604.2 |
| save | 32466 | 10.0 | 90.8 | 133.2 | 383.3 |
| signup | 1000 | 399.1 | 486.7 | 497.8 | 569.4 |
| start | 1000 | 14.4 | 34.7 | 57.4 | 118.4 |
| status | 20824 | 3.9 | 30.9 | 66.1 | 218.3 |
| submit | 1000 | 21.5 | 208.1 | 353.9 | 519.0 |

DB ops (mongod `top`, this DB only): {'queries': 155467, 'getmore': 123, 'insert': 7827, 'update': 14294, 'remove': 0, 'commands': 52257, 'read_ms': 36224, 'write_ms': 50053, 'per_student': 230.0}
DB ops per student by collection: {'tejas_attempts': 73.01, 'tejas_phone_profiles': 38.4, 'tejas_sessions': 34.83, 'tejas_class_entries': 16.99, 'tejas_jobs': 13.99, 'tejas_ledgers': 9.15, 'tejas_score_versions': 7.0, 'tejas_class_stats': 4.69, 'tejas_feed_meta': 3.86, 'tejas_catalog_sections': 2.63, 'tejas_catalog_exams': 2.59, 'tejas_series': 2.5, 'tejas_board_meta': 2.38, 'tejas_sets': 2.23, 'tejas_audits': 2.0, 'tejas_attempt_timeline': 1.68, 'tejas_users': 1.68, 'tejas_site_flags': 1.46, 'tejas_feed_log': 1.33, 'tejas_feed_nonces': 1.33, 'tejas_feed_rate': 1.33, 'tejas_board_counts': 1.17, 'tejas_preflight': 1.0, 'tejas_reviews': 1.0, 'tejas_series_schedule': 0.49, 'tejas_live_day': 0.38, 'tejas_feed_items': 0.25, 'tejas_live_minutes': 0.21, 'tejas_operations': 0.14, 'tejas_guides': 0.12, 'tejas_hc_settings': 0.03, 'tejas_choice_settings': 0.02, 'tejas_choice_papers': 0.01, 'tejas_hc_items': 0.01, 'tejas_matched_mocks': 0.01, 'tejas_matched_shifts': 0.01, 'tejas_matched_students': 0.01, 'tejas_yaad_cards': 0.01, 'tejas_packs': 0.01, 'tejas_profiles': 0.0, 'tejas_student_packs': 0.0}
Worker CPU: {'worker_cpu_s': 308.2, 'ms_per_student': 308.2, 'worker_util': 0.171, 'rss_peak_mb': [218, 221, 200, 231, 199]}
Generator CPU share (1.0 = one core busy): [0.141, 0.138]
Events: {'batches re-sent': 1500, 'failover': 254, 'reloads': 111, 'save batches': 30966, 'started': 1000, 'submitted': 1000}
Codes: {'board 200': 3000, 'live_status 200': 20828, 'pack 200': 1000, 'paper_open 200': 1111, 'preflight 200': 1000, 'result 200': 1000, 'result 202': 706, 'save 200': 32466, 'signup 200': 1000, 'start 200': 1000, 'status 200': 20824, 'submit 202': 1000}
Devices: {'total': 1000, 'slow_4g': 248, 'reload': 111, 'offline_blip': 94, 'failed': Counter()}
Timeline: [[144.2, 'worker 2 SIGKILL'], [154.2, 'worker 2 back'], [180.2, 'Redis stand-in killed'], [216.3, 'slow DB on (+25 ms a reply)'], [288.4, 'slow DB off'], [362.1, 'window closed: boards open']]
Live day vs tool: {'dashboard': {'starts': 1000, 'saves': 32428, 'submits': 1000}, 'tool': {'starts': 1000, 'saves': 32466, 'submits': 1000}, 'off_pct': {'starts': 0.0, 'saves': 0.1, 'submits': 0.0}, 'minutes_covered': 8}
Puller: {'rounds': 83, 'calls': 1328, 'errors': {}, 'mismatches': 0, 'items': 4}
Crawler: {'requests': 7534, 'codes': {200: 7487, 'conn': 47}, 'p50': 4.1, 'p95': 30.0}
