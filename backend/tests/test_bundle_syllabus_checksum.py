"""Root (21 Dec, item a): a syllabus write keeps /api/health/content files_ok true - the bundle checksum is refreshed in the same write.
Runs on a temp copy of the backend data (never the real files)."""
import json
import shutil
from pathlib import Path

from features.content import bundle_files

REAL = Path("/app/backend")


def _tmp_backend(tmp_path: Path, monkeypatch) -> Path:
    for rel in ("data/bundle/files.json", "data/syllabus/neet.json"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REAL / rel, tmp_path / rel)
    files = json.loads((tmp_path / "data/bundle/files.json").read_text())
    (tmp_path / "data/bundle/files.json").write_text(json.dumps({k: v for k, v in files.items() if k in ("data/syllabus/neet.json",)}))
    monkeypatch.setattr(bundle_files, "BACKEND", tmp_path)
    return tmp_path


def test_write_json_keeps_files_ok(tmp_path, monkeypatch):
    t = _tmp_backend(tmp_path, monkeypatch)
    assert bundle_files.bad() == []
    d = json.loads((t / "data/syllabus/neet.json").read_text())
    d["_test_marker"] = 1
    bundle_files.write_json("data/syllabus/neet.json", d, indent=1, ensure_ascii=False)
    assert bundle_files.bad() == []
    (t / "data/syllabus/neet.json").write_text("{}")  # a raw write without the refresh is caught
    assert bundle_files.bad() == ["data/syllabus/neet.json"]


def test_pyq3_add_subtopic_keeps_files_ok(tmp_path, monkeypatch):
    t = _tmp_backend(tmp_path, monkeypatch)
    from features.witcards.engine import pyq3
    ch = "neet-bio-11-morphology-of-flowering-plants"
    sid = pyq3.add_subtopic(ch)
    assert sid == f"{ch}-s93" and sid in (t / "data/syllabus/neet.json").read_text()
    assert bundle_files.bad() == []
    assert (REAL / "data/syllabus/neet.json").read_text() != (t / "data/syllabus/neet.json").read_text() or sid in (REAL / "data/syllabus/neet.json").read_text()


def test_real_bundle_files_ok():
    monkey = bundle_files.BACKEND
    assert monkey == REAL and bundle_files.bad() == []
