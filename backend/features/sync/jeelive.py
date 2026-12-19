"""Phase 33: JEELIVE Sync — read-only, on demand, command line only (no route; the app never calls GitHub).

    cd /app/backend && python -m features.sync.jeelive --dry-run [--source github | zip PATH | dir PATH] [--deep]
    cd /app/backend && python -m features.sync.jeelive --apply   [--source ...]

- Lists the source's backend/rapidfire/cards/**, neetlive/content/cards/** and backend/rank_data/** (blob SHAs) and
  reads only files whose SHA differs from data/sync/state.json (the last applied listing). --deep, or no state yet,
  reads every card file, so each card is compared with our database.
- Dry run: a plain-words report per exam → subject → chapter (new / changed / unchanged / removed), Rank data files with
  checksums, and everything it cannot map (unknown exam, subject or chapter), flagged and never guessed. It writes only
  the report under data/sync/reports/.
- Apply, with the Phase 2 rules: same ids; old brand → "Wit Cards" in card text; chapters linked through
  content_build's RF_LINK onto our syllabus backbone; JEE Physics / Chemistry shared with NEET as in Phase 2; a new
  question identical to a stored one is kept but not served; held / pending review status and unmapped chapters stay out
  of play. Changed cards update in place with the previous fields under wc.history. Removed cards are hidden
  (wc.served false, wc.removed), never deleted. Player data is never touched. Rank files are staged into data/rank only
  when their checksum is new, the old file kept under data/rank/_previous/; a new exam's file is staged, not wired.
  Then the content bundle (content_cards + manifest) and files.json are refreshed and one line goes to history.jsonl.
"""
import argparse
import gzip
import hashlib
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from content_build.copy_content import BRAND, EXAM_OF, link, load_backbone, neet_twin, question_key
from features.sync.sources import HOLD, PREFIXES, SyncError, blob_sha, open_source

BACKEND = Path(__file__).resolve().parents[2]
CARD_PREFIXES, RANK_PREFIX = PREFIXES[:2], PREFIXES[2]
HELD = re.compile(r"reject", re.IGNORECASE)  # serve what the source serves: only a rejected status holds a card back
HOLD_REASON = "on the source hold list"  # backend/wc_neet_held.json (answer key and explanation disagree)


@dataclass
class Where:
    data: Path = BACKEND / "data"
    sync: Path = field(default=None)
    rank: Path = field(default=None)
    bundle: Path = field(default=None)

    def __post_init__(self):
        self.sync = self.sync or self.data / "sync"
        self.rank = self.rank or self.data / "rank"
        self.bundle = self.bundle or self.data / "bundle"


def rebrand(obj, path=""):
    """(copy with the old brand → "Wit Cards", [field paths changed])."""
    if isinstance(obj, str):
        new = BRAND.sub("Wit Cards", obj)
        return new, ([path] if new != obj else [])
    if isinstance(obj, dict):
        out, paths = {}, []
        for k, v in obj.items():
            out[k], p = rebrand(v, f"{path}.{k}" if path else k)
            paths += p
        return out, paths
    if isinstance(obj, list):
        out, paths = [], []
        for i, v in enumerate(obj):
            x, p = rebrand(v, f"{path}[{i}]")
            out.append(x)
            paths += p
        return out, paths
    return obj, []


LOCAL_FIELDS = ("wc", "_id", "picture")  # picture: a Commons picture we attached (Phase 33b), not a field of the source's card


def source_fields(doc: dict) -> dict:
    return {k: v for k, v in doc.items() if k not in LOCAL_FIELDS}


def chapter_key(card: dict, exam: str | None) -> tuple:
    return (exam or "?", card.get("subject") or "?", card.get("chapter") or "?")


def load_state(where: Where) -> dict | None:
    p = where.sync / "state.json"
    return json.loads(p.read_text()) if p.exists() else None


