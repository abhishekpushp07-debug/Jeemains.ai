"""TEST-ONLY (NeetLive Phase 36 S2): speed_api.py five times on one bridge; prints each run's p50 and the median of the five.
Run: cd /app/backend && bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/p36_speed5.py"""
import json, os, statistics, subprocess, sys

KEYS = ('health', 'catalogue', 'start', 'save', 'submit', 'result')
runs = []
for i in range(1, 6):
    out = f'/root/p2/speed36_{i}.json'
    subprocess.run([sys.executable, '-u', '/app/scripts/neetlive/speed_api.py'], env={**os.environ, 'SPEED_OUT': out}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    d = json.load(open(out)); runs.append({k: d[k]['p50_ms'] for k in KEYS})
    print('run', i, runs[-1], flush=True)
print('MEDIAN5', json.dumps({k: round(statistics.median(r[k] for r in runs), 1) for k in KEYS}), 'SPREAD', json.dumps({k: [min(r[k] for r in runs), max(r[k] for r in runs)] for k in KEYS}))
