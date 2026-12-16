"""Phase 31 (REQ-801): the importer, a command-line tool (never a public route).

    cd /app/backend && python -m features.colleges.importer FILE [FILE ...]        # check, then publish
    cd /app/backend && python -m features.colleges.importer --check FILE [...]      # only check, change nothing

Each file: one or several college.v1 objects (JSON, or JSON inside ChatGPT ```json code blocks). Each college is matched to
an existing one by normalised name + city (the base list's de-dup rule) or created. Sections that pass the checker go live;
the others stay "coming soon". Re-importing keeps the previous version (live: false); nothing is ever deleted.

Phase 39a (REQ-934..940): college.v2 files (12 stories, engineering or medical) too, and a whole batch at once:

    cd /app/backend && python -m features.colleges.importer BATCH.zip              # a ZIP or a folder of .json / .md / .txt
    cd /app/backend && python -m features.colleges.importer --check BATCH.zip      # only check, change nothing
    add --no-pictures to publish the stories without fetching their pictures (they can be fetched by a later run)

A batch gives one report: per college matched / created, stories published / held (why), pictures kept / dropped (why),
and the flags "needs pictures" and "fewer than 3 rankings". Engineering colleges match the 379 base colleges; medical
colleges match the medical list (name + city); anything else is created with its stream.

Phase 42a (REQ-1006, 1010, 1014): college.v3 files (12 sections of 1–6 tabs, see v3.py) through the same command, and
a roll-back that keeps every version:

    cd /app/backend && python -m features.colleges.importer --rollback COLLEGE_ID              # each section one version back
    cd /app/backend && python -m features.colleges.importer --rollback COLLEGE_ID --to 3       # each section to its version 3
    cd /app/backend && python -m features.colleges.importer --rollback COLLEGE_ID --story campus   # (43b) that one section only
    cd /app/backend && python -m features.colleges.importer --versions COLLEGE_ID              # list the versions"""
import asyncio
import datetime as dt
import io
import sys
import zipfile
from pathlib import Path

from features.colleges.base import match_keys, slug
from features.colleges import story_pictures as sp
from features.colleges.check import check_college, parse_text
from features.colleges.v2 import FORMAT, ORDER, check_v2
from features.colleges import v3

COLLEGES, SECTIONS_COLL, IMPORTS = "colleges", "college_sections", "college_imports"
STORIES_COLL = "college_stories"
READ = (".json", ".md", ".txt")
ZIP_FILES, FILE_MAX, ZIP_MAX = 200, 5_000_000, 50_000_000  # a batch is ~10 files; anything far bigger is refused


async def ensure_indexes(db):
    await db[COLLEGES].create_index("id", unique=True, name="id_unique")
    await db[SECTIONS_COLL].create_index([("college_id", 1), ("section", 1), ("version", 1)], unique=True, name="college_section_version")
    await db[SECTIONS_COLL].create_index([("live", 1)], name="live")
    await db[STORIES_COLL].create_index([("college_id", 1), ("story", 1), ("version", 1)], unique=True, name="college_story_version")
    await db[STORIES_COLL].create_index([("live", 1), ("college_id", 1)], name="live_college")
    await db["college_story_images"].create_index([("college_id", 1), ("story", 1), ("live", 1)], name="college_story_live")


class Matcher:
    """The colleges of one stream with their match keys, read once per batch (100 colleges x 379 stays fast)."""
    def __init__(self):
        self.rows = {}

    async def of(self, db, stream: str) -> list:
        if stream not in self.rows:
            q = {"stream": "medical"} if stream == "medical" else {"stream": {"$ne": "medical"}}
            self.rows[stream] = [(set(match_keys(c["name"], c["short"], c["city"])), c) async for c in db[COLLEGES].find(q, {"_id": 0})]
        return self.rows[stream]

    def add(self, doc: dict):
        self.rows.setdefault(doc.get("stream", "engineering"), []).append((set(match_keys(doc["name"], doc["short"], doc["city"])), doc))


