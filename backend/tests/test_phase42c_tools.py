# Phase 42c pockets 21 + 25: the NIRF refresh hook (on a TEST college, with a fake NIRF 2026 file) and backup + verify.
import io
import tarfile

from features.colleges import backup, importer as im, refresh, v3, v3_fixtures as fx
from test_phase39a_colleges import fake_edges, run  # noqa: F401
from test_phase42a_v3 import PICS, text_of

FAKE = {"list": "NIRF 2026 Engineering", "rows": [
    {"name": "TEST · Wit Cards V3 Sample", "city": "Testpur", "state": "Test Pradesh", "rank": 7, "band": None, "source": "https://www.nirfindia.org/Rankings/2026/EngineeringRanking.html"},
    {"name": "Nowhere Institute of Testing", "city": "Nocity", "state": "Nostate", "rank": 8, "band": None, "source": "https://www.nirfindia.org/Rankings/2026/EngineeringRanking.html"}]}


def test_refresh_updates_only_rankings_as_a_new_version():
    async def go(db):
        await im.import_text(db, text_of(fx.v3_college(PICS)), "v3.md")
        before = {s["story"]: s["version"] async for s in db["college_stories"].find({"college_id": "test-v3", "live": True})}
        dry = await refresh.refresh(db, FAKE, "nirf2026.json", dry=True)
        assert dry["updated"] == [{"college": "test-v3", "rank": 7, "version": 2}] and dry["not_in_base"] == 1
        assert await db["college_stories"].count_documents({"college_id": "test-v3", "story": "rankings"}) == 1  # --dry writes nothing
        rep = await refresh.refresh(db, FAKE, "nirf2026.json")
        assert rep["updated"][0]["college"] == "test-v3"
        live = await db["college_stories"].find_one({"college_id": "test-v3", "story": "rankings", "live": True})
        assert live["version"] == 2 and live["file"] == "nirf2026.json"
        ranks = next(t for t in live["data"]["tabs"] if t["kind"] == "ranks")
        assert ranks["rows"][0] == {"type": "NIRF Engineering", "rank": 7, "year": 2026, "source": FAKE["rows"][0]["source"]}
        assert sum(r["type"] == "NIRF Engineering" for r in ranks["rows"]) == 1 and len(ranks["rows"]) <= v3.ITEMS["ranks"]
        after = {s["story"]: s["version"] async for s in db["college_stories"].find({"college_id": "test-v3", "live": True})}
        assert {k: v for k, v in after.items() if k != "rankings"} == {k: v for k, v in before.items() if k != "rankings"}  # nothing else moved
        assert (await refresh.refresh(db, FAKE, "nirf2026.json"))["unchanged"] == ["test-v3"]  # same file again: no new version
        assert (await im.rollback(db, "test-v3"))["rankings"] == "v2 -> v1"  # and it rolls back like any import
    run(go)


def test_refresh_v2_items_keep_other_rankings():
    d = refresh.new_data({"items": [{"type": "NIRF Engineering", "rank": 9, "year": 2025, "source": "a"}, {"type": "QS World", "rank": 118, "year": 2026, "source": "b"}],
                          "sources": ["a", "b"]}, "NIRF Engineering", "101-150", 2026, "c")
    assert d["items"] == [{"type": "NIRF Engineering", "rank": "101-150", "year": 2026, "source": "c"}, {"type": "QS World", "rank": 118, "year": 2026, "source": "b"}]
    assert d["sources"] == ["a", "b", "c"]


def test_backup_export_and_verify(tmp_path):
    async def go(db):
        await im.import_text(db, text_of(fx.v3_college(PICS)), "v3.md")
        path = str(tmp_path / "b.tar.gz")
        man = await backup.export(db, path)
        assert man["files"]["colleges"]["count"] == await db["colleges"].count_documents({}) and man["files"]["college_stories"]["count"] == 12 and man["pictures"]["records"] > 0
        assert backup.verify(path) == []
        # a changed archive is caught
        bad = str(tmp_path / "bad.tar.gz")
        with tarfile.open(path, "r:gz") as src, tarfile.open(bad, "w:gz") as dst:
            for m in src.getmembers():
                data = src.extractfile(m).read()
                if m.name == "college_stories.jsonl":
                    data = data.replace(b'"live": true', b'"live": false', 1)
                m.size = len(data)
                dst.addfile(m, io.BytesIO(data))
        assert any("sha256 differs" in b for b in backup.verify(bad))
    run(go)
