"""Phase 39b: two clearly marked TEST colleges (one engineering, one medical) for the preview screens, built from the
39a test fixture, renamed "TEST · …", with real free-licence Commons photos already in our pictures store (their
captions say whose campus they show). Never for production: nothing here is a real college.

    cd /app/backend && python -m features.colleges.testdata --import    # import both (through the normal importer)
    cd /app/backend && python -m features.colleges.testdata --remove    # remove both and everything they made
    cd /app/backend && python -m features.colleges.testdata --remove test-medical   # remove only that one
    cd /app/backend && python -m features.colleges.testdata --import-max   # Phase 41: the max-length TEST college
    cd /app/backend && python -m features.colleges.testdata --remove test-max   # remove only that one
    cd /app/backend && python -m features.colleges.testdata --import-v3    # Phase 42a: test-v3, a college.v3 TEST college at the limits
    cd /app/backend && python -m features.colleges.testdata --import-fit   # Phase 42a (Q-404): 8 TEST colleges of 568 random tabs at the limits
    cd /app/backend && python -m features.colleges.testdata --remove test-v3   # remove only that one (--remove fit: all 8 fit colleges)
    cd /app/backend && python -m features.colleges.testdata --import-many  # Phase 42c: 420 TEST colleges a stream, no stories (Home at 400+)
    cd /app/backend && python -m features.colleges.testdata --remove many  # remove only those 840
"""
import asyncio
import json
import sys
from pathlib import Path

from features.colleges import importer as im
from features.colleges.story_pictures import STORY_IMAGES
from features.colleges.v2 import PICTURE_LED

FIXTURE = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "colleges" / "v2" / "good_two.md"
MARK, BATCH = "TEST · ", "witcards_test_colleges"
NAMES = {"engineering": ("TEST · Wit Cards Engineering Sample", "TEST Engineering"), "medical": ("TEST · Wit Cards Medical Sample", "TEST Medical")}


async def _photos(db, n: int) -> list:
    """Real free-licence photos we already store (Commons pages), as story picture entries."""
    out, seen = [], set()
    async for r in db["college_images"].find({"kind": "real", "live": True}, {"_id": 0, "source_page": 1, "college_short": 1}):
        if r.get("source_page") and r["source_page"] not in seen and "commons.wikimedia.org/wiki/File:" in r["source_page"]:
            seen.add(r["source_page"])
            out.append({"source": r["source_page"], "caption": f"Test photo: {r['college_short']} campus (not this college)"})
        if len(out) >= n:
            break
    return out


async def build(db) -> str:
    text = FIXTURE.read_text()
    blocks = [json.loads(b.split("\n```")[0]) for b in text.split("```json\n")[1:]]
    pool = await _photos(db, 40)
    out = []
    for c in blocks:
        name, short = NAMES[c["stream"]]
        c.update(name=name, short_name=short, city="Testpur", state="Test Pradesh", type="Private" if c["stream"] == "engineering" else "Govt Medical")
        raw = json.dumps(c, ensure_ascii=False)
        for a, b in (("National Institute of Technology Tiruchirappalli", name), ("Tiruchirappalli", "Testpur"), ("NIT Trichy", short), ("AIIMS New Delhi", short),
                     ("All India Institute of Medical Sciences New Delhi", name), ("Ansari Nagar, New Delhi", "Test Road, Testpur"), ("New Delhi", "Testpur")):
            raw = raw.replace(a, b)
        c = json.loads(raw)
        k = 0
        for key, s in c["stories"].items():
            if isinstance(s, dict) and "pictures" in s:
                want = 4 if key in PICTURE_LED else 1
                s["pictures"] = pool[k:k + want] if pool else []
                k = (k + want) % max(1, len(pool) - 4)
        c["stories"].setdefault("about", {})["summary"] = f"TEST DATA for the preview only. {c['stories']['about'].get('summary', '')}"[:280]
        # Phase 41: a second (State 85%) quota row and a "checked on" date, so the quota chips and the Updates date show
        adm, upd = c["stories"].get("admission"), c["stories"].get("updates")
        if c["stream"] == "medical" and isinstance(adm, dict) and adm.get("rows"):
            adm["rows"].append({**adm["rows"][0], "quota": "State 85%", "closing_rank": 1450, "counselling": "State"})
        if isinstance(upd, dict):
            upd["checked_on"] = "2026-11-20"
        out.append("```json\n" + json.dumps(c, ensure_ascii=False) + "\n```")
    return "\n\n".join(out)


