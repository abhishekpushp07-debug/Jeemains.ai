"""T1 iteration 117 (P129 retest): Punjab ON (BFUHS official allotment lists R1/R2/R3/STRAY), MP low fixes, RJ/UP off, regression."""
import gzip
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
    return r.json()


# Meta: PB + MP ON, RJ / UP off with reasons
def test_meta(s):
    st = {x["code"]: x for x in s.get(f"{API}/meta", timeout=30).json()["states"]}
    assert st["PB"]["on"] is True and st["MP"]["on"] is True
    assert st["RJ"]["on"] is True and st["UP"]["on"] is False and st["UP"]["source_kind"] == "andaza"  # P130/130b (JRN-13051/13052/13056 supersede): RJ ON from its board site, UP/GJ/KA = labelled andaza
    for c in ("TN", "MH", "BR", "KL", "WB"):
        assert st[c]["on"] is True, c


# PB default view
def test_pb_default(s):
    d = get(s, state="PB", course="MBBS")
    assert d["status"] == "ok" and d["rank_label"] == "AIR" and d["close_label"] == "Last rank allotted"
    assert [r["label"] for r in d["rounds"]] == ["Round 1", "Round 2", "Round 3", "Stray Vacancy Round"]
    assert d["final_round"] == "R3" and d["categories"][0] == "Open"
    assert [r["dated"] for r in d["rounds"]] == ["printed 14.08.2025", "printed 26.09.2025", "printed 03.11.2025", "printed 18.11.2025"]
    assert all(r["line"] == f"Last rank allotted · {r['label']} · official allotment list" for r in d["rounds"])
    assert all(r[5] >= r[6] >= 1 and r[7] >= 1 for r in d["rows"])


def test_pb_quota_names_as_printed(s):
    d = get(s, state="PB", course="MBBS")
    q = {r[2] for r in d["rows"]}
    assert {"Govt. Quota", "Management Quota", "NRI Quota"} <= q


# PB BDS must be reachable with course=BDS (rows are stored as the printed 'B.D.S')
def test_pb_bds_rows(s):
    d = get(s, state="PB", course="BDS")
    assert d["status"] == "ok"
    assert len(d["rows"]) > 0, "PB BDS returns 0 rows: stored course is 'B.D.S' (pb129.py COURSE map lacks 'B.D.S')"


def test_pb_stray_groups(s):
    n = sum(len(get(s, state="PB", course=c, round="STRAY")["rows"]) for c in ("MBBS", "BDS", "B.D.S"))
    assert n == 26


@pytest.mark.parametrize("course", ["MBBS", "BDS"])
def test_pb_size_privacy(s, course):
    r = s.get(API, params={"state": "PB", "course": course}, headers={"Accept-Encoding": "identity"}, timeout=30)
    assert len(gzip.compress(r.content, 9)) <= 60 * 1024
    txt = re.sub(r'"(sha256|object)":"[^"]*"', "", r.text)  # file hashes are not roll numbers
    assert not re.search(r"(?<![0-9a-f])\d{9,}(?![0-9a-f])", txt)


def test_pb_empty_combo(s):
    d = get(s, state="PB", course="MBBS", category="ZZZ")
    assert d["status"] == "not_published"
    d = get(s, state="PB", course="MBBS", round="R9")
    assert d["status"] == "not_published"


# MP low fixes
def test_mp_fixes(s):
    d = get(s, state="MP", course="MBBS")
    assert d["rounds"][0]["dated"] == "printed 20.08.2025"
    assert all(r["dated"].startswith("printed ") for r in d["rounds"])
    assert d.get("info") and "Mop-up" in d["info"]


@pytest.mark.parametrize("code", ["RJ", "UP"])
def test_off_states(s, code):
    d = get(s, state=code, course="MBBS")
    assert d["status"] in ("ok", "andaza") and d["link" if d["status"] == "andaza" else "label"]  # P130/130b (JRN-13051/13052/13056 supersede): RJ ON from its board site, UP/GJ/KA = labelled andaza


@pytest.mark.parametrize("code", ["TN", "MH", "BR", "KL", "WB"])
def test_regression(s, code):
    d = get(s, state=code, course="MBBS")
    assert d["status"] == "ok" and d["rows"]
