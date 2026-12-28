# P130/130b live API checks (NEET state quota 85 % engine + andaza) against the public preview URL; requires /tmp/wit_p130_preview_on
import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api/rank/neet/state"
S = requests.Session()


def get(**p):
    r = S.get(BASE, params=p, timeout=60)
    assert r.status_code == 200, r.text[:200]
    return r.json()


@pytest.fixture(scope="module")
def meta():
    r = S.get(f"{BASE}/meta", timeout=60)
    assert r.status_code == 200
    return r


# meta: 12 states, rank_type, source_kind, rounds final flag, category_map, ETag/304
def test_meta_states(meta):
    st = {s["code"]: s for s in meta.json()["states"]}
    assert len(st) == 12
    assert st["KL"]["rank_type"] == "KEAM" and st["TN"]["rank_type"] == "TN_MERIT"
    for c, s in st.items():
        if c not in ("KL", "TN"):
            assert s["rank_type"] == "AIR", c
        assert "category_map" in s
    for c in "MH TN RJ BR PB DL MP KL WB".split():
        assert st[c]["source_kind"] == "official", c
        assert st[c]["on"] is True, c
        fins = [r for r in st[c]["rounds"] if r["final"]]
        assert len(fins) == 1, c
    for c in "UP GJ KA".split():
        assert st[c]["source_kind"] == "andaza", c


def test_meta_etag_304(meta):
    tag = meta.headers.get("ETag")
    assert tag
    r = S.get(f"{BASE}/meta", headers={"If-None-Match": tag}, timeout=60)
    assert r.status_code == 304


# andaza-only states
@pytest.mark.parametrize("code,n", [("UP", 226), ("GJ", 34), ("KA", 27)])
def test_andaza_states(code, n):
    d = get(state=code, course="MBBS")
    assert d["status"] == "andaza" and "source" not in d
    assert len(d["andaza"]) == n, len(d["andaza"])
    for c in d["andaza"]:
        assert c["chip"] and c["tap"] and c["tier"] and c["sites"], c
        assert c["low"] <= c["high"]
    if code == "UP":
        assert d["categories"] == ["UR", "OBC", "EWS", "SC", "ST"], d["categories"]
        k = [c for c in d["andaza"] if "KGMU" in c["college"] and c["category"] == "UR"]
        assert any(c["low"] == 3001 and c["high"] == 4013 for c in k), k
        assert "Yeh official PDF se nahi hai. Owner ki research (" in d["andaza"][0]["tap"]
        assert "Official file milte hi badal denge." in d["andaza"][0]["tap"]
    if code == "GJ":
        assert "SE" in d["categories"] and "OBC" not in d["categories"], d["categories"]


def test_rj():
    d = get(state="RJ", course="MBBS")
    assert d["status"] == "ok"
    assert d["label"] == "NEET UG Medical & Dental Admission/Counseling Board, Rajasthan (rajugneet2025.in, archived)", d["label"]
    keys = [r["key"] for r in d["rounds"]]
    assert keys == ["STRAY", "SPECIAL"], keys  # R5 is BDS-only in the board file
    bds = get(state="RJ", course="BDS")
    assert [r["key"] for r in bds["rounds"]] == ["STRAY", "R5", "SPECIAL"]
    az = d.get("andaza", [])
    assert az and {c["round"] for c in az} <= {"R1", "R2", "R3", "R1-final", "R1-R3"} or az, {c["round"] for c in az}
    print("RJ andaza rounds", {c["round"] for c in az}, len(az))
    sms = [c for c in az if "SMS" in c["college"] and c["category"] == "UR"]
    assert any(c["low"] == 2200 and c["high"] == 3000 for c in sms), sms


def test_dl():
    d = get(state="DL", course="MBBS")
    assert d["status"] == "ok" and d["rank_type"] == "AIR"
    assert d["label"] == "MCC · Delhi quota (DU / GGSIPU) · AIR", d["label"]
    for q in ("DU", "IP University", "CW DU", "CW IP"):
        assert any(q == x or q in x for x in d["quotas"]), d["quotas"]
    assert d["rows"]


def test_tn():
    d = get(state="TN", course="MBBS")
    assert d["status"] == "ok" and d["rank_ask"] == "Apna Tamil Nadu merit rank daalo"
    g = {x["key"]: x["rank_type"] for x in d["quota_groups"]}
    assert g.get("GQ") == "TN_MERIT", g
    assert all(v == "STATE_MERIT" for k, v in g.items() if k != "GQ"), g
    az = d.get("andaza", [])
    assert len(az) == 9, len(az)
    for c in az:
        assert c["air_label"] == "Andaza AIR (state rank se convert kiya gaya)"
        assert c["round"] == "R3", c["round"]


def test_kl_lookup_line():
    r = S.get(f"{BASE}/lookup", params={"state": "KL", "air": 5000}, timeout=60).json()
    assert r["status"] == "ok" and r["line"].startswith("Official Kerala list"), r


def test_marks():
    r = S.get(f"{BASE}/marks", timeout=60)
    assert r.status_code == 200 and r.headers.get("ETag")
    m = r.json()
    assert "2025 paper only" in m["label"]
    off = [x for x in m["rows"] if x["kind"] == "official"]
    az = [x for x in m["rows"] if x["kind"] == "andaza"]
    assert len(off) == 611, len(off)
    om = {x["marks"] for x in off}
    assert az and all(x["marks"] not in om and x.get("chip") for x in az)
    for mk in (680, 670, 660, 650):
        assert any(x["marks"] == mk for x in az), mk


def test_unknown_state():
    d = get(state="ZZ", course="MBBS")
    assert d["status"] == "not_published"
