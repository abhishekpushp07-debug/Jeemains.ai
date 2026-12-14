# Load run `r5_full_1000_after` (full)

Disposable DB `tejas_isolated_book170_l10173a35b` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 6.76 GB · 4 uvicorn workers, 2 generator processes, window 360 s (a 180-minute paper compressed ×30.0). Infra: none. Chaos: none. Students: 1000 (sign-up 5.4 s before t0). Run: 450.5 s.

**Answers lost: 0** of 162088 · **score differences: 0** of 1000 attempts (on the phone's result: 0) · student-visible errors 0 · calm states 0

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| board | 3000 | 18.0 | 33.9 | 95.7 | 235.1 |
| live_status | 21012 | 2.0 | 3.5 | 17.5 | 109.3 |
| pack | 1000 | 3.8 | 8.9 | 16.4 | 49.6 |
| paper_open | 1111 | 12.4 | 23.2 | 47.0 | 115.2 |
| preflight | 1000 | 10.5 | 37.6 | 69.6 | 115.8 |
| result | 1738 | 40.3 | 104.2 | 200.3 | 292.2 |
| save | 32877 | 8.8 | 14.2 | 44.6 | 256.8 |
| signup | 1000 | 400.8 | 503.6 | 569.6 | 581.1 |
| start | 1000 | 14.5 | 41.9 | 68.2 | 128.8 |
| status | 21008 | 3.7 | 5.8 | 10.5 | 106.7 |
| submit | 1000 | 11.1 | 69.3 | 164.0 | 185.9 |

DB ops (mongod `top`, this DB only): {'queries': 111331, 'getmore': 143, 'insert': 8048, 'update': 14031, 'remove': 0, 'commands': 58018, 'read_ms': 32927, 'write_ms': 52314, 'per_student': 191.6}
DB ops per student by collection: {'tejas_attempts': 73.27, 'tejas_phone_profiles': 21.84, 'tejas_sessions': 18.27, 'tejas_jobs': 14.22, 'tejas_class_entries': 14.12, 'tejas_ledgers': 9.09, 'tejas_class_stats': 4.6, 'tejas_feed_meta': 4.13, 'tejas_score_versions': 4.0, 'tejas_catalog_sections': 2.95, 'tejas_catalog_exams': 2.9, 'tejas_series': 2.8, 'tejas_sets': 2.29, 'tejas_audits': 2.0, 'tejas_attempt_timeline': 1.59, 'tejas_users': 1.59, 'tejas_site_flags': 1.54, 'tejas_feed_log': 1.43, 'tejas_feed_nonces': 1.43, 'tejas_feed_rate': 1.43, 'tejas_board_counts': 1.21, 'tejas_board_meta': 1.11, 'tejas_preflight': 1.0, 'tejas_reviews': 1.0, 'tejas_series_schedule': 0.5, 'tejas_live_day': 0.38, 'tejas_feed_items': 0.25, 'tejas_live_minutes': 0.21, 'tejas_operations': 0.17, 'tejas_guides': 0.12, 'tejas_hc_settings': 0.03, 'tejas_choice_settings': 0.02, 'tejas_choice_papers': 0.01, 'tejas_hc_items': 0.01, 'tejas_matched_mocks': 0.01, 'tejas_matched_shifts': 0.01, 'tejas_matched_students': 0.01, 'tejas_yaad_cards': 0.01, 'tejas_packs': 0.01, 'tejas_profiles': 0.0, 'tejas_student_packs': 0.0}
Worker CPU: {'worker_cpu_s': 319.7, 'ms_per_student': 319.7, 'worker_util': 0.177, 'rss_peak_mb': [215, 217, 207, 217]}
Pod CPU (cgroup): {'used_core_s': 630.1, 'avg_cores_busy': 1.4, 'quota_cores': 4.0, 'throttled_periods_pct': 1.3, 'throttled_s': 3.7, 'mongod_core_s': 151.8, 'generators_core_s': 122.8, 'workers_core_s': 319.7}
Generator CPU share (1.0 = one core busy): [0.137, 0.136]
Events: {'batches re-sent': 1565, 'reloads': 111, 'save batches': 31312, 'started': 1000, 'submitted': 1000}
Codes: {'board 200': 3000, 'live_status 200': 21012, 'pack 200': 1000, 'paper_open 200': 1111, 'preflight 200': 1000, 'result 200': 1000, 'result 202': 738, 'save 200': 32877, 'signup 200': 1000, 'start 200': 1000, 'status 200': 21008, 'submit 202': 1000}
Devices: {'total': 1000, 'slow_4g': 248, 'reload': 111, 'offline_blip': 94, 'failed': Counter()}
Timeline: [[362.1, 'window closed: boards open']]
Live day vs tool: {'dashboard': {'starts': 1000, 'saves': 32877, 'submits': 1000}, 'tool': {'starts': 1000, 'saves': 32877, 'submits': 1000}, 'off_pct': {'starts': 0.0, 'saves': 0.0, 'submits': 0.0}, 'minutes_covered': 9}
Puller: {'rounds': 89, 'calls': 1424, 'errors': {}, 'mismatches': 0, 'items': 4}
Crawler: {'requests': 8119, 'codes': {200: 8119}, 'p50': 4.2, 'p95': 9.3}
