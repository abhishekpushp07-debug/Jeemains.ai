"""TEST-ONLY: where are pinkish pixels in the API PDF? edges (anti-alias) or fills. Run via solo.sh."""
import asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as F  # noqa: E402
from book_publishing_iso170 import H  # noqa: E402


def pinkish(c):
    r, g, b = c
    return r > 235 and 180 < g < 248 and 190 < b < 248 and r - g > 8 and b >= g - 2


async def main():
    import fitz
    from PIL import Image
    f = await F.build()
    c, aid = f['hero'], f['hero_attempt']
    await F.analysis(c, aid)
    r = await c.get(f'/api/attempts/{aid}/analysis/report.pdf')
    doc = fitz.open(stream=r.content, filetype='pdf')
    for i, pg in enumerate(doc):
        for dpi in (60, 120):
            pix = pg.get_pixmap(dpi=dpi)
            im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
            px = im.load()
            pts = [(x, y) for y in range(im.height) for x in range(im.width) if pinkish(px[x, y])]
            # a fill: a pink pixel whose 4 neighbours are also pink
            s = set(pts)
            core = [p for p in pts if all((p[0] + dx, p[1] + dy) in s for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            if pts:
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                print(f'page {i + 1} dpi {dpi}: pink {len(pts)} core {len(core)} bbox {min(xs)},{min(ys)}-{max(xs)},{max(ys)} sample {set(px[p] for p in core[:5])}')
        # vector fills: list drawing fill colours
        fills = {tuple(round(v, 3) for v in d['fill']) for d in pg.get_drawings() if d.get('fill')}
        print(f'page {i + 1} fills', sorted('#%02X%02X%02X' % tuple(round(v * 255) for v in fl) for fl in fills))


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(run())
