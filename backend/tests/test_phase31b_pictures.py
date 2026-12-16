# Phase 31b: college pictures pipeline + 3 sample colleges (REQ-810..817, Q-280..285).
# Live data (the 3 samples' 33 stored pictures) is checked via the public URL and the database; the fallback path runs in
# a scratch database with Commons switched off.
import asyncio
import gzip
import json
import os
import random
import re

import requests
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

from core.config import DB_NAME, MONGO_URL
from features.colleges import pictures as pc
from features.colleges.check import SECTIONS, parse_text, check_college
import pytest
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)
pytestmark = pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
import pytest

load_dotenv('/app/frontend/.env')
HOST = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/')
API = HOST + '/api'
LOCAL = 'http://localhost:8001/api'
SAMPLES = ["iit-bombay", "nit-trichy", "r-v-college-of-engineering"]
S = requests.Session()


def db_run(fn, name=DB_NAME):
    async def go():
        cl = AsyncIOMotorClient(MONGO_URL)
        try:
            return await fn(cl[name])
        finally:
            cl.close()
    return asyncio.run(go())


def live_images():
    return db_run(lambda db: db[pc.IMAGES].find({"college_id": {"$in": SAMPLES}, "live": True}, {"_id": 0}).to_list(None))


# ---------- Q-280 licences and credits ----------
def test_licence_rule():
    m = lambda short, code="": {"LicenseShortName": {"value": short}, "License": {"value": code or short}}
    for ok in ("CC BY-SA 4.0", "CC BY 2.0", "CC0", "Public domain", "cc-by-sa-3.0", "pd"):
        assert pc.licence(m(ok)), ok
    for bad in ("CC BY-NC 4.0", "CC BY-ND 2.0", "CC BY-NC-SA 3.0", "GFDL", "All rights reserved", "", "Fair use"):
        assert not pc.licence(m(bad)), bad
    assert not pc.licence({**m("CC BY 4.0"), "NonFree": {"value": "true"}})


def test_every_stored_photo_is_free_and_credited():
    recs = live_images()
    assert recs
    for r in recs:
        if r["kind"] == "drawing":
            continue
        assert pc.FREE.match(r["license"].strip()) and not re.search(r"nc|nd", r["license"], re.I), r["title"]
        assert r["author"] and r["license_url"].startswith("http") and r["source_page"].startswith("https://commons.wikimedia.org/"), r["title"]


# ---------- Q-281 honesty ----------
def test_representative_and_drawings_are_labelled():
    recs = live_images()
    for r in recs:
        if r["kind"] == "representative":
            assert r["caption"].startswith(pc.REPRESENTATIVE) and r["author"] and r["of_college"] != r["college_id"]
        if r["kind"] == "drawing":
            assert r["caption"] == "Illustration" and r["author"] == "Wit Cards" and r["source_page"] is None
    n = db_run(lambda db: db[pc.DRAWINGS].count_documents({"live": True, "generated": {"$ne": True}}))  # Phase 51: the medical representative set is separate
    assert n <= 12
    themes = json.load(open(pc.DRAW_SRC))["drawings"]
    assert set(themes) == set(pc.SLOTS)  # one per section theme, imaginary (see data/colleges/drawings/sources.json)


def test_fallback_representative_then_drawing_offline():
    """JRN-403: a college with no Commons photos gets representative photos of another college of the same type,
    captioned, with their own credit; the rest are drawings. Commons is switched off."""
    async def go(db):
        live = await AsyncIOMotorClient(MONGO_URL)[DB_NAME][pc.IMAGES].find({"college_id": "iit-bombay", "live": True, "kind": "real"}, {"_id": 0}).to_list(None)
        draws = await AsyncIOMotorClient(MONGO_URL)[DB_NAME][pc.DRAWINGS].find({"live": True}, {"_id": 0}).to_list(None)
        for c in ("colleges", pc.IMAGES, pc.DRAWINGS):
            await db.drop_collection(c)
        await db["colleges"].insert_one({"id": "iit-test-nowhere", "name": "IIT Test", "short": "IIT Test", "city": "X", "state": "Y", "type": "IIT", "rank_ids": {}})
        await db[pc.IMAGES].insert_many([dict(r) for r in live[:4]])
        await db[pc.DRAWINGS].insert_many([dict(d) for d in draws])
        old = pc._candidates
        pc._candidates = lambda c, reject: []
        try:
            res = await pc.fetch(db, "iit-test-nowhere")
        finally:
            pc._candidates = old
        recs = await db[pc.IMAGES].find({"college_id": "iit-test-nowhere", "live": True}).to_list(None)
        assert res == {"college": "iit-test-nowhere", "real": 0, "representative": 4, "drawing": 7}
        assert len({r["slot"] for r in recs}) == 11
        for r in recs:
            if r["kind"] == "representative":
                assert r["caption"].startswith("Representative photo, not this campus") and r["author"] and r["license_url"] and r["of_college"] == "iit-bombay"
            else:
                assert r["kind"] == "drawing"
        again = await pc.fetch(db, "iit-test-nowhere")  # resumable: a finished college is skipped
        assert "skipped" in again
    db_run(go, "witcards_p31b_scratch")


