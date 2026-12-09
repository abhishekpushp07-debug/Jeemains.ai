"""NeetLive guide: brand files from the owner's three logo pictures (9 Dec 2026). Writes docs/neetlive/brand/:
transparent logo and mark, favicons, app icons, the social card, and the colour board. Run from the repo root:
    python3 docs/neetlive/tools/make_brand.py
The owner's originals are public links (06_BRAND.md); this script downloads them once into /tmp."""
import os
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'docs' / 'neetlive' / 'brand'
SRC = {'full': 'https://customer-assets-lxgj4vgw.emergentagent.net/job_jee-mock-tests-9--2smdd7gg/artifacts/ac780f4d57ba044c_IMG-20261209-WA9678.webp',
       'wide': 'https://customer-assets-lxgj4vgw.emergentagent.net/job_jee-mock-tests-9--2smdd7gg/artifacts/0c92aa6a553b8365_IMG-20261209-WA6496.webp',
       'icon': 'https://customer-assets-lxgj4vgw.emergentagent.net/job_jee-mock-tests-9--2smdd7gg/artifacts/78651c6233c53d88_IMG-20261209-WA3566.jpg'}
NAVY = (11, 18, 43)
PALETTE = [  # name, hex, use, text colour on it
    ('Royal Blue 600', '#2350D9', 'primary buttons, active tab, links on white', '#FFFFFF'),
    ('Royal Blue 700', '#1C3FB7', 'hover, link text, headings accent', '#FFFFFF'),
    ('Royal Blue 800', '#16318C', 'pressed, dark text accent', '#FFFFFF'),
    ('Baby Pink 200', '#F8C8DC', 'brand bands, badges, selected chips', '#0B122B'),
    ('Baby Pink 100', '#FCE4EE', 'soft cards, brand-soft surfaces', '#0B122B'),
    ('Baby Pink 50', '#FFF4F8', 'page tint behind cards', '#0B122B'),
    ('Pink Ink 700', '#A3164F', 'pink text on light (only dark pink is text)', '#FFFFFF'),
    ('Orange 500 (logo)', '#FA771E', 'live, streak, highlights: dark text only', '#0B122B'),
    ('Orange 700', '#C2410C', 'orange text, warnings', '#FFFFFF'),
    ('Royal Red 900 (logo)', '#85070B', 'wrong answers, danger, destructive', '#FFFFFF'),
    ('Royal Red 600', '#B0121B', 'danger buttons', '#FFFFFF'),
    ('Navy (logo ground)', '#0B122B', 'dark mode ground, featured dark cards', '#FFFFFF'),
    ('Success', '#0E7C45', 'correct answers (kept from JeeLive)', '#FFFFFF'),
    ('Ink / Muted', '#111827', 'text; muted #5B6478', '#FFFFFF'),
]


def fetch(name):
    p = Path('/tmp/nl_brand_' + name + Path(SRC[name]).suffix)
    if not p.exists():
        urllib.request.urlretrieve(SRC[name], p)
    return Image.open(p).convert('RGB')


def lum(h):
    r, g, b = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True)
    return (x + 0.05) / (y + 0.05)


def clear_navy(im, soft=38, hard=16):
    """The navy ground made transparent, edges kept soft."""
    im = im.convert('RGBA')
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b, _ = px[x, y]
            d = max(abs(r - NAVY[0]), abs(g - NAVY[1]), abs(b - NAVY[2]))
            a = 0 if d <= hard else 255 if d >= soft else int(255 * (d - hard) / (soft - hard))
            px[x, y] = (r, g, b, a)
    return im.crop(im.getbbox())


