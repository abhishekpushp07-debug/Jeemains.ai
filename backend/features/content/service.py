"""Pockets r–u: the content service. Reads the backbone from data/syllabus/*.json (built once, checked in) and card
counts from Mongo (`content_cards`), keeps ready-made JSON bytes and their ETag in memory, so answers are fast."""
import hashlib
import json
import re
import time
from pathlib import Path
from typing import Optional

from core.db import get_db

DATA = Path(__file__).resolve().parents[2] / "data"
COUNTS_SECONDS = 60
BRAND = re.compile(r"(jee|neet)\s?live(\.ai)?", re.IGNORECASE)

_backbone: dict = {}
_counts: dict = {"at": 0.0, "value": None}
_built: dict = {}


def scrub(obj):
    """REQ-118: every old-brand word in served text becomes "Wit Cards". The stored copy stays unchanged."""
    if isinstance(obj, str):
        return BRAND.sub("Wit Cards", obj)
    if isinstance(obj, dict):
        return {k: scrub(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [scrub(v) for v in obj]
    return obj


def backbone(exam: str) -> dict:
    if exam not in _backbone:
        _backbone[exam] = json.loads((DATA / "syllabus" / f"{exam.lower()}.json").read_text())
    return _backbone[exam]


def chapters_of(doc: dict):
    for subj in doc["subjects"]:
        for grp in subj.get("groups") or [{"classes": subj.get("classes") or []}]:
            for cl in grp["classes"]:
                yield from cl["chapters"]


def chapter_index() -> dict:
    if "index" not in _backbone:
        _backbone["index"] = {ch["id"]: ch for exam in ("JEE", "NEET", "BITSAT") for ch in chapters_of(backbone(exam))}
    return _backbone["index"]


async def card_counts() -> dict:
    now = time.monotonic()
    if _counts["value"] is not None and now - _counts["at"] < COUNTS_SECONDS:
        return _counts["value"]
    try:
        # served cards per backbone chapter; a shared JEE card counts in both its JEE and its NEET chapter (REQ-117b)
        rows = await get_db()["content_cards"].aggregate([
            {"$match": {"wc.served": True}}, {"$project": {"_id": 0, "l": "$wc.links"}}, {"$unwind": "$l"},
            {"$group": {"_id": "$l", "n": {"$sum": 1}}}]).to_list(None)
        value = {r["_id"]: r["n"] for r in rows if r["_id"]}
        _counts.update(at=now, value=value)
    except Exception:
        value = _counts["value"] or {}
        _counts.update(at=now - COUNTS_SECONDS + 5, value=value)  # try Mongo again in 5 s
    return value


def _pack(payload: dict) -> tuple[bytes, str]:
    body = json.dumps(scrub(payload), ensure_ascii=False, separators=(",", ":")).encode()
    return body, 'W/"' + hashlib.sha256(body).hexdigest()[:32] + '"'


async def syllabus(exam: str) -> tuple[bytes, str]:
    counts = await card_counts()
    key = ("syllabus", exam, hash(frozenset(counts.items())))
    if key not in _built:
        doc = backbone(exam)

        def with_counts(cl):
            return {"name": cl["name"], "chapters": [{**ch, "card_count": counts.get(ch["id"], 0)} for ch in cl["chapters"]]}

        subjects = []
        for s in doc["subjects"]:
            if s.get("groups"):
                subjects.append({"name": s["name"], "groups": [{"name": g["name"], "classes": [with_counts(c) for c in g["classes"]]} for g in s["groups"]]})
            else:
                subjects.append({"name": s["name"], "classes": [with_counts(c) for c in s["classes"]]})
        chs = list(chapters_of(doc))
        payload = {"exam": exam, "version": doc["version"], "source": doc["source"], "subjects": subjects,
                   "chapter_count": len(chs), "card_count": sum(counts.get(c["id"], 0) for c in chs)}
        _built[key] = _pack(payload)
    return _built[key]


async def chapter(chapter_id: str) -> Optional[tuple[bytes, str]]:
    ch = chapter_index().get(chapter_id)
    if not ch or ch["exam"] == "BITSAT":
        return None
    counts = await card_counts()
    payload = {"id": ch["id"], "name": ch["name"], "exam": ch["exam"], "subject": ch["subject"], "group": ch.get("group"),
               "class_name": ch.get("class"), "order": ch["order"], "ncert": ch.get("ncert"), "source": ch["source"],
               "subtopics": ch["subtopics"], "card_count": counts.get(ch["id"], 0)}
    return _pack(payload)


async def report() -> tuple[bytes, str]:
    db = get_db()
    meta = await db["content_meta"].find_one({"_id": "copy"}) or {}
    col = db["content_cards"]
    # iteration 93: the copy is the reference bank only; Witcircle's own questions (expansion candidates + card factory,
    # provenance "Witcircle ...") are counted on their own
    stored = await col.aggregate([{"$match": {"provenance": {"$not": {"$regex": "^Witcircle"}}}},
                                  {"$group": {"_id": {"exam": "$wc.exam", "subject": "$subject"}, "n": {"$sum": 1}}}]).to_list(None)
    factory = await col.count_documents({"provenance": {"$regex": "^Witcircle"}})
    served = await col.aggregate([
        {"$match": {"wc.served": True}}, {"$project": {"_id": 0, "subject": 1, "origin": "$wc.exam", "l": "$wc.links"}}, {"$unwind": "$l"},
        {"$group": {"_id": {"chapter_id": "$l", "subject": "$subject", "origin": "$origin"}, "n": {"$sum": 1}}}]).to_list(None)
    idx = chapter_index()

    # 1. the copy: what we store against what the source has (every card, unchanged)
    source = {(s["exam"], s["subject"]): s["cards"] for s in meta.get("source_counts", [])}
    ours = {(r["_id"]["exam"], r["_id"]["subject"]): r["n"] for r in stored}
    copy_rows = [{"exam": e, "subject": subj, "source": source.get((e, subj), 0), "ours": ours.get((e, subj), 0),
                  "equal": source.get((e, subj), 0) == ours.get((e, subj), 0)} for e, subj in sorted(set(source) | set(ours))]
    total = sum(ours.values())

    # 2. what each exam serves: own cards + shared JEE cards, per subject, class and chapter
    by_chapter, serve = {}, {}
    for r in served:
        k = r["_id"]
        ch = idx.get(k["chapter_id"])
        if not ch:
            continue
        exam = ch["exam"]
        kind = "own" if k["origin"] == exam else "shared"
        row = by_chapter.setdefault(ch["id"], {"exam": exam, "subject": ch["subject"], "group": ch.get("group"), "class": ch.get("class"),
                                               "chapter_id": ch["id"], "chapter": ch["name"], "own": 0, "shared": 0})
        row[kind] += r["n"]
        srow = serve.setdefault((exam, ch["subject"]), {"exam": exam, "subject": ch["subject"], "own": 0, "shared": 0})
        srow[kind] += r["n"]
    chapters = sorted(by_chapter.values(), key=lambda x: (x["exam"], x["subject"], idx[x["chapter_id"]]["order"]))
    for row in chapters:
        row["total"] = row["own"] + row["shared"]
    by_class = {}
    for row in chapters:
        c = by_class.setdefault((row["exam"], row["subject"], row["group"], row["class"]),
                                {"exam": row["exam"], "subject": row["subject"], "group": row["group"], "class": row["class"], "own": 0, "shared": 0})
        c["own"] += row["own"]
        c["shared"] += row["shared"]
    serving = sorted(serve.values(), key=lambda x: (x["exam"], x["subject"]))
    for row in list(by_class.values()) + serving:
        row["total"] = row["own"] + row["shared"]
    exam_totals = {}
    for row in serving:
        t = exam_totals.setdefault(row["exam"], {"exam": row["exam"], "own": 0, "shared": 0})
        t["own"] += row["own"]
        t["shared"] += row["shared"]
    for t in exam_totals.values():
        t["total"] = t["own"] + t["shared"]
    not_served = await col.count_documents({"wc.served": False})
    unlinked = meta.get("unlinked", [])
    payload = {
        "copied_at": meta.get("at"), "copy_runs": meta.get("runs", 0),
        "copy": {"ours": total, "source_unique_ids": meta.get("unique_ids"), "source_rows": meta.get("source_rows"),
                 "same_id_in_both_banks": meta.get("duplicates_merged"), "complete": total == meta.get("unique_ids"), "by_subject": copy_rows, "witcircle_cards": factory},
        "serving": {"note": "own = the exam's own cards; shared = JEE Physics / Chemistry cards whose chapter is in the NEET syllabus (REQ-117b). "
                            "NEET cards asking the same question as a JEE card are stored but not served (kept once).",
                    "by_exam": sorted(exam_totals.values(), key=lambda x: x["exam"]), "by_subject": serving,
                    "by_class": sorted(by_class.values(), key=lambda x: (x["exam"], x["subject"], str(x["group"]), str(x["class"]))),
                    "by_chapter": chapters, "stored_not_served_duplicates": not_served, "sharing": meta.get("sharing", [])},
        "linkage": {"linked": total - len(unlinked), "unlinked": len(unlinked), "linked_pct": round(100 * (total - len(unlinked)) / total, 3) if total else 0},
        "unlinked": unlinked,
        "brand_flagged": {"count": len(meta.get("brand_flagged", [])), "served_as": "Wit Cards", "items": meta.get("brand_flagged", [])},
        "rank_files": meta.get("rank_files", []),
        "rapid_fire_tables": meta.get("tables", {}),
        "rapid_fire_art_files": len(meta.get("art_files", {})),
    }
    return _pack(payload)
