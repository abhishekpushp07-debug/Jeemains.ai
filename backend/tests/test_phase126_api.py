# P126 public-API regression: NEET state quota (BR every round, KL P1-P3, lookup, MH unchanged)
import os
import requests
from dotenv import load_dotenv
import json as _json
import pytest as _pytest
pytestmark = _pytest.mark.skipif(not _json.load(open("/app/backend/data/rank/neet_state/release_p126.json"))["on"], reason="P126 release flag OFF (served preview unchanged until the flip)")


load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api/rank/neet/state'


def test_meta_12_states():
    j = requests.get(f"{B}/meta", timeout=30).json()
    codes = [s['code'] for s in j['states']]
    assert codes == ["UP", "MH", "KA", "TN", "RJ", "BR", "PB", "DL", "MP", "KL", "GJ", "WB"], codes
    on = {s['code'] for s in j['states'] if s['on']}
    assert {"KL", "MH", "BR"} <= on
    for c in ("GJ",):  # WB ON since P127
        s = next(x for x in j['states'] if x['code'] == c)
        assert not s['on'] and s.get('reason') and s['link'].startswith('http')
    print("ON:", on)


def test_br_rounds():
    j = requests.get(B, params={"state": "BR", "course": "MBBS"}, timeout=30).json()
    assert [r['key'] for r in j['rounds']] == ["R1", "R2", "R3", "STRAY"]
    assert j['final_round'] == "STRAY"
    assert {r[4] for r in j['rows']} == {"R1", "R2", "R3", "STRAY"}


def test_kl_label_rounds():
    j = requests.get(B, params={"state": "KL", "course": "MBBS", "category": "SM"}, timeout=30).json()
    assert j['status'] == 'ok'
    assert j['rank_label'] == "KEAM rank (state)"
    assert [r['key'] for r in j['rounds']] == ["P1", "P2", "P3"]
    assert "AIR" not in j['rank_label']
    assert j['label'] == "State quota 85 % · CEE Kerala (KEAM) · 2025", j['label']
    assert all(r[3] == "SM" for r in j['rows'])


def test_kl_lookup():
    j = requests.get(f"{B}/lookup", params={"state": "KL", "air": 2830}, timeout=30).json()
    assert j['row_air'] == 2829 and j['rank'] == 182
    assert j['line'] == "Official Kerala list: AIR 2,829 → KEAM rank 182", j['line']  # P130 REQ-13006 wording
    # exact printed row
    j2 = requests.get(f"{B}/lookup", params={"state": "KL", "air": 2829}, timeout=30).json()
    assert j2['row_air'] == 2829 and j2['rank'] == 182


def test_lookup_edges():
    assert requests.get(f"{B}/lookup", params={"state": "MH", "air": 2830}, timeout=30).json()['status'] == 'not_published'
    assert requests.get(f"{B}/lookup", params={"state": "ZZ", "air": 2830}, timeout=30).json()['status'] == 'not_published'
    assert requests.get(f"{B}/lookup", params={"state": "KL", "air": 0}, timeout=30).status_code == 422
    j = requests.get(f"{B}/lookup", params={"state": "KL", "air": 1}, timeout=30).json()
    print("KL air=1 ->", j)


def test_mh_unchanged():
    j = requests.get(B, params={"state": "MH", "course": "MBBS"}, timeout=30).json()
    assert j['status'] == 'ok'  # P127 (REQ-12707): MH now has every proven round; R1 stays byte-equal (test_phase127)
    assert [r['key'] for r in j['rounds']][0] == 'R1' and j['final_round'] == 'S1' and "lookup" not in j


def test_gj_wb_not_published():
    for c in ("GJ",):  # WB ON since P127
        j = requests.get(B, params={"state": c, "course": "MBBS"}, timeout=30).json()
        assert j['status'] == 'andaza' and j['link'].startswith('http') and j['note'] and j['andaza']  # P130b: GJ = labelled andaza ranges


def test_bad_round_and_cat():
    assert requests.get(B, params={"state": "KL", "course": "MBBS", "round": "R9"}, timeout=30).json()['status'] == 'not_published'
    assert requests.get(B, params={"state": "BR", "course": "MBBS", "category": "NOPE"}, timeout=30).json()['status'] == 'not_published'
