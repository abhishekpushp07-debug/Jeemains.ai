# Probe: Phase 51 medical pockets via public API (slots, representative, fees, eyebrow)
import os, json, requests
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api/colleges'
IDS = ["aiims-delhi-new-delhi", "christian-medical-college-vellore", "siksha-o-anusandhan-bhubaneswar-medical",
       "banaras-hindu-university-varanasi", "national-institute-of-mental-health-and-neuro-sciences-banga",
       "madras-medical-college-and-government-general-hospital-chenn"]
ORDER = ['Main building', 'Academic block', 'Hospital', 'Hostel', 'Mess', 'Library', 'Sports', 'Auditorium']

def picstr(p):
    return json.dumps(p)[:200] if p else None

for cid in IDS + ["post-graduate-institute-of-medical-education-and-research-ch", "iit-delhi", "nit-trichy"]:
    r = requests.get(f"{B}/{cid}", timeout=60)
    d = r.json()
    print("=====", cid, r.status_code, "| eyebrow:", d.get("eyebrow") or d.get("kicker"), "| type:", d.get("type"))
    hero = d.get("hero") or d.get("cover") or {}
    print(" hero keys:", list(d.keys())[:40])
    for s in d.get("stories", []):
        tabs = (s.get("data") or {}).get("tabs", []) if isinstance(s.get("data"), dict) else []
        print(f"  story {s.get('key')} status={s.get('status')} tabs={len(tabs)}")
        if s.get('key') in ('campus', 'hostel_life', 'campus_life', 'fees'):
            if s.get('key') == 'fees':
                print("   FEES:", json.dumps(s.get('data'))[:600])
            for t in tabs:
                p = t.get('pic') or {}
                print(f"   - [{t.get('kind')}] {t.get('caption') or t.get('title')} | slot={t.get('slot')} gen={p.get('generated') if isinstance(p, dict) else None} kind={p.get('kind') if isinstance(p, dict) else None} img={(p.get('key_mid') or p.get('mid') or p.get('url')) if isinstance(p, dict) else None}")
