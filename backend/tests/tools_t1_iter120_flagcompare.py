# P130c: spot compare existing pages with the P130c preview marker ON vs OFF (restores marker). Run: python tools_t1_iter120_flagcompare.py on|off
import hashlib, json, os, sys, requests
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/')
idx = requests.get(f"{B}/api/colleges/index", timeout=60).json()
L = idx if isinstance(idx, list) else idx.get('colleges') or idx.get('items') or list(idx.values())[0]
ids = [x['id'] if isinstance(x, dict) else x for x in L]
aiims = [i for i in ids if 'aiims' in i or 'all-india-institute' in i][:1]
pick = ['iit-bombay', 'nit-agartala'] + aiims + ['madras-medical-college-and-government-general-hospital-chenn', 'seth-gs-medical-college-and-kem-hospital-mumbai', 'maulana-azad-medical-college-delhi']
out = {}
for i in pick:
    for u in (f"{B}/api/colleges/{i}", f"{B}/api/rank/neet/state/college/{i}"):
        r = requests.get(u, timeout=60)
        out[u.replace(B, '')] = (r.status_code, hashlib.sha256(r.content).hexdigest()[:16])
for st in ("MP", "TN"):
    r = requests.get(f"{B}/api/rank/neet/state", params={"state": st, "course": "MBBS"}, timeout=60).json()
    r.pop("pages", None)
    out[f"state-{st}-minus-pages"] = hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()[:16]
out["catalog"] = requests.get(f"{B}/api/rank/neet/state/catalog", timeout=60).json().get("status")
out["cat-page"] = requests.get(f"{B}/api/rank/neet/state/catalog/sq-mp-101", timeout=60).status_code
json.dump(out, open(f"/tmp/p130c_{sys.argv[1]}.json", "w"), indent=1)
print(json.dumps(out, indent=1))
