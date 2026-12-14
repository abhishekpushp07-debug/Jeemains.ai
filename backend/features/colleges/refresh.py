"""Phase 42c pocket 21 (REQ-1029): the NIRF ranking refresh hook (CLI only). When NIRF publishes a new year, it
updates ONLY each college's rankings section, as a new version (the old one kept; roll back with importer --rollback).

    python -m features.colleges.research.nirf list engineering --out nirf2026_eng.json     (once NIRF 2026 is out;
        set YEAR = 2026 in research/nirf.py, or hand in any file in that shape)
    python -m features.colleges.refresh nirf nirf2026_eng.json [--dry]

The file: {"list": "NIRF 2026 Engineering", "rows": [{name, city, state, rank | band, source}, ...]} (research.nirf's
output). Each row is matched to a college with lists.match (the importer's match keys, same state); only a certain
match is used, and "needs match" rows are reported, never applied. A college whose rankings section is live
(college.v2 items or college.v3 ranks tabs) gets that NIRF entry replaced (or added) with the new rank, year and
source; every other section and every other ranking stays as it is. Colleges with no live rankings section are listed
(their pages come from the pockets)."""
import asyncio
import copy
import datetime as dt
import json
import re
import sys

from features.colleges import importer as im, lists, v2, v3


def _year(doc: dict) -> int:
    m = re.search(r"NIRF (\d{4}) (Engineering|Medical)", doc.get("list", ""))
    if not m:
        raise ValueError('"list" must say e.g. "NIRF 2026 Engineering"')
    return int(m.group(1))


def new_data(data: dict, kind: str, rank, year: int, source: str) -> dict:
    """The rankings section with its `kind` NIRF entry set to (rank, year, source); nothing else changes."""
    d = copy.deepcopy(data)
    entry = {"type": kind, "rank": rank, "year": year, "source": source}
    if d.get("format") == v3.FORMAT:
        tab = next((t for t in d["tabs"] if t["kind"] == "ranks"), None)
        if tab is None:
            return d
        rows = [r for r in tab["rows"] if r["type"] != kind]
        tab["rows"] = ([entry] + rows)[: v3.ITEMS["ranks"]]
        tab["sources"] = list(dict.fromkeys(tab.get("sources", []) + [source]))
        d["sources"] = list(dict.fromkeys(u for t in d["tabs"] for u in t.get("sources", [])))
        return d
    items = [i for i in d.get("items", []) if i.get("type") != kind]
    d["items"] = [entry] + items
    d["sources"] = list(dict.fromkeys(d.get("sources", []) + [source]))
    return d


async def refresh(db, doc: dict, file: str, dry: bool = False) -> dict:
    year = _year(doc)
    stream = "medical" if "Medical" in doc["list"] else "engineering"
    kind = v2.NIRF[stream]
    q = {"stream": "medical"} if stream == "medical" else {"stream": {"$ne": "medical"}}
    base = [c async for c in db[im.COLLEGES].find(q, {"_id": 0, "id": 1, "name": 1, "short": 1, "city": 1, "state": 1})]
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    rep = {"list": doc["list"], "year": year, "updated": [], "unchanged": [], "needs_match": [], "no_rankings_section": [], "not_in_base": 0, "dry": dry}
    for row in doc.get("rows", []):
        m = lists.match(row, base)
        if m["match"] == "needs match":
            rep["needs_match"].append({"name": row["name"], "candidates": m["candidates"]})
            continue
        if m["match"] != "matched":
            rep["not_in_base"] += 1
            continue
        cid = m["id"]
        live = await db[im.STORIES_COLL].find_one({"college_id": cid, "story": "rankings", "live": True}, {"_id": 0})
        if not live:
            rep["no_rankings_section"].append(cid)
            continue
        rank = row["rank"] if row.get("rank") else row.get("band")
        data = new_data(live["data"], kind, rank, year, row["source"])
        if data.get("format") == v3.FORMAT:  # the v3 rules still hold for the new tab (limits, sources, ranks)
            try:
                data = v3.section("rankings", {"tabs": data["tabs"]}, stream, "")["data"]
            except v3.Bad as e:
                rep.setdefault("refused", []).append({"college": cid, "why": str(e)})
                continue
        if data == live["data"]:
            rep["unchanged"].append(cid)
            continue
        if not dry:
            await im.publish(db, cid, "rankings", data, file, now, im.STORIES_COLL, "story")
        rep["updated"].append({"college": cid, "rank": rank, "version": (live.get("version") or 0) + 1})
    return rep


def main(argv: list) -> int:
    if len(argv) < 2 or argv[0] != "nirf" or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if "-h" in argv or "--help" in argv else 2
    from core.db import get_db
    doc = json.loads(open(argv[1]).read())
    rep = asyncio.run(refresh(get_db(), doc, argv[1].split("/")[-1], "--dry" in argv))
    print(json.dumps(rep, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