async def _match(db, head: dict, matcher: "Matcher" = None):
    """-> (college doc or None, problem or None). Matched on the same keys the base list was de-duplicated with, within
    the college's stream (engineering: the 379 base colleges and earlier imports; medical: the medical list)."""
    keys = set(match_keys(head["name"], head["short"], head["city"]))
    found = [c for k, c in await (matcher or Matcher()).of(db, head.get("stream", "engineering")) if keys & k]
    if len(found) > 1:
        return None, f"\"{head['name']}\" ({head['city']}) {len(found)} colleges se milta hai: {', '.join(c['short'] for c in found)}. Poora naam aur shehar likho."
    return (found[0] if found else None), None


async def _create(db, head: dict, file: str) -> dict:
    base = head.get("id") or slug(head["short"]) or slug(head["name"])  # Phase 43a: the list's own id when the file gives one
    sid, n = base, 2
    while await db[COLLEGES].find_one({"id": sid}, {"_id": 1}):
        sid, n = f"{base}-{n}", n + 1
    stream = head.get("stream", "engineering")
    doc = {"id": sid, "name": head["name"], "short": head["short"], "city": head["city"], "state": head["state"], "type": head["type"],
           "stream": stream, "exams": ["neet"] if stream == "medical" else [], "rank_ids": {}, "sources": [f"Owner file {file}"], "origin": "import"}
    await db[COLLEGES].insert_one(dict(doc))
    return doc


async def publish(db, cid: str, name: str, data: dict, file: str, now: str, coll: str = SECTIONS_COLL, field: str = "section") -> str:
    """-> "published" (new version live, the old one kept) or "unchanged". v1 sections, and v2 stories (STORIES_COLL, "story")."""
    live = await db[coll].find_one({"college_id": cid, field: name, "live": True}, {"_id": 0})
    if live and live["data"] == data:
        return "unchanged"
    last = await db[coll].find_one({"college_id": cid, field: name}, {"version": 1}, sort=[("version", -1)])
    version = (last["version"] if last else 0) + 1
    await db[coll].insert_one({"college_id": cid, field: name, "version": version, "live": True, "data": data, "file": file, "imported_at": now})
    await db[coll].update_many({"college_id": cid, field: name, "live": True, "version": {"$ne": version}}, {"$set": {"live": False}})
    return "published"


async def import_text(db, text: str, file: str, dry: bool = False, pictures: bool = True, resolve=None, matcher: Matcher = None,
                      log: bool = True, keep_richer: bool = False, replace: set = frozenset()) -> dict:
    """One owner file -> a report: {"file", "problems", "colleges": [{name, college_id, action, errors, sections: {name: status}}]}.
    college.v2 entries report "stories" instead of "sections" (see _import_v2)."""
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    found, problems = parse_text(text)
    rep = {"file": file, "problems": problems, "colleges": [], "dry": dry}
    matcher = matcher or Matcher()
    for c in found:
        if c.get("format") == FORMAT:
            rep["colleges"].append(await _import_v2(db, c, file, now, dry, pictures, resolve, matcher))
            continue
        if c.get("format") == v3.FORMAT:
            rep["colleges"].append(await _import_v3(db, c, file, now, dry, pictures, resolve, matcher, keep_richer, replace))
            continue
        res = check_college(c)
        item = {"name": c.get("name") if isinstance(c.get("name"), str) else "?", "college_id": None, "action": None, "errors": list(res["errors"]), "sections": {}}
        rep["colleges"].append(item)
        if res["errors"] or not res["head"]:
            item["action"] = "skipped"
            continue
        head = res["head"]
        doc, why = await _match(db, head, matcher)
        if why:
            item["errors"].append(why)
            item["action"] = "skipped"
            continue
        if doc and doc["type"] != head["type"]:
            item["errors"].append(f"type: hamari list mein {doc['short']} '{doc['type']}' hai, file mein '{head['type']}'. Type theek karo.")
            item["action"] = "skipped"
            continue
        item["action"] = "matched" if doc else "created"
        if not dry and not doc:
            doc = await _create(db, head, file)
            matcher.add(doc)
        item["college_id"] = doc["id"] if doc else slug(head["short"])
        has_rank = bool(doc and doc.get("rank_ids"))
        for name, r in res["sections"].items():
            if not r["ok"]:
                item["sections"][name] = {"status": "coming soon", "reason": r["reason"]}
                continue
            status = "ok (check only)" if dry else await publish(db, item["college_id"], name, r["data"], file, now)
            note = "Cut offs hamare Rank data se dikhenge; ye rows sirf backup." if name == "cutoffs" and has_rank else None
            item["sections"][name] = {"status": status, **({"note": note} if note else {})}
    if not dry and log:
        await db[IMPORTS].insert_one({"file": file, "at": now, "report": rep})
    return rep


