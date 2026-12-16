# Build contact sheets of campus + life photos per college (visual check of slots / representative)
import os, io, requests, sys
from PIL import Image, ImageDraw
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
U = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/')
IDS = ["aiims-delhi-new-delhi", "christian-medical-college-vellore", "banaras-hindu-university-varanasi",
       "national-institute-of-mental-health-and-neuro-sciences-banga", "madras-medical-college-and-government-general-hospital-chenn"]
seen = {}
for cid in IDS + ["siksha-o-anusandhan-bhubaneswar-medical"]:
    for k in ("campus", "hostel_life", "campus_life"):
        d = requests.get(f"{U}/api/colleges/{cid}/section/{k}", timeout=120).json().get('data') or {}
        for t in d.get('lead') or []:
            p = t.get('pic') or {}
            m = p.get('key_mid') or p.get('mid')
            if m and m not in seen:
                seen[m] = f"{cid[:14]}|{t.get('caption')}"[:60]
tiles = []
for m, cap in seen.items():
    url = m if m.startswith('http') else U + m
    im = Image.open(io.BytesIO(requests.get(url, timeout=60).content)).convert('RGB')
    im.thumbnail((360, 270))
    t = Image.new('RGB', (360, 300), 'white'); t.paste(im, (0, 0))
    ImageDraw.Draw(t).text((4, 278), cap, fill='black')
    tiles.append(t)
cols = 4
for i in range(0, len(tiles), 12):
    chunk = tiles[i:i + 12]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 360, rows * 300), 'white')
    for j, t in enumerate(chunk):
        sheet.paste(t, ((j % cols) * 360, (j // cols) * 300))
    sheet.save(f"/tmp/sheet{i // 12}.jpg", quality=60)
print(len(tiles), "tiles")
