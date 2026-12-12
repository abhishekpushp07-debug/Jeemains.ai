"""Phase 31 (REQ-801): the importer, a command-line tool (never a public route).

    cd /app/backend && python -m features.colleges.importer FILE [FILE ...]        # check, then publish
    cd /app/backend && python -m features.colleges.importer --check FILE [...]      # only check, change nothing

Each file: one or several college.v1 objects (JSON, or JSON inside ChatGPT ```json code blocks). Each college is matched to
an existing one by normalised name + city (the base list's de-dup rule) or created. Sections that pass the checker go live;
the others stay "coming soon". Re-importing keeps the previous version (live: false); nothing is ever deleted."""
import asyncio
import datetime as dt
import sys
from pathlib import Path

from features.colleges.base import match_keys, slug
from features.colleges.check import check_college, parse_text

COLLEGES, SECTIONS_COLL, IMPORTS = "colleges", "college_sections", "college_imports"


async def ensure_indexes(db):
    await db[COLLEGES].create_index("id", unique=True, name="id_unique")
    await db[SECTIONS_COLL].create_index([("college_id", 1), ("section", 1), ("version", 1)], unique=True, name="college_section_version")
    await db[SECTIONS_COLL].create_index([("live", 1)], name="live")


async def _match(db, head: dict):
    """-> (college doc or None, problem or None). Matched on the same keys the base list was de-duplicated with."""
    keys = set(match_keys(head["name"], head["short"], head["city"]))
    found = [c async for c in db[COLLEGES].find({}, {"_id": 0}) if keys & set(match_keys(c["name"], c["short"], c["city"]))]
    if len(found) > 1:
        return None, f"\"{head['name']}\" ({head['city']}) {len(found)} colleges se milta hai: {', '.join(c['short'] for c in found)}. Poora naam aur shehar likho."
    return (found[0] if found else None), None


async def _create(db, head: dict, file: str) -> dict:
    base = slug(head["short"]) or slug(head["name"])
    sid, n = base, 2
    while await db[COLLEGES].find_one({"id": sid}, {"_id": 1}):
        sid, n = f"{base}-{n}", n + 1
    doc = {"id": sid, "name": head["name"], "short": head["short"], "city": head["city"], "state": head["state"], "type": head["type"],
           "stream": "engineering", "exams": [], "rank_ids": {}, "sources": [f"Owner file {file}"], "origin": "import"}
    await db[COLLEGES].insert_one(dict(doc))
    return doc


async def publish(db, cid: str, name: str, data: dict, file: str, now: str) -> str:
    """-> "published" (new version live, the old one kept) or "unchanged"."""
    live = await db[SECTIONS_COLL].find_one({"college_id": cid, "section": name, "live": True}, {"_id": 0})
    if live and live["data"] == data:
        return "unchanged"
    last = await db[SECTIONS_COLL].find_one({"college_id": cid, "section": name}, {"version": 1}, sort=[("version", -1)])
    version = (last["version"] if last else 0) + 1
    await db[SECTIONS_COLL].insert_one({"college_id": cid, "section": name, "version": version, "live": True, "data": data, "file": file, "imported_at": now})
    await db[SECTIONS_COLL].update_many({"college_id": cid, "section": name, "live": True, "version": {"$ne": version}}, {"$set": {"live": False}})
    return "published"


async def import_text(db, text: str, file: str, dry: bool = False) -> dict:
    """One owner file -> a report: {"file", "problems", "colleges": [{name, college_id, action, errors, sections: {name: status}}]}."""
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    found, problems = parse_text(text)
    rep = {"file": file, "problems": problems, "colleges": [], "dry": dry}
    for c in found:
        res = check_college(c)
        item = {"name": c.get("name") if isinstance(c.get("name"), str) else "?", "college_id": None, "action": None, "errors": list(res["errors"]), "sections": {}}
        rep["colleges"].append(item)
        if res["errors"] or not res["head"]:
            item["action"] = "skipped"
            continue
        head = res["head"]
        doc, why = await _match(db, head)
        if why:
            item["errors"].append(why)
            item["action"] = "skipped"
            continue
        if doc and doc["type"] != head["type"]:
            item["errors"].append(f"type: hamari list mein {doc['short']} '{doc['type']}' hai, file mein '{head['type']}'. Type theek karo.")
            item["action"] = "skipped"
            continue
        item["action"] = "matched" if doc else "created"
        if not dry:
            doc = doc or await _create(db, head, file)
        item["college_id"] = doc["id"] if doc else slug(head["short"])
        has_rank = bool(doc and doc.get("rank_ids"))
        for name, r in res["sections"].items():
            if not r["ok"]:
                item["sections"][name] = {"status": "coming soon", "reason": r["reason"]}
                continue
            status = "ok (check only)" if dry else await publish(db, item["college_id"], name, r["data"], file, now)
            note = "Cut offs hamare Rank data se dikhenge; ye rows sirf backup." if name == "cutoffs" and has_rank else None
            item["sections"][name] = {"status": status, **({"note": note} if note else {})}
    if not dry:
        await db[IMPORTS].insert_one({"file": file, "at": now, "report": rep})
    return rep


def words(rep: dict) -> str:
    """The report in plain words, for the owner."""
    out = [f"File: {rep['file']}" + ("  (sirf check, kuch badla nahi)" if rep["dry"] else "")]
    out += [f"  ✗ {p}" for p in rep["problems"]]
    for c in rep["colleges"]:
        act = {"matched": "hamari list ke college se mila", "created": "naya college banega" if rep["dry"] else "naya college banaya", "skipped": "import NAHI hua"}[c["action"]]
        out.append(f"• {c['name']}: {act}" + (f" [{c['college_id']}]" if c["college_id"] else ""))
        out += [f"    ✗ {e}" for e in c["errors"]]
        for name, s in c["sections"].items():
            mark = "✓" if s["status"] in ("published", "unchanged", "ok (check only)") else "…"
            say = {"published": "live ho gaya", "unchanged": "pehle jaisa hi, kuch nahi badla", "ok (check only)": "theek hai", "coming soon": "coming soon rahega"}[s["status"]]
            out.append(f"    {mark} {name}: {say}" + (f": {s['reason']}" if s.get("reason") else "") + (f" ({s['note']})" if s.get("note") else ""))
    ok = sum(1 for c in rep["colleges"] for s in c["sections"].values() if s["status"] in ("published", "unchanged", "ok (check only)"))
    bad = sum(1 for c in rep["colleges"] for s in c["sections"].values() if s["status"] == "coming soon")
    out.append(f"Kul: {len(rep['colleges'])} college, {ok} section theek, {bad} section coming soon, {sum(1 for c in rep['colleges'] if c['action'] == 'skipped')} college skip.")
    return "\n".join(out)


async def main(argv: list) -> int:
    from core.db import get_db
    dry = "--check" in argv
    files = [a for a in argv if a != "--check"]
    if not files:
        print(__doc__)
        return 2
    db = get_db()
    await ensure_indexes(db)
    bad = 0
    for f in files:
        rep = await import_text(db, Path(f).read_text(encoding="utf-8"), Path(f).name, dry=dry)
        print(words(rep) + "\n")
        bad += bool(rep["problems"]) + sum(c["action"] == "skipped" for c in rep["colleges"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
