# Load run `r7_full_2000_after` (full)

Disposable DB `tejas_isolated_book170_l101b60189` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 7.04 GB · 4 uvicorn workers, 2 generator processes, window 600 s (a 180-minute paper compressed ×18.0). Infra: none. Chaos: none. Students: 2000 (sign-up 10.8 s before t0). Run: 586.3 s.

**Answers lost: 0** of 204791 · **score differences: 0** of 1263 attempts (on the phone's result: 0) · student-visible errors 0 · calm states 0

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| live_status | 69037 | 2.8 | 78.9 | 2253.1 | 24120.0 |
| pack | 2000 | 4.3 | 36.2 | 83.1 | 391.8 |
| paper_open | 2208 | 13.8 | 66.2 | 193.3 | 10405.4 |
| preflight | 2000 | 14.2 | 111.4 | 240.3 | 398.0 |
| result | 1549 | 50.8 | 5786.8 | 9494.6 | 20497.1 |
| save | 106067 | 10.3 | 182.4 | 2711.8 | 23586.5 |
| signup | 2000 | 402.6 | 494.4 | 506.4 | 576.2 |
| start | 2000 | 17.3 | 117.7 | 256.3 | 496.7 |
| status | 68836 | 4.8 | 55.8 | 1798.6 | 19897.9 |
| submit | 1263 | 266.2 | 6335.5 | 13330.5 | 20158.9 |

DB ops (mongod `top`, this DB only): {'queries': 221085, 'getmore': 0, 'insert': 10611, 'update': 9962, 'remove': 0, 'commands': 121410, 'read_ms': 61391, 'write_ms': 146866, 'per_student': 181.5}
DB ops per student by collection: {'tejas_attempts': 99.04, 'tejas_phone_profiles': 27.27, 'tejas_sessions': 26.26, 'tejas_jobs': 7.22, 'tejas_ledgers': 2.72, 'tejas_feed_meta': 2.62, 'tejas_sets': 2.19, 'tejas_catalog_sections': 1.89, 'tejas_catalog_exams': 1.86, 'tejas_series': 1.78, 'tejas_audits': 1.64, 'tejas_site_flags': 1.0, 'tejas_preflight': 1.0, 'tejas_feed_log': 0.9, 'tejas_feed_nonces': 0.9, 'tejas_feed_rate': 0.9, 'tejas_reviews': 0.58, 'tejas_score_versions': 0.58, 'tejas_series_schedule': 0.32, 'tejas_live_day': 0.27, 'tejas_feed_items': 0.15, 'tejas_operations': 0.14, 'tejas_live_minutes': 0.14, 'tejas_guides': 0.08, 'tejas_hc_settings': 0.02, 'tejas_choice_papers': 0.01, 'tejas_choice_settings': 0.01, 'tejas_hc_items': 0.01, 'tejas_matched_mocks': 0.01, 'tejas_matched_shifts': 0.01, 'tejas_matched_students': 0.01, 'tejas_yaad_cards': 0.01, 'tejas_packs': 0.0, 'tejas_profiles': 0.0, 'tejas_student_packs': 0.0}
Worker CPU: {'worker_cpu_s': 648.6, 'ms_per_student': 324.3, 'worker_util': 0.277, 'rss_peak_mb': [220, 220, 213, 216]}
Pod CPU (cgroup): {'used_core_s': 1525.4, 'avg_cores_busy': 2.6, 'quota_cores': 4.0, 'throttled_periods_pct': 9.0, 'throttled_s': 79.1, 'mongod_core_s': 336.9, 'generators_core_s': 480.8, 'workers_core_s': 648.6}
Generator CPU share (1.0 = one core busy): [0.406, 0.415]
Events: {'batches re-sent': 4935, 'failover': 146, 'reloads': 208, 'save batches': 101145, 'started': 2000, 'stopped by the memory guard': 2, 'submitted': 1263}
Codes: {'live_status 200': 69037, 'pack 200': 2000, 'paper_open 200': 2208, 'preflight 200': 2000, 'result 200': 1116, 'result 202': 433, 'save 200': 106067, 'signup 200': 2000, 'start 200': 2000, 'status 200': 68836, 'submit 202': 1263}
Devices: {'total': 2000, 'slow_4g': 489, 'reload': 210, 'offline_blip': 196, 'failed': Counter()}
Timeline: [[584.7, 'STOPPED: pod memory 7.04 GB > 7.04 GB (88 % of the limit)']]
Live day vs tool: {'dashboard': {'starts': 2000, 'saves': 105546, 'submits': 1054}, 'tool': {'starts': 2000, 'saves': 106067, 'submits': 1263}, 'off_pct': {'starts': 0.0, 'saves': 0.5, 'submits': 16.5}, 'minutes_covered': 11}
Puller: {'rounds': 113, 'calls': 1808, 'errors': {}, 'mismatches': 0, 'items': 4}
Crawler: {'requests': 10275, 'codes': {200: 10275}, 'p50': 4.4, 'p95': 12.1}
