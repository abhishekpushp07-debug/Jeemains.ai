# T1 independent checks of Matched ladder (matched_grade.mock_view / tag_tier / better / grade / combine). Pure, no DB.
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from tejas import matched_grade as G  # noqa: E402


def tiers(**counts):
    out, q = {}, 1
    for rung, n in counts.items():
        for _ in range(n):
            out[q] = rung
            q += 1
    while q <= 75:
        out[q] = None
        q += 1
    return out


# Ladder: owner gate first, stays when aim reached there
def test_gate_kept_when_aim_reached():
    v = G.mock_view(tiers(A=20, C2=30, D=10), 45, 40, 'C2')
    assert v['gate'] == 'C2' and not v['loosened'] and v['matched'] == 50 and v['state'] == 'ok'


# Ladder: loosens one rung at a time and stops at first rung reaching aim
def test_loosens_stops_at_first_rung():
    v = G.mock_view(tiers(B=10, C2=20, D=5, S=6, T=10, F=10), 45, 40, 'C2')
    assert v['gate'] == 'T' and v['loosened'] and v['matched'] == 51
    v = G.mock_view(tiers(C2=30, D=5, S=10, T=20), 45, 40, 'C2')
    assert v['gate'] == 'S' and v['matched'] == 45


def test_never_past_chapter_short_and_low():
    v = G.mock_view(tiers(C2=10, F=20), 45, 40, 'C2')
    assert v['gate'] == 'F' and v['matched'] == 30 and v['state'] == 'short'
    v = G.mock_view(tiers(C2=10, F=32), 45, 40, 'C2')
    assert v['state'] == 'low' and v['matched'] == 42


# Every match keeps its rung (counts per rung unchanged by loosening)
def test_rung_names_kept():
    v = G.mock_view(tiers(A=1, C2=4, S=10, F=40), 45, 40, 'C2')
    assert v['each']['F'] == 40 and v['each']['S'] == 10 and v['each']['A'] == 1 and v['each']['C2'] == 4
    assert G.NAMES['F'] == 'Same chapter' and G.NAMES['S'] == 'Same subtopic' and G.NAMES['T'] == 'Same topic'


def test_strict_gate_counts_only_up_to_gate():
    v = G.mock_view(tiers(A=50, C2=20), 45, 40, 'A')
    assert v['gate'] == 'A' and v['matched'] == 50
    v = G.mock_view(tiers(A=10, C2=40), 45, 40, 'A')
    assert v['gate'] == 'C2' and v['matched'] == 50 and v['loosened']


def test_empty_mock():
    v = G.mock_view({q: None for q in range(1, 76)}, 45, 40, 'C2')
    assert v['matched'] == 0 and v['state'] == 'short' and v['gate'] == 'F'


# tag_tier and better
def test_tag_tier_and_better():
    keys = {'S': {('mech', 'work', 'spring')}, 'T': {('mech', 'work'), ('opt', 'lens')}, 'F': {'mech', 'opt', 'waves'}}
    assert G.tag_tier([('mech', 'work', 'spring')], keys) == 'S'
    assert G.tag_tier([('waves', 'x', 'y'), ('opt', 'lens', 'z')], keys) == 'T'
    assert G.tag_tier([('opt', 'lens', 'z'), ('waves', '', '')], keys) == 'T'
    assert G.tag_tier([('waves', 'q', '')], keys) == 'F'
    assert G.tag_tier([('', 'work', 'spring'), ('thermo', '', '')], keys) is None
    assert G.better('D', 'S') == 'D' and G.better(None, 'F') == 'F' and G.better('T', None) == 'T' and G.better('A', 'B') == 'A'


# grade: memory never A; combine lower on dispute
def test_grade_and_combine():
    same = {f: 'SAME' for f in G.WEIGHTS}
    assert G.grade(same, True, 'DIRECT') == (100.0, 'A')
    assert G.grade(same, True, 'DIRECT', memory_based=True)[1] == 'B'
    diff = {f: 'DIFFERENT' for f in G.WEIGHTS}
    assert G.grade(diff, False, 'NO') == (0.0, 'E')
    assert G.combine('B', 'C2') == ('C2', 'DISPUTED') and G.combine('D', 'D') == ('D', 'CONFIRMED')
