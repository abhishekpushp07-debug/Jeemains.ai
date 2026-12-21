"""Root (20 Dec): ⚥ ♂ ♀ in formula SVGs are drawn vector paths, never a system-font <text>."""
import re

from features.witcards.engine.glyph78 import VEC, preview, replace_text_glyphs
from features.witcards.importer import shrink_svg

MJ = ('<svg viewBox="0 -750 1656 1000"><defs><path id="MJX-1-TEX-N-4B" d="M10 20L30 40"/></defs><g transform="scale(1,-1)">'
      '<g transform="translate(1056,0)"><text data-variant="normal" transform="scale(1,-1)" font-size="884px" font-family="serif">⚥</text></g>'
      '<use xlink:href="#MJX-1-TEX-N-4B"/></g></svg>')


def test_each_symbol_becomes_a_path():
    for ch in VEC:
        out = replace_text_glyphs(f'<g><text font-size="884px">{ch}</text></g>')
        assert "<text" not in out and ch not in out and 'stroke="currentColor"' in out and VEC[ch] in out


def test_scale_follows_font_size():
    assert 'scale(0.884)' in replace_text_glyphs('<text font-size="884px">⚥</text>')
    assert 'scale(0.707)' in replace_text_glyphs('<text font-size="707px">♀</text>')


def test_other_text_is_left_alone():
    s = '<text font-size="884px">⁻¹⁹</text>'
    assert replace_text_glyphs(s) == s


def test_importer_shrink_applies_it_after_rounding():
    svg, glyphs = shrink_svg(MJ)
    assert "<text" not in svg and "scale(0.884)" in svg and 'stroke="currentColor"' in svg and glyphs == {"TEX-N-4B": "M10 20L30 40"}


def test_glyphs_fit_the_mathjax_advance():
    for d in VEC.values():
        xs = [float(x) for x in re.findall(r"[ML](-?\d+)\s", d)]
        assert min(xs) >= 0 and max(xs) <= 680


def test_preview_is_self_contained():
    svg, glyphs = shrink_svg(MJ)
    p = preview(svg, glyphs)
    assert '<path id="TEX-N-4B"' in p and "currentColor" not in p