async def _import_v2(db, c: dict, file: str, now: str, dry: bool, pictures: bool, resolve, matcher: Matcher) -> dict:
    """One college.v2 college -> {name, stream, college_id, action, errors, stories: {key: {status, reason?, pictures?, flags?}}, flags}."""
    res = check_v2(c)
    item = {"name": c.get("name") if isinstance(c.get("name"), str) else "?", "format": FORMAT, "stream": c.get("stream"), "college_id": None,
            "action": None, "errors": list(res["errors"]), "stories": {}, "flags": []}
    head = res["head"]
    if res["errors"] or not head:
        item["action"] = "skipped"
        return item
    doc, why = await _match(db, head, matcher)
    if not why and doc and doc["type"] != head["type"]:
        why = f"type: hamari list mein {doc['short']} '{doc['type']}' hai, file mein '{head['type']}'. Type theek karo."
    if why:
        item["errors"].append(why)
        item["action"] = "skipped"
        return item
    item["action"] = "matched" if doc else "created"
    if not dry and not doc:
        doc = await _create(db, head, file)
        matcher.add(doc)
    cid = item["college_id"] = doc["id"] if doc else slug(head["short"])
    for key in ORDER[head["stream"]] + [k for k in res["stories"] if k not in ORDER[head["stream"]]]:  # wrong / unknown keys: held, reported
        if key not in res["stories"]:
            continue
        r = res["stories"][key]
        out = {"flags": list(r["flags"])}
        if not r["ok"]:
            out.update(status="coming soon", reason=r["reason"])
        else:
            out["status"] = "ok (check only)" if dry else await publish(db, cid, key, r["data"], file, now, STORIES_COLL, "story")
            if r.get("skip"):
                out["status"] = "skipped" if dry else out["status"]
                out["note"] = "Hostel nahi: ye story nahi dikhegi."
            asked = r["data"].get("pictures", [])
            pic = {"asked": len(asked) + len(r["dropped"]), "dropped": [d for d in r["dropped"] if "source" in d]}
            if not dry and pictures and not r.get("skip"):
                got = await sp.process(db, cid, key, asked, resolve, now)
                pic["kept"], pic["dropped"] = got["kept"], pic["dropped"] + got["dropped"]
            elif not dry:
                pic["kept"] = await db[sp.STORY_IMAGES].count_documents({"college_id": cid, "story": key, "live": True})
                pic["note"] = "pictures is baar fetch nahi kiye (--no-pictures)" if asked else None
            else:
                pic["kept"] = len(asked)
                pic["note"] = "check only: licences import par Commons se check honge" if asked else None
            out["pictures"] = {k: v for k, v in pic.items() if v is not None}
            if not r.get("skip") and sp.needs_pictures(key, pic["kept"]):
                out["flags"].append("needs pictures")
            items = [d for d in r["dropped"] if "item" in d]
            if items:
                out["dropped_items"] = items
        if r["ok"] is False and r["dropped"]:
            out["pictures"] = {"asked": len(r["dropped"]), "kept": 0, "dropped": r["dropped"]}
        if not out["flags"]:
            del out["flags"]
        item["stories"][key] = out
        item["flags"] += [f"{key}: {f}" for f in out.get("flags", [])]
    return item


