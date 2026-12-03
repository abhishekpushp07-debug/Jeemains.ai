# Read-only (Dec 2026): how the website tells a test page about the student's open attempt. TEST 9000004282 only.
# Sign-in, then GETs only. Prints the shape (keys, attempt field) of /my/sets/{id} for papers in progress and finished.
import json, os, sys, uuid, urllib.request

BACKEND = "http://localhost:8001"  # our own server, same /api/jl proxy the app uses
SID = str(uuid.uuid4())

def call(path, body=None):
    req = urllib.request.Request(BACKEND + "/api/jl" + path, data=None if body is None else json.dumps(body).encode(),
                                 method="GET" if body is None else "POST",
                                 headers={"Accept": "application/json", "Content-Type": "application/json", "X-JL-Sid": SID})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")

def data(b):
    return b.get("data", b) if isinstance(b, dict) else b

s, _ = call("/auth/phone", {"phone": "9000004282", "pin": "4282"})
print("sign-in", s)
for tab in ["progress", "completed"]:
    s, b = call(f"/my/tests?tab={tab}&page=1&q=&status=all&exam=")
    items = (data(b) or {}).get("items") or []
    print(f"\n=== {tab}: {s}, {len(items)} items; keys of first: {list(items[0].keys()) if items else None}")
    for t in items[:3]:
        print("  item", {k: t.get(k) for k in ("id", "set_id", "status", "title", "mode", "resumable")})
        sid = t.get("set_id")
        if not sid:
            s2, a = call(f"/attempts/{t['id']}")
            sid = (data(a) or {}).get("set_id")
        if not sid:
            continue
        s3, st = call(f"/my/sets/{sid}")
        d = data(st) or {}
        print(f"  /my/sets/{sid} -> {s3}; keys={sorted(d.keys())}")
        for k in d:
            if "attempt" in k.lower() or k in ("active", "resume", "in_progress", "status"):
                print(f"    {k} = {json.dumps(d[k])[:300]}")