def plan(src, db, where: Where, deep=False) -> dict:
    """The dry run: what an apply would do. Reads only; never writes to the database."""
    commit = src.commit()
    remote = {}
    for p in PREFIXES + (HOLD,):
        remote.update(src.listing(p))
    state = load_state(where)
    base = (state or {}).get("files", {})
    cards_remote = {p: s for p, s in remote.items() if p.startswith(CARD_PREFIXES) and p.endswith(".json")}
    cards_base = {p: s for p, s in base.items() if p.startswith(CARD_PREFIXES) and p.endswith(".json")}
    read = sorted((p for p, s in cards_remote.items() if deep or not state or cards_base.get(p) != s),
                  key=lambda p: (not p.startswith(CARD_PREFIXES[0]), p))  # rapidfire bank first: first seen wins (Phase 2)
    gone_files = sorted(p for p in cards_base if p not in cards_remote)
    col = db["content_cards"]
    look = load_backbone()
    seen, secondary, flagged = {}, [], []
    for path in read:
        try:
            rows = json.loads(src.read(path, cards_remote[path]))
        except ValueError as e:
            flagged.append({"what": "file is not valid JSON", "file": path, "detail": str(e)[:120]})
            continue
        for c in rows if isinstance(rows, list) else []:
            if not isinstance(c, dict) or not c.get("id"):
                flagged.append({"what": "card without an id", "file": path})
                continue
            if c["id"] in seen:
                secondary.append({"id": c["id"], "file": path, "first": seen[c["id"]][1]})
                continue
            seen[c["id"]] = (c, path)
    stored = {d["id"]: d for d in col.find({"id": {"$in": list(seen)}}, {"_id": 0})}
    read_set = set(read)
    tree = defaultdict(Counter)
    new, changed, unchanged = [], [], []
    for cid, (raw, path) in seen.items():
        c, brand = rebrand(raw)
        exam = EXAM_OF.get(c.get("syllabus"))
        s = stored.get(cid)
        if s and s["wc"].get("source_file") not in read_set and s["wc"].get("source_file") != path and s["wc"].get("source_file") in cards_remote:
            secondary.append({"id": cid, "file": path, "first": s["wc"]["source_file"]})  # the other bank's copy of a kept card
            continue
        if s is None:
            chapter_id = link(c, exam, look) if exam else None
            if not exam:
                flagged.append({"what": "unknown exam (syllabus)", "id": cid, "file": path, "syllabus": c.get("syllabus")})
            elif not chapter_id:
                flagged.append({"what": "unknown chapter: not in our syllabus mapping", "id": cid, "file": path, "exam": exam,
                                "subject": c.get("subject"), "chapter": c.get("chapter"), "topic": c.get("topic")})
            new.append({"id": cid, "file": path, "card": c, "exam": exam, "chapter_id": chapter_id, "brand": brand})
            tree[chapter_key(c, exam)]["new"] += 1
            continue
        old = source_fields(s)
        if old == c and not s["wc"].get("removed"):
            unchanged.append(cid)
            tree[chapter_key(c, s["wc"]["exam"])]["unchanged"] += 1
            continue
        diff = sorted(k for k in set(old) | set(c) if old.get(k) != c.get(k))
        changed.append({"id": cid, "file": path, "card": c, "exam": exam or s["wc"]["exam"], "fields": diff, "brand": brand,
                        "restored": bool(s["wc"].get("removed")), "moved_from": s["wc"]["source_file"] if s["wc"]["source_file"] != path else None})
        tree[chapter_key(c, exam or s["wc"]["exam"])]["changed"] += 1
    removed = []
    for d in col.find({"wc.source_file": {"$in": read + gone_files}, "wc.removed": {"$exists": False}}, {"_id": 0, "id": 1, "subject": 1, "chapter": 1, "wc.exam": 1, "wc.source_file": 1}):
        if d["id"] not in seen:
            removed.append({"id": d["id"], "file": d["wc"]["source_file"], "exam": d["wc"]["exam"], "subject": d["subject"], "chapter": d["chapter"]})
            tree[chapter_key(d, d["wc"]["exam"])]["removed"] += 1
    quiet, quiet_unchanged = [p for p in cards_remote if p not in read_set], 0  # files not read: their cards are unchanged by definition
    if quiet:
        for g in col.aggregate([{"$match": {"wc.source_file": {"$in": quiet}, "wc.removed": {"$exists": False}}},
                                {"$group": {"_id": {"e": "$wc.exam", "s": "$subject", "c": "$chapter"}, "n": {"$sum": 1}}}]):
            tree[(g["_id"]["e"], g["_id"]["s"], g["_id"]["c"])]["unchanged"] += g["n"]
            quiet_unchanged += g["n"]
    hold = None
    if HOLD in remote and (deep or not state or base.get(HOLD) != remote[HOLD] or new):
        try:
            listed = {str(c["id"]) for c in json.loads(src.read(HOLD, remote[HOLD]))["cards"] if c.get("id")}
        except (ValueError, KeyError, TypeError) as e:
            listed = None
            flagged.append({"what": "hold list is not {\"cards\": [{\"id\"…}]}", "file": HOLD, "detail": str(e)[:120]})
        if listed is not None:
            held_now = {d["id"] for d in col.find({"wc.held": HOLD_REASON}, {"_id": 0, "id": 1})}
            known = {d["id"] for d in col.find({"id": {"$in": list(listed)}}, {"_id": 0, "id": 1})}
            new_ids = {n["id"] for n in new}
            hold = {"listed": len(listed), "ids": sorted(listed), "hold": sorted(known & listed - held_now), "release": sorted(held_now - listed),
                    "unknown": sorted(listed - known - new_ids)}
            for i in hold["unknown"]:
                flagged.append({"what": "hold list names a card we do not have", "id": i, "file": HOLD})
    rank = []
    for p, s in sorted(remote.items()):
        if p.startswith(RANK_PREFIX + "/"):
            ours = where.rank / p[len(RANK_PREFIX) + 1:]
            mine = blob_sha(ours.read_bytes()) if ours.exists() else None
            rank.append({"file": p[len(RANK_PREFIX) + 1:], "blob_sha": s, "ours_blob_sha": mine,
                         "status": "unchanged" if mine == s else ("new (staged, not wired)" if mine is None else "changed")})
    for p in base:
        if p.startswith(RANK_PREFIX + "/") and p not in remote:
            rank.append({"file": p[len(RANK_PREFIX) + 1:], "blob_sha": None, "ours_blob_sha": base[p], "status": "gone upstream (ours kept)"})
    return {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source": src.kind, "commit": commit, "deep": deep,
            "had_state": bool(state), "listing": remote, "files": {"card_files": len(cards_remote), "read": len(read), "gone": gone_files},
            "calls": dict(src.calls), "new": new, "changed": changed, "unchanged": len(unchanged) + quiet_unchanged, "removed": removed,
            "secondary_copies": len(secondary), "flagged": flagged, "rank": rank, "hold": hold,
            "tree": {"|".join(k): dict(v) for k, v in sorted(tree.items())}}


