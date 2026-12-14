"""NeetLive Phase 18 guard (REQ-182, JRN-163): chart components never carry a raw hex for a subject colour, and JS reads colours only through lib/colours.js.
Run: cd /app/backend && python -m pytest -q tests/test_p18_chart_hex.py"""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / 'frontend' / 'src'
CHARTS = ['components/analysis', 'components/series/insights', 'components/series/JourneyCard.js', 'components/results/ResultAnalysis.js',
          'components/results/JourneyChart.js', 'components/results/LearningMeters.js', 'components/rank/DreamMeter.js', 'features/score200/parts.js']
# Subject colours: NeetLive light / dark (app-theme.css --subj-*) and the JeeLive ones these charts used before Phase 18.
SUBJECT_HEX = {'#2350D9', '#5B83F0', '#FA771E', '#C2410C', '#0E7C45', '#22A06B', '#A3164F', '#E879A9', '#2563EB', '#0E9F6E', '#D97706', '#059669'}
HEX = re.compile(r'#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b')
COLOUR_READ = re.compile(r"getComputedStyle\([^)]*\)\.getPropertyValue\(\s*['\"]--(?![\w-]*(width|height|size|gap|zoom))")


def chart_files():
    for c in CHARTS:
        p = SRC / c
        yield from (sorted(p.rglob('*.js')) if p.is_dir() else [p])


def subject_hex_in(text):
    return sorted({h.upper() for h in HEX.findall(text) if h.upper() in SUBJECT_HEX})


def test_chart_files_exist():
    assert all(p.exists() for p in chart_files())


def test_no_raw_subject_hex_in_chart_components():
    found = {str(p.relative_to(SRC)): subject_hex_in(p.read_text()) for p in chart_files()}
    assert not {k: v for k, v in found.items() if v}, found


def test_scratch_insert_is_caught():
    p = SRC / 'components/series/insights/parts.js'
    scratch = p.read_text() + "\nconst SCRATCH = {Physics: '#2350D9'};\n"
    assert subject_hex_in(scratch) == ['#2350D9']


def test_colour_reads_go_through_the_helper():
    others = [str(p.relative_to(SRC)) for p in SRC.rglob('*.js') if 'colours.js' not in p.name and COLOUR_READ.search(p.read_text())]
    assert not others, others


def test_subjects_have_four_tokens():
    helper = (SRC / 'lib/colours.js').read_text()
    for s in ('physics', 'chemistry', 'botany', 'zoology'):
        assert f"{s}: '--subj-{s}'" in helper
    css = (SRC / 'app-theme.css').read_text()
    assert '--subj-zoology:#A3164F' in css and '--subj-physics:#2350D9' in css and '--subj-chemistry:#FA771E' in css and '--subj-botany:#0E7C45' in css