def font(size, bold=False):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    full, wide, icon = fetch('full'), fetch('wide'), fetch('icon')
    full.save(OUT / 'logo_full_on_navy.png'); wide.save(OUT / 'logo_wide_on_navy.png'); icon.save(OUT / 'app_icon_rounded.png')
    wide_t = clear_navy(wide.resize((1200, 400)))
    wide_t.save(OUT / 'logo_wide_transparent.png')
    mark = clear_navy(icon.crop((380, 360, 1260, 1240)).resize((512, 512)))
    mark.save(OUT / 'mark_transparent.png')
    square = icon.crop((180, 180, 1420, 1420)).resize((512, 512))   # navy square, no rounded corners: maskable icon
    square.save(OUT / 'icon_maskable_512.png')
    for s in (16, 32, 48, 180, 192, 512):
        (square if s >= 180 else icon.crop((300, 300, 1300, 1300))).resize((s, s), Image.LANCZOS).save(OUT / f'icon_{s}.png')
    icon.crop((300, 300, 1300, 1300)).resize((48, 48)).save(OUT / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
    og = Image.new('RGB', (1200, 630), NAVY)
    og.paste(full.resize((1200, 600)), (0, 15))
    og.save(OUT / 'social_card_1200x630.png')
    board(wide_t)
    print('brand files:', ', '.join(sorted(p.name for p in OUT.iterdir())))


def board(logo):
    W, row = 1600, 74
    im = Image.new('RGB', (W, 300 + row * len(PALETTE) + 360), '#FFFFFF')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 250), fill='#0B122B')
    im.paste(logo.resize((540, 180)), (40, 35), logo.resize((540, 180)))
    d.text((640, 70), 'NeetLive colour board', fill='#FFFFFF', font=font(44, True))
    d.text((640, 135), 'Main: baby pink + royal blue.  Accents: orange + royal red (from the logo).', fill='#F8C8DC', font=font(24))
    d.text((640, 175), 'Contrast ratios are WCAG; 4.5 is the minimum for body text.', fill='#C9D3F5', font=font(20))
    y = 280
    for name, hx, use, on in PALETTE:
        d.rectangle((40, y, 300, y + row - 14), fill=hx, outline='#E7E3EC')
        d.text((56, y + 18), hx, fill=on, font=font(22, True))
        d.text((330, y + 6), name, fill='#111827', font=font(24, True))
        d.text((330, y + 36), use, fill='#5B6478', font=font(19))
        d.text((1080, y + 6), f'on white {ratio(hx, "#FFFFFF"):.1f}:1', fill='#111827', font=font(19))
        d.text((1080, y + 34), f'{on} on it {ratio(hx, on):.1f}:1', fill='#5B6478', font=font(19))
        y += row
    y += 20
    d.text((40, y), 'Buttons and surfaces', fill='#111827', font=font(28, True)); y += 50
    d.rounded_rectangle((40, y, 330, y + 64), 32, fill='#2350D9'); d.text((92, y + 18), 'Start mock', fill='#FFFFFF', font=font(24, True))
    d.rounded_rectangle((360, y, 650, y + 64), 32, fill='#F8C8DC'); d.text((410, y + 18), 'Chapter-wise', fill='#0B122B', font=font(24, True))
    d.rounded_rectangle((680, y, 970, y + 64), 32, fill='#FA771E'); d.text((735, y + 18), 'LIVE NOW', fill='#0B122B', font=font(24, True))
    d.rounded_rectangle((1000, y, 1290, y + 64), 32, fill='#85070B'); d.text((1060, y + 18), 'Wrong 12', fill='#FFFFFF', font=font(24, True))
    y += 100
    d.rounded_rectangle((40, y, 760, y + 170), 28, fill='#FCE4EE')
    d.text((70, y + 24), 'Soft card on baby pink 100', fill='#0B122B', font=font(26, True))
    d.text((70, y + 70), 'Body text #111827 on #FCE4EE  ' + f'{ratio("#111827", "#FCE4EE"):.1f}:1', fill='#111827', font=font(20))
    d.text((70, y + 104), 'Link #1C3FB7 on #FCE4EE  ' + f'{ratio("#1C3FB7", "#FCE4EE"):.1f}:1', fill='#1C3FB7', font=font(20, True))
    d.rounded_rectangle((800, y, 1560, y + 170), 28, fill='#0B122B')
    d.text((830, y + 24), 'Featured dark card (navy)', fill='#FFFFFF', font=font(26, True))
    d.text((830, y + 70), 'Pink on navy #F8C8DC  ' + f'{ratio("#F8C8DC", "#0B122B"):.1f}:1', fill='#F8C8DC', font=font(20))
    d.text((830, y + 104), 'Orange on navy #FA771E  ' + f'{ratio("#FA771E", "#0B122B"):.1f}:1', fill='#FA771E', font=font(20, True))
    im.save(OUT / 'colour_board.png')


if __name__ == '__main__':
    main()
