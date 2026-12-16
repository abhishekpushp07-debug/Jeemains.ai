# Phase 42c: shared exam Updates feed API (read-only, public URL)
import os
import requests
import pytest
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api/colleges"
ENG_HOSTS = {"josaa.nic.in", "cdnbbsr.s3waas.gov.in", "jeeadv.ac.in", "jeemain.nta.nic.in", "wbjeeb.nic.in"}


def host(u):
    return u.split("/")[2]


@pytest.fixture(scope="module")
def s():
    return requests.Session()


# Feed endpoint
def test_feed_engineering(s):
    r = s.get(f"{BASE}/updates", params={"stream": "engineering"}, timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert len(d["items"]) == 6
    assert {host(i["url"]) for i in d["items"]} <= ENG_HOSTS
    assert [t["title"] for t in d["tabs"]] == ["Exam updates", "Exam updates (contd.)"]
    assert all(t["kind"] == "links" for t in d["tabs"])
    assert sum(len(t["links"]) for t in d["tabs"]) == 6
    assert {i["chip"] for i in d["items"]} == {"JoSAA", "CSAB", "JEE Advanced", "JEE Main", "WBJEE"}


def test_feed_medical(s):
    d = s.get(f"{BASE}/updates", params={"stream": "medical"}, timeout=30).json()
    assert [i["chip"] for i in d["items"]] == ["NEET UG", "MCC"]
    assert [t["title"] for t in d["tabs"]] == ["Exam updates"]


def test_feed_default_and_bad(s):
    assert s.get(f"{BASE}/updates", timeout=30).json()["stream"] == "engineering"
    assert s.get(f"{BASE}/updates", params={"stream": "law"}, timeout=30).status_code == 422


@pytest.mark.parametrize("m", ["post", "put", "delete", "patch"])
def test_feed_no_writes(s, m):
    assert getattr(s, m)(f"{BASE}/updates", json={}, timeout=30).status_code == 405


# Section endpoint carries the feed only on Updates
@pytest.mark.parametrize("cid,stream,n", [("test-engineering", "engineering", 6), ("test-medical", "medical", 2)])
def test_section_updates_shared(s, cid, stream, n):
    r = s.get(f"{BASE}/{cid}/section/updates", timeout=30)
    assert r.status_code == 200
    sh = r.json()["shared"]
    assert sh["stream"] == stream and len(sh["items"]) == n


def test_other_section_no_shared(s):
    r = s.get(f"{BASE}/test-engineering/section/rankings", timeout=30)
    assert r.status_code == 200 and "shared" not in r.json()


@pytest.mark.parametrize("q", ["", "?cover=1"])
def test_plain_no_shared(s, q):
    r = s.get(f"{BASE}/test-engineering{q}", timeout=30)
    assert r.status_code == 200 and '"shared"' not in r.text


# Index
def test_index_list_pos(s):
    d = s.get(f"{BASE}/index", params={"stream": "engineering"}, timeout=60).json()
    rows = d if isinstance(d, list) else d.get("colleges") or d.get("items") or d.get("rows")
    assert len(rows) == 424  # Phase 47: + 14 new (76-100); Phase 46: + 8 new (51-75); Phase 45 CTO: + Amity; Phase 43b: + VIT; Phase 44: + SRM, Anna, SOA, Amrita, Jamia (batch 1-25); Phase 45: + 13 new (batch 26-50)
    # Phase 43a pocket a settled 24 of the 44 "needs match" entries with evidence: 46 + 24 = 70 matched list entries;
    # Phase 43b (REQ-1073): + the imported "new" pilot VIT Vellore at its list position (16)
    assert sum(1 for r in rows if "list_pos" in r) == 112  # Phase 47: + 14 (RGIPT, Vel Tech after CTO decisions); Phase 44: + 5, Phase 45: + 14, Phase 46: + 8 new batch colleges on the list
    assert next(r for r in rows if r["id"] == "vellore-institute-of-technology-vellore")["list_pos"] == 16


def test_search_iitb(s):
    d = s.get(f"{BASE}/index", params={"stream": "engineering", "q": "IITB"}, timeout=60)
    assert d.status_code == 200
