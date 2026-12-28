# P130c (REQ-13015..13019): names-only medical college catalog - public API regression via EXPO_PUBLIC_BACKEND_URL
import collections
import json
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
API = f"{BASE_URL}/api/rank/neet/state"
CAT = json.load(open('/app/backend/data/rank/neet_state/catalog_p130.json'))
S = requests.Session()


def g(url, **kw):
    return S.get(url, timeout=60, **kw)


# Catalog coverage + joins
def test_catalog_summary():
    r = g(f"{API}/catalog")
    assert r.status_code == 200
    j = r.json()
    assert j["status"] == "ok"
    assert j["coverage"] == {"served_colleges": 439, "with_page": 439, "silent_unmatched": 0}
    for k, v in {"state_link": 13, "exact_page": 6, "reviewed_fuzzy": 6, "own_page": 414}.items():
        assert j["joins"][k] == v, (k, j["joins"])


# Names-only page
def test_names_only_page_mp101():
    r = g(f"{API}/catalog/sq-mp-101")
    assert r.status_code == 200
    j = r.json()
    assert j["name"] == "GANDHI MEDICAL COLLEGE BHOPAL"
    assert j["state"] == "Madhya Pradesh"
    assert j["logo"] is None and j["photo"] is None and j["kind"] == "names_only"
    assert len(j["states"]) == 1 and j["states"][0]["state"] == "MP"
    st = j["states"][0]
    assert st["rows"] and all(x[0] == "101" for x in st["rows"])
    assert st["rounds"] and st["source"]["url"]
    print("facts:", j["state"], j["city"], j["type"], "rows", len(st["rows"]))


@pytest.mark.parametrize("pid", ["madras-medical-college-and-government-general-hospital-chenn", "seth-gs-medical-college-and-kem-hospital-mumbai",
                                 "does-not-exist", "sq-xx-999"])
def test_existing_or_unknown_page_404(pid):
    assert g(f"{API}/catalog/{pid}").status_code == 404


# Every names-only page in the catalog answers with rows
def test_every_names_only_page_answers():
    pages = sorted({v["page"] for v in CAT["colleges"].values() if v["kind"] == "names_only"})
    assert len(pages) == 414
    bad = []
    for pid in pages[::10]:  # sample 1/10
        r = g(f"{API}/catalog/{pid}")
        if r.status_code != 200 or not r.json()["states"] or not r.json()["states"][0]["rows"]:
            bad.append((pid, r.status_code))
    assert not bad, bad


# No auto-merge: each names-only page id maps to exactly one state|code
def test_no_merge_names_only():
    c = collections.Counter(v["page"] for v in CAT["colleges"].values() if v["kind"] == "names_only")
    assert all(n == 1 for n in c.values()), [k for k, n in c.items() if n > 1]


# State view pages map
@pytest.mark.parametrize("st", ["MP", "TN", "DL", "RJ", "WB", "MH", "BR", "KL", "PB"])
def test_state_pages_map(st):
    r = g(API, params={"state": st, "course": "MBBS"})
    assert r.status_code == 200
    j = r.json()
    if j["status"] != "ok":
        pytest.skip(f"{st} status {j['status']}")
    assert "pages" in j
    codes = {x[0] for x in j["rows"]}
    missing = codes - set(j["pages"])
    assert not missing, missing
    assert all(v.startswith("sq-") or CAT["colleges"].get(f"{st}|{k}", {}).get("kind") == "existing" for k, v in j["pages"].items())


# Reviewed fuzzy join + unchanged existing
def test_college_madras_tn_rows():
    j = g(f"{API}/college/madras-medical-college-and-government-general-hospital-chenn").json()
    tn = [s for s in j["states"] if s["state"] == "TN"]
    assert tn and all(r[0] == "TN054" for r in tn[0]["rows"])


def test_college_kem_mh_rows():
    j = g(f"{API}/college/seth-gs-medical-college-and-kem-hospital-mumbai").json()
    mh = [s for s in j["states"] if s["state"] == "MH"]
    assert mh and all(r[0] == "1103" for r in mh[0]["rows"])


# Every existing page id the catalog points to is a real college page
def test_existing_ids_resolve():
    ids = sorted({v["page"] for v in CAT["colleges"].values() if v["kind"] == "existing"})
    bad = [i for i in ids if g(f"{BASE_URL}/api/colleges/{i}").status_code != 200]
    assert not bad, bad
