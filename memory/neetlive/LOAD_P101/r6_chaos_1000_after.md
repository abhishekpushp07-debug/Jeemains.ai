# Load run `r6_chaos_1000_after` (full)

Disposable DB `tejas_isolated_book170_l101e99b0e` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 6.84 GB · 4 uvicorn workers, 2 generator processes, window 360 s (a 180-minute paper compressed ×30.0). Infra: standin. Chaos: worker_kill, cache_down, slow_db. Students: 1000 (sign-up 5.6 s before t0). Run: 451.7 s.

**Answers lost: 0** of 162015 · **score differences: 0** of 1000 attempts (on the phone's result: 0) · student-visible errors 0 · calm states 0

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| board | 3000 | 20.3 | 41.1 | 71.5 | 171.7 |
| live_status | 20771 | 2.1 | 4.3 | 30.3 | 137.0 |
| pack | 1000 | 3.7 | 9.3 | 14.1 | 33.8 |
| paper_open | 1111 | 12.4 | 27.0 | 46.1 | 153.5 |
| preflight | 1000 | 11.2 | 35.2 | 51.3 | 99.5 |
| result | 1712 | 47.9 | 226.5 | 302.8 | 549.9 |
| save | 32473 | 9.8 | 89.6 | 118.6 | 272.4 |
| signup | 1000 | 402.4 | 489.4 | 495.0 | 501.6 |
| start | 1000 | 15.1 | 36.2 | 55.4 | 80.9 |
| status | 20767 | 4.1 | 31.3 | 53.5 | 172.1 |
| submit | 1000 | 20.6 | 143.8 | 233.6 | 277.9 |

DB ops (mongod `top`, this DB only): {'queries': 110737, 'getmore': 136, 'insert': 7837, 'update': 14746, 'remove': 0, 'commands': 57687, 'read_ms': 33045, 'write_ms': 51635, 'per_student': 191.1}
DB ops per student by collection: {'tejas_attempts': 73.26, 'tejas_phone_profiles': 21.74, 'tejas_sessions': 18.17, 'tejas_class_entries': 14.91, 'tejas_jobs': 13.93, 'tejas_ledgers': 9.27, 'tejas_class_stats': 4.8, 'tejas_score_versions': 4.0, 'tejas_feed_meta': 3.86, 'tejas_catalog_sections': 2.69, 'tejas_catalog_exams': 2.64, 'tejas_series': 2.54, 'tejas_sets': 2.23, 'tejas_audits': 2.0, 'tejas_attempt_timeline': 1.79, 'tejas_users': 1.79, 'tejas_site_flags': 1.51, 'tejas_feed_log': 1.33, 'tejas_feed_nonces': 1.33, 'tejas_feed_rate': 1.33, 'tejas_board_counts': 1.18, 'tejas_board_meta': 1.09, 'tejas_preflight': 1.0, 'tejas_reviews': 1.0, 'tejas_series_schedule': 0.48, 'tejas_live_day': 0.39, 'tejas_feed_items': 0.25, 'tejas_live_minutes': 0.2, 'tejas_operations': 0.15, 'tejas_guides': 0.12, 'tejas_hc_settings': 0.03, 'tejas_choice_settings': 0.02, 'tejas_choice_papers': 0.01, 'tejas_hc_items': 0.01, 'tejas_matched_mocks': 0.01, 'tejas_matched_shifts': 0.01, 'tejas_matched_students': 0.01, 'tejas_yaad_cards': 0.01, 'tejas_packs': 0.01, 'tejas_profiles': 0.0, 'tejas_student_packs': 0.0}
Worker CPU: {'worker_cpu_s': 295.7, 'ms_per_student': 295.7, 'worker_util': 0.164, 'rss_peak_mb': [223, 221, 200, 232, 199]}
Pod CPU (cgroup): {'used_core_s': 664.9, 'avg_cores_busy': 1.47, 'quota_cores': 4.0, 'throttled_periods_pct': 0.9, 'throttled_s': 2.3, 'mongod_core_s': 152.6, 'generators_core_s': 127.6, 'workers_core_s': 295.7}
Generator CPU share (1.0 = one core busy): [0.142, 0.142]
Events: {'batches re-sent': 1557, 'failover': 254, 'reloads': 111, 'save batches': 30916, 'started': 1000, 'submitted': 1000}
Codes: {'board 200': 3000, 'live_status 200': 20771, 'pack 200': 1000, 'paper_open 200': 1111, 'preflight 200': 1000, 'result 200': 1000, 'result 202': 712, 'save 200': 32473, 'signup 200': 1000, 'start 200': 1000, 'status 200': 20767, 'submit 202': 1000}
Devices: {'total': 1000, 'slow_4g': 248, 'reload': 111, 'offline_blip': 94, 'failed': Counter()}
Timeline: [[144.2, 'worker 2 SIGKILL'], [154.2, 'worker 2 back'], [180.2, 'Redis stand-in killed'], [216.4, 'slow DB on (+25 ms a reply)'], [288.5, 'slow DB off'], [362.1, 'window closed: boards open']]
Live day vs tool: {'dashboard': {'starts': 1000, 'saves': 32424, 'submits': 1000}, 'tool': {'starts': 1000, 'saves': 32473, 'submits': 1000}, 'off_pct': {'starts': 0.0, 'saves': 0.2, 'submits': 0.0}, 'minutes_covered': 9}
Puller: {'rounds': 83, 'calls': 1328, 'errors': {}, 'mismatches': 0, 'items': 4}
Crawler: {'requests': 7521, 'codes': {200: 7473, 'conn': 48}, 'p50': 4.3, 'p95': 30.6}
