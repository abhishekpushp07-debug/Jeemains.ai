"""Phase 55 (OWNER ORDER): remove every college photo. New story/section versions without picture refs, Campus stories withdrawn,
picture records deleted, the re-encoded disk cache deleted. Non-college images are never touched (only the college collections below).
python3 nophotos55.py            # dry run: counts only
python3 nophotos55.py --apply"""
import asyncio
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402

load_dotenv("/app/backend/.env")
from core.db import get_db  # noqa: E402
from features.colleges import importer  # noqa: E402
from features.colleges.release import PICTURE_COLLS  # noqa: E402
from features.colleges.router import LEAN_DIR  # noqa: E402

PIC = re.compile(r'witcards/colleges/|/api/colleges/img/|"picture"|"pic"|"pictures"|"key_full"|"kind": "photo"')
APPLY = "--apply" in sys.argv


def clean(o):
    """Data without photo tabs, picture fields or picture lists (the text, facts and sources stay)."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if k not in ("picture", "pic", "pictures", "hero", "image", "images")}
    if isinstance(o, list):
        return [clean(v) for v in o if not (isinstance(v, dict) and v.get("kind") in ("photo", "drawing"))]
    return o


async def main():
    db = get_db()
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    rep = {"story_versions": 0, "section_versions": 0, "campus_withdrawn": 0, "refs_removed": 0, "records_deleted": {}, "disk_files": 0, "disk_bytes": 0}
    for coll, field in ((importer.STORIES_COLL, "story"), (importer.SECTIONS_COLL, "section")):
        async for d in db[coll].find({"live": True}, {"_id": 0}):
            s = json.dumps(d.get("data"), default=str)
            if d.get("college_id", "").startswith("test-"):
                continue
            if field == "story" and d[field] == "campus":
                rep["campus_withdrawn"] += 1
                rep["refs_removed"] += len(PIC.findall(s))
                if APPLY:
                    await db[coll].update_many({"college_id": d["college_id"], "story": "campus"}, {"$set": {"live": False, "withdrawn_by": "phase55-no-photos"}})
                continue
            if not PIC.search(s):
                continue
            rep["refs_removed"] += len(PIC.findall(s))
            rep["story_versions" if field == "story" else "section_versions"] += 1
            if APPLY:
                await importer.publish(db, d["college_id"], d[field], clean(d["data"]), "phase55-no-photos", now, coll, field)
    for coll in PICTURE_COLLS:
        n = await db[coll].count_documents({})
        rep["records_deleted"][coll] = n
        if APPLY:
            await db[coll].delete_many({})
    if LEAN_DIR.exists():
        for f in LEAN_DIR.rglob("*"):
            if f.is_file():
                rep["disk_files"] += 1
                rep["disk_bytes"] += f.stat().st_size
                if APPLY:
                    f.unlink()
    rep["applied"] = APPLY
    print(json.dumps(rep))
    if APPLY:
        Path("/app/memory/product/phase55/proof/nophotos55.json").write_text(json.dumps(rep, indent=1))


asyncio.run(main())
