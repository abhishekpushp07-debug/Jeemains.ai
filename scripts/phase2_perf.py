"""Phase 2 Q-22: p95 of the content routes from outside (public preview URL, keep-alive, gzip), 100 calls each.
Run: python3 /app/scripts/phase2_perf.py"""
import re
import statistics
import time
from pathlib import Path

import requests

BASE = re.search(r'EXPO_PUBLIC_BACKEND_URL="?([^"\n]+)', Path("/app/frontend/.env").read_text()).group(1)
ROUTES = ["/api/content/syllabus?exam=JEE", "/api/content/syllabus?exam=NEET", "/api/content/chapters/neet-bio-11-plant-kingdom",
          "/api/content/chapters/jee-math-12-integrals", "/api/content/report"]

s = requests.Session()
s.headers["Accept-Encoding"] = "gzip"
for path in ROUTES:
    s.get(BASE + path, timeout=30)  # warm
    times, size = [], 0
    for _ in range(100):
        t = time.perf_counter()
        r = s.get(BASE + path, timeout=30)
        times.append((time.perf_counter() - t) * 1000)
        size = len(r.content)
        assert r.status_code == 200
    times.sort()
    etag = r.headers.get("ETag")
    t = time.perf_counter()
    c = s.get(BASE + path, headers={"If-None-Match": etag}, timeout=30).status_code
    t304 = (time.perf_counter() - t) * 1000
    print(f"{path:55s} p50 {statistics.median(times):6.0f} ms  p95 {times[94]:6.0f} ms  raw {size/1024:6.1f} KB  304:{c} {t304:4.0f} ms")
