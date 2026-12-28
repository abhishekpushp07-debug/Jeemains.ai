"""Phase 128 REQ-12808: Karnataka retry - every KA official URL (P125's list + the one Wayback CDX capture under ugneet2025/ + the KEA
host variants) through pod (long timeouts) -> Wayback (exact official URL). The crawl tool is NOT a source here (text only, no
original bytes). Each outcome is written onto the URL's register row as tries.p128_*; a fetched original would be stored as in P125.
    cd /app/backend && set -a && . ./.env && set +a && nice -n 10 python3 /app/memory/product/phase128/ka128.py"""
import json
import sys
from datetime import datetime, timezone

import httpx

sys.path.insert(0, "/app/memory/product/phase125")
import intake  # noqa: E402

EXTRA = ["https://cetonline.karnataka.gov.in/keawebentry456/ugneet2025/20250714193053kannada.pdf",  # the one CDX capture (ugneet2025/ prefix)
         "https://kea.kar.nic.in/", "https://cetonline.karnataka.gov.in/kea/ugneet2025", "https://cetonline.karnataka.gov.in/kea/"]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/124"}


def pod(url):
    try:
        with httpx.Client(headers=UA, timeout=httpx.Timeout(120, connect=60), follow_redirects=True, verify=False) as c:
            r = c.get(url)
            return (r.content if r.status_code == 200 else None), f"HTTP {r.status_code}"
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {str(e)[:80]}"


reg = json.load(open(intake.REG))
rows = {f["url"]: f for f in reg["files"] if f["state"] == "KA"}
urls = [u for u, f in rows.items() if f["outcome"] == "failed"] + [u for u in EXTRA if u not in rows]
now = datetime.now(timezone.utc).isoformat()[:19]
got = []
for u in urls:
    b, why = pod(u)
    wb = None
    if b is None:
        b, wb, ts = intake.wayback(u)
        why = f"{why}; wayback: {wb}"
    f = rows.get(u)
    if f is None:
        f = {"url": u, "state": "KA", "official": True, "outcome": "failed", "stored": False, "tries": {}, "phase": "p128"}
        reg["files"].append(f)
    f.setdefault("tries", {})[f"p128_retry_{now}"] = ("bytes " + str(len(b))) if b else why
    if b:
        got.append((u, len(b)))
    print(u[-60:], "->", f["tries"][f"p128_retry_{now}"][:120], flush=True)
json.dump(reg, open(intake.REG, "w"), indent=1)
print("fetched", got)
