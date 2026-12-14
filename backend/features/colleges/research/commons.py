"""Phase 42b (REQ-1017): free-licence photo candidates for a college from Wikimedia Commons (CLI only), for the
researcher to pick one per photo tab.

    python -m features.colleges.research.commons iit-bombay [--limit 20] [--out FILE]
    python -m features.colleges.research.commons --name "All India Institute of Medical Sciences, New Delhi" --short "AIIMS New Delhi" --city "New Delhi"

The same finder the picture pipeline uses (pictures._candidates: the college's own category and its sub-categories, then
search hits that clearly name the college; licence via pictures.licence: CC0 / PD / CC BY / CC BY-SA only, no NC / ND),
with the research rules on top: at least 1200 px wide; no logos, maps, plans, documents, scans, screenshots or posters,
no portraits / people / events (pictures.SKIP); teen-safe (nothing about nudity, violence, weapons, alcohol, smoking,
accidents or protests). Ranked best first: in the college's category, names the college, a campus word, wide, landscape.
Each candidate: file page, licence + licence URL, author, size. Picking and importing stays a separate, human step."""
import re
import sys

from features.colleges import pictures as pp
from features.colleges.research import net

MIN_W = 1200
UNSAFE = re.compile(r"nud(e|ity)|naked|topless|erotic|sex|porn|lingerie|blood|gore|injur|wound|corpse|dead body|weapon|gun|rifle|pistol|knife|"
                    r"alcohol|beer|wine|liquor|whisk(e)?y|vodka|cigarette|smok(e|ing)|tobacco|drug|accident|crash|riot|protest|violence|fire\b|burning", re.I)
SCAN = re.compile(r"\bscan(ned)?\b|scanned|photocopy|page \d+|\bpdf\b|form\b|admit card|notice|prospectus|brochure|timetable", re.I)


def candidates(c: dict, limit: int = 20) -> dict:
    found = pp._candidates(c, set(), min_width=MIN_W)
    keep, dropped = [], {"unsafe": 0, "scan": 0, "portrait_shape": 0}
    for x in found:
        text = f"{x['title']} {x['caption']} {x.get('categories', '')}"
        if UNSAFE.search(text):
            dropped["unsafe"] += 1
            continue
        if SCAN.search(text):
            dropped["scan"] += 1
            continue
        if x.get("height") and x["height"] > x["width"] * 1.25:  # tall frames are mostly people / close-ups; campus photos are wide
            dropped["portrait_shape"] += 1
            continue
        keep.append({"rank": len(keep) + 1, "file_page": x["page"], "title": x["title"], "license": x["license"], "license_url": x["license_url"],
                     "author": x["author"], "width": x["width"], "height": x.get("height"), "found_in": x.get("found_in"), "score": round(x["score"], 2),
                     "preview": x["url"], "caption_from_file_name": x["caption"]})
    return {"college": {k: c[k] for k in ("name", "short", "city")}, "fetched_on": net.today(), "rules": f"free licence, >= {MIN_W} px wide, teen-safe, no logos / maps / documents / portraits",
            "candidates": keep[:limit], "more": max(0, len(keep) - limit), "dropped_by_research_rules": dropped}


async def _college(cid: str) -> dict | None:
    from core.db import get_db
    return await get_db()["colleges"].find_one({"id": cid}, {"_id": 0, "name": 1, "short": 1, "city": 1})


def main(argv: list) -> int:
    if not argv or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if argv else 2
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    if opt("--name"):
        c = {"name": opt("--name"), "short": opt("--short") or opt("--name"), "city": opt("--city") or ""}
    else:
        import asyncio
        c = asyncio.run(_college(argv[0]))
        if not c:
            print(f"'{argv[0]}' hamari list mein nahi. --name / --short / --city do.")
            return 2
    res = candidates(c, int(opt("--limit") or 20))
    net.out(res, opt("--out"))
    return 0 if res["candidates"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
