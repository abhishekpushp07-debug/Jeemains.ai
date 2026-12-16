"""Phase 55 (OWNER ORDER): no college photos anywhere - API, release, loader."""
import asyncio
import gzip
import json
import re
import shutil
import uuid
from pathlib import Path

import requests
from motor.motor_asyncio import AsyncIOMotorClient

from core import config
from features.colleges import photos, release as R

API = "http://localhost:8001/api/colleges"
PIC = re.compile(r'witcards/colleges/|/api/colleges/img/|"key_full"|"key_thumb"|"picture":\s*[^n\s]|"kind": ?"photo"')  # a null slot is not a ref
OLD = Path("/tmp/rel_old")  # a pre-Phase-55 release (r-11f99b0612e41119), kept for this test


def test_switch_is_off():
    assert photos.OFF is True


def test_release_has_no_picture_keys():
    n = sum(len(PIC.findall(line)) for f in R.DIR.glob("*.jsonl.gz") for line in gzip.open(f, "rt"))
    assert n == 0
    man = R.check()["manifest"]
    assert all(man["counts"].get(c, 0) == 0 for c in R.PICTURE_COLLS)


def test_older_release_on_top_never_re_adds_pictures():
    if not OLD.exists():
        import pytest
        pytest.skip("no pre-Phase-55 release copy")

    async def go():
        db = AsyncIOMotorClient(config.MONGO_URL)[f"scratch_55_test_{uuid.uuid4().hex[:8]}"]
        try:
            await R.apply(db, pictures=False)
            tmp = Path(f"/tmp/rel_old_{uuid.uuid4().hex[:6]}")
            shutil.copytree(OLD, tmp)
            await R.apply(db, src=tmp, pictures=True)
            shutil.rmtree(tmp)
            pics = {c: await db[c].count_documents({}) for c in R.PICTURE_COLLS}
            campus = await db["college_stories"].count_documents({"story": "campus", "live": True})
            refs = sum([len(PIC.findall(json.dumps(d.get("data"), default=str))) async for d in db["college_stories"].find({"live": True})])
            return pics, campus, refs
        finally:
            await db.client.drop_database(db.name)

    pics, campus, refs = asyncio.run(go())
    assert pics == {c: 0 for c in R.PICTURE_COLLS} and campus == 0 and refs == 0


def test_api_serves_no_pictures():
    assert requests.get(f"{API}/img/anything.webp", timeout=30).status_code == 404
    for stream in ("engineering", "medical"):
        rows = requests.get(f"{API}/index", params={"stream": stream}, timeout=60).json()
        rows = rows if isinstance(rows, list) else rows.get("colleges") or rows.get("rows")
        assert not any(r.get("hero_thumb") or r.get("preview") for r in rows)
    for cid in ("iit-bombay", "aiims-delhi-new-delhi", "christian-medical-college-vellore"):
        d = requests.get(f"{API}/{cid}", timeout=60).json()
        assert not d.get("hero") and all(s["key"] != "campus" for s in d.get("stories", []))
        assert not PIC.search(json.dumps(d))
        h = requests.get(f"{API}/{cid}/section/hostel_life", timeout=60)
        if h.status_code == 200:
            assert not PIC.search(h.text) and "Representative" not in h.text
