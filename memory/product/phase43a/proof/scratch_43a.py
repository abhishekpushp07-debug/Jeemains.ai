"""Phase 43a JRN-579 / JRN-580 in a SCRATCH database (a new one per run: nothing is dropped, the live DB is only read).
JRN-579: IIT Bombay's live v1 sections are copied into the scratch DB, the engine's DRY draft of IIT Bombay is imported
there with the never-downgrade rule, then rolled back to before the import (--to 0). JRN-580: a "needs match" entry and
a "type unknown" entry are run WITHOUT --dry (into the scratch DB): both must be refused, nothing created or changed.
    cd /app/backend && python3 /app/memory/product/phase43a/proof/scratch_43a.py   -> scratch_43a.json"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402
load_dotenv("/app/backend/.env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

from core.db import get_db  # noqa: E402
from features.colleges import base as cb, importer as im, pocket, v3  # noqa: E402
from features.colleges.router import college_doc  # noqa: E402

OUT = Path(__file__).with_name("scratch_43a.json")
COLLS = ("colleges", "college_sections", "college_stories", "college_story_images", "college_images", "college_imports")


async def counts(db) -> dict:
    return {c: await db[c].count_documents({}) for c in COLLS}


def shown(doc: dict) -> dict:
    return {s["key"]: [s["status"], s.get("from"), v3.sourced_facts(s.get("data"))] for s in doc["stories"]}


async def main():
    live = get_db()
    live_before = await counts(live)
    cl = AsyncIOMotorClient(os.environ["MONGO_URL"])
    db = cl[f"witcards_p43a_scratch_{int(time.time())}"]
    await db["colleges"].insert_many([dict(r) for r in cb.load()])
    await im.ensure_indexes(db)
    async for s in live[im.SECTIONS_COLL].find({"college_id": "iit-bombay"}, {"_id": 0}):  # read-only copy of the earlier content
        await db[im.SECTIONS_COLL].insert_one(s)
    before = shown(await college_doc(db, "iit-bombay"))
    draft = Path("/app/backend/data/colleges/drafts/engineering_top200_3_iit-bombay.json").read_text()
    rep = await im.import_text(db, draft, "engineering_top200_3_iit-bombay.json", pictures=False, keep_richer=True)
    item = rep["colleges"][0]
    after = shown(await college_doc(db, "iit-bombay"))
    vers = {k: len(v) for k, v in (await im.versions(db, "iit-bombay")).items()}
    back = await im.rollback(db, "iit-bombay", 0)
    rolled = shown(await college_doc(db, "iit-bombay"))
    again = await im.rollback(db, "iit-bombay", 1)  # and forward again: every version is still there
    j579 = {"action": item["action"], "stories": {k: v["status"] + (f" ({v['reason']})" if v.get("reason") else "") for k, v in item["stories"].items()},
            "before": before, "after_import": after, "versions_kept": vers, "rollback_to_0": back, "after_rollback_equals_before": rolled == before,
            "forward_again": again, "colleges_in_scratch_unchanged": await db["colleges"].count_documents({}) == len(cb.load())}

    # JRN-580: refused imports (no --dry), into the scratch DB
    async def imp(text, file, dry):
        return await im.import_text(db, text, file, dry=dry, pictures=False, keep_richer=True)

    async def base(cid):
        return await db["colleges"].find_one({"id": cid}, {"_id": 0}) if cid else None
    pocket._import, pocket._base = imp, base
    c0 = await counts(db)
    refused = {}
    for lst, n in (("engineering_top200", 175), ("engineering_top200", 16)):
        r = await pocket.run(lst, n, dry=False, qa=False)
        refused[f"{lst} #{n} {r['college_id']}"] = {"hold": r.get("hold"), "import": r["import"]["action"], "stories": sorted(set((r["import"].get("stories") or {}).values()))}
    j580 = {"refused": refused, "scratch_counts_unchanged": await counts(db) == c0}
    res = {"scratch_db": db.name, "jrn579": j579, "jrn580": j580, "live_db_unchanged": await counts(live) == live_before, "live_counts": live_before}
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({"579_stories": j579["stories"], "rollback_equals_before": j579["after_rollback_equals_before"], "580": refused,
                      "580_unchanged": j580["scratch_counts_unchanged"], "live_unchanged": res["live_db_unchanged"]}, ensure_ascii=False)[:1500])
    cl.close()


asyncio.run(main())
