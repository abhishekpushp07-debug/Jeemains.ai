"""TEST-ONLY (testing agent, Phase 18): GET report.pdf + share.png through the API in a disposable DB; sample every PDF page and the PNG for colours.
Run: cd /app/backend && bash /root/p2/solo.sh python tests/p18_endpoint_colours.py   -> /tmp/p18t/*.png; drops its DB."""
import asyncio, io, json, os, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as F  # noqa: E402
from book_publishing_iso170 import H  # noqa: E402

OUT = '/tmp/p18t'
BANNED = {'jeelive_red': (0xD9, 0x12, 0x21), 'jeelive_red2': (0xD9, 0x12, 0x22), 'rose_e11d48': (0xE1, 0x1D, 0x48), 'pink_ff6974': (0xFF, 0x69, 0x74),
          'baby_pink_fde2e4': (0xFD, 0xE2, 0xE4), 'pink_fce7f3': (0xFC, 0xE7, 0xF3), 'pink_ffe4e6': (0xFF, 0xE4, 0xE6), 'pink_fff1f2': (0xFF, 0xF1, 0xF2)}
WANT = {'action': (0x23, 0x50, 0xD9), 'wrong': (0xB0, 0x12, 0x1B), 'correct': (0x0E, 0x7C, 0x45), 'soft': (0xE9, 0xF7, 0xF5)}


def near(a, b, t=6):
    return all(abs(x - y) <= t for x, y in zip(a, b))


def pinkish(c):
    r, g, b = c
    return r > 235 and 180 < g < 235 and 190 < b < 240 and r - g > 15 and b > g


def sample(im):
    cnt = Counter(im.getdata())
    found = {k: sum(n for c, n in cnt.items() if near(c, v)) for k, v in {**BANNED, **WANT}.items()}
    found['pinkish_any'] = sum(n for c, n in cnt.items() if pinkish(c))
    return found


async def main():
    import fitz
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    f = await F.build()
    c, aid = f['hero'], f['hero_attempt']
    r, an = await F.analysis(c, aid)
    assert r.status_code == 200, r.text[:200]
    res = {}
    r = await c.get(f'/api/attempts/{aid}/analysis/report.pdf')
    res['pdf_status'] = r.status_code
    res['pdf_ct'] = r.headers.get('content-type')
    doc = fitz.open(stream=r.content, filetype='pdf')
    tot = Counter()
    for i, pg in enumerate(doc):
        pix = pg.get_pixmap(dpi=80)
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        if i < 3:
            im.save(f'{OUT}/pdf_p{i + 1}.png')
        s = sample(im)
        tot.update(s)
        txt = pg.get_text('dict')
        for b in txt['blocks']:
            for ln in b.get('lines', []):
                for sp in ln['spans']:
                    t = sp['text'].strip()
                    if t in ('Galat', 'Sahi') or t.startswith('Galat') or t.startswith('Sahi'):
                        res.setdefault('span_colours', Counter())[f"{t[:5]}:#{sp['color']:06X}"] += 1
                    if sp['flags'] & 16 and sp['size'] >= 11:
                        res.setdefault('bold_heading_colours', Counter())[f"#{sp['color']:06X}"] += 1
    res['pdf_pages'] = len(doc)
    res['pdf_colour_pixels'] = dict(tot)
    r2 = await c.get(f'/api/attempts/{aid}/analysis/share.png')
    res['png_status'] = r2.status_code
    im = Image.open(io.BytesIO(r2.content)).convert('RGB')
    im.save(f'{OUT}/share_api.png')
    res['png_size'] = im.size
    res['png_bg_corner'] = '#%02X%02X%02X' % im.getpixel((540, 1320))
    res['png_band'] = '#%02X%02X%02X' % im.getpixel((540, 5))
    res['png_banned'] = {k: v for k, v in sample(im).items() if k in BANNED or k == 'pinkish_any'}
    res['png_right_margin_ink'] = sum(1 for y in range(1200, 1260) for x in range(1008, 1080) if sum(im.getpixel((x, y))) > 600)
    for k in ('span_colours', 'bold_heading_colours'):
        res[k] = dict(res.get(k, {}))
    # wrong student / signed out cannot read another's report
    other = f.get('others') or []
    res['fixture_keys'] = list(f.keys())
    Path(OUT + '/result.json').write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(run())