def _wc_for(card: dict, exam: str, chapter_id: str | None, look, neet_ids, jee_q: dict, brand, path, at, commit, hold_ids=()) -> dict:
    exams, links, dup = [exam], [chapter_id] if chapter_id else [], None
    if exam == "JEE" and card.get("subject") in ("Physics", "Chemistry"):
        twin = neet_twin(chapter_id, neet_ids)
        if twin:
            exams.append("NEET")
            links.append(twin)
    if card.get("subject") in ("Physics", "Chemistry", "Biology"):
        dup = jee_q.get(question_key(card))
    held = [r for r, bad in (("unmapped chapter", not chapter_id), ("review status: " + str(card.get("review_status")), bool(HELD.search(str(card.get("review_status") or "")))),
                             ("same question as " + str(dup), bool(dup)), (HOLD_REASON, card["id"] in hold_ids)) if bad]
    return {"exam": exam, "exams": exams, "chapter_id": chapter_id, "links": [] if dup else links, "served": not held,
            "held": held, "duplicate_of": dup, "source": "sync", "source_file": path, "also_in": [], "brand_fields": [],
            "brand_fixed": brand, "synced": {"at": at, "commit": commit}}


def apply(p: dict, src, db, where: Where) -> dict:
    """Writes what plan() found. Never deletes a card or touches any collection but content_cards."""
    col, at = db["content_cards"], p["at"]
    commit = p["commit"]["sha"] or p["commit"]["label"]
    look = load_backbone()
    neet_ids = {v for (exam, _), names in look.items() if exam == "NEET" for v in names.values()}
    jee_q = {}
    if p["new"]:
        for d in col.find({"wc.served": True, "subject": {"$in": list({n["card"].get("subject") for n in p["new"]})}}, {"_id": 0, "id": 1, "subject": 1, "prompt": 1, "options": 1, "answer": 1}):
            jee_q[question_key(d)] = d["id"]
    done = Counter()
    for n in p["new"]:
        wc = _wc_for(n["card"], n["exam"] or "?", n["chapter_id"], look, neet_ids, jee_q, n["brand"], n["file"], at, commit, set((p.get("hold") or {}).get("ids", [])))
        r = col.update_one({"id": n["id"]}, {"$setOnInsert": {**n["card"], "wc": wc}}, upsert=True)
        done["added"] += 1 if r.upserted_id is not None else 0
        done["added_out_of_play"] += 0 if wc["served"] else 1
    for c in p["changed"]:
        s = col.find_one({"id": c["id"]}, {"_id": 0})
        before = {k: s.get(k) for k in c["fields"]}
        sets = {k: v for k, v in c["card"].items() if k in c["fields"]}
        unsets = {k: "" for k in c["fields"] if k not in c["card"]}
        upd = {"$push": {"wc.history": {"at": at, "commit": commit, "event": "restored" if c["restored"] else "changed",
                                        "file": c["file"], "before": before}}}
        sets.update({"wc.source_file": c["file"], "wc.synced": {"at": at, "commit": commit}})
        if c["brand"]:
            sets["wc.brand_fixed"] = c["brand"]
        if {"subject", "chapter", "topic", "syllabus"} & set(c["fields"]):
            ch = link(c["card"], c["exam"], look)
            sets.update({"wc.exam": c["exam"], "wc.chapter_id": ch, "wc.links": [ch] if ch else []})
        if HELD.search(str(c["card"].get("review_status") or "")) and s["wc"].get("served"):
            sets.update({"wc.served": False, "wc.held": ["review status: " + str(c["card"].get("review_status"))]})
        if c["restored"]:
            upd["$unset"] = {"wc.removed": ""}
            sets["wc.served"] = s["wc"].get("duplicate_of") is None and not sets.get("wc.held")
        upd["$set"] = sets
        if unsets:
            upd.setdefault("$unset", {}).update(unsets)
        done["updated"] += col.update_one({"id": c["id"]}, upd).modified_count
    for r in p["removed"]:
        done["hidden"] += col.update_one({"id": r["id"], "wc.removed": {"$exists": False}}, {
            "$set": {"wc.served": False, "wc.removed": {"at": at, "commit": commit, "file": r["file"]}},
            "$push": {"wc.history": {"at": at, "commit": commit, "event": "hidden: removed upstream", "file": r["file"]}}}).modified_count
    h = p.get("hold") or {}
    for cid, on in [(i, True) for i in h.get("hold", [])] + [(i, False) for i in h.get("release", [])]:
        s = col.find_one({"id": cid}, {"_id": 0, "wc": 1, "review_status": 1})
        reasons = [r for r in (s["wc"].get("held") or []) if r != HOLD_REASON] + ([HOLD_REASON] if on else [])
        serve = not reasons and not s["wc"].get("duplicate_of") and bool(s["wc"].get("chapter_id")) and not s["wc"].get("removed")
        col.update_one({"id": cid}, {"$set": {"wc.held": reasons, "wc.served": False if on else serve, "wc.synced": {"at": at, "commit": commit}},
                                     "$push": {"wc.history": {"at": at, "commit": commit, "event": "held: on the hold list" if on else "released from the hold list"}}})
        done["held" if on else "released"] += 1
    staged = []
    files_json = where.bundle / "files.json"
    files = json.loads(files_json.read_text()) if files_json.exists() else {}
    for r in p["rank"]:
        if r["status"].startswith(("new", "changed")):
            data = src.read(f"{RANK_PREFIX}/{r['file']}", r["blob_sha"])
            dst = where.rank / r["file"]
            if dst.exists():
                keep = where.rank / "_previous" / f"{r['file']}.{r['ours_blob_sha'][:12]}"
                keep.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dst, keep)  # the old file is kept
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            key = str(dst.relative_to(where.data.parent)) if where.data.parent in dst.parents else str(dst)
            files[key] = hashlib.sha256(data).hexdigest()
            staged.append({"file": r["file"], "status": r["status"], "sha256": files[key]})
    if staged:
        files_json.parent.mkdir(parents=True, exist_ok=True)
        files_json.write_text(json.dumps(files, indent=1))
    bundle = refresh_bundle(db, where) if any(done.values()) else None
    (where.sync).mkdir(parents=True, exist_ok=True)
    (where.sync / "state.json").write_text(json.dumps({"source": p["source"], "commit": p["commit"], "at": at, "files": p["listing"]}, indent=1, sort_keys=True))
    served = {e: col.count_documents({"wc.served": True, "wc.exams": e}) for e in ("JEE", "NEET", "BITSAT")}
    line = {"at": at, "source": p["source"], "commit": commit, "new": len(p["new"]), "changed": len(p["changed"]), "removed": len(p["removed"]),
            "unchanged": p["unchanged"], "flagged": len(p["flagged"]), "rank_staged": len(staged),
            "hold_listed": h.get("listed"), **done, "served": served,
            "bundle_sha256": bundle and bundle["sha256"]}
    with open(where.sync / "history.jsonl", "a") as f:
        f.write(json.dumps(line, sort_keys=True) + "\n")
    return {"done": dict(done), "rank_staged": staged, "bundle": bundle, "served": served, "history": line}


