"""Phase 52 public-URL regression: medical photo rule (no foreign photos), non-MCC Updates, medical 26-50, engineering untouched."""
import json
import os
import re

import pytest
import requests
from dotenv import load_dotenv
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api"
S = requests.Session()
FOREIGN = re.compile(r"(w[łl]oc[łl]awek|poland|polish|województwo|voivodeship|technical sciences and modern technologies|"
                     r"germany|united states|united kingdom|pakistan|bangladesh|nepal|sri lanka|china|russia)", re.I)


def get(p):
    r = S.get(BASE + p, timeout=90)
    return r


@pytest.fixture(scope="module")
def medical():
    r = get("/colleges/index?stream=medical")
    assert r.status_code == 200
    return r.json()["colleges"]


# BUG1: Saveetha campus has no Polish photo
def test_saveetha_campus_no_polish(medical):
    ids = [c["id"] for c in medical if "saveetha" in c["id"]]
    assert ids, "saveetha not in medical index"
    for cid in ids:
        doc = get(f"/colleges/{cid}")
        assert doc.status_code == 200
        camp = get(f"/colleges/{cid}/section/campus")
        txt = json.dumps(doc.json(), ensure_ascii=False) + (camp.text if camp.status_code == 200 else "")
        assert not FOREIGN.search(txt), (cid, FOREIGN.search(txt).group(0))


# BUG1 broad: every live medical campus section free of foreign place names
@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_all_medical_campus_no_foreign(medical):
    bad, checked = [], 0
    for c in medical:
        if not c.get("has_content"):
            continue
        r = get(f"/colleges/{c['id']}/section/campus")
        if r.status_code != 200:
            continue
        checked += 1
        m = FOREIGN.search(r.text)
        if m:
            bad.append((c["id"], m.group(0)))
    print("campus sections checked:", checked)
    assert checked > 10
    assert not bad, bad


# BUG2: non-MCC Updates have NTA + own/state page, no MCC
@pytest.mark.parametrize("cid,own,state", [
    ("christian-medical-college-vellore", "admissions.cmcvellore.ac.in", "tnmedicalselection.net"),
    ("amrita-vishwa-vidyapeetham-coimbatore-medical", "amrita.edu/program/m-b-b-s", None),
    ("national-institute-of-mental-health-and-neuro-sciences-banga", "nimhans.ac.in/academics/admissions", None),
])
def test_non_mcc_updates(cid, own, state):
    r = get(f"/colleges/{cid}/section/updates")
    assert r.status_code == 200, r.status_code
    d = r.json()
    t = r.text
    print(cid, json.dumps(d, ensure_ascii=False)[:1500])
    assert "neet.nta.nic.in" in t
    assert own in t
    assert "mcc.nic.in" not in t
    if state:
        assert state in t


# Spot check new 26-50 colleges open
@pytest.mark.parametrize("cid", ["maulana-azad-medical-college-delhi", "aiims-patna", "kasturba-medical-college-mangalore-mangaluru"])
def test_new_medical_open(cid, medical):
    ids = {c["id"] for c in medical}
    assert cid in ids, f"{cid} not in index"
    r = get(f"/colleges/{cid}")
    assert r.status_code == 200
    assert r.json().get("name")


# Fees official with source link
@pytest.mark.parametrize("cid", ["kasturba-medical-college-mangalore-mangaluru", "aiims-patna",
                                 "govt-medical-college-and-hospital-chandigarh", "b-j-medical-college-ahmadabad"])
def test_fees_official(cid):
    r = get(f"/colleges/{cid}/section/fees")
    assert r.status_code == 200, r.status_code
    t = r.text
    print(cid, t[:800])
    assert "http" in t
    assert re.search(r"(₹|rs\.?|inr|\d{2,}[,\d]*)", t, re.I)


def test_medical_26_50_count(medical):
    rows = [c for c in medical if 26 <= (c.get("list_pos") or 0) <= 50 and c.get("has_content")]
    print("26-50 live:", len(rows))
    assert len(rows) >= 18


# Engineering untouched
def test_engineering_iit_opens():
    r = get("/colleges/index?stream=engineering")
    assert r.status_code == 200
    iits = [c for c in r.json()["colleges"] if c["id"].startswith("iit") and c.get("has_content")]
    assert iits
    d = get(f"/colleges/{iits[0]['id']}")
    assert d.status_code == 200
