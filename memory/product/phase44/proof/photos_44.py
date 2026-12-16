"""Phase 44 (CTO bug 2): the tightened photo picker, per college: candidates kept / dropped by reason (research rules)
and picked / skipped by reason (variety picker). Read-only (Commons through the cached research fetcher); writes photos_44.json.
    cd /app/backend && python3 /app/memory/product/phase44/proof/photos_44.py [id ...]"""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, "/app/backend")
from features.colleges import pocket  # noqa: E402
from features.colleges.research import commons  # noqa: E402

BATCH = json.loads(Path("/app/backend/data/colleges/drafts/batch_engineering_top200_1-25.json").read_text())
IDS = [r["college"] for r in BATCH["rows"]] + ["jamia-millia-islamia-new-delhi", "aiims-delhi-new-delhi", "madras-medical-college-and-government-general-hospital-chenn"]


async def main(ids):
    out = {}
    for cid in dict.fromkeys(ids):
        c = await commons._college(cid)
        if not c:
            continue
        who = {"name": c["name"], "short": c.get("short") or c["name"], "city": c["city"]}
        got = commons.candidates(who)
        p = commons.pick(got["candidates"], who, pocket.PHOTOS, pocket._cities())
        out[cid] = {"candidates_kept": len(got["candidates"]) + got["more"], "dropped": got["dropped_by_research_rules"],
                    "picked": [f"{x['sub_place']}: {x['title'][5:70]} ({x['width']}x{x['height']})" for x in p["picked"]], "skipped": p["skipped"]}
        print(cid[:30], len(p["picked"]), {k: v for k, v in {**got["dropped_by_research_rules"], **p["skipped"]}.items() if v})
        for x in out[cid]["picked"]:
            print("    ", x)
    if len(ids) > 5:
        Path(__file__).with_name("photos_44.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


asyncio.run(main(sys.argv[1:] or IDS))
