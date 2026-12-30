# T1 (P133c root): Stories ring counts through the public URL + the 10 accepted slides visible with their cleared text
import json
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv("/app/mobile/.env")
BASE = os.environ.get("EXPO_PUBLIC_BACKEND_URL").rstrip("/") + "/api"
DEC = json.load(open("/app/memory/product/phase124/work/stories_decisions.json"))
RINGS = [f"jee-{s}-{c}" for s in ("physics", "chemistry", "maths") for c in (11, 12)] + \
        [f"neet-{s}-{c}" for s in ("physics", "chemistry", "botany", "zoology") for c in (11, 12)]
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 T1-tests"


@pytest.fixture(scope="module")
def rings():
    out = {}
    for rid in RINGS:
        r = S.get(f"{BASE}/stories/ring/{rid}", timeout=60)
        assert r.status_code == 200, (rid, r.status_code)
        out[rid] = r.json()
    return out


# Stories: 14 rings, 556 visible slides in total
def test_total_visible_slides_is_556(rings):
    total = sum(len(r["slides"]) for r in rings.values())
    assert total == 556, total


# Stories: the 10 accepted-after-fix slides are visible and their text matches the cleared hash
def test_accepted_slides_visible_with_cleared_text(rings):
    from features.stories import hidelist
    from pymongo import MongoClient
    from core.config import DB_NAME, MONGO_URL
    db = MongoClient(MONGO_URL)[DB_NAME]
    assert len(DEC["accepted_after_fix"]) == 10
    for k in DEC["accepted_after_fix"]:
        rid, sid = k.split(":")
        s = next((s for s in rings[rid]["slides"] if s["id"] == sid), None)
        assert s is not None, k
        doc = db["story_hide"].find_one({"ring": rid, "card_id": sid}, {"_id": 0})
        assert doc and doc["cleared_hash"] == hidelist.text_hash(s["title"], s["text"], s.get("latex")), k


# Stories: no mongo _id leaks; rings list endpoint answers
def test_ring_shape_no_object_id(rings):
    for rid, r in rings.items():
        assert "_id" not in r
        assert all("_id" not in s and s.get("id") for s in r["slides"]), rid
