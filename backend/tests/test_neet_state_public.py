"""Phase 111/112: NEET state quota API via public URL (meta, MH view, not_published paths, college rows)."""
import json
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api/rank/neet/state"


# Meta: 9 states in order, only MH ON, OFF ones with reason + https link
def test_meta():
    r = requests.get(f"{BASE}/meta", timeout=30)
    assert r.status_code == 200
    m = r.json()
    assert [s["code"] for s in m["states"]] == ["UP", "MH", "KA", "TN", "RJ", "BR", "PB", "DL", "MP", "KL", "GJ", "WB"]  # P126 REQ-12615: 12 plan states
    assert [s["code"] for s in m["states"] if s["on"]] == ["MH", "TN", "RJ", "BR", "PB", "DL", "MP", "KL", "WB"]  # RJ + DL since P130  # MP + PB since P129  # TN since P128 (full-row 0)  # WB since P127 (full-row 0)  # KL since P126 (20/20)  # BR since the P113 state retry (archived official capture)
    for s in m["states"]:
        assert s["link"].startswith("https://")
        if not s["on"]:
            assert s.get("reason")
        else:
            assert "reason" not in s
    assert m["other_link"].startswith("https://")


# MH OPEN MBBS view
def test_mh_open_mbbs():
    r = requests.get(BASE, params={"state": "MH", "course": "MBBS", "category": "OPEN"}, timeout=30, headers={"Accept-Encoding": "gzip"})
    assert r.status_code == 200
    v = r.json()
    assert v["status"] == "ok"
    assert v["label"] == "State quota 85 % · State CET Cell · 2025"
    assert v["rank_label"] == "AIR"
    assert v["rows"]
    for row in v["rows"]:
        assert row[1] == "MBBS" and row[3] == "OPEN"
        assert row[6] <= row[5]
        assert row[0] in v["colleges"]
    assert len(json.dumps(v)) < 60_000
    print("rows", len(v["rows"]), "raw bytes", len(r.content), "enc", r.headers.get("content-encoding"))


@pytest.mark.parametrize("cat", ["OBC", "SC", "ST", "EWS", "SEBC"])
def test_mh_other_categories(cat):
    v = requests.get(BASE, params={"state": "MH", "course": "MBBS", "category": cat}, timeout=30).json()
    assert v["status"] in ("ok", "not_published")
    if v["status"] == "ok":
        assert all(r[3] == cat for r in v["rows"])
        assert len(json.dumps(v)) < 60_000


# Unfiltered MH view size (what happens with no category)
def test_mh_unfiltered_size():
    v = requests.get(BASE, params={"state": "MH"}, timeout=30).json()
    assert v["status"] == "ok"
    print("unfiltered json bytes", len(json.dumps(v)))


# Not-published paths
def test_mh_r2_not_published():
    v = requests.get(BASE, params={"state": "MH", "round": "R9"}, timeout=30).json()
    assert v["status"] == "not_published" and v["link"].startswith("https://") and v["state"] == "MH"


def test_up_not_published():
    v = requests.get(BASE, params={"state": "UP"}, timeout=30).json()
    assert v["status"] == "andaza" and v["link"] == "https://upneet.gov.in/" and v["note"] and v["andaza"]  # P130b: labelled andaza, never blank
    assert all(c["chip"] == "Andaza · official nahi" for c in v["andaza"])


def test_xx_not_published():
    v = requests.get(BASE, params={"state": "XX"}, timeout=30).json()
    assert v["status"] == "not_published" and v["state"] is None and v["link"].startswith("https://")


def test_missing_state_param_422():
    assert requests.get(BASE, timeout=30).status_code == 422


def test_unknown_category_not_published():
    v = requests.get(BASE, params={"state": "MH", "category": "TEST_NOPE"}, timeout=30).json()
    assert v["status"] == "not_published"


# College rows
def test_kem_college():
    v = requests.get(f"{BASE}/college/seth-gs-medical-college-and-kem-hospital-mumbai", timeout=30).json()
    assert len(v["states"]) == 1
    s = v["states"][0]
    assert s["state"] == "MH" and s["official_name"] == "GSMC MUMBAI" and s["rank_label"] == "AIR"
    assert any(r[1] == "MBBS" and r[3] == "OPEN" for r in s["rows"])


def test_unknown_college():
    v = requests.get(f"{BASE}/college/TEST_no-such-college", timeout=30).json()
    assert v["states"] == []
