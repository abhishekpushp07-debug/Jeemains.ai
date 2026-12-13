# Load run `b0_board_10k_before` (board)

Disposable DB `tejas_isolated_book170_l101d0f37e` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 5.3 GB · 4 uvicorn workers, 2 generator processes, window 360 s (a 180-minute paper compressed ×30.0). Infra: none. Chaos: none. Students: 1000 (sign-up 5.2 s before t0). Run: 91.1 s.

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| board | 14166 | 17.2 | 28.6 | 51.8 | 185.6 |
| signin | 1000 | 395.5 | 497.3 | 508.0 | 578.9 |

DB ops (mongod `top`, this DB only): {'queries': 148487, 'getmore': 0, 'insert': 0, 'update': 40, 'remove': 0, 'commands': 14184, 'read_ms': 31761, 'write_ms': 8, 'per_student': 162.7}
DB ops per student by collection: {'tejas_class_entries': 56.87, 'tejas_score_versions': 28.33, 'tejas_phone_profiles': 21.35, 'tejas_attempts': 14.17, 'tejas_class_stats': 14.17, 'tejas_ledgers': 14.17, 'tejas_sessions': 7.17, 'tejas_board_meta': 5.81, 'tejas_jobs': 0.37, 'tejas_board_counts': 0.2, 'tejas_live_day': 0.08, 'tejas_live_minutes': 0.04}
Worker CPU: {'worker_cpu_s': 169.6, 'ms_per_student': 169.6, 'worker_util': 0.465, 'rss_peak_mb': [228, 228, 227, 227]}
Generator CPU share (1.0 = one core busy): [0.128, 0.129]
Events: {}
Codes: {'board 200': 14166, 'signin 200': 1000}
Devices: {'total': 1000, 'slow_4g': 248, 'reload': 111, 'offline_blip': 94, 'failed': Counter()}
Timeline: []
Live day vs tool: {'dashboard': {'starts': 0, 'saves': 0, 'submits': 0}, 'tool': {'starts': 0, 'saves': 0, 'submits': 0}, 'off_pct': {'starts': None, 'saves': None, 'submits': None}, 'minutes_covered': 3}
Puller: None
Crawler: None
