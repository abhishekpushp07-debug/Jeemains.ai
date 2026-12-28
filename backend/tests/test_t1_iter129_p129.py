"""T1 iteration P129: NEET state quota - MP ON (DME official opening/closing), RJ/UP/PB not_published, size/privacy/regression."""
import gzip
import json
import os
import re

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/mobile/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
API = f"{BASE_URL}/api/rank/neet/state"


@pytest.fixture(scope="module")
def s():
    return requests.Session()


def get(s, **p):
    r = s.get(API, params=p, timeout=30)
    assert r.status_code == 200, r.text[:300]
    return r


# Meta / picker
def test_meta_states(s):
    d = s.get(f"{API}/meta", timeout=30).json()
    st = {x["code"]: x for x in d["states"]}
    assert st["MP"]["on"] is True
    assert st["RJ"]["on"] is True and st["UP"]["on"] is False and st["UP"]["source_kind"] == "andaza"  # P130/130b (JRN-13051/13052/13056 supersede): RJ ON from its board site, UP/GJ/KA = labelled andaza
    assert st["PB"]["on"] is True
    for c in ("TN", "MH", "BR", "KL", "WB"):
        assert st[c]["on"] is True, c


# MP no round
def test_mp_default(s):
    d = get(s, state="MP", course="MBBS").json()
    assert d["status"] == "ok" and d["rank_label"] == "AIR"
    assert [r["label"] for r in d["rounds"]] == ["Round 1 (revised)", "Round 2", "Mop-up Round"]
    assert d["final_round"] == "MOPUP" and d["categories"][0] == "UR/X/OP"
    assert {r[4] for r in d["rows"]} == {"R1", "R2", "MOPUP"}
    assert all(r[1] == "MBBS" for r in d["rows"])
    assert all(r["title"].startswith(f"DME Madhya Pradesh · {r['label']} · 2025") for r in d["rounds"])
    assert all(r[5] >= r[6] >= 1 and r[7] >= 1 for r in d["rows"])
    assert set(d["quotas"]) == {"GOVT · MP domicile YES", "Private · MP domicile NO", "Private · MP domicile YES"}


@pytest.mark.parametrize("course", ["MBBS", "BDS"])
def test_mp_size_privacy(s, course):
    r = s.get(API, params={"state": "MP", "course": course}, headers={"Accept-Encoding": "identity"}, timeout=30)
    gz = len(gzip.compress(r.content, 9))
    assert gz <= 60 * 1024, gz
    assert not re.search(r"\d{9,}", r.text)


def test_mp_category_round(s):
    d = get(s, state="MP", course="MBBS", category="UR/X/OP", round="MOPUP").json()
    assert d["status"] == "ok" and d["rows"]
    assert all(r[3] == "UR/X/OP" and r[4] == "MOPUP" for r in d["rows"])
    assert set(d["colleges"]) == {r[0] for r in d["rows"]}


def test_mp_category_known_empty_and_unknown(s):
    d = get(s, state="MP", course="MBBS", category="ZZ/X/OP").json()
    assert d["status"] == "not_published" and d["link"]
    d = get(s, state="MP", course="MBBS", round="R9").json()
    assert d["status"] == "not_published"


@pytest.mark.parametrize("code", ["RJ", "UP"])  # PB ON since iteration 117
def test_off_states(s, code):
    for p in ({}, {"round": "R1"}):
        d = get(s, state=code, course="MBBS", **p).json()
        assert d["status"] in ("ok", "andaza", "not_published")  # RJ ON (R1 is not a board-list round -> not_published); UP andaza  # P130/130b (JRN-13051/13052/13056 supersede): RJ ON from its board site, UP/GJ/KA = labelled andaza


def test_unknown_state(s):
    d = get(s, state="XX").json()
    assert d["status"] == "not_published"


@pytest.mark.parametrize("code", ["TN", "MH", "BR", "KL", "WB"])
def test_regression_states(s, code):
    d = get(s, state=code, course="MBBS").json()
    assert d["status"] == "ok" and d["rows"]
