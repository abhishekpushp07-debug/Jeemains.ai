"""Root (20 Dec): MathJax has no glyph for ⚥ ♂ ♀ and falls back to <text font-family="serif">, i.e. the phone's system font.
These are replaced by drawn vector paths in font units (em = 1000, y-up, baseline 0; MathJax's advance for an unknown character is
0.68 em, so each glyph lives in x 0..680), stroked like the neighbouring glyphs' weight and scaled by the <text>'s own font-size.
  replace_text_glyphs(svg) -> svg ; preview(svg, glyphs) -> a self-contained SVG for a server-side check render"""
import re

_ARROW = "M{x0} {y0}L600 630M600 630L470 630M600 630L600 500"
VEC = {  # stroke paths, y-up font units
    "⚥": "M470 330A170 170 0 1 0 130 330A170 170 0 1 0 470 330Z" + _ARROW.format(x0=420, y0=450) + "M300 160L300 -150M180 -40L420 -40",
    "♂": "M470 260A190 190 0 1 0 90 260A190 190 0 1 0 470 260Z" + _ARROW.format(x0=414, y0=394),
    "♀": "M530 420A190 190 0 1 0 150 420A190 190 0 1 0 530 420Z" + "M340 230L340 -150M210 30L470 30",
}
TEXT = re.compile(r'<text([^>]*)>([⚥♂♀])</text>')


def replace_text_glyphs(svg: str) -> str:
    def rep(m):
        fs = float((re.search(r'font-size="([\d.]+)px"', m.group(1)) or [0, 1000])[1])
        return (f'<g transform="scale({fs / 1000:.3f})"><path d="{VEC[m.group(2)]}" fill="none" stroke="currentColor" '
                f'stroke-width="62" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return TEXT.sub(rep, svg or "")


def preview(svg: str, glyphs: dict) -> str:
    defs = "".join(f'<path id="{k}" d="{v}"/>' for k, v in (glyphs or {}).items())
    return svg.replace(">", "><defs>" + defs + "</defs>", 1).replace('fill="currentColor"', 'fill="#1F2A37"').replace('stroke="currentColor"', 'stroke="#1F2A37"')