async def _head(db, head: dict, file: str, dry: bool, matcher: Matcher, item: dict):
    """The v2 match rules -> the college id, or None (item says why)."""
    doc, why = await _match(db, head, matcher)
    if not why and doc and doc["type"] != head["type"]:
        why = f"type: hamari list mein {doc['short']} '{doc['type']}' hai, file mein '{head['type']}'. Type theek karo."
    if why:
        item["errors"].append(why)
        item["action"] = "skipped"
        return None
    item["action"] = "matched" if doc else "created"
    if not dry and not doc:
        doc = await _create(db, head, file)
        matcher.add(doc)
    return doc["id"] if doc else head.get("id") or slug(head["short"])


async def _import_v3(db, c: dict, file: str, now: str, dry: bool, pictures: bool, resolve, matcher: Matcher, keep_richer: bool = False,
                     replace: set = frozenset()) -> dict:
    """One college.v3 college. Each section's photo / band tabs bring one picture each (the v2 pictures pipeline); a tab
    whose picture is dropped (licence / fetch) is left out and reported; a section with no tab left stays "coming soon"."""
    res = v3.check_v3(c)
    item = {"name": c.get("name") if isinstance(c.get("name"), str) else "?", "format": FORMAT, "stream": c.get("stream"), "college_id": None,
            "action": None, "errors": list(res["errors"]), "stories": {}, "flags": []}
    head = res["head"]
    if res["errors"] or not head:
        item["action"] = "skipped"
        return item
    cid = item["college_id"] = await _head(db, head, file, dry, matcher, item)
    if not cid:
        return item
    live = {}
    if keep_richer and item.get("action") == "matched":  # Phase 43a (REQ-1055): what this college shows today, section by section
        from features.colleges.router import college_doc
        live = {s["key"]: v3.sourced_facts(s.get("data")) for s in (await college_doc(db, cid))["stories"] if s.get("status") == "published"}
    for key, r in res["sections"].items():
        if not r["ok"]:
            item["stories"][key] = {"status": "coming soon", "reason": r["reason"]}
            continue
        if key in live and key not in replace and v3.sourced_facts(r["data"]) < live[key]:  # never downgrade: the earlier section stays live
            item["stories"][key] = {"status": "kept", "reason": f"never downgrade: the live section has {live[key]} sourced facts, the new draft {v3.sourced_facts(r['data'])}"}
            continue
        data, out = r["data"], {}
        asked = [{**t["picture"], "caption": t.get("caption") or t.get("title")} for t in data["tabs"] if "picture" in t]
        if asked and not dry and pictures:
            got = await sp.process(db, cid, key, asked, resolve, now)
            dropped = {d["source"] for d in got["dropped"]}
            out["pictures"] = {"asked": len(asked), "kept": got["kept"], "dropped": got["dropped"]}
            if dropped:
                data = {**data, "tabs": [t for t in data["tabs"] if t.get("picture", {}).get("source") not in dropped]}
        elif asked:
            out["pictures"] = {"asked": len(asked), "kept": len(asked) if dry else 0, "dropped": [],
                               "note": "check only: licences import par Commons se check honge" if dry else "pictures is baar fetch nahi kiye (--no-pictures)"}
        if not data["tabs"]:
            out.update(status="coming soon", reason="Is section ke saare photo tabs ki photo nahi mili.")
        else:
            out["status"] = "ok (check only)" if dry else await publish(db, cid, key, data, file, now, STORIES_COLL, "story")
        item["stories"][key] = out
    for key in sorted(set(replace) & set(live) - set(res["sections"])):  # Phase 44: a replaced section the new draft no longer has
        if not dry:  # (no photo passes the tightened picker): not live any more, the honest fallback shows; every version is kept
            await db[STORIES_COLL].update_many({"college_id": cid, "story": key}, {"$set": {"live": False}})
            await db[sp.STORY_IMAGES].update_many({"college_id": cid, "story": key}, {"$set": {"live": False}})
        item["stories"][key] = {"status": "withdrawn", "reason": "replaced: the new draft has no such section; every version kept"}
    return item


