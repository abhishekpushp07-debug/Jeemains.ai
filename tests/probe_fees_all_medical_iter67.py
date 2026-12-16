# Probe: which medical colleges show a Fees section (cover) and whether it is a 'Not available' placeholder
import os, json, requests
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api/colleges'
rows = requests.get(f"{B}/index", params={"stream": "medical"}, timeout=60).json()["colleges"]
for r in rows:
    c = requests.get(f"{B}/{r['id']}?cover=1", timeout=120).json()
    f = next((s for s in c.get("stories", []) if s["key"] == "fees"), None)
    fees_cover = f and f.get("status") == "published"
    na = None
    if fees_cover:
        s = requests.get(f"{B}/{r['id']}/section/fees", timeout=120).json()
        na = "Not available" in json.dumps(s.get("data") or {}) and not (s.get("data") or {}).get("lead")
    print(f"{r['id'][:55]:55} fees_section={'YES' if fees_cover else 'no '} placeholder_only={na} city={r.get('city')} state={r.get('state')}")
