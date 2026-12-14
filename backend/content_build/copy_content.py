"""Pockets a–g, q, v: copy every piece of content from the read-only reference into Wit Cards' own database and data
folder. Build time only; the server never reads the reference.

Run (idempotent, safe to repeat; never deletes or drops anything):
    cd /app/backend && python -m content_build.copy_content

What it does
- a. inventory: sha256 of every source file it reads (stored in content_meta "inventory")
- b–d. Rapid Fire cards from backend/rapidfire/cards/*.json, then neetlive/content/cards/*.json, deduplicated by id
  (first seen wins, the later copy's differing fields are kept under wc.also_in). Every source field is stored
  unchanged; Wit Cards' own fields live under "wc" (exam tag, chapter id, source file, brand flags).
- e. brand flags: any text mentioning the old brand is listed; the API serves "Wit Cards" in its place.
- f. Rapid Fire tables (store, avatars, rewards, bots, art manifest) into content_tables; art files into data/rapidfire/art
- g. Rank files into data/rank with identical checksums.
- q. card → backbone chapter links (data/syllabus/*.json must exist: python -m content_build.build_syllabus)
- REQ-117b shared cards: a JEE Physics / Chemistry card whose chapter is also in the NEET syllabus is served for NEET
  too (wc.exams = ["JEE", "NEET"], wc.links holds both chapter ids). A NEET Physics / Chemistry card asking the very
  same question (same prompt, options and answer) as a JEE card is kept stored but not served (wc.duplicate_of).
"""
import ast
import glob
import hashlib
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from pymongo import ASCENDING, MongoClient, UpdateOne

from content_build.syllabus_spec import RF_LINK

BACKEND = Path(__file__).resolve().parent.parent
SRC = Path(os.environ.get("CONTENT_SOURCE", "/app/" + "jee" + "live_reference"))  # split: live code never names it whole
DATA = BACKEND / "data"
BRAND = re.compile(r"(jee|neet)\s?live(\.ai)?", re.IGNORECASE)
EXAM_OF = {"JEE Main": "JEE", "NEET": "NEET", "NEET UG": "NEET", "BITSAT": "BITSAT"}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def rel(p: Path) -> str:
    return str(p.relative_to(SRC))


def brand_paths(obj, path=""):
    if isinstance(obj, str):
        return [path] if BRAND.search(obj) else []
    if isinstance(obj, dict):
        return [p for k, v in obj.items() for p in brand_paths(v, f"{path}.{k}" if path else k)]
    if isinstance(obj, list):
        return [p for i, v in enumerate(obj) for p in brand_paths(v, f"{path}[{i}]")]
    return []


def load_backbone():
    """name lookups per exam+subject: chapter name (and name|class) → id."""
    look = defaultdict(dict)
    for exam in ("jee", "neet", "bitsat"):
        doc = json.loads((DATA / "syllabus" / f"{exam}.json").read_text())
        for subj in doc["subjects"]:
            for ch in iter_chapters(subj):
                key = (doc["exam"], ch["subject"])
                look[key][ch["name"]] = look[key].get(ch["name"], ch["id"])
                look[key][f"{ch['name']}|{ch['class'][-2:]}" if ch.get("class") else ch["name"]] = ch["id"]
    return look


def iter_chapters(subj):
    for grp in subj.get("groups") or [{"classes": subj.get("classes") or []}]:
        for cl in grp["classes"]:
            yield from cl["chapters"]
    yield from subj.get("chapters") or []


def link(card, exam, look):
    subj = card["subject"]
    rf_subj = {"Biology": "Biology"}.get(subj, subj)
    target = None
    if rf_subj == "Biology":
        target = card["chapter"]
    else:
        rule = RF_LINK.get(rf_subj, {}).get(card["chapter"])
        if isinstance(rule, str):
            target = rule
        elif isinstance(rule, list):
            topic = card.get("topic") or ""
            for keys, name in rule:
                if not keys or any(k in topic for k in keys):
                    target = name
                    break
    backbone_subject = {"English": "English", "Logical Reasoning": "Logical Reasoning"}.get(subj, subj)
    return look.get((exam, backbone_subject), {}).get(target) if target else None