async def versions(db, cid: str) -> dict:
    """{story: [(version, imported_at, live)]} of one college (v2 / v3 stories)."""
    out = {}
    async for s in db[STORIES_COLL].find({"college_id": cid}, {"_id": 0, "story": 1, "version": 1, "imported_at": 1, "live": 1}).sort([("story", 1), ("version", 1)]):
        out.setdefault(s["story"], []).append((s["version"], s["imported_at"], s["live"]))
    return out


async def rollback(db, cid: str, to: int | None = None, only: str | None = None) -> dict:
    """REQ-1014: each story of the college goes live at `to` (or one version back); nothing is deleted. The story's pictures
    go back to the set that was live with that version (the newest set fetched at or before it)."""
    rep = {}
    for key, vs in (await versions(db, cid)).items():
        if only and key != only:  # Phase 43b: --story KEY rolls back that one section
            continue
        live = next((v for v, _, l in vs if l), None)
        want = to if to is not None else (live - 1 if live else None)
        if want == 0 and live:  # Phase 43a: --to 0 = before any import: the earlier content (v1 sections) shows again; nothing is deleted
            await db[STORIES_COLL].update_many({"college_id": cid, "story": key}, {"$set": {"live": False}})
            await db[sp.STORY_IMAGES].update_many({"college_id": cid, "story": key}, {"$set": {"live": False}})
            rep[key] = f"v{live} -> v0 (the earlier content)"
            continue
        target = next(((v, at) for v, at, _ in vs if v == want), None)
        if not target or want == live:
            rep[key] = f"v{live} (no change)" if live else "no live version"
            continue
        await db[STORIES_COLL].update_one({"college_id": cid, "story": key, "version": target[0]}, {"$set": {"live": True}})  # never a moment with none live
        await db[STORIES_COLL].update_many({"college_id": cid, "story": key, "version": {"$ne": target[0]}}, {"$set": {"live": False}})
        pic = await db[sp.STORY_IMAGES].find_one({"college_id": cid, "story": key, "fetched_at": {"$lte": target[1]}}, {"fetched_at": 1}, sort=[("fetched_at", -1)])
        if pic:
            await db[sp.STORY_IMAGES].update_many({"college_id": cid, "story": key}, [{"$set": {"live": {"$eq": ["$fetched_at", pic["fetched_at"]]}}}])
        rep[key] = f"v{live} -> v{target[0]}"
    return rep


def read_batch(path: str) -> tuple:
    """A ZIP, a folder or one file -> ([(name, text)], problems). Read in memory (a ZIP is never unpacked to disk)."""
    p, files, problems = Path(path), [], []
    def keep(name: str) -> bool:
        parts = Path(name).parts
        return name.lower().endswith(READ) and not any(x.startswith(".") or x == "__MACOSX" for x in parts)
    if p.is_dir():
        for f in sorted(x for x in p.rglob("*") if x.is_file()):
            rel = str(f.relative_to(p))
            if keep(rel):
                files.append((rel, f.read_text(encoding="utf-8", errors="replace")))
    elif zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            infos = [i for i in z.infolist() if not i.is_dir() and keep(i.filename)]
            if len(infos) > ZIP_FILES or sum(i.file_size for i in infos) > ZIP_MAX:
                return [], [f"ZIP bahut bada hai ({len(infos)} files). Ek batch mein ~10 files bhejo."]
            for i in sorted(infos, key=lambda i: i.filename):
                if i.file_size > FILE_MAX:
                    problems.append(f"{i.filename}: file bahut badi hai ({i.file_size:,} bytes), chhodi.")
                    continue
                files.append((i.filename, io.TextIOWrapper(z.open(i), encoding="utf-8", errors="replace").read()))
    elif p.is_file():
        files.append((p.name, p.read_text(encoding="utf-8", errors="replace")))
    else:
        problems.append(f"{path}: na file, na folder, na ZIP.")
    if not files and not problems:
        problems.append(f"{p.name}: isme koi .json / .md / .txt file nahi mili.")
    return files, problems