MAX_NAME = ("TEST · Wit Cards Max-Length Sample", "TEST Max")


def _fill(tag: str, n: int) -> str:
    """Plain test words to exactly n characters (no AI-style words, unique per tag)."""
    base = f"Test {tag} text for the longest allowed field, with plain words to fill the line "
    return (base * (n // len(base) + 1))[:n].rstrip() + "."


async def build_max(db) -> str:
    """Phase 41 (JRN-555): one TEST engineering college with every text field at its checker limit (summary 280,
    8 cards × 60-char titles × 8 points of 220, captions 140, 5 news / updates with 140-char titles, big money values)."""
    text = FIXTURE.read_text()
    c = next(json.loads(b.split("\n```")[0]) for b in text.split("```json\n")[1:] if '"engineering"' in b.split("\n```")[0])
    c.update(name=MAX_NAME[0], short_name=MAX_NAME[1], city="Testpur Maximum Length City Name", state="Test Pradesh", type="Private")
    pool = await _photos(db, 40)
    k = 0
    for key, s in c["stories"].items():
        if not isinstance(s, dict):
            continue
        if "summary" in s:
            s["summary"] = ("TEST DATA. " if key == "about" else "") + _fill(f"{key} summary", 268 if key == "about" else 279)
        if "cards" in s:
            s["cards"] = [{"title": _fill(f"{key} card {i}", 59)[:59], "points": [_fill(f"{key} {i}.{j}", 219) for j in range(8)]} for i in range(8)]
        if "pictures" in s:
            want = 6 if key in PICTURE_LED else 2
            s["pictures"] = [{**p, "caption": _fill(f"{key} photo {i}", 139)} for i, p in enumerate(pool[k:k + want])]
            k = (k + want) % max(1, len(pool) - 6)
        if key == "placements":
            s["news"] = [{**(s.get("news") or [{}])[0], "headline": _fill(f"news {i}", 139), "date": f"2025-0{i + 1}"} for i in range(5)]
        if key == "updates":
            s["items"] = [{**s["items"][0], "title": _fill(f"update {i}", 139), "date": f"2026-0{i + 1}-1{i}"} for i in range(5)]
        if key == "fees":
            # each at the checker's top of range (v2.py money limits), so the largest headline is tested
            s.update(tuition_per_year_inr=5_000_000, hostel_per_year_inr=1_000_000, mess_per_year_inr=1_000_000, one_time_inr=3_000_000)
    return "```json\n" + json.dumps(c, ensure_ascii=False) + "\n```"


async def run_import_max(db) -> dict:
    await im.ensure_indexes(db)
    rep = await im.import_text(db, await build_max(db), BATCH + "_max.md")
    await db[im.COLLEGES].update_many({"name": MAX_NAME[0]}, {"$set": {"test_data": True}})
    return rep


async def _v3_import(db, colleges: list, tag: str) -> dict:
    from features.colleges import v3_fixtures  # noqa: F401 (kept out of the app's import path)
    await im.ensure_indexes(db)
    text = "\n\n".join("```json\n" + json.dumps(c, ensure_ascii=False) + "\n```" for c in colleges)
    rep = await im.import_text(db, text, f"{BATCH}_{tag}.md")
    await db[im.COLLEGES].update_many({"name": {"$in": [c["name"] for c in colleges]}}, {"$set": {"test_data": True}})
    return rep


async def run_import_v3(db) -> dict:
    from features.colleges.v3_fixtures import v3_college
    return await _v3_import(db, [v3_college([{"source": p["source"]} for p in await _photos(db, 40)])], "v3")


async def run_import_fit(db) -> dict:
    from features.colleges.v3_fixtures import fit_colleges
    return await _v3_import(db, fit_colleges([{"source": p["source"]} for p in await _photos(db, 40)]), "fit")


CITIES = [("Testpur", "Test Pradesh"), ("Demo Nagar", "Demo State"), ("Sample City", "Sample Pradesh"), ("Mockabad", "Mock State")]


async def run_import_many(db, n: int = 420) -> dict:
    """Phase 42c (REQ-1028): n TEST colleges per stream with no stories, to test Colleges Home at 400+ (removed with --remove many)."""
    docs = []
    for stream, types in (("engineering", ["Private", "State Govt"]), ("medical", ["Private Medical", "Govt Medical"])):
        for i in range(n):
            city, state = CITIES[i % len(CITIES)]
            docs.append({"id": f"test-many-{stream[:3]}-{i:03d}", "name": f"{MARK}Wit Cards Scroll Sample {stream.title()} {i:03d}", "short": f"TEST Scroll {i:03d}",
                         "city": city, "state": state, "type": types[i % 2], "stream": stream, "exams": ["neet"] if stream == "medical" else [], "rank_ids": {},
                         "sources": [f"Owner file {BATCH}_many.md"], "origin": "import", "test_data": True})
    await db[im.COLLEGES].delete_many({"id": {"$regex": "^test-many-"}})
    await db[im.COLLEGES].insert_many([dict(d) for d in docs])
    return {"colleges": len(docs)}


async def run_import(db) -> dict:
    await im.ensure_indexes(db)
    rep = await im.import_text(db, await build(db), BATCH + ".md")
    await db[im.COLLEGES].update_many({"name": {"$regex": f"^{MARK}"}}, {"$set": {"test_data": True}})
    return rep


async def run_remove(db, only: str | None = None) -> dict:
    """All TEST colleges (engineering, medical, max-length), or only the one named (its id); a real college can never be removed by this."""
    q = {"name": {"$regex": f"^{MARK}"}, "origin": "import",
         **({"id": {"$regex": "^test-fit-"}} if only == "fit" else {"id": {"$regex": "^test-many-"}} if only == "many" else {"id": only} if only else {})}
    ids = [c["id"] async for c in db[im.COLLEGES].find(q, {"id": 1})]
    gone = {"colleges": ids}
    for coll in (im.STORIES_COLL, STORY_IMAGES, im.SECTIONS_COLL):
        gone[coll] = (await db[coll].delete_many({"college_id": {"$in": ids}})).deleted_count
    gone["dreams"] = (await db["college_dream"].delete_many({"college_id": {"$in": ids}})).deleted_count
    left = await db[im.COLLEGES].count_documents({"name": {"$regex": f"^{MARK}"}, "origin": "import", "id": {"$nin": ids}})
    gone["imports"] = 0 if left else (await db[im.IMPORTS].delete_many({"file": {"$in": [BATCH + ".md", BATCH + "_max.md", BATCH + "_v3.md", BATCH + "_fit.md"]}})).deleted_count  # the log goes with the last one
    await db[im.COLLEGES].delete_many({"id": {"$in": ids}})
    return gone


async def main(argv: list) -> int:
    from core.db import get_db
    db = get_db()
    if "--import-many" in argv:
        print(await run_import_many(db))
    elif "--import-v3" in argv:
        print(im.words(await run_import_v3(db)))
    elif "--import-fit" in argv:
        print(im.words(await run_import_fit(db)))
    elif "--import-max" in argv:
        print(im.words(await run_import_max(db)))
    elif "--import" in argv:
        print(im.words(await run_import(db)))
    elif "--remove" in argv:
        rest = [a for a in argv if not a.startswith("--")]
        print(await run_remove(db, rest[0] if rest else None))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
