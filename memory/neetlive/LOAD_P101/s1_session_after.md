# Load run `s1_session_after` (session)

Disposable DB `tejas_isolated_book170_l1011e8739` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 6.12 GB · 4 uvicorn workers, 3 generator processes, window 360 s (a 180-minute paper compressed ×30.0). Infra: none. Chaos: none. Students: 2000 (sign-up 11.3 s before t0). Run: 32.0 s.

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| session | 12084 | 6351.5 | 24045.8 | 28641.5 | 31088.6 |
| signin | 2000 | 600.7 | 898.4 | 976.9 | 995.2 |

DB ops (mongod `top`, this DB only): {'queries': 6636, 'getmore': 0, 'insert': 0, 'update': 2024, 'remove': 0, 'commands': 1, 'read_ms': 1396, 'write_ms': 417, 'per_student': 4.3}
DB ops per student by collection: {'tejas_phone_profiles': 2.63, 'tejas_sessions': 1.63, 'tejas_jobs': 0.07, 'tejas_live_minutes': 0.01, 'tejas_attempts': 0.0}
Worker CPU: {'worker_cpu_s': 15.0, 'ms_per_student': 7.5, 'worker_util': 0.117, 'rss_peak_mb': [192, 193, 193, 192]}
Pod CPU (cgroup): {'used_core_s': 111.1, 'avg_cores_busy': 3.47, 'quota_cores': 4.0, 'throttled_periods_pct': 9.1, 'throttled_s': 2.1, 'mongod_core_s': 4.2, 'generators_core_s': 89.3, 'workers_core_s': 15.0}
Generator CPU share (1.0 = one core busy): [1.008, 1.017, 1.006]
Events: {'session ok': 12084}
Codes: {'session 200': 12084, 'signin 200': 2000}
Devices: {'total': 2000, 'slow_4g': 472, 'reload': 197, 'offline_blip': 193, 'failed': Counter()}
Timeline: []
Live day vs tool: {'dashboard': {'starts': 0, 'saves': 0, 'submits': 0}, 'tool': {'starts': 0, 'saves': 0, 'submits': 0}, 'off_pct': {'starts': None, 'saves': None, 'submits': None}, 'minutes_covered': 2}
Puller: None
Crawler: None
