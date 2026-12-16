# Probe iter68: medical index hero_thumb, SOA backticks, Madras/Amrita fees, AIIMS/Madras no hospital rep in campus_life
import os, json, requests
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api/colleges'
idx = requests.get(f"{B}/index?stream=medical", timeout=60).json()
rows = idx if isinstance(idx, list) else (idx.get('rows') or idx.get('colleges') or idx.get('items') or [])
print("index type", type(idx).__name__, "keys", list(idx.keys())[:10] if isinstance(idx, dict) else None, "rows", len(rows))
with_thumb = [r.get('id') for r in rows if r.get('hero_thumb')]
print("with hero_thumb:", len(with_thumb), with_thumb)
for r in rows:
    if r.get('id') in ('aiims-delhi-new-delhi', 'banaras-hindu-university-varanasi'):
        print(r.get('id'), json.dumps(r.get('hero_thumb'))[:300])
# backticks in SOA
cid = 'siksha-o-anusandhan-bhubaneswar-medical'
blob = requests.get(f"{B}/{cid}?cover=1", timeout=60).text
for k in ('fees', 'hostel_life', 'campus_life', 'about', 'admission', 'courses', 'contact', 'updates', 'opportunities', 'rankings'):
    t = requests.get(f"{B}/{cid}/section/{k}", timeout=120).text
    print(f"SOA {k}: backticks={t.count('`')}")
print("SOA cover backticks:", blob.count('`'))
# all medical rows with any hospital rep in campus_life while campus has hospital slot
for r in rows:
    i = r.get('id')
    camp = requests.get(f"{B}/{i}/section/campus", timeout=120).json().get('data') or {}
    life = requests.get(f"{B}/{i}/section/campus_life", timeout=120).json().get('data') or {}
    has_h = any((t.get('slot') == 'hospital') for t in (camp.get('lead') or []) + camp.get('tabs', []))
    rep_h = [t.get('caption') for t in (life.get('lead') or []) + life.get('tabs', []) if 'Hospital corridor' in (t.get('caption') or '')]
    print(f"{i}: own_hospital={has_h} rep_hospital={bool(rep_h)} {'BAD' if has_h and rep_h else ''}")