def refresh_bundle(db, where: Where) -> dict:
    """content_cards.jsonl.gz + its manifest entry, exactly as content_build.export_bundle writes them."""
    name = "content_cards"
    docs = sorted(({k: v for k, v in d.items() if k != "_id"} for d in db[name].find({})), key=lambda d: str(d["id"]))
    path = where.bundle / f"{name}.jsonl.gz"
    where.bundle.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=9) as f:
        for d in docs:
            f.write(json.dumps(d, sort_keys=True, ensure_ascii=False, default=str) + "\n")
    mpath = where.bundle / "manifest.json"
    manifest = json.loads(mpath.read_text()) if mpath.exists() else {"collections": {}}
    entry = manifest["collections"].setdefault(name, {"key": "id", "file": path.name, "indexes": []})
    marks = [max((d["wc"].get("synced") or {}).get("at") or "", (d["wc"].get("removed") or {}).get("at") or "") for d in docs if d.get("wc")]
    entry.update({"count": len(docs), "sha256": hashlib.sha256(gzip.open(path, "rb").read()).hexdigest(), "sync_mark": max(marks, default="") or None})
    mpath.write_text(json.dumps(manifest, indent=1))
    return {"count": len(docs), "sha256": entry["sha256"]}


def render(p: dict, applied: dict | None = None) -> str:
    """The plain-words report."""
    c = p["commit"]
    out = [f"# Wit Cards sync report — {'APPLY' if applied else 'DRY RUN'} — {p['at']}", "",
           f"- **Source:** {p['source']} · {c['label']}" + (f" · commit `{c['sha']}` ({c['date']})" if c.get("sha") else ""),
           f"- **Card files:** {p['files']['card_files']} listed, {p['files']['read']} read" + (" (deep: every card compared with our database)" if p["deep"] or not p["had_state"] else " (only files whose blob SHA changed)")
           + f", {len(p['files']['gone'])} gone upstream. Requests: {p['calls']}",
           f"- **Cards:** **{len(p['new'])} new · {len(p['changed'])} changed · {p['unchanged']} unchanged · {len(p['removed'])} removed**"
           + f" · {p['secondary_copies']} second-bank copies of kept cards (first seen wins, as in Phase 2)",
           "- **Rank data:** " + (", ".join(f"{r['status']}: {sum(1 for x in p['rank'] if x['status'] == r['status'])}" for r in {x['status']: x for x in p['rank']}.values()) or "no files"),
           f"- **Hold list** (`{HOLD}`): " + (f"{p['hold']['listed']} listed · {len(p['hold']['hold'])} to hold · {len(p['hold']['release'])} to release · {len(p['hold']['unknown'])} unknown"
                                               if p.get("hold") else "not in this source (nothing held or released)"),
           f"- **Flagged (not guessed):** {len(p['flagged'])}", ""]
    if not (p["new"] or p["changed"] or p["removed"] or any(r["status"] != "unchanged" for r in p["rank"]) or (p.get("hold") and (p["hold"]["hold"] or p["hold"]["release"]))):
        out += ["**Nothing new.** Our cards and Rank data match the source.", ""]
    if applied:
        out += ["## Applied", f"- {applied['done']}", f"- Rank staged: {applied['rank_staged'] or 'none'}",
                f"- Bundle: {applied['bundle'] or 'unchanged (no card writes)'}", f"- Served now: {applied['served']}", ""]
    if p["flagged"]:
        out += ["## Flagged", "| What | Card / file | Detail |", "|---|---|---|"]
        out += [f"| {f['what']} | {f.get('id', '')} {f.get('file', '')} | {', '.join(f'{k}: {v}' for k, v in f.items() if k not in ('what', 'id', 'file'))} |" for f in p["flagged"]]
        out.append("")
    for title, rows in (("New cards", p["new"]), ("Changed cards", p["changed"]), ("Removed cards (hidden on apply, never deleted)", p["removed"])):
        if rows:
            out += [f"## {title}", "| Id | File | Exam · subject · chapter | Detail |", "|---|---|---|---|"]
            for r in rows[:500]:
                card = r.get("card", r)
                detail = r.get("chapter_id") or ", ".join(r.get("fields", [])) or ""
                out.append(f"| {r['id']} | {r['file'].split('/')[-1]} | {r.get('exam')} · {card.get('subject')} · {card.get('chapter')} | {detail} |")
            out.append("")
    out += ["## Rank data files", "| File | Status | Source blob SHA | Ours |", "|---|---|---|---|"]
    out += [f"| {r['file']} | {r['status']} | `{(r['blob_sha'] or '')[:12]}` | `{(r['ours_blob_sha'] or '')[:12]}` |" for r in p["rank"]]
    out += ["", "## Per exam → subject → chapter", "| Exam | Subject | Chapter | New | Changed | Unchanged | Removed |", "|---|---|---|---|---|---|---|"]
    for k, v in p["tree"].items():
        e, s, ch = k.split("|", 2)
        out.append(f"| {e} | {s} | {ch} | {v.get('new', 0)} | {v.get('changed', 0)} | {v.get('unchanged', 0)} | {v.get('removed', 0)} |")
    return "\n".join(out) + "\n"


