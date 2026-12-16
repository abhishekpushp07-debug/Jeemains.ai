"""Phase 48 (CTO): the VISION PASS over every live photo of engineering 1-100 + AIIMS + MMC.
- Engine campus photos (stories[0].pictures): checked on our own stored 720 px "mid" variant; a rejected one marks the
  college for an outage-safe re-pick (pocket --replace=campus, vision on), which withdraws it (older version kept).
- Older v1 slot photos (college_images, live real photos): a rejected one is withdrawn (live False + note), never deleted.
- Unchecked (outage / cap / bad answer): nothing is changed.
Writes proof/vision_pass_48.json and /tmp/rr48.list (re-pick: a rejected photo, or fewer than 2 photos left).
    cd /app/backend && python3 /app/memory/product/phase48/proof/vision_pass_48.py [--apply]"""
import asyncio, collections, json, os, sys, urllib.request
sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
from features.colleges.research import vision as V  # noqa: E402

load_dotenv("/app/backend/.env")
APPLY = "--apply" in sys.argv
API = "http://localhost:8001"
SCOPE = [("engineering_top200", n) for n in range(1, 101)] + [("medical_top200", 1), ("medical_top200", 16)]


def get(u):
    return urllib.request.urlopen(API + u, timeout=60).read()


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    lists, out, repick, labels = {}, {}, [], collections.Counter()
    for lst, n in SCOPE:
        cid = lists.setdefault(lst, json.load(open(f"/app/backend/data/colleges/lists/{lst}.json"))["colleges"])[n - 1].get("id")
        if not cid:
            continue
        try:
            d = json.loads(get(f"/api/colleges/{cid}"))
        except Exception:
            continue
        pics = ((d.get("stories") or [{}])[0] or {}).get("pictures") or []
        row = {"list": lst, "pos": n, "college": cid, "engine_before": len(pics), "engine": [], "v1": []}
        for p in pics:
            key = (p.get("credit") or {}).get("title") or p.get("caption")
            v = V.check(key, None, cid, fetch=lambda u=p["mid"]: get(u))
            row["engine"].append({"file": key, "label": v and v["label"], "keep": v and v["keep"], "unchecked": v is None})
            labels[(v["label"] if v and not v["keep"] else "kept" if v else "unchecked")] += 1
        async for r in db.college_images.find({"college_id": cid, "live": True, "kind": "real"}, {"_id": 0}):
            key = r.get("title") if str(r.get("title", "")).startswith("File:") else "File:" + str(r.get("source_page", "")).rsplit("File:", 1)[-1].replace("_", " ")
            sp = (d.get("hero") or {}) if r["slot"] == "hero" else (((d.get("sections") or {}).get(r["slot"]) or {}).get("picture") or {})
            v = V.check(key, None, cid, fetch=lambda u=sp.get("mid") or sp.get("thumb"): get(u))
            row["v1"].append({"slot": r["slot"], "file": key, "label": v and v["label"], "keep": v and v["keep"], "unchecked": v is None})
            labels[("v1 " + v["label"] if v and not v["keep"] else "v1 kept" if v else "v1 unchecked")] += 1
            if v and not v["keep"] and APPLY:
                await db.college_images.update_one({"college_id": cid, "slot": r["slot"], "live": True, "sha": r["sha"]},
                    {"$set": {"live": False, "withdrawn": f"Phase 48 (CTO decision): the vision check says '{v['label']}', not a campus building / area; record kept"}})
        rejected = sum(1 for x in row["engine"] if x["keep"] is False)
        row["engine_kept"] = sum(1 for x in row["engine"] if x["keep"] is not False)
        row["spent"] = V.spent(cid)
        if rejected or row["engine_kept"] < 2:
            repick.append(f"{lst} {n}")
        out[cid] = row
    total = round(sum(r["spent"]["usd"] for r in out.values()), 4)
    summary = {"colleges": len(out), "labels": dict(labels), "repick": len(repick), "usd": total,
               "calls": sum(r["spent"]["calls"] for r in out.values()), "max_usd_college": max((r["spent"]["usd"] for r in out.values()), default=0), "applied": APPLY}
    json.dump({"summary": summary, "rows": out}, open("/app/memory/product/phase48/proof/vision_pass_48.json", "w"), indent=0)
    open("/tmp/rr48.list", "w").write("".join(x + "\n" for x in repick))
    print(summary)

asyncio.run(main())
