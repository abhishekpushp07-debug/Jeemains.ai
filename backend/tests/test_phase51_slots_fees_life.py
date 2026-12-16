"""Phase 51 pockets b, d, e, g: photo slots, the representative set, official fees, Hostel life + Campus life (medical only)."""
import json
import os
import re
import sys
import urllib.request

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from features.colleges.medical_present import SLOT_LABEL  # noqa: E402
from features.colleges.research import medical_fees  # noqa: E402
from features.colleges.research.medical_photos import SLOTS  # noqa: E402
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)

API = "http://localhost:8001/api"


def get(path):
    return json.load(urllib.request.urlopen(API + path, timeout=60))


@pytest.fixture(scope="module")
def live():
    return [c["id"] for c in get("/colleges/index?stream=medical")["colleges"] if c.get("has_content") and c["id"] != "test-medical"]


def section(cid, key):
    return get(f"/colleges/{cid}/section/{key}")


def test_campus_story_in_slot_order_and_never_representative(live):
    for cid in live:
        d = get(f"/colleges/{cid}")
        camp = next((s for s in d["stories"] if s["key"] == "campus" and s["status"] == "published"), None)
        if not camp:
            continue
        lead = section(cid, "campus")["data"]["lead"]
        assert all(not (t.get("pic") or {}).get("generated") for t in lead), cid
        slots = [t["slot"] for t in section(cid, "campus")["data"]["tabs"] if t.get("slot")]
        assert slots == sorted(slots, key=SLOTS.index), (cid, slots)
        assert all(max(slots.count(x) for x in set(slots)) <= 2 for _ in [0]) if slots else True
        for t in lead:
            if t.get("slot"):
                assert t["caption"].startswith(SLOT_LABEL[t["slot"]] + " · ")


def test_every_live_medical_has_hostel_and_campus_life(live):
    for cid in live:
        keys = {s["key"] for s in get(f"/colleges/{cid}")["stories"] if s["status"] == "published"}
        assert ({"hostel_life"} if PHOTOS_OFF else {"hostel_life", "campus_life"}) <= keys, cid  # Phase 55: photo-only Campus life is gone
        h = section(cid, "hostel_life")["data"]["lead"]
        titles = [t.get("title") for t in h if t["kind"] == "points"]
        assert titles == ["Hostel: questions to ask", "What to pack"], (cid, titles)
        for t in h + (section(cid, "campus_life")["data"]["lead"] if "campus_life" in keys else []):
            assert not (PHOTOS_OFF and t.get("pic")), cid
            if (t.get("pic") or {}).get("generated"):
                assert t["pic"]["kind"] == "representative" and t["pic"]["credit"] is None
                assert "representative image" in t["caption"]


def test_engineering_has_no_synthesized_life_sections():
    d = get("/colleges/iit-delhi")
    for s in d["stories"]:
        assert s.get("from") != "template"
        for t in ((s.get("data") or {}).get("lead") or []):
            assert not (t.get("pic") or {}).get("generated")


def test_fees_only_from_verified_official_documents(live):
    ver = medical_fees.verified()
    for cid, e in ver.items():
        assert medical_fees.official(cid, e["url"]), cid
        for r in e["rows"]:
            assert medical_fees.amount_in(medical_fees.norm(r["quote"]), r["inr"]), (cid, r)
    for cid in live:
        s = next((s for s in get(f"/colleges/{cid}")["stories"] if s["key"] == "fees"), None)
        if s and s.get("from") == "official":
            assert cid in ver
            lead = section(cid, "fees")["data"]["lead"][0]
            assert lead["sources"] == [ver[cid]["url"]]
            # a year from the document, or (CTO 2c) "as published on the official site · checked <date>"
            assert re.search(r"\([^)]*20\d\d[^)]*\)", lead["headline"]) or "as published on the official site · checked 20" in lead["headline"]


@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_representative_images_served():
    d = get("/colleges/christian-medical-college-vellore/section/hostel_life")
    pic = next(t["pic"] for t in d["data"]["lead"] if (t.get("pic") or {}).get("generated"))
    r = urllib.request.urlopen(API.removesuffix("/api") + pic["mid"], timeout=60)
    assert r.status == 200 and r.headers["Content-Type"] == "image/webp"


def test_scanned_fee_documents_read_identically_twice():
    """CTO 2a: an OCR'd official PDF row counts only when both DPI passes agree; the page image hashes are kept."""
    for cid, e in medical_fees.verified().items():
        if e.get("ocr"):
            assert len(e["ocr"]["dpi"]) == 2 and len(e["ocr"].get("page_image_sha256", [])) == 2, cid
            assert all(r.get("column") for r in e["rows"]), cid