# ---------- Q-282 / REQ-810 slots ----------
def test_all_33_slots_filled_and_reviewed():
    recs = live_images()
    review = json.load(open(pc.REVIEW))
    for cid in SAMPLES:
        mine = [r for r in recs if r["college_id"] == cid]
        # Phase 44 (CTO decision): NIT Trichy's v1 "fees" slot (the 957x350 Orion panorama) is withdrawn under the new picker rules (record kept)
        # Phase 47 (CTO decision): every older v1 photo failing the positive photo rule is withdrawn (record kept):
        # IIT Bombay about / campus_life / cutoffs / placements / scholarships / special, NIT Trichy admission / rankings
        gone = {(w["college"], w["slot"]) for w in json.load(open("/app/memory/product/phase47/proof/v1_withdraw_47.json")) if w["withdraw"]} | WITHDRAWN_48
        assert sorted(r["slot"] for r in mine) == sorted(s for s in pc.SLOTS if not (cid == "nit-trichy" and s == "fees") and (cid, s) not in gone)
        assert next(r for r in mine if r["slot"] == "hero")["title"] == review["hero"][cid]  # the by-eye hero
        assert not [r for r in mine if r.get("title") in review["reject"]]
    assert len(recs) == 24 - len(WITHDRAWN_48)  # Phase 48: minus the vision-rejected v1 photos (1: IIT Bombay admission, an interior); Phase 47 (CTO decision): 32 -> 24, the 8 v1 photos failing the positive rule; Phase 44: 33 -> 32, NIT Trichy's panorama


# ---------- Q-283 sizes, served by us ----------
def test_sizes_webp_and_long_cache():
    recs = live_images()
    assert all(r["bytes_full"] <= 150_000 and r["bytes_thumb"] <= 25_000 and len(r["preview"]) <= 2_800 for r in recs)
    d = S.get(f"{API}/colleges/iit-bombay", timeout=60).json()
    live = next(v["picture"] for v in d["sections"].values() if isinstance(v, dict) and v.get("picture"))  # Phase 47 / 48: withdrawn slots skipped
    for p in [d["hero"], live]:
        for k, lim in (("full", 150_000), ("thumb", 25_000)):
            r = S.get(HOST + p[k], timeout=60)
            assert r.status_code == 200 and r.headers["content-type"] == "image/webp" and len(r.content) <= lim and r.content[8:12] == b"WEBP"
            loc = requests.get("http://localhost:8001" + p[k], timeout=60)
            assert "max-age=31536000" in loc.headers["cache-control"] and "immutable" in loc.headers["cache-control"]
            assert "wikimedia" not in p[k]
    assert S.get(f"{API}/colleges/img/iit-bombay/nope.webp", timeout=30).status_code == 404
    assert S.get(f"{API}/colleges/img/../../etc/passwd", timeout=30).status_code == 404


# ---------- REQ-815/816, Q-284: samples + API ----------
WITHDRAWN_47 = {(w["college"], w["slot"]) for w in json.load(open("/app/memory/product/phase47/proof/v1_withdraw_47.json")) if w["withdraw"]}
# Phase 48 (CTO): v1 photos the vision check rejected (withdrawn, record kept)
WITHDRAWN_48 = {(c, x["slot"]) for c, r in json.load(open("/app/memory/product/phase48/proof/vision_pass_48.json"))["rows"].items() for x in r["v1"] if x["keep"] is False}
WITHDRAWN_47 |= WITHDRAWN_48

def test_samples_imported_with_years_and_sources():
    found, problems = parse_text(open("/app/backend/data/colleges/samples/samples_v1.md").read())
    assert problems == [] and len(found) == 3
    for c in found:
        r = check_college(c)
        assert not r["errors"]
    want = {"iit-bombay": 3, "nit-trichy": 9, "r-v-college-of-engineering": "101-150"}
    for cid in SAMPLES:
        d = S.get(f"{API}/colleges/{cid}", timeout=60).json()
        s = d["sections"]
        assert s["rankings"]["data"]["NIRF"] == {"rank": want[cid], "year": 2025} and "nirfindia.org" in s["rankings"]["data"]["sources"][0]
        assert s["cutoffs"]["status"] == "published" and s["cutoffs"]["from"] == "rank_data"
        assert s["fees"]["status"] == "published" and s["fees"]["data"]["year"] and s["fees"]["data"]["sources"]
        assert sum(v["status"] == "published" for v in s.values()) >= 7
        for k, v in [("hero", d["hero"]), *[(k, x["picture"]) for k, x in s.items()]]:
            if v is None and ((cid == "nit-trichy" and k == "fees") or (cid, k) in WITHDRAWN_47):
                continue  # Phase 44 / 47 (CTO decisions): a withdrawn v1 photo slot shows the honest fallback
            assert v and v["thumb"] and v["full"] and v["preview"].startswith("data:image/webp;base64,") and v["kind"] in ("real", "representative", "drawing")
            assert (v["credit"] is None) == (v["kind"] == "drawing")
    assert S.get(f"{API}/colleges/iit-bombay", timeout=60).json()["sections"]["fees"]["data"]["tuition_per_year_inr"] == 200000


def test_index_hero_thumbs_and_still_light():
    d = S.get(f"{API}/colleges/index", timeout=30).json()
    by = {c["id"]: c for c in d["colleges"]}
    for cid in SAMPLES:
        assert by[cid]["hero_thumb"].startswith("/api/colleges/img/") and re.fullmatch(r"#[0-9a-f]{6}", by[cid]["preview"])
    assert "hero_thumb" not in by["iit-delhi"]
    pad = []
    for i in range(500):  # worst case: 500 colleges, every one with a hero
        x = dict(random.Random(i).choice(d["colleges"]))
        x.update(id=f"{x['id']}-{i}", hero_thumb=f"/api/colleges/img/{x['id']}-{i}/hero-{i:012x}-thumb.webp", preview="#8a9b6c")
        pad.append(x)
    size = len(gzip.compress(json.dumps({"v": 1, "count": 500, "colleges": pad}, separators=(",", ":")).encode()))
    print(f"index for 500 colleges all with heroes: {size / 1024:.1f} KB gzipped")
    assert size <= 60 * 1024
