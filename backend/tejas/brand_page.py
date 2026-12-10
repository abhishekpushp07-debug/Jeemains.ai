"""Super Admin › Brand (NeetLive Phase 20, REQ-193..195): the owner's read-only brand page — the colour board, the logos and the
side-by-side sheet (Phase 4 before pictures next to the Phase 20 after pictures), plus a Download PDF of the sheet. Owner only; nothing writes."""
import csv, io, re
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Path as P
from fastapi.responses import FileResponse, Response
from fastapi.concurrency import run_in_threadpool
from .auth import owner
from . import brand_palette

router = APIRouter(prefix='/api', tags=['Brand'])
ROOT = Path(__file__).resolve().parents[2]
SIDES = {'before': ROOT / 'memory/neetlive/before_pictures', 'after': ROOT / 'memory/neetlive/after_pictures'}
LOGOS = ['neetlive-logo-wide.svg', 'neetlive-logo-wide-light.webp', 'neetlive-logo-wide-dark.webp', 'neetlive-mark.svg', 'neetlive-icon-512.png', 'neetlive-icon-maskable-512.png', 'neetlive-icon-180.png', 'neetlive-social-1200x630.png', 'neetlive-colour-board.png']
NAME = P(pattern=r'^[a-z0-9_]{1,60}__(340|390|1440)__(light|dark)\.jpg$')
_READ = ('owner_only_brand_page_read', 'normal', 'read')
CONTRACTS = {'brand_page.board': _READ, 'brand_page.picture': _READ, 'brand_page.sheet_pdf': ('owner_only_brand_sheet_pdf', 'normal', 'read')}
# 06_BRAND.md colours the owner signs off (light / dark), the four subjects, the teal family of Phase 16.1.
BOARD = [('Royal Blue 600 · actions', '#2350D9', '#2350D9'), ('Royal Ink 800 · strong blue', '#16318C', '#9DB4FF'), ('Navy 950 · text / dark page', '#0B122B', '#0B122B'),
         ('Card (dark)', '#FFFFFF', '#121A38'), ('Royal Red 600 · wrong / danger', '#B0121B', '#FF7A85'), ('Orange 500 · live / attention', '#FA771E', '#FA771E'),
         ('Orange 700 · orange text', '#C2410C', '#FA771E'), ('Green 700 · correct', '#0E7C45', '#56D99A'), ('Teal Ink · teal text', '#0D6B66', '#A9E0D9'),
         ('Teal 100 · soft grounds', '#E9F7F5', '#133540'), ('Teal line', '#DCEBE8', '#26335E'),
         ('Physics', '#2350D9', '#5B83F0'), ('Chemistry', '#FA771E', '#FA771E'), ('Botany', '#0E7C45', '#22A06B'), ('Zoology', '#A3164F', '#E879A9')]


def rows():
    out = []
    with (SIDES['before'] / 'index.csv').open() as fh:
        for r in csv.DictReader(fh):
            name = Path(r['path']).name
            out.append({'screen': r['screen'], 'width': int(r['width']), 'mode': r['mode'], 'name': name, 'url': r['url'],
                        'before': (SIDES['before'] / name).exists(), 'after': (SIDES['after'] / name).exists()})
    return out


@router.get('/admin/brand')
async def board(u=Depends(owner)):
    r = rows()
    return {'colours': [{'name': n, 'light': a, 'dark': b} for n, a, b in BOARD], 'palette': {k: v for k, v in brand_palette.P.items() if k != 'subjects'},
            'logos': ['/brand/' + l for l in LOGOS], 'rows': r, 'pairs': sum(x['before'] and x['after'] for x in r), 'missing_after': [x['name'] for x in r if not x['after']]}


@router.get('/admin/brand/picture/{side}/{name}')
async def picture(side: str = P(pattern='^(before|after)$'), name: str = NAME, u=Depends(owner)):
    f = SIDES[side] / name
    if not f.exists():
        raise HTTPException(404, 'Yeh picture abhi nahi hai.')
    return FileResponse(f, media_type='image/jpeg', headers={'Cache-Control': 'private, max-age=300'})


def _sheet():
    import fitz
    from PIL import Image
    doc = fitz.open(); W, H = 595, 842
    page = doc.new_page(width=W, height=H)
    page.insert_text((40, 56), 'NeetLive.ai · brand sheet (G2)', fontsize=18, color=brand_palette.pdf('ink'))
    page.insert_text((40, 76), 'Colour board: light | dark', fontsize=10, color=brand_palette.pdf('mute'))
    y = 92
    for n, a, b in BOARD:
        for x, h in ((40, a), (100, b)):
            rgb = tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
            page.draw_rect(fitz.Rect(x, y, x + 52, y + 26), color=brand_palette.pdf('line'), fill=rgb)
        page.insert_text((166, y + 17), f'{n}   {a} / {b}', fontsize=9.5, color=brand_palette.pdf('ink')); y += 34
    def thumb(f, w=250):
        im = Image.open(f).convert('RGB'); im.thumbnail((w * 2, 380 * 2)); b = io.BytesIO(); im.save(b, 'JPEG', quality=62); return b.getvalue(), im.size
    per, r = 2, [x for x in rows() if x['before'] or x['after']]
    for i in range(0, len(r), per):
        page = doc.new_page(width=W, height=H); y = 40
        for x in r[i:i + per]:
            page.insert_text((40, y + 10), f"{x['screen']} · {x['width']} px · {x['mode']}   (left: before, old look · right: after, new look)", fontsize=9, color=brand_palette.pdf('ink'))
            for col, side in ((40, 'before'), (305, 'after')):
                f = SIDES[side] / x['name']
                if f.exists():
                    data, (tw, th) = thumb(f); h = min(360, 250 * th / tw)
                    page.insert_image(fitz.Rect(col, y + 16, col + 250, y + 16 + h), stream=data, keep_proportion=True)
                else:
                    page.insert_text((col, y + 40), 'no picture', fontsize=9, color=brand_palette.pdf('mute'))
            y += 390
    return doc.tobytes(garbage=4, deflate=True)


@router.get('/admin/brand/sheet.pdf')
async def sheet_pdf(u=Depends(owner)):
    data = await run_in_threadpool(_sheet)
    return Response(data, media_type='application/pdf', headers={'Content-Disposition': 'attachment; filename="NeetLive-brand-sheet.pdf"', 'Cache-Control': 'no-store'})
