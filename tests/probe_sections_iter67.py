# Probe sections (lazy) for Phase 51: campus / hostel_life / campus_life / fees, and cover hero
import os, json, requests, sys
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api/colleges'
IDS = sys.argv[1:] or ["aiims-delhi-new-delhi", "christian-medical-college-vellore", "siksha-o-anusandhan-bhubaneswar-medical",
       "banaras-hindu-university-varanasi", "national-institute-of-mental-health-and-neuro-sciences-banga",
       "madras-medical-college-and-government-general-hospital-chenn"]
for cid in IDS:
    c = requests.get(f"{B}/{cid}?cover=1", timeout=120).json()
    h = c.get('hero') or {}
    print("=====", cid, "| hero:", json.dumps(h)[:260])
    print("  cover stories:", [(s.get('key'), s.get('status')) for s in c.get('stories', [])])
    for k in ('campus', 'hostel_life', 'campus_life', 'fees'):
        r = requests.get(f"{B}/{cid}/section/{k}", timeout=120)
        if r.status_code != 200:
            print(f"  [{k}] HTTP {r.status_code} {r.text[:120]}"); continue
        s = r.json()
        d = s.get('data') or {}
        print(f"  [{k}] status={s.get('status')} title={s.get('title')}")
        if k == 'fees':
            print("    ", json.dumps(d, ensure_ascii=False)[:900]); continue
        for t in (d.get('lead') or []) + d.get('tabs', []):
            p = t.get('pic') if isinstance(t.get('pic'), dict) else {}
            print(f"    - [{t.get('kind')}] {t.get('caption') or t.get('title')} tid={t.get('tid')} pts={len(t.get('points') or [])} | slot={t.get('slot')} gen={p.get('generated')} rep={p.get('kind')} badge={t.get('badge') or p.get('badge')} img={(p.get('key_mid') or p.get('mid') or '')[-50:]}")