def save_report(p: dict, where: Where, applied=None) -> Path:
    d = where.sync / "reports"
    d.mkdir(parents=True, exist_ok=True)
    stem = p["at"].replace(":", "").replace("+0000", "Z") + ("-apply" if applied else "-dry-run")
    (d / f"{stem}.md").write_text(render(p, applied))
    slim = {k: v for k, v in p.items() if k != "listing"}
    slim["new"] = [{k: v for k, v in n.items() if k != "card"} for n in p["new"]]
    slim["changed"] = [{k: v for k, v in n.items() if k != "card"} for n in p["changed"]]
    (d / f"{stem}.json").write_text(json.dumps({"plan": slim, "applied": applied}, indent=1, default=str))
    return d / f"{stem}.md"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m features.sync.jeelive", description="Read-only card + Rank data sync (Phase 33)")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    ap.add_argument("--source", nargs="+", default=["github"], metavar=("KIND", "PATH"), help="github | zip PATH | dir PATH")
    ap.add_argument("--deep", action="store_true", help="read every card file and compare each card with our database")
    a = ap.parse_args(argv)
    from core.db import DB_NAME, MONGO_URL  # noqa: F401  (backend/.env)
    from pymongo import MongoClient
    db = MongoClient(MONGO_URL)[DB_NAME]
    where = Where()
    try:
        src = open_source(a.source[0], a.source[1] if len(a.source) > 1 else None)
        p = plan(src, db, where, deep=a.deep)
        applied = apply(p, src, db, where) if a.apply else None
    except SyncError as e:
        print(f"sync stopped: {e}", file=sys.stderr)
        return 2
    path = save_report(p, where, applied)
    print(f"{len(p['new'])} new · {len(p['changed'])} changed · {p['unchanged']} unchanged · {len(p['removed'])} removed · "
          f"{len(p['flagged'])} flagged · rank {Counter(r['status'] for r in p['rank'])} · requests {p['calls']}\nreport: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