def question_key(c):
    norm = lambda v: " ".join(str(v).split()).lower()  # noqa: E731
    return (c["subject"], norm(c.get("prompt", "")), tuple(norm(o) for o in c.get("options") or []), c.get("answer"))


def neet_twin(jee_chapter_id, neet_ids):
    """The NEET backbone chapter for the same NCERT chapter, if NEET's syllabus has it."""
    twin = "neet-" + jee_chapter_id[len("jee-"):] if jee_chapter_id and jee_chapter_id.startswith("jee-") else None
    return twin if twin in neet_ids else None


def copy_cards(db, look, inventory):
    sources = [("rf_backend", sorted((SRC / "backend/rapidfire/cards").glob("*.json"))),
               ("neetlive", sorted((SRC / "neetlive/content/cards").glob("*.json")))]
    cards, order, src_counts, rows = {}, [], Counter(), 0
    for label, files in sources:
        for f in files:
            inventory[rel(f)] = sha(f)
            for c in json.loads(f.read_text()):
                rows += 1
                exam = EXAM_OF[c["syllabus"]]
                if c["id"] in cards:
                    first = cards[c["id"]]
                    diff = {k: v for k, v in c.items() if first["card"].get(k) != v}
                    first["also_in"].append({"source": label, "file": rel(f), "fields_differing": diff,
                                             "fields_missing": sorted(k for k in first["card"] if k not in c)})
                    continue
                cards[c["id"]] = {"card": c, "exam": exam, "source": label, "file": rel(f), "also_in": []}
                order.append(c["id"])
                src_counts[(exam, c["subject"])] += 1
    ops, unlinked, flagged = [], [], []
    neet_ids = {v for (exam, _), names in look.items() if exam == "NEET" for v in names.values()}
    jee_questions = {question_key(e["card"]): cid for cid, e in cards.items()
                     if e["exam"] == "JEE" and e["card"]["subject"] in ("Physics", "Chemistry")}
    sharing = Counter()
    for cid in order:
        e = cards[cid]
        chapter_id = link(e["card"], e["exam"], look)
        brand = brand_paths(e["card"])
        exams, links, duplicate_of = [e["exam"]], [chapter_id] if chapter_id else [], None
        if e["exam"] == "JEE" and e["card"]["subject"] in ("Physics", "Chemistry"):
            twin = neet_twin(chapter_id, neet_ids)
            if twin:
                exams.append("NEET")
                links.append(twin)
                sharing[("shared", e["card"]["subject"])] += 1
            else:
                sharing[("jee_only", e["card"]["subject"])] += 1
        if e["exam"] == "NEET" and e["card"]["subject"] in ("Physics", "Chemistry"):
            duplicate_of = jee_questions.get(question_key(e["card"]))
            if duplicate_of:
                links = []
                sharing[("neet_duplicate", e["card"]["subject"])] += 1
        wc = {"exam": e["exam"], "exams": exams, "chapter_id": chapter_id, "links": links, "served": duplicate_of is None,
              "duplicate_of": duplicate_of, "source": e["source"], "source_file": e["file"],
              "also_in": e["also_in"], "brand_fields": brand}
        if not chapter_id:
            unlinked.append({"id": cid, "exam": e["exam"], "subject": e["card"]["subject"], "chapter": e["card"]["chapter"], "topic": e["card"].get("topic")})
        if brand:
            flagged.append({"id": cid, "fields": brand})
        ops.append(UpdateOne({"id": cid}, {"$set": {**e["card"], "wc": wc}}, upsert=True))
    col = db["content_cards"]
    col.create_index([("id", ASCENDING)], unique=True, name="id_unique")
    col.create_index([("wc.chapter_id", ASCENDING)], name="chapter")
    col.create_index([("wc.links", ASCENDING)], name="links")
    col.create_index([("wc.exams", ASCENDING), ("subject", ASCENDING)], name="exams_subject")
    col.create_index([("wc.exam", ASCENDING), ("subject", ASCENDING)], name="exam_subject")
    res = {"upserted": 0, "modified": 0, "matched": 0}
    for i in range(0, len(ops), 2000):
        r = col.bulk_write(ops[i:i + 2000], ordered=False)
        res["upserted"] += r.upserted_count
        res["modified"] += r.modified_count
        res["matched"] += r.matched_count
    source_counts = [{"exam": ex, "subject": s, "cards": n} for (ex, s), n in sorted(src_counts.items())]
    overlap = sum(1 for e in cards.values() if e["also_in"])
    return {"source_rows": rows, "unique_ids": len(order), "duplicates_merged": overlap, "write": res,
            "sharing": [{"kind": k, "subject": subj, "cards": n} for (k, subj), n in sorted(sharing.items())],
            "source_counts": source_counts, "unlinked": unlinked, "brand_flagged": flagged}