async def import_batch(db, path: str, dry: bool = False, pictures: bool = True, resolve=None) -> dict:
    """REQ-934/935: every file of a ZIP / folder -> one batch report (also stored in college_imports)."""
    files, problems = read_batch(path)
    matcher, reps = Matcher(), []
    for name, txt in files:
        reps.append(await import_text(db, txt, name, dry, pictures, resolve, matcher, log=False))
    cols = [c for r in reps for c in r["colleges"]]
    rep = {"batch": Path(path).name, "dry": dry, "problems": problems, "files": reps, "totals": {
        "files": len(reps), "colleges": len(cols), "matched": sum(c["action"] == "matched" for c in cols),
        "created": sum(c["action"] == "created" for c in cols), "skipped": sum(c["action"] == "skipped" for c in cols),
        "stories_live": sum(s["status"] in ("published", "unchanged", "ok (check only)") for c in cols for s in c.get("stories", {}).values()),
        "stories_held": sum(s["status"] == "coming soon" for c in cols for s in c.get("stories", {}).values()),
        "pictures_kept": sum(s.get("pictures", {}).get("kept", 0) for c in cols for s in c.get("stories", {}).values()),
        "pictures_dropped": sum(len(s.get("pictures", {}).get("dropped", [])) for c in cols for s in c.get("stories", {}).values()),
        "flags": sum(len(c.get("flags", [])) for c in cols)}}
    if not dry:
        await db[IMPORTS].insert_one({"batch": rep["batch"], "at": dt.datetime.now(dt.timezone.utc).isoformat(), "report": rep})
    return rep


def words(rep: dict) -> str:
    """The report in plain words, for the owner."""
    out = [f"File: {rep['file']}" + ("  (sirf check, kuch badla nahi)" if rep["dry"] else "")]
    out += [f"  ✗ {p}" for p in rep["problems"]]
    for c in rep["colleges"]:
        act = {"matched": "hamari list ke college se mila", "created": "naya college banega" if rep["dry"] else "naya college banaya", "skipped": "import NAHI hua"}[c["action"]]
        out.append(f"• {c['name']}: {act}" + (f" [{c['college_id']}]" if c["college_id"] else ""))
        out += [f"    ✗ {e}" for e in c["errors"]]
        if c.get("format") == FORMAT:
            out += _words_v2(c)
            continue
        for name, s in c["sections"].items():
            mark = "✓" if s["status"] in ("published", "unchanged", "ok (check only)") else "…"
            say = {"kept": "pehle wala live rahega (never downgrade)", "published": "live ho gaya", "unchanged": "pehle jaisa hi, kuch nahi badla", "ok (check only)": "theek hai", "coming soon": "coming soon rahega"}[s["status"]]
            out.append(f"    {mark} {name}: {say}" + (f": {s['reason']}" if s.get("reason") else "") + (f" ({s['note']})" if s.get("note") else ""))
    every = [s for c in rep["colleges"] for s in (c.get("sections") or c.get("stories") or {}).values()]
    ok = sum(1 for s in every if s["status"] in ("published", "unchanged", "ok (check only)"))
    bad = sum(1 for s in every if s["status"] == "coming soon")
    out.append(f"Kul: {len(rep['colleges'])} college, {ok} section theek, {bad} section coming soon, {sum(1 for c in rep['colleges'] if c['action'] == 'skipped')} college skip.")
    return "\n".join(out)


