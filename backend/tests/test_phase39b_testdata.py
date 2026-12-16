# Phase 39b: the TEST colleges for the preview are clearly marked and remove cleanly (scratch database).
from features.colleges import testdata as td
from features.colleges.router import build_index, college_doc
from test_phase39a_colleges import fake_edges, run  # noqa: F401  (fake_edges: autouse, no network / storage)
import pytest
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)
import pytest


def test_test_colleges_are_marked_and_remove_cleanly():
    async def go(db):
        rep = await td.run_import(db)
        assert [c["action"] for c in rep["colleges"]] == ["created", "created"]
        cols = [c async for c in db["colleges"].find({"test_data": True}, {"_id": 0})]
        assert sorted(c["id"] for c in cols) == ["test-engineering", "test-medical"] and all(c["name"].startswith("TEST · ") for c in cols)
        med = await college_doc(db, "test-medical")
        assert med["stream"] == "medical" and any(str((x.get("data") or {}).get("summary", "")).startswith("TEST DATA") for x in med["stories"])
        assert [c["id"] for c in await build_index(db, "medical")] == ["test-medical"]
        await db["college_dream"].insert_one({"uid": "g:x", "college_id": "test-medical"})
        one = await td.run_remove(db, "test-medical")  # only that one; a real college id removes nothing
        assert one["colleges"] == ["test-medical"] and one["dreams"] == 1 and one["imports"] == 0
        assert (await td.run_remove(db, "iit-bombay"))["colleges"] == [] and await db["colleges"].count_documents({"id": "iit-bombay"}) == 1
        assert [c["id"] for c in await build_index(db)] .count("test-engineering") == 1 and await build_index(db, "medical") == []
        gone = await td.run_remove(db)
        assert gone["colleges"] == ["test-engineering"] and gone["college_stories"] > 0 and gone["imports"] == 1
        assert await db["colleges"].count_documents({"test_data": True}) == 0 and await db["college_stories"].count_documents({}) == 0
        assert len(await build_index(db)) == 379 and await build_index(db, "medical") == []
    run(go)


def test_mid_size_is_made_and_back_filled_without_downloading():
    """Q-388: new pictures get a 720 px WebP; stored ones get it from our own 1080 px copy (no Commons download)."""
    import io
    from PIL import Image
    from features.colleges import mid_backfill, pictures as pp, storage

    buf = io.BytesIO()
    Image.new("RGB", (2000, 1300), (40, 90, 160)).save(buf, "JPEG")
    pic = pp.make(buf.getvalue())
    mid = Image.open(io.BytesIO(pic["mid"]))
    assert mid.size[0] == 720 and len(pic["mid"]) <= pp.MID_MAX and len(pic["mid"]) < len(pic["full"])
    stored = {}

    async def go(db):
        put0 = storage.put
        storage.put = lambda path, data, content_type="image/webp": stored.setdefault(path, data) and path
        try:
            await db["college_images"].insert_one({"college_id": "x", "key_full": "witcards/colleges/x/hero-abc-full.webp", "live": True})
            done = await mid_backfill.backfill(db, get=lambda key: pic["full"])
            r = await db["college_images"].find_one({"college_id": "x"})
            assert done["college_images"] == 1 and r["key_mid"] == "witcards/colleges/x/hero-abc-mid.webp" and r["bytes_mid"] <= pp.MID_MAX
            assert (await mid_backfill.backfill(db, get=lambda key: 1 / 0))["college_images"] == 0  # re-run: nothing to do
        finally:
            storage.put = put0
    run(go)
