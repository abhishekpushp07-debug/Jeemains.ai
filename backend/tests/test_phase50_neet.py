# Phase 50 (medical presentable, NEET in Rank, in-place reading, LQIP): read-only public API + offline checks
import json
import os
import re
import sys

import pytest
import requests
from dotenv import load_dotenv
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)

sys.path.insert(0, "/app/backend")
load_dotenv('/app/mobile/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
AIIMS = "aiims-delhi-new-delhi"


@pytest.fixture(scope="module")
def s():
    return requests.Session()


@pytest.fixture(scope="module")
def aiims(s):
    r = s.get(f"{BASE_URL}/api/colleges/{AIIMS}", timeout=60)
    assert r.status_code == 200
    return r.json()


def inst_of(s, cid):
    from features.rank import neet
    return neet.data()["colleges"][cid]


# ---- the dataset (REQ-1173, Q-489/490)
def test_dataset_rounds_rows_and_ties():
    d = json.load(open("/app/backend/data/colleges/neet/mcc_2025.json"))
    assert d["format"] == "neet-mcc.v1" and d["year"] == 2025
    assert [r["key"] for r in d["rounds"]] == ["R1", "R2", "R3", "STRAY", "SPECIAL"]
    assert all(r["source"].startswith("https://cdnbbsr.s3waas.gov.in/") for r in d["rounds"])
    assert all(r["coverage_pct"] >= 95 for r in d["rounds"])
    assert len(d["rows"]) > 8000 and len(d["institutes"]) > 550
    assert len(d["colleges"]) >= 16
    # PwD rows are their own category
    cats = {r[3] for r in d["rows"]}
    assert {"Open", "OBC", "SC", "ST", "EWS", "Open-PwD"} <= cats


def test_release_ships_the_dataset():
    from features.colleges import release as R
    c = R.check()
    assert c["ok"], c["why"]
    files = c["manifest"]["files"]
    assert files["neet_mcc_2025.json.gz"]["data"] == "neet/mcc_2025.json"
    assert files["medical_copy.json.gz"]["data"] == "templates/medical_copy.json"


# ---- Rank NEET API (REQ-1172)
def test_meta(s):
    r = s.get(f"{BASE_URL}/api/rank/neet/meta", timeout=60)
    assert r.status_code == 200
    m = r.json()
    assert m["year"] == 2025 and len(m["rounds"]) == 5 and len(m["institutes"]) > 550
    assert all({"id", "name", "state", "courses"} <= set(i) for i in m["institutes"][:20])


def test_cutoff_aiims_numbers(s):
    iid = inst_of(s, AIIMS)
    r = s.get(f"{BASE_URL}/api/rank/neet/cutoff", params={"id": iid}, timeout=60)
    assert r.status_code == 200
    q = next(x for x in r.json()["quotas"] if x["quota"] == "Open Seat Quota")
    rows = {x["category"]: x["cells"] for x in q["rows"]}
    assert rows["Open"]["R1"]["close"] == 48  # JRN-653
    assert rows["OBC"]["R1"]["close"] == 206 and rows["OBC"]["R2"]["close"] == 207  # JRN-654


def test_cutoff_bad_input(s):
    assert s.get(f"{BASE_URL}/api/rank/neet/cutoff", params={"id": "mnotreal00"}, timeout=30).status_code == 404
    assert s.get(f"{BASE_URL}/api/rank/neet/cutoff", params={"id": "m23b07bf0db", "course": "BAMS"}, timeout=30).status_code == 422
    assert s.post(f"{BASE_URL}/api/rank/neet/world", json={"rank": 0, "category": "Open"}, timeout=30).status_code == 422
    assert s.post(f"{BASE_URL}/api/rank/neet/world", json={"rank": 100, "category": "GEN"}, timeout=30).status_code == 422


def test_world_obc(s):
    r = s.post(f"{BASE_URL}/api/rank/neet/world", json={"rank": 25000, "category": "OBC", "pwd": False}, timeout=60)
    assert r.status_code == 200
    g = r.json()["groups"]
    assert g and g[0]["quota"] == "All India"
    for grp in g:
        for it in grp["items"]:
            assert it["category"] in ("OBC", "Open")
            assert max(it["cells"].values()) >= 25000 and it["cells"][it["first_in"]] >= 25000


# ---- presented medical tabs (REQ-1166..1169) + deep links (REQ-1174/1175)
def test_medical_tabs_presented(aiims):
    from features.rank import neet
    tpl = [re.compile("^" + re.sub(r"\\\{\w+\\\}", ".+?", re.escape(t)) + "$") for t in neet.copy()["sentences"].values()]
    leads = [t for st in aiims["stories"] for t in (st.get("data") or {}).get("lead", []) if t["kind"] == "lead"]
    assert len(leads) >= 6
    for t in leads:
        assert t["headline"] and 1 <= len(t["big"]) <= 3 and t["visual"]["kind"] in ("spark", "chips", "bar", "icons")
        for x in [t["headline"], *t["lines"]]:
            assert any(p.match(x) for p in tpl), x
            assert not re.search(r"\[|\]|Program\(s\)", x)
    adm = next(st for st in aiims["stories"] if st["key"] == "admission")["data"]["lead"][0]
    assert adm["headline"] == "General AIQ seat closed at AIR 48 (MCC 2025, Round 1)."


def test_admission_chips_match_rank(s, aiims):
    adm = next(st for st in aiims["stories"] if st["key"] == "admission")["data"]["lead"]
    cut = s.get(f"{BASE_URL}/api/rank/neet/cutoff", params={"id": adm[0]["see_all"]["id"]}, timeout=60).json()
    rows = {(q["quota"], r["category"]): r["cells"] for q in cut["quotas"] for r in q["rows"]}
    n = 0
    for t in adm:
        for c in t["visual"]["items"]:
            ln = c["link"]
            assert rows[(ln["quota"], ln["category"])][ln["round"]]["close"] == ln["close"] == int(c["value"].replace(",", ""))
            n += 1
    assert n >= 8


def test_hero_and_chance_block(aiims):
    m = aiims["medical"]
    assert m["hero"]["type_chip"] == "AIIMS" and len(m["hero"]["chips"]) == 3
    assert m["chance"]["footnote"].startswith("Based on MCC 2025 closing ranks")
    assert m["admission"]["institute"]["name"].startswith("AIIMS")


def test_fees_placeholder_section_not_shown(s):
    d = s.get(f"{BASE_URL}/api/colleges/aiims-bhopal", timeout=60).json()
    assert "fees" not in {st["key"] for st in d["stories"]}  # "Fees: Not available" is a placeholder (REQ-1167)


def test_engineering_untouched(s):
    d = s.get(f"{BASE_URL}/api/colleges/iit-bombay", timeout=60).json()
    assert "medical" not in d
    assert all("lead" not in (st.get("data") or {}) for st in d["stories"])


# ---- LQIP (Q-481)
def test_cover_inline_preview(s):
    c = s.get(f"{BASE_URL}/api/colleges/{AIIMS}", params={"cover": 1}, timeout=60).json()
    first = next(st for st in c["stories"] if not st.get("lazy"))
    pre = [p.get("preview") for p in [c.get("hero") or {}, (first.get("pictures") or [{}])[0]] if p.get("preview")]
    if PHOTOS_OFF:  # Phase 55: no picture previews at all
        assert not pre
        return
    assert pre and all(x.startswith("data:image/") and len(x) <= 1024 for x in pre)