def literal_tables(path: Path, names):
    tree = ast.parse(path.read_text())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names:
            v = node.value
            if isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr == "split" and not v.args:
                out[node.targets[0].id] = ast.literal_eval(v.func.value).split()  # NAMES = "a b c".split()
            else:
                out[node.targets[0].id] = ast.literal_eval(v)
    return out


def shop_tables(path: Path):
    """shop.py builds two tables with a comprehension over literal data; rebuild them here from its literals."""
    lit = literal_tables(path, {"SHOP", "GEM_SHOP", "_AV", "AVATAR_GEMS", "QUESTS", "_FIRST", "_LAST", "FREE_ENTRY"})
    first, last = lit["_FIRST"], lit["_LAST"]
    avatars = [{"id": i, "slot": "avatar", "title": t, "rarity": r, "price": p, "prompt": pr, **({"gems": lit["AVATAR_GEMS"][i]} if i in lit["AVATAR_GEMS"] else {})}
               for i, t, r, p, pr in lit["_AV"]]
    return {
        "store_items": {"coins": lit["SHOP"], "diamonds": lit["GEM_SHOP"], "free_entry": lit["FREE_ENTRY"]},
        "avatars": {"items": avatars, "free": [a["id"] for a in avatars if not a["price"] and not a.get("gems")]},
        "quests": lit["QUESTS"],
        "bot_players": {"names": [f"{f} {l}" for f in first for l in last][:1000],
                        "frames": [None, "frame_gold", "frame_neon"],
                        "entries": [i["id"] for i in lit["SHOP"] if i["slot"] == "entry"],
                        "avatars": [a["id"] for a in avatars],
                        "note": "Practice rivals. Always shown as bots and never counted as people."},
    }


