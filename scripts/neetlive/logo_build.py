"""TEST-ONLY tooling (NeetLive Phase 11.1): build the shipped NeetLive logo files from one vector traced from the owner's master picture
(docs/neetlive/brand/owner_2026-12-09/WA0329_MASTER.webp). Inputs: potrace outputs in docs/neetlive/brand/owner_2026-12-09/final/trace (mark_o.svg orange hexagon, mark_r.svg red pulse,
word.svg wordmark, strap.svg strapline). Writes docs/neetlive/brand/owner_2026-12-09/final/*.svg and frontend/public/brand + backend/assets/brand files."""
import io, re, shutil
from pathlib import Path
import cairosvg
from PIL import Image

T = Path('/app/docs/neetlive/brand/owner_2026-12-09/final/trace'); FINAL = Path('/app/docs/neetlive/brand/owner_2026-12-09/final'); PUB = Path('/app/frontend/public/brand'); BACK = Path('/app/backend/assets/brand')
# gradient stops measured on the master picture (its orange runs #FA8A1A → #E0450F; the owner's SVG stops #FFB300 → #FF3D00 render lighter)
NAVY_LOGO, NAVY_UI = '#0F1733', '#0B122B'
DEFS = ('<defs><linearGradient id="nlo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FA8A1A"/><stop offset=".5" stop-color="#EE6414"/>'
        '<stop offset="1" stop-color="#E0450F"/></linearGradient><linearGradient id="nlr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#A50000"/>'
        '<stop offset="1" stop-color="#7A0000"/></linearGradient><linearGradient id="nlw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#EA7628"/>'
        '<stop offset="1" stop-color="#E2712A"/></linearGradient></defs>')


def part(name):
    s = (T / f'{name}.svg').read_text()
    tr = re.search(r'<g transform="([^"]*)"', s).group(1)
    tr = re.sub(r'(\d+\.\d+)', lambda m: ('%.4f' % float(m.group(1))).rstrip('0').rstrip('.'), tr)
    paths = ''.join(re.findall(r'<path d="([^"]*)"', s))
    w, h = (float(x) for x in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
    return tr, re.sub(r'\s+', ' ', paths), w, h


MO, MR, WD = part('mark_o'), part('mark_r'), part('word')
ST = part('strap') if (T / 'strap.svg').exists() else None
MW, MH = MO[2], MO[3]


def mark(x=0, y=0, s=1):
    return (f'<g transform="translate({x:g} {y:g}) scale({s:g})"><g transform="{MO[0]}"><path fill="url(#nlo)" d="{MO[1]}"/></g>'
            f'<g transform="{MR[0]}"><path fill="url(#nlr)" d="{MR[1]}"/></g></g>')


def word(x, y, s, fill='url(#nlw)'):
    return f'<g transform="translate({x:g} {y:g}) scale({s:g})"><g transform="{WD[0]}"><path fill="{fill}" d="{WD[1]}"/></g></g>'


def svg(w, h, body, bg=None, rx=0):
    rect = f'<rect width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{bg}"/>' if bg else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" role="img" aria-label="NeetLive.ai">{DEFS}{rect}{body}</svg>'


def wide():  # horizontal: word height 0.40 of the mark, gap 0.256 (owner's horizontal picture), centred
    ws = 0.40 * MH / WD[3]; gap = 0.256 * MH; W = MW + gap + WD[2] * ws
    return svg(W, MH, mark() + word(MW + gap, (MH - WD[3] * ws) / 2, ws))


def stacked(bg=None, strap=False):  # the master layout: word under the mark (offsets measured on the master)
    pad = 120; W = max(MW, WD[2]) + 2 * pad; wy = MH + 63
    H = wy + WD[3] + pad + (int(ST[3] * 0.62) + 70 if strap and ST else 0)
    body = mark((W - MW) / 2, pad) + word((W - WD[2]) / 2 - 12, pad + wy, 1)
    if strap and ST:
        s = 0.62; body += f'<g transform="translate({(W - ST[2] * s) / 2:g} {pad + wy + WD[3] + 70:g}) scale({s})"><g transform="{ST[0]}"><path fill="#E8EAF2" d="{ST[1]}"/></g></g>'
    return svg(W, H + pad, body, bg)


def icon(size=1000, bg=NAVY_LOGO, rx=225, pad=0.17):
    s = size * (1 - 2 * pad) / max(MW, MH)
    return svg(size, size, mark((size - MW * s) / 2, (size - MH * s) / 2, s), bg, rx)


def png(svg_text, w, h=None):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg_text.encode(), output_width=w, output_height=h))).convert('RGBA')


def main():
    FINAL.mkdir(parents=True, exist_ok=True)
    files = {'neetlive-mark.svg': svg(MW, MH, mark()), 'neetlive-logo-wide.svg': wide(), 'neetlive-logo-stacked.svg': stacked(),
             'neetlive-logo-stacked-navy.svg': stacked(NAVY_LOGO), 'neetlive-logo-stacked-strapline-navy.svg': stacked(NAVY_LOGO, True),
             'neetlive-icon.svg': icon()}
    for n, t in files.items():
        (FINAL / n).write_text(t)
    for n in ('neetlive-mark.svg', 'neetlive-logo-wide.svg'):
        shutil.copyfile(FINAL / n, PUB / n)
    for sz in (16, 32, 48, 180, 192, 512):
        png(icon(pad=0.12 if sz <= 48 else 0.17, rx=180 if sz <= 48 else 225), sz).save(PUB / f'neetlive-icon-{sz}.png', optimize=True)
    png(icon(rx=0), 180).convert('RGB').save(PUB / 'neetlive-icon-180.png', optimize=True)
    png(icon(rx=0, pad=0.24, bg=NAVY_LOGO), 512).save(PUB / 'neetlive-icon-maskable-512.png', optimize=True)
    ico = [png(icon(pad=0.12, rx=180), s) for s in (16, 32, 48)]
    ico[2].save(PUB / 'neetlive-favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
    shutil.copyfile(PUB / 'neetlive-favicon.ico', PUB.parent / 'favicon.ico')
    png(icon(), 1600).save(PUB / 'neetlive-app-icon.png', optimize=True)
    card = Image.new('RGBA', (1200, 630), NAVY_LOGO)
    st = png(stacked(None, True), 900); k = min(560 / st.height, 1100 / st.width); st = st.resize((round(st.width * k), round(st.height * k)), Image.LANCZOS)
    card.alpha_composite(st, ((1200 - st.width) // 2, (630 - st.height) // 2)); card.convert('RGB').save(PUB / 'neetlive-social-1200x630.png', optimize=True)
    w = png(wide(), 420); w.save(BACK / 'neetlive-logo-report.png', optimize=True)
    png(wide(), 560).save(BACK / 'neetlive-logo-share-dark.png', optimize=True)
    png(wide(), 480).save(PUB / 'neetlive-logo-wide-transparent.png', optimize=True)
    png(stacked(NAVY_LOGO), 2000).convert('RGB').save(PUB / 'neetlive-logo-full-navy.png', optimize=True)
    png(svg(MW, MH, mark()), 481).save(PUB / 'neetlive-mark.png', optimize=True)
    png(svg(MW, MH, mark()), 96).save(PUB / 'neetlive-mark-96.png', optimize=True)
    for n in files:
        print(n, len(files[n]))


main()
