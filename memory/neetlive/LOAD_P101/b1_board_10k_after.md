# Load run `b1_board_10k_after` (board)

Disposable DB `tejas_isolated_book170_l10129b68c` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 6.09 GB · 4 uvicorn workers, 2 generator processes, window 360 s (a 180-minute paper compressed ×30.0). Infra: none. Chaos: none. Students: 1000 (sign-up 5.6 s before t0). Run: 91.1 s.

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| board | 14291 | 14.9 | 22.6 | 34.6 | 173.3 |
| signin | 1000 | 404.1 | 675.7 | 696.8 | 707.8 |

DB ops (mongod `top`, this DB only): {'queries': 80509, 'getmore': 0, 'insert': 0, 'update': 40, 'remove': 0, 'commands': 42890, 'read_ms': 33822, 'write_ms': 7, 'per_student': 123.4}
DB ops per student by collection: {'tejas_class_entries': 43.08, 'tejas_phone_profiles': 18.31, 'tejas_attempts': 14.29, 'tejas_class_stats': 14.29, 'tejas_ledgers': 14.29, 'tejas_score_versions': 14.29, 'tejas_sessions': 4.0, 'tejas_jobs': 0.37, 'tejas_board_meta': 0.2, 'tejas_board_counts': 0.2, 'tejas_live_day': 0.08, 'tejas_live_minutes': 0.04}
Worker CPU: {'worker_cpu_s': 145.1, 'ms_per_student': 145.1, 'worker_util': 0.398, 'rss_peak_mb': [227, 225, 226, 227]}
Pod CPU (cgroup): {'used_core_s': 226.7, 'avg_cores_busy': 2.49, 'quota_cores': 4.0, 'throttled_periods_pct': 0.3, 'throttled_s': 0.8, 'mongod_core_s': 50.8, 'generators_core_s': 20.5, 'workers_core_s': 145.1}
Generator CPU share (1.0 = one core busy): [0.113, 0.113]
Events: {}
Codes: {'board 200': 14291, 'signin 200': 1000}
Devices: {'total': 1000, 'slow_4g': 248, 'reload': 111, 'offline_blip': 94, 'failed': Counter()}
Timeline: []
Live day vs tool: {'dashboard': {'starts': 0, 'saves': 0, 'submits': 0}, 'tool': {'starts': 0, 'saves': 0, 'submits': 0}, 'off_pct': {'starts': None, 'saves': None, 'submits': None}, 'minutes_covered': 3}
Puller: None
Crawler: None
