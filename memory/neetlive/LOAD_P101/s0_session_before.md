# Load run `s0_session_before` (session)

Disposable DB `tejas_isolated_book170_l101ffb05a` (dropped: True). Pod shared with the preview services (pod cgroup: 4.0 CPU, 8.0 GB; host 16 cores) · pod memory peak 4.93 GB · 4 uvicorn workers, 2 generator processes, window 360 s (a 180-minute paper compressed ×30.0). Infra: none. Chaos: none. Students: 2000 (sign-up 10.9 s before t0). Run: 30.0 s.

| path | n | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| session | 10639 | 6566.1 | 26130.5 | 28765.8 | 30456.4 |
| signin | 2000 | 406.6 | 529.4 | 598.7 | 675.4 |

DB ops (mongod `top`, this DB only): {'queries': 8128, 'getmore': 0, 'insert': 0, 'update': 2020, 'remove': 0, 'commands': 1, 'read_ms': 1567, 'write_ms': 441, 'per_student': 5.1}
DB ops per student by collection: {'tejas_phone_profiles': 3.0, 'tejas_sessions': 2.0, 'tejas_jobs': 0.06, 'tejas_live_minutes': 0.01, 'tejas_attempts': 0.0}
Worker CPU: {'worker_cpu_s': 14.6, 'ms_per_student': 7.3, 'worker_util': 0.122, 'rss_peak_mb': [192, 192, 192, 192]}
Generator CPU share (1.0 = one core busy): [1.032, 1.035]
Events: {'session ok': 10639}
Codes: {'session 200': 10639, 'signin 200': 2000}
Devices: {'total': 2000, 'slow_4g': 489, 'reload': 210, 'offline_blip': 196, 'failed': Counter()}
Timeline: []
Live day vs tool: {'dashboard': {'starts': 0, 'saves': 0, 'submits': 0}, 'tool': {'starts': 0, 'saves': 0, 'submits': 0}, 'off_pct': {'starts': None, 'saves': None, 'submits': None}, 'minutes_covered': 2}
Puller: None
Crawler: None
