# Phase 43a API regression checks (read-only GETs)
import os
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
load_dotenv('/app/mobile/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')


def find_key(o, key, path=""):
    hits = []
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key:
                hits.append((path + "/" + k, v))
            hits += find_key(v, key, path + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            hits += find_key(v, key, f"{path}[{i}]")
    return hits


def test_openapi():
    r = requests.get(f"{BASE}/api/openapi.json", timeout=30)
    assert r.status_code == 200 and "paths" in r.json()


def test_cover_contact_has_website():
    r = requests.get(f"{BASE}/api/colleges/test-engineering?cover=1", timeout=30)
    assert r.status_code == 200
    d = r.json()
    hits = find_key(d, "website")
    print("website hits:", hits[:5])
    assert any(v for _, v in hits)
    contact = [s for s in d.get("stories", []) if s.get("key") == "contact"]
    assert contact and contact[0].get("data", {}).get("website")


def test_plain_url_keys_unchanged():
    plain = requests.get(f"{BASE}/api/colleges/test-engineering", timeout=30)
    cover = requests.get(f"{BASE}/api/colleges/test-engineering?cover=1", timeout=30)
    assert plain.status_code == 200
    pk = set(plain.json().keys())
    print("plain keys:", sorted(pk))
    print("cover-only keys:", sorted(set(cover.json().keys()) - pk))
    # plain URL must not carry the cover/story additions
    assert "website" not in pk


def test_index_engineering():
    r = requests.get(f"{BASE}/api/colleges/index", params={"stream": "engineering"}, timeout=60)
    assert r.status_code == 200
    d = r.json()
    rows = d if isinstance(d, list) else (d.get("colleges") or d.get("rows") or d.get("items"))
    with_pos = [x for x in rows if x.get("list_pos") is not None]
    print("rows", len(rows), "with list_pos", len(with_pos))
    assert len(rows) == 424  # Phase 47: + 14 new (76-100); Phase 46: + 8 new (51-75); Phase 45 CTO: + Amity; Phase 43b: + VIT; Phase 44: + SRM, Anna, SOA, Amrita, Jamia (batch 1-25); Phase 45: + 13 new (batch 26-50)
    assert len(with_pos) == 112  # Phase 47: + 14 (RGIPT, Vel Tech after CTO decisions); Phase 44: + 5, Phase 45: + 14, Phase 46: + 8 new batch colleges
    by = {x.get("id"): x.get("list_pos") for x in with_pos}
    assert by.get("nit-trichy") == 9 and by.get("bits-pilani") == 11 and by.get("dtu-delhi") == 30
