"""Phase 52: the medical photo rule, Updates for non-MCC colleges, medical 26-50 live."""
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from features.colleges.research.medical_photos import abroad, name_parts  # noqa: E402

API = "http://localhost:8001/api"


def get(path):
    return json.load(urllib.request.urlopen(API + path, timeout=60))


def test_photo_rule_rejects_abroad_and_generic_name_parts():
    assert abroad("File:Włocławek-Center of Technical Sciences and Modern Technologies.jpg", {})
    assert abroad("Category:Buildings in Poland", {})
    assert abroad("x", {"GPSLatitude": {"value": "52.65"}, "GPSLongitude": {"value": "19.07"}})
    assert not abroad("File:AIIMS Bhopal Building Front.jpg", {"GPSLatitude": {"value": "23.2"}, "GPSLongitude": {"value": "77.4"}})
    assert name_parts("Saveetha Institute of Medical and Technical Sciences", "Chennai") == []
    assert "Safdarjung Hospital" in name_parts("Vardhman Mahavir Medical College and Safdarjung Hospital", "New Delhi")


def test_saveetha_campus_has_no_polish_photo():
    s = json.dumps(get("/colleges/saveetha-institute-of-medical-and-technical-sciences"), ensure_ascii=False)
    assert "Włocławek" not in s and "Technical Sciences and Modern Technologies" not in s


def test_non_mcc_updates_have_nta_and_own_or_state_page():
    for cid, own in [("christian-medical-college-vellore", "admissions.cmcvellore.ac.in"), ("amrita-vishwa-vidyapeetham-coimbatore-medical", "amrita.edu"),
                     ("national-institute-of-mental-health-and-neuro-sciences-banga", "nimhans.ac.in/academics/admissions")]:
        up = json.dumps(get(f"/colleges/{cid}/section/updates"), ensure_ascii=False)
        assert "neet.nta.nic.in" in up and own in up and "mcc.nic.in" not in up, cid


def test_medical_26_50_live_with_list_positions():
    rows = [c for c in get("/colleges/index?stream=medical")["colleges"] if 26 <= (c.get("list_pos") or 0) <= 50 and c.get("has_content")]
    assert len(rows) >= 18
