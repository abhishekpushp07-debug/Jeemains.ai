# Stories P1 (plan/plan_contacts_stories.md): Home's Stories row config. Public read + the owner's page.
# The write test signs in with a short owner session made in the preview database (it expires by itself) and puts
# the saved config back the way it was afterwards; nothing is deleted.
import hashlib
import os
import secrets
import sys
from datetime import datetime, timedelta, timezone

import pytest
import requests
from dotenv import dotenv_values
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stories  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
BASE = "http://localhost:8001/api"
IDS = ["friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "comedk", "wb", "advanced"]


def test_defaults_are_the_owners_nine_in_order():
    d = stories.defaults()
    assert [s["id"] for s in d] == IDS
    assert [s["name"] for s in d] == ["Friends", "JEE PYQs", "BITSAT", "Bloodline", "Wing Fire", "Chapter-wise",
                                      "COMEDK Mocks", "WB Mocks", "JEE Advanced Mock"]
    assert [s["state"] for s in d] == ["live"] * 6 + ["soon"] * 3


def test_merged_keeps_owner_order_drops_unknown_and_adds_missing():
    saved = [{"id": "wb", "name": "West Bengal", "state": "live"}, {"id": "ghost", "name": "x", "state": "live"},
             {"id": "pyq", "name": "", "state": "weird"}, {"id": "wb", "name": "dup", "state": "hidden"}]
    m = stories.merged(saved)
    assert [s["id"] for s in m][:2] == ["wb", "pyq"] and len(m) == 9 and sorted(s["id"] for s in m) == sorted(IDS)
    assert m[0] == {"id": "wb", "name": "West Bengal", "state": "live"}
    assert m[1] == {"id": "pyq", "name": "JEE PYQs", "state": "live"}  # empty name / bad state -> defaults
    assert stories.merged(None) == stories.defaults() and stories.merged("junk") == stories.defaults()


def test_checked_needs_each_story_once():
    ok = stories.Stories(items=[stories.Story(**s) for s in stories.defaults()])
    assert stories.checked(ok) == stories.defaults()
    with pytest.raises(Exception):
        stories.checked(stories.Stories(items=[stories.Story(**s) for s in stories.defaults()[:8]]))
    two = stories.defaults()
    two[8] = {**two[0]}
    with pytest.raises(Exception):
        stories.checked(stories.Stories(items=[stories.Story(**s) for s in two]))
    spaced = stories.defaults()
    spaced[0]["name"] = "  My   Friends "
    assert stories.checked(stories.Stories(items=[stories.Story(**s) for s in spaced]))[0]["name"] == "My Friends"
    with pytest.raises(Exception):
        stories.Story(id="pyq", name="x" * 25, state="live")
    with pytest.raises(Exception):
        stories.Story(id="pyq", name="ok", state="later")


def test_public_read():
    r = requests.get(f"{BASE}/app/stories", timeout=20)
    # Stories 2.0: the answer carries our server's clock, so no cache may keep it (it would be off by its age).
    assert r.status_code == 200 and r.headers.get("cache-control", "") == "no-store"
    b = r.json()
    assert len(b["version"]) == 12 and sorted(s["id"] for s in b["items"]) == sorted(IDS)
    assert all(set(s) == {"id", "name", "state"} for s in b["items"])


def test_owner_doors_closed_without_sign_in():
    assert requests.get(f"{BASE}/owner/stories/data", timeout=20).status_code == 401
    body = {"items": stories.defaults()}
    assert requests.put(f"{BASE}/owner/stories/data", json=body, timeout=20).status_code == 403  # no X-Owner-Panel
    assert requests.put(f"{BASE}/owner/stories/data", json=body, headers={"X-Owner-Panel": "1"}, timeout=20).status_code == 401
    page = requests.get(f"{BASE}/owner/stories", timeout=20)
    assert page.status_code == 200 and 'data-testid="stories-page"' in page.text and "nonce-" in page.headers["content-security-policy"]


@pytest.fixture()
def owner():
    db = MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
    token = secrets.token_urlsafe(32)
    db.owner_sessions.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "who": "te***@test",
                                  "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5)})
    before = (db.app_settings.find_one({"_id": "stories"}) or {}).get("items")
    yield {"Cookie": f"jl_owner={token}", "X-Owner-Panel": "1"}
    # Put the saved config back (or the default when there was none): nothing removed.
    requests.put(f"{BASE}/owner/stories/data", json={"items": stories.merged(before)},
                 headers={"Cookie": f"jl_owner={token}", "X-Owner-Panel": "1"}, timeout=20)


def test_owner_reorders_renames_and_phones_see_it(owner):
    items = stories.defaults()[::-1]
    items[0]["name"], items[0]["state"] = "JEE Adv 2027", "live"
    r = requests.put(f"{BASE}/owner/stories/data", json={"items": items}, headers=owner, timeout=20)
    assert r.status_code == 200, r.text
    assert r.json()["updated_by"] == "te***@test"
    pub = requests.get(f"{BASE}/app/stories", timeout=20).json()
    assert [s["id"] for s in pub["items"]] == IDS[::-1] and pub["items"][0] == {"id": "advanced", "name": "JEE Adv 2027", "state": "live"}
    bad = requests.put(f"{BASE}/owner/stories/data", json={"items": items[:5]}, headers=owner, timeout=20)
    assert bad.status_code == 422
    got = requests.get(f"{BASE}/owner/stories/data", headers=owner, timeout=20).json()
    assert got["items"] == pub["items"] and got["defaults"] == stories.defaults()
