"""Phase 91 (REQ-9108, REQ-9123): Match schema-v1 storage. Own collections only (match_*), indexes, the ID-owner registry, the
chapter catalog row and the content hash that pins a pack / a session to exact content. Sync pymongo (importer, CLI, tests);
the API reads the same collections through motor."""
import hashlib
import json
import os
from datetime import datetime, timezone

from pymongo import ASCENDING, MongoClient

SETS, CHAPTERS, SESSIONS, IMPORTS, MIGRATIONS, PACKS = "match_v1_sets", "match_v1_chapters", "match_sessions", "match_import_log", "match_migrations", "match_v1_packs"
# ID ownership by prefix (REQ-9109): only the owning pipeline may write ids with its prefix.
OWNERS = {"mf": "content factory v1 (phase 92, match-jee-phy)", "md": "card-derived sets (match-pilot / pilot2)", "m3": "advanced card-derived sets (match-pilot3)", "mq": "Rapid Fire question <-> answer pairs"}
SYLLABUS = "/app/backend/data/syllabus"
ENGINE_KEYS = ("set_id", "kind", "anchor", "fact_pool", "level", "lookalike_key", "trap_key", "learned_line")


def sync_db(name: str | None = None):
    return MongoClient(os.environ["MONGO_URL"])[name or os.environ["DB_NAME"]]


def ensure_indexes(db) -> None:
    db[SETS].create_index("set_id", unique=True)
    db[SETS].create_index([("chapter_id", ASCENDING), ("status", ASCENDING), ("level", ASCENDING), ("set_id", ASCENDING)])
    db[CHAPTERS].create_index("chapter_id", unique=True)
    db[SESSIONS].create_index("session_id", unique=True)
    db[SESSIONS].create_index([("player_id", ASCENDING), ("created_at", ASCENDING)])
    db[IMPORTS].create_index("at")
    db[PACKS].create_index("content_hash", unique=True)


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def engine_view(x: dict) -> dict:
    """The fields the engine reads (both engines consume exactly this), in a stable form. Phase 139: a NEET-plus set also carries
    beyond_ncert {source} (display only, the engine ignores it); absent on every other set, so their packs and hashes are unchanged."""
    v = {k: x.get(k) for k in ENGINE_KEYS}
    if x.get("beyond_ncert"):
        v["beyond_ncert"] = {"source": x["beyond_ncert"]["source"]}
    return v


def content_hash(sets: list) -> str:
    body = json.dumps(sorted((engine_view(x) for x in sets), key=lambda x: x["set_id"]), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(body.encode("utf-8")).hexdigest()


_SYL: dict = {}


def syllabus_chapters() -> dict:
    # Phase 102 part 2 (P3): parsed once per change of the syllabus files (it re-read and re-parsed every file on every
    # catalog request). Keyed by the files' names, sizes and mtimes, so an edited file is read again.
    sig = tuple((f, st.st_size, st.st_mtime_ns) for f in sorted(os.listdir(SYLLABUS)) for st in [os.stat(f"{SYLLABUS}/{f}")])
    if _SYL.get("sig") != sig:
        _SYL.update(sig=sig, out=_syllabus_chapters())
    return {k: dict(v) for k, v in _SYL["out"].items()}  # a fresh copy per call (each value is a flat dict), as before


def _syllabus_chapters() -> dict:
    out = {}
    for f in sorted(os.listdir(SYLLABUS)):
        d = json.load(open(f"{SYLLABUS}/{f}"))
        subs = [g for sub in d["subjects"] for g in (sub.get("groups") or [sub])]  # NEET Biology: Botany / Zoology groups
        for sub in subs:
            for cl in sub.get("classes") or [{"name": None, "chapters": sub.get("chapters") or []}]:  # bitsat: no class level
                for ch in cl.get("chapters") or []:
                    if not isinstance(ch, dict) or ch.get("id") in out:
                        continue
                    out[ch["id"]] = {"exam": d["exam"], "subject": sub["name"], "class": cl["name"], "title": ch["name"], "order": ch.get("order", 0)}
    return out


def refresh_chapter(db, chapter_id: str) -> dict:
    """Recompute a chapter's catalog row from its published sets: count, content_ceiling, content_hash."""
    from features.match.engine.core import content_ceiling
    sets = list(db[SETS].find({"chapter_id": chapter_id, "status": "published"}, {"_id": 0}))
    meta = syllabus_chapters().get(chapter_id, {})
    row = {"chapter_id": chapter_id, "exam": meta.get("exam"), "subject": meta.get("subject"), "class": meta.get("class"), "title": meta.get("title", chapter_id),
           "order": meta.get("order", 0), "set_count": len(sets), "question_sets": sum(1 for x in sets if x["kind"] == "question"),
           "content_ceiling": content_ceiling(sets) if sets else None, "content_hash": content_hash(sets), "updated_at": now()}
    db[CHAPTERS].replace_one({"chapter_id": chapter_id}, row, upsert=True)
    if not db[PACKS].find_one({"content_hash": row["content_hash"]}, {"_id": 1}):  # immutable snapshot: sessions replay against it
        db[PACKS].insert_one({"content_hash": row["content_hash"], "chapter_id": chapter_id, "created_at": row["updated_at"],
                              "sets": sorted(sets, key=lambda x: x["set_id"])})
    return row
