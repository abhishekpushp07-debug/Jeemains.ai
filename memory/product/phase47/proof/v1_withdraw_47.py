"""Phase 47 (CTO decision 5): the POSITIVE photo rule on the older v1 slots of the three pilots (IIT Bombay, NIT Trichy,
RVCE). A live real photo that fails commons.weak() (title + its own Commons categories + the too-dark check) is
WITHDRAWN: live False + a `withdrawn` note; the record is kept, nothing deleted. Drawings are not photos (untouched).
    cd /app/backend && python3 /app/memory/product/phase47/proof/v1_withdraw_47.py [--apply]"""
import asyncio, json, os, sys, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
from features.colleges.research import commons as C  # noqa: E402
from features.colleges import pictures as P  # noqa: E402

load_dotenv("/app/backend/.env")
APPLY = "--apply" in sys.argv
PILOTS = ["iit-bombay", "nit-trichy", "r-v-college-of-engineering"]
UA = {"User-Agent": "WitCards/1.0 (college facts from open sources; contact via the app)"}


def cats(title: str) -> str:
    """The file's own Commons categories (the app's polite Commons API client, one request a second)."""
    pages = P._api(action="query", prop="categories", cllimit=50, titles=title)["query"]["pages"]
    return " | ".join(c["title"] for p in pages for c in p.get("categories", []))


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    out = []
    for cid in PILOTS:
        col = await db.colleges.find_one({"id": cid}, {"_id": 0, "name": 1, "short": 1}) or {}
        async for d in db.college_images.find({"college_id": cid, "live": True, "kind": "real"}, {"_id": 0}):
            page = d.get("source_page") or ""
            title = "File:" + urllib.parse.unquote(page.rsplit("File:", 1)[-1]).replace("_", " ") if "File:" in page else d.get("title", "")
            bare = title.removeprefix("File:").rsplit(".", 1)[0]
            why = C.weak({"title": title, "in_category": cats(title), "preview": d.get("preview")}, bare, col, [])
            out.append({"college": cid, "slot": d["slot"], "title": bare, "withdraw": why})
            if why and APPLY:
                await db.college_images.update_one({"college_id": cid, "slot": d["slot"], "live": True, "sha": d["sha"]},
                    {"$set": {"live": False, "withdrawn": f"Phase 47 (CTO decision): fails the positive photo rule ({why}); record kept"}})
    for r in out:
        print(r["college"], r["slot"], r["title"][:50], "->", r["withdraw"] or "keep")
    Path("/app/memory/product/phase47/proof/v1_withdraw_47.json").write_text(json.dumps(out, indent=1))
    print({"checked": len(out), "withdrawn": sum(1 for r in out if r["withdraw"]), "applied": APPLY})

asyncio.run(main())
