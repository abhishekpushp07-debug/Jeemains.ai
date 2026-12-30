# Phase 134 public-API checks: catalog hides NEET (portal OFF), JEE 4088, preview dev override starts NEET rounds from mf-neet-* / mf-neetw-* only
import json
import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv("/app/mobile/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api/match/v1"


def _g():
    return {"X-Guest-Id": f"g-{uuid.uuid4().hex}"}


@pytest.fixture(scope="module")
def catalog():
    r = requests.get(f"{BASE}/catalog", timeout=30)
    assert r.status_code == 200
    return r.json()


# catalog: portal flags and counts
def test_catalog_portal_flags(catalog):
    assert catalog["features"]["portal"] == {"JEE": True, "NEET": False}


def test_catalog_neet_zero_jee_4088(catalog):
    ex = {e["exam"]: e for e in catalog["exams"]}
    print({k: v.get("set_count") for k, v in ex.items()})
    assert ex.get("NEET", {"set_count": 0})["set_count"] == 0
    assert ex["JEE"]["set_count"] == 4088
    neet_rows = [c for e in catalog["exams"] if e["exam"] == "NEET" for s in e.get("subjects", []) for c in s.get("chapters", [])]
    assert all(c.get("set_count", 0) == 0 for c in neet_rows)


def test_portal_json_file():
    assert json.load(open("/app/backend/data/match_release/portal.json")) == {"JEE": True, "NEET": False}


# sessions: preview dev override opens NEET round with NEET's own sets only
def test_neet_session_dev_override():
    r = requests.post(f"{BASE}/sessions", headers=_g(), json={"chapter_id": "neet-chem-11-equilibrium", "level": 20, "rules_version": "2.0.0"}, timeout=30)
    print(r.status_code, r.text[:600])
    assert r.status_code in (200, 201)
    body = r.json()
    txt = json.dumps(body)
    import re
    ids = set(re.findall(r'"set_id":\s*"([^"]+)"', txt))
    print("set ids", ids)
    assert ids and all(i.startswith(("mf-neet-", "mf-neetw-")) for i in ids)


def test_jee_session_still_works():
    r = requests.post(f"{BASE}/sessions", headers=_g(), json={"chapter_id": "jee-phy-11-laws-of-motion", "level": 20, "rules_version": "2.0.0"}, timeout=30)
    print(r.status_code, r.text[:300])
    assert r.status_code in (200, 201)
    import re
    ids = set(re.findall(r'"set_id":\s*"([^"]+)"', r.text))
    assert ids and not any(i.startswith(("mf-neet-", "mf-neetw-")) for i in ids)


def test_neet_unknown_chapter_404():
    r = requests.post(f"{BASE}/sessions", headers=_g(), json={"chapter_id": "neet-nope-xyz", "level": 20, "rules_version": "2.0.0"}, timeout=30)
    print(r.status_code, r.text[:200])
    assert r.status_code in (400, 404, 422)
