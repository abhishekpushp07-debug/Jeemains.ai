# T1 read-only peek: signs TEST 9000004282 in and GETs My Tests' Saved tab once, to see whether saved rows carry `id`.
import json, uuid
import requests

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
H = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) Chrome/131.0 Mobile Safari/537.36", "Content-Type": "application/json", "X-JL-Sid": "t1-peek-" + uuid.uuid4().hex}
c = requests.Session()
r = c.post(f"{BASE}/api/jl/auth/phone", headers=H, json={"phone": "9000004282", "pin": "4282"}, timeout=30)
print("sign-in", r.status_code)
for tab in ("saved", "completed"):
    g = c.get(f"{BASE}/api/jl/my/tests?tab={tab}&page=1&q=&status=all&exam=", headers=H, timeout=30)
    d = (g.json() or {}).get("data") or {}
    items = d.get("items") or []
    print(tab, g.status_code, "items", len(items), "keys of first:", sorted(items[0].keys()) if items else None,
          "kind_counts:", json.dumps(d.get("kind_counts")), "ids:", [i.get("id") for i in items][:5])
