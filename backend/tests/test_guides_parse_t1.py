"""TEST-ONLY (T1, 5 Dec): pure unit checks of tejas/guides.py parse()/safe_href()/inline() - no DB call is made (DB_NAME is pointed
at a never-used tejas_isolated_* name before import, and only pure functions run).
Run: cd /app/backend && bash /root/p2/solo.sh python -m pytest -q -p no:cacheprovider tests/test_guides_parse_t1.py
"""
import os
import sys
from pathlib import Path

os.environ['DB_NAME'] = 'tejas_isolated_t1_unit_never_used'
if 'MONGO_URL' not in os.environ:  # motor connects lazily; nothing here issues a query
    os.environ['MONGO_URL'] = [l.split('=', 1)[1].strip().strip('"') for l in open(Path(__file__).resolve().parents[1] / '.env') if l.startswith('MONGO_URL=')][0]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from tejas.guides import parse, safe_href, inline  # noqa: E402

GOOD = "slug: test-unit-guide\n# TEST Unit H1\nFirst para with **bold** and [pyq](/jee-main/pyq).\n## Sec\n- a\n- b\n1. one\n2. two\n"


# Parser: shape of a normal article
def test_parse_basic():
    meta, blocks = parse(GOOD)
    assert meta['slug'] == 'test-unit-guide' and meta['h1'] == 'TEST Unit H1'
    assert meta['title'].endswith('| NeetLive.ai')
    assert [b['t'] for b in blocks] == ['p', 'h2', 'ul', 'ol']
    assert {'t': 'a', 'v': 'pyq', 'href': '/jee-main/pyq'} in blocks[0]['x']


# Links: javascript:, data:, protocol-relative are dropped to text
@pytest.mark.parametrize('h', ['javascript:alert(1)', 'data:text/html,x', '//evil.com', 'http://evil.com', 'JavaScript:alert(1)'])
def test_bad_hrefs_dropped(h):
    assert safe_href(h) is None
    assert not [s for s in inline(f'[x]({h})') if s['t'] == 'a']


# Backslash variant: browsers treat "/\evil.com" as "//evil.com" (protocol-relative) -> should also be refused
def test_backslash_protocol_relative_refused():
    assert safe_href('/\\evil.com') is None, 'safe_href lets "/\\evil.com" through (browsers open https://evil.com)'


# Required heading / paragraph give 422
def test_missing_h1_422():
    with pytest.raises(HTTPException) as e:
        parse('just a paragraph without any heading here')
    assert e.value.status_code == 422


def test_no_paragraph_422():
    with pytest.raises(HTTPException) as e:
        parse('# Only a heading\n## and a sub\n')
    assert e.value.status_code == 422


# Practice links: only site paths are kept, max 4
def test_practice_only_site_paths():
    meta, _ = parse('practice: Mocks | /jee-main/free-mock-tests\npractice: Bad | https://evil.com\n# TEST H\nPara text here.')
    assert meta['practice'] == [{'text': 'Mocks', 'href': '/jee-main/free-mock-tests'}]


# <script> stays plain text inside a segment
def test_script_is_text():
    _, blocks = parse('# TEST H\n<script>alert(1)</script> para')
    assert blocks[0]['x'] == [{'t': 's', 'v': '<script>alert(1)</script> para'}]
