"""TEST-ONLY tooling (NeetLive Phase 18, JRN-161 / JRN-162): the A4 report page 1 and the share picture, drawn from a TEST attempt in a disposable DB.
Run: cd /app/backend && python tests/p18_pictures.py   -> /tmp/p18/ report_p1.png, share_<case>.png, colours.json; drops its DB.
Cases: result + series title, the long preview host and a short host (FRONTEND_URL set inside this run only), 3 and 4 subjects."""
import asyncio, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as F  # noqa: E402
from book_publishing_iso170 import H  # noqa: E402

OUT = '/tmp/p18'


def edge_ink(png, band=1200):
    """Whether any text pixel touches the right edge of the address band (the address must never be cut)."""
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(png)).convert('RGB'); w, h = im.size
    bright = [x for y in range(band, min(h, band + 60)) for x in range(w - 72, w) if sum(im.getpixel((x, y))) > 600]
    right = max((x for y in range(band, min(h, band + 60)) for x in range(w) if sum(im.getpixel((x, y))) > 600), default=0)
    return {'ink_in_right_margin': len(bright), 'rightmost_text_px': right, 'width': w}


async def main():
    import fitz
    from tejas import analysis_pdf, brand_palette
    os.makedirs(OUT, exist_ok=True)
    f = await F.build()
    r, an = await F.analysis(f['hero'], f['hero_attempt'])
    assert r.status_code == 200, r.text[:200]
    doc = fitz.open(stream=analysis_pdf.render(an, {'mine': [], 'previous': None}), filetype='pdf')
    doc[0].get_pixmap(dpi=110).save(OUT + '/report_p1.png')
    out = {'pdf_pages': len(doc), 'palette': {k: v for k, v in brand_palette.P.items() if k != 'subjects'}, 'subjects': brand_palette.P['subjects'], 'share': {}}
    four = json.loads(json.dumps(an))
    subs = four['overview'].get('subjects') or []
    names = ['Physics', 'Chemistry', 'Botany', 'Zoology']
    while subs and len(subs) < 4:
        subs.append(dict(subs[-1]))
    for g, n in zip(subs, names):
        g['name'] = n; g['subject'] = n
    series = dict(an, title='All India NEET Test Series · Mock 3')
    long_url = os.environ['FRONTEND_URL']
    for case, data, url in [('result_long', an, long_url), ('result_short', an, 'https://neetlive.ai'), ('series_long', series, long_url),
                            ('series_short', series, 'https://neetlive.ai'), ('four_subjects', four, long_url),
                            ('very_long', an, 'https://a-very-very-long-preview-host-name-for-testing-the-share-picture-address-line.preview.emergentagent.com')]:
        os.environ['FRONTEND_URL'] = url
        png = analysis_pdf.share_png(data)
        Path(f'{OUT}/share_{case}.png').write_bytes(png)
        out['share'][case] = edge_ink(png)
    os.environ['FRONTEND_URL'] = long_url
    Path(OUT + '/colours.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out['share']), 'pages', out['pdf_pages'])


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(run())