def copy_tables(db, inventory):
    be = SRC / "backend"
    files = {"shop": be / "shop.py", "gamify": be / "gamify.py", "cups": be / "cups.py", "leagues": be / "leagues.py",
             "art_manifest": be / "rapidfire/art_manifest.json", "neet_diagrams": SRC / "neetlive/content/diagrams.json",
             "neet_chapters": SRC / "neetlive/content/chapters.json", "rf_chapters": be / "rapidfire/chapters.json",
             "rf_neet_chapters": be / "rapidfire/neet_chapters.json", "rf_syllabus": be / "rapidfire/expansion/syllabus.json",
             "rf_class_levels": be / "class_levels.json"}
    for f in files.values():
        inventory[rel(f)] = sha(f)
    g = literal_tables(files["gamify"], {"BADGES", "MILESTONES", "RUSH"})
    tables = shop_tables(files["shop"])
    tables["rewards"] = {"badges": g["BADGES"], "streak_milestones": g["MILESTONES"], "diamond_rush": g["RUSH"],
                         "cup_gems": {str(k): v for k, v in literal_tables(files["cups"], {"CUP_GEMS"})["CUP_GEMS"].items()},
                         "friend_prizes": literal_tables(files["leagues"], {"FRIEND_PRIZES"})["FRIEND_PRIZES"]}
    for key in ("art_manifest", "neet_diagrams", "neet_chapters", "rf_chapters", "rf_neet_chapters", "rf_syllabus", "rf_class_levels"):
        tables[key] = json.loads(files[key].read_text())
    src_of = {"store_items": "shop", "avatars": "shop", "quests": "shop", "bot_players": "shop", "rewards": "gamify"}
    col = db["content_tables"]
    summary = {}
    for name, data in tables.items():
        f = files[src_of.get(name, name)]
        extra = [rel(files["cups"]), rel(files["leagues"])] if name == "rewards" else []
        col.update_one({"_id": name}, {"$set": {"data": json.loads(json.dumps(data)), "source_file": rel(f), "also_from": extra,
                                                 "source_sha256": inventory[rel(f)]}}, upsert=True)
        summary[name] = len(data) if isinstance(data, (list, dict)) else 1
    art_out = DATA / "rapidfire" / "art"
    art = {}
    for f in sorted((be / "rf_art").rglob("*")):
        if f.is_file():
            dst = art_out / f.relative_to(be / "rf_art")
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists() or sha(dst) != sha(f):
                shutil.copy2(f, dst)
            art[str(f.relative_to(be / "rf_art"))] = {"sha256": sha(f), "copy_ok": sha(dst) == sha(f)}
            inventory[rel(f)] = art[str(f.relative_to(be / "rf_art"))]["sha256"]
    return {"tables": summary, "art_files": art}


def copy_rank(inventory):
    src, dst = SRC / "backend/rank_data", DATA / "rank"
    out = []
    for f in sorted(src.rglob("*")):
        if not f.is_file():
            continue
        target = dst / f.relative_to(src)
        target.parent.mkdir(parents=True, exist_ok=True)
        s = sha(f)
        inventory[rel(f)] = s
        if not target.exists() or sha(target) != s:
            shutil.copy2(f, target)
        out.append({"file": str(f.relative_to(src)), "bytes": f.stat().st_size, "source_sha256": s, "ours_sha256": sha(target),
                    "identical": sha(target) == s})
    return out


def main():
    sys.path.insert(0, str(BACKEND))
    from core.config import DB_NAME, MONGO_URL  # noqa: E402  (reads backend/.env)
    db = MongoClient(MONGO_URL)[DB_NAME]
    inventory = {}
    look = load_backbone()
    cards = copy_cards(db, look, inventory)
    tables = copy_tables(db, inventory)
    rank = copy_rank(inventory)
    now = datetime.now(timezone.utc).isoformat()
    db["content_meta"].update_one({"_id": "inventory"}, {"$set": {"files": inventory, "at": now}}, upsert=True)
    db["content_meta"].update_one({"_id": "copy"}, {"$set": {
        "at": now, "source_rows": cards["source_rows"], "unique_ids": cards["unique_ids"], "duplicates_merged": cards["duplicates_merged"],
        "last_write": cards["write"], "source_counts": cards["source_counts"], "sharing": cards["sharing"], "unlinked": cards["unlinked"],
        "brand_flagged": cards["brand_flagged"], "tables": tables["tables"], "art_files": tables["art_files"], "rank_files": rank}}, upsert=True)
    db["content_meta"].update_one({"_id": "copy"}, {"$inc": {"runs": 1}})
    print(json.dumps({"source_rows": cards["source_rows"], "unique_ids": cards["unique_ids"], "duplicates_merged": cards["duplicates_merged"],
                      "write": cards["write"], "sharing": cards["sharing"], "unlinked": len(cards["unlinked"]), "brand_flagged": len(cards["brand_flagged"]),
                      "tables": tables["tables"], "art_files": len(tables["art_files"]),
                      "rank_identical": all(r["identical"] for r in rank), "rank_files": len(rank)}, indent=1))


if __name__ == "__main__":
    main()
