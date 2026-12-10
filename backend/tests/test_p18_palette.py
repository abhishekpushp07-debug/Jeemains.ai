"""NeetLive Phase 18 (REQ-180 / REQ-181): backend picture makers read brand_palette (MACHINE) with the LOCAL NeetLive values.
Run: cd /app/backend && python -m pytest -q tests/test_p18_palette.py"""
import json, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tejas import brand_palette  # noqa: E402

TEJAS = Path(__file__).resolve().parents[1] / 'tejas'
PINK = {'#F8C8DC', '#FCE4EE', '#FFF4F8', '#FF6974', '#FF8E98', '#E11D48', '#FF5C8A'}
JEELIVE_RED = {'#D91221', '#D91222', '#D90F23', '#E11D48'}


def test_makers_carry_no_raw_colour():
    for f in ('analysis_pdf.py', 'reports.py'):
        s = (TEJAS / f).read_text()
        assert not re.findall(r"['\"]#[0-9A-Fa-f]{6}['\"]", s), f
        assert not re.findall(r'\(0\.\d+, ?0\.\d+, ?0\.\d+\)', s), f


def test_neetlive_values_and_split_red():
    p = brand_palette.P
    assert p['action'] == '#2350D9' and p['wrong'] == '#B0121B' and p['correct'] == '#0E7C45' and p['soft'] == '#E9F7F5' and p['ink'] == '#0B122B'
    used = {v.upper() for k, v in p.items() if isinstance(v, str)} | {v.upper() for v in p['subjects'].values()}
    assert not used & PINK and not used & JEELIVE_RED, used & (PINK | JEELIVE_RED)


def test_four_subjects():
    s = brand_palette.subject
    # The share picture is navy, so its bars use the dark-theme subject colours of app-theme.css (light #2350D9 / #FA771E / #0E7C45 / #A3164F).
    assert (s('Physics'), s('Chemistry'), s('Botany'), s('Zoology')) == ('#5B83F0', '#FA771E', '#22A06B', '#E879A9')
    css = (Path(__file__).resolve().parents[2] / 'frontend/src/app-theme.css').read_text()
    assert all(f'--subj-{k}:{v}' in css for k, v in (('physics', '#5B83F0'), ('botany', '#22A06B'), ('zoology', '#E879A9')))
    assert len({s('Physics'), s('Mathematics')}) == 2


def test_stored_pictures_follow_the_palette():
    assert len(brand_palette.SIG) == 10 and "field + '_palette': SIG" in (TEJAS / 'analysis_api.py').read_text()


def test_jeelive_default_without_local_file(tmp_path):
    p = brand_palette.load(str(tmp_path / 'none.json'))
    assert p['action'] == p['wrong'] == '#D91221' and p == brand_palette.JEELIVE


def test_local_file_overrides_only_known_keys(tmp_path):
    f = tmp_path / 'p.json'; f.write_text(json.dumps({'action': '#000000', 'nonsense': '#123456', 'subjects': {'phys': '#111111'}}))
    p = brand_palette.load(str(f))
    assert p['action'] == '#000000' and 'nonsense' not in p and p['subjects']['phys'] == '#111111'


def test_address_line_fits(monkeypatch):
    from PIL import Image, ImageDraw, ImageFont
    import matplotlib
    from tejas.analysis_pdf import address_line
    base = matplotlib.get_data_path() + '/fonts/ttf/DejaVuSans'
    font = lambda size, bold=True: ImageFont.truetype(base + ('-Bold.ttf' if bold else '.ttf'), size)
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    lead = 'Free mock tests + poora analysis: '
    for host in ('neetlive.ai', 'neet-mock-live--064ec8ar.preview.emergentagent.com', 'x' * 160 + '.example.com'):
        size, line = address_line(d, font, lead, host, 936)
        assert d.textlength(line, font=font(size)) <= 936 and size >= 20
        assert line.startswith(lead) and (line == lead + host or '…' in line)
    assert address_line(d, font, lead, 'neetlive.ai', 936) == (30, lead + 'neetlive.ai')
