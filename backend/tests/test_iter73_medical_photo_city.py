# Iteration 73: medical campus photo city rule (Phase 53) + medical index city_alt + updates source chips
import os
import re
import sys

import pytest
import requests
from dotenv import load_dotenv
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)
pytestmark = pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
sys.path.insert(0, '/app/backend')

# Independent list of big Indian cities (not the app's gazetteer) for a second, non-circular check
CITIES = ["kollam", "parippally", "pune", "ajmer", "mumbai", "delhi", "kolkata", "chennai", "bangalore", "bengaluru", "hyderabad",
          "ahmedabad", "ahmadabad", "jaipur", "lucknow", "patna", "bhopal", "nagpur", "indore", "surat", "kanpur", "chandigarh",
          "mangalore", "mangaluru", "manipal", "vellore", "belagavi", "belgaum", "aligarh", "cuttack", "bhubaneswar", "jodhpur",
          "raipur", "rishikesh", "guwahati", "thiruvananthapuram", "trivandrum", "kochi", "kozhikode", "calicut", "mysore", "mysuru",
          "madurai", "coimbatore", "varanasi", "agra", "meerut", "gorakhpur", "ranchi", "dehradun", "amritsar", "ludhiana",
          "srinagar", "jammu", "shimla", "nashik", "aurangabad", "kolhapur", "sangli", "solapur", "udaipur", "bikaner", "kota",
          "gwalior", "jabalpur", "rewa", "vizag", "visakhapatnam", "vijayawada", "guntur", "tirupati", "warangal", "puducherry",
          "pondicherry", "madras", "bombay", "calcutta", "rohtak", "wardha", "sevagram", "karad", "loni", "davangere", "hubli",
          "dharwad", "gulbarga", "kalaburagi", "bellary", "ballari", "tumkur", "mandya", "hassan", "shimoga", "udupi", "thrissur",
          "kottayam", "alappuzha", "kannur", "salem", "tirunelveli", "thanjavur", "chengalpattu", "kilpauk", "egmore", "sion",
          "bhilai", "jhansi", "allahabad", "prayagraj", "bareilly", "moradabad", "saharanpur", "jamnagar", "rajkot", "vadodara",
          "baroda", "bhavnagar", "gandhinagar", "silchar", "dibrugarh", "imphal", "shillong", "agartala", "gangtok", "burla",
          "berhampur", "darbhanga", "gaya", "bhagalpur", "muzaffarpur", "dhanbad", "jamshedpur", "goa", "panaji", "bathinda",
          "faridkot", "patiala", "kalyani", "siliguri", "burdwan", "bankura", "mangalagiri", "bibinagar", "deoghar", "gorakhpur"]


def get(path):
    r = requests.get(f"{BASE}{path}", timeout=60)
    return r


@pytest.fixture(scope="module")
def med_index():
    r = get("/api/colleges/index?stream=medical")
    assert r.status_code == 200
    return r.json()["colleges"]


def texts(obj):
    """All caption/credit/title strings inside a campus section."""
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("caption", "title", "description", "alt") and isinstance(v, str):
                out.append(v)
            elif k == "source" and isinstance(v, str) and "commons" in v:
                out.append(v.rsplit("File:", 1)[-1].replace("_", " "))
            else:
                out += texts(v)
    elif isinstance(obj, list):
        for x in obj:
            out += texts(x)
    return out


class TestReportedColleges:
    @pytest.mark.parametrize("cid,bad", [
        ("govt-medical-college-and-hospital-chandigarh", ["kollam", "parippally"]),
        ("b-j-medical-college-ahmadabad", ["pune"]),
        ("jawaharlal-nehru-medical-college-belagavi", ["ajmer"]),
        ("aligarh-muslim-university", ["city school"]),
    ])
    def test_no_other_city_photo(self, cid, bad):
        r = get(f"/api/colleges/{cid}/section/campus")
        assert r.status_code == 200
        blob = " ".join(texts(r.json())).lower()
        for b in bad:
            assert b not in blob, f"{cid}: '{b}' in campus captions"


class TestAllLiveMedicalCampus:
    def test_index_has_city_alt(self, med_index):
        assert len(med_index) >= 60
        assert all("city_alt" in c for c in med_index)
        bj = next(c for c in med_index if c["id"] == "b-j-medical-college-ahmadabad")
        assert "ahmedabad" in bj["city_alt"]

    def test_no_foreign_city_in_campus_captions(self, med_index):
        from features.colleges.research import gazetteer as g
        bad = []
        for c in [x for x in med_index if x.get("has_content")]:
            r = get(f"/api/colleges/{c['id']}/section/campus")
            assert r.status_code == 200, c["id"]
            sec = r.json()
            if sec.get("status") != "published":
                continue
            own = g.own_names(c["city"]) | set(c.get("city_alt") or []) | {g.norm(c["city"])}
            for t in set(texts(sec.get("data", {}))):
                nt = g.norm(t)
                found = {p for p in g.places_in(t)} | {p for p in CITIES if re.search(rf"\b{p}\b", nt)}
                foreign = {p for p in found if p not in own and not g.same(p, c["city"])}
                if foreign:
                    bad.append((c["id"], c["city"], t[:90], sorted(foreign)))
        for b in bad:
            print("FOREIGN:", b)
        assert not bad, f"{len(bad)} captions name other cities"


class TestUpdatesChips:
    @pytest.mark.parametrize("cid,dom", [("christian-medical-college-vellore", "cmcvellore"), ("amrita-vishwa-vidyapeetham-coimbatore-medical", "amrita.edu"),
                                         ("national-institute-of-mental-health-and-neuro-sciences-banga", "nimhans.ac.in"), ("armed-forces-medical-college-pune", "afmc.nic.in")])
    def test_updates_source(self, cid, dom, med_index):
        ids = [c["id"] for c in med_index]
        real = next((i for i in ids if i == cid), None) or next((i for i in ids if cid.split("-")[0] in i), None)
        if not real:
            pytest.skip(f"{cid} not in index")
        r = get(f"/api/colleges/{real}/section/updates")
        assert r.status_code == 200
        print(real, str(r.json())[:1500])
        assert dom in str(r.json())


class TestSiblingCampusPhotos:
    """A satellite campus must not reuse the main campus's photos (JIPMER Karaikal vs JIPMER Puducherry)."""
    def test_no_campus_photo_shared_between_colleges(self, med_index):
        seen, dup = {}, []
        for c in [x for x in med_index if x.get("has_content") and x["id"] != "test-medical"]:
            sec = get(f"/api/colleges/{c['id']}/section/campus").json()
            if sec.get("status") != "published":
                continue
            for t in sec["data"].get("tabs", []):
                src = (t.get("picture") or {}).get("source")
                if src and src in seen and seen[src] != c["id"]:
                    dup.append((src, seen[src], c["id"]))
                seen.setdefault(src, c["id"])
        assert not dup, dup
