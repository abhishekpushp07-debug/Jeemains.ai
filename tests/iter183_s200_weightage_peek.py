"""iter183: read-only peek — what the live website's Score 200 series door says about weightage_on, and what the app's adapter hands the phone (GETs only, TEST account 9000004281)."""
import json, os
import httpx

B = os.environ.get("BACKEND", "http://localhost:8001") + "/api"
S = json.load(open("/tmp/sc_attempt_9000004281.json"))
H = {"X-JL-Sid": S["sid"]}
for series in ("wingfire", "bloodline"):
    raw = httpx.get(f"{B}/jl/score200/{series}", headers=H, timeout=40)
    try:
        j = raw.json()
        d = j.get("data", j) if isinstance(j, dict) else j
    except ValueError:
        d = raw.text[:200]
    keys = sorted(d.keys()) if isinstance(d, dict) else None
    print(series, "website door:", raw.status_code, "keys:", keys)
    if isinstance(d, dict):
        print("  live:", d.get("live"), "weightage_on:", repr(d.get("weightage_on")), "weightage rows:", len(d.get("weightage") or []))
        for k in ("switches", "flags", "weightage_enabled", "weightage_open"):
            if k in d:
                print("  ", k, "=", d[k])
    ad = httpx.get(f"{B}/score200/{series}", headers=H, timeout=40)
    a = ad.json()
    a = a.get("data", a) if isinstance(a, dict) else a
    print("  adapter:", ad.status_code, "ready:", a.get("ready"), "fresh_open:", a.get("fresh_open"), "fresh:", len(a.get("fresh") or []))