SAY = {"kept": "pehle wali live rahegi (never downgrade)", "published": "live ho gayi", "unchanged": "pehle jaisi hi, kuch nahi badla", "ok (check only)": "theek hai", "coming soon": "coming soon rahegi (hold)",
       "skipped": "nahi dikhegi"}


def _words_v2(c: dict) -> list:
    out = [f"    stream: {c['stream']}"]
    for key, s in c["stories"].items():
        mark = "✓" if s["status"] in ("published", "unchanged", "ok (check only)") else "…"
        line = f"    {mark} {key}: {SAY[s['status']]}" + (f": {s['reason']}" if s.get("reason") else "") + (f" ({s['note']})" if s.get("note") else "")
        p = s.get("pictures")
        if p and p.get("asked"):
            line += f"  [photos {p['kept']} rakhi, {len(p['dropped'])} chhodi" + (f"; {p['note']}" if p.get("note") else "") + "]"
        out.append(line)
        out += [f"        photo chhodi: {d['source'][:90]}: {d['reason']}" for d in (p or {}).get("dropped", [])]
        out += [f"        update hataya: {d['item']}: {d['reason']}" for d in s.get("dropped_items", [])]
        out += [f"        ⚑ {f}" for f in s.get("flags", [])]
    return out


def batch_words(rep: dict) -> str:
    t = rep["totals"]
    out = [f"Batch: {rep['batch']}" + ("  (sirf check, kuch badla nahi)" if rep["dry"] else "")] + [f"  ✗ {p}" for p in rep["problems"]]
    out += [words(r) for r in rep["files"]]
    out.append(f"BATCH KUL: {t['files']} files, {t['colleges']} college ({t['matched']} mile, {t['created']} naye, {t['skipped']} skip), "
               f"{t['stories_live']} stories live, {t['stories_held']} hold, photos {t['pictures_kept']} rakhi / {t['pictures_dropped']} chhodi, {t['flags']} flags.")
    return "\n\n".join(out)


async def main(argv: list) -> int:
    from core.db import get_db
    dry, pics = "--check" in argv, "--no-pictures" not in argv
    files = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in ("--rollback", "--versions", "--to", "--story"))]
    if not files and "--rollback" not in argv and "--versions" not in argv:
        print(__doc__)
        return 2
    db = get_db()
    await ensure_indexes(db)
    if "--rollback" in argv or "--versions" in argv:
        cid = argv[argv.index("--rollback" if "--rollback" in argv else "--versions") + 1]
        if "--versions" in argv:
            for k, vs in (await versions(db, cid)).items():
                print(f"{k}: " + ", ".join(f"v{v}{' (live)' if l else ''} {at[:10]}" for v, at, l in vs))
            return 0
        to = int(argv[argv.index("--to") + 1]) if "--to" in argv else None
        rep = await rollback(db, cid, to, argv[argv.index("--story") + 1] if "--story" in argv else None)
        for k, v in rep.items():
            print(f"{k}: {v}")
        return 0 if rep else 1
    bad = 0
    for f in files:
        if Path(f).is_dir() or zipfile.is_zipfile(f):
            rep = await import_batch(db, f, dry=dry, pictures=pics)
            print(batch_words(rep) + "\n")
            bad += bool(rep["problems"]) + rep["totals"]["skipped"] + sum(bool(r["problems"]) for r in rep["files"])
            continue
        rep = await import_text(db, Path(f).read_text(encoding="utf-8"), Path(f).name, dry=dry, pictures=pics)
        print(words(rep) + "\n")
        bad += bool(rep["problems"]) + sum(c["action"] == "skipped" for c in rep["colleges"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
