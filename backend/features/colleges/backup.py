"""Phase 42c pocket 25 (REQ-1031): back up all college data, every version, plus the picture manifest, to one archive,
and verify it (CLI only; no restore here, on purpose: a restore is a separate, reviewed step).

    python -m features.colleges.backup export /tmp/colleges_backup.tar.gz
    python -m features.colleges.backup verify /tmp/colleges_backup.tar.gz

The archive holds one JSON-lines file per collection (colleges, college_sections, college_stories,
college_story_images, college_images, college_drawings, college_imports; every version, live or not) and manifest.json:
counts, sha256 per file, the date, and the picture manifest summary (stored keys of every picture variant). The picture
bytes themselves stay in object storage; the manifest lists the keys they live under.
verify re-reads the archive and checks: the sha256s and counts; every line parses; one live version at most per
college + section / story; every live story picture names its stored thumb / 720 / 1080 keys."""
import asyncio
import datetime as dt
import hashlib
import io
import json
import sys
import tarfile

COLLS = ["colleges", "college_sections", "college_stories", "college_story_images", "college_images", "college_drawings", "college_imports"]


def _line(doc: dict) -> str:
    doc.pop("_id", None)
    return json.dumps(doc, ensure_ascii=False, sort_keys=True, default=str)


async def export(db, path: str) -> dict:
    man = {"format": "witcards.colleges.backup.v1", "made_at": dt.datetime.now(dt.timezone.utc).isoformat(), "files": {}}
    with tarfile.open(path, "w:gz") as tar:
        for c in COLLS:
            data = "".join([_line(d) + "\n" async for d in db[c].find({})]).encode()
            info = tarfile.TarInfo(f"{c}.jsonl")
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
            man["files"][c] = {"count": data.count(b"\n"), "sha256": hashlib.sha256(data).hexdigest()}
        pics = [d async for d in db["college_story_images"].find({}, {"_id": 0, "college_id": 1, "story": 1, "source": 1, "key_full": 1, "key_mid": 1, "key_thumb": 1, "live": 1})]
        man["pictures"] = {"records": len(pics), "stored_files": len({k for p in pics for k in (p.get("key_full"), p.get("key_mid"), p.get("key_thumb")) if k})}
        raw = json.dumps(man, indent=1).encode()
        info = tarfile.TarInfo("manifest.json")
        info.size = len(raw)
        tar.addfile(info, io.BytesIO(raw))
    return man


def verify(path: str) -> list:
    bad = []
    with tarfile.open(path, "r:gz") as tar:
        man = json.loads(tar.extractfile("manifest.json").read())
        rows = {}
        for c, meta in man["files"].items():
            data = tar.extractfile(f"{c}.jsonl").read()
            if hashlib.sha256(data).hexdigest() != meta["sha256"]:
                bad.append(f"{c}: sha256 differs")
            lines = data.decode().splitlines()
            if len(lines) != meta["count"]:
                bad.append(f"{c}: {len(lines)} lines, manifest says {meta['count']}")
            try:
                rows[c] = [json.loads(l) for l in lines]
            except json.JSONDecodeError as e:
                bad.append(f"{c}: a line does not parse ({e})")
                rows[c] = []
    for c, field in (("college_sections", "section"), ("college_stories", "story")):
        live = {}
        for d in rows.get(c, []):
            if d.get("live"):
                k = (d["college_id"], d[field])
                live[k] = live.get(k, 0) + 1
        bad += [f"{c}: {k} has {n} live versions" for k, n in live.items() if n > 1]
    for p in rows.get("college_story_images", []):
        if p.get("live") and p.get("kind") == "real" and not all(p.get(k) for k in ("key_full", "key_mid", "key_thumb")):
            bad.append(f"picture {p.get('college_id')}/{p.get('story')} {p.get('source', '')[:60]}: a stored variant key is missing")
    return bad


def main(argv: list) -> int:
    if len(argv) != 2 or argv[0] not in ("export", "verify"):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    if argv[0] == "export":
        from core.db import get_db
        man = asyncio.run(export(get_db(), argv[1]))
        print(json.dumps({k: v["count"] for k, v in man["files"].items()}), man["pictures"], "->", argv[1])
        return 0
    bad = verify(argv[1])
    print("verify:", "OK" if not bad else bad[:20])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
