"""Phase 91 (REQ-9108..9110): the gated Match importer, countgate and the schema v0 -> v1 migration. $0 - no model calls.
    python -m features.match.importer migrate            v0 (match_sets, status pilot) -> v1 (match_v1_sets), with a report
    python -m features.match.importer import FILE OWNER [--replace] [--reason "..."]
A set enters only if it passes every gate; a rejected set is logged with its reasons and the good sets still import. A batch
that would cut a chapter's published set count by more than 20 % without a reason writes nothing and raises a countgate alert."""
import json
import os
import sys
import uuid

import jsonschema

from features.match import lint, tilefit
from features.match.store import CHAPTERS, IMPORTS, MIGRATIONS, OWNERS, SETS, ensure_indexes, now, refresh_chapter, sync_db

SCHEMA = json.load(open(os.path.join(os.path.dirname(__file__), "set_schema_v1.json")))
_VALIDATOR = jsonschema.Draft202012Validator(SCHEMA)
DROP = 0.20


class CountgateAlert(Exception):
    pass


def _suffix(i: str) -> str:
    return i.split("-", 1)[1] if "-" in i else ""


def gate(x: dict, owner: str, db, chapter_anchors: dict) -> list:
    """Every gate's verdict for one set; [] = pass. chapter_anchors: akey -> set_id already claimed in the chapter."""
    bad = [f"schema: {e.message[:120]} at {'/'.join(str(p) for p in e.absolute_path)}" for e in _VALIDATOR.iter_errors(x)][:3]
    if bad:
        return bad  # the later gates read fields the schema guarantees
    sid, facts = x["set_id"], x["fact_pool"]
    pre = sid.split("-", 1)[0]
    if pre not in OWNERS or (owner != "*" and pre != owner) or x["owner"] != pre:
        bad.append(f"id_ownership: {sid} is not owned by {owner}")
    if any(not f["fact_id"].startswith(tuple(f"{p}-" for p in OWNERS)) or _suffix(f["fact_id"]).split(".")[0] != _suffix(sid) for f in facts):
        bad.append("id_ownership: a fact id does not belong to its set")
    if not tilefit.fits(x["anchor"]["text"]) or any(not tilefit.fits(f["text"]) for f in facts):
        bad.append("tile_fit: a tile does not fit 4 lines at 12 px on 5x5")
    fl = lint.anchor_flags(x["anchor"]["text"]) + [g for f in facts for g in lint.fact_flags(f["text"])
                                                   if not (g == "label_tile" and x["kind"] == "question")]  # a one-word answer is a legal Q<->A tile (W1)
    if x["kind"] == "question" and not lint.QBLANK(x["anchor"]["text"]):
        fl.append("question_blank")  # root 21 Dec: a question anchor shows "__" or ends with "?"
    if fl:
        bad.append(f"lint: {sorted(set(fl))}")
    if any(not (f.get("verify") or {}).get("ok") for f in facts):
        bad.append("verified_only: an unverified fact")
    cards = x.get("source_card_ids") or []
    if cards:
        live = {c["id"] for c in db["witcards"].find({"id": {"$in": cards}, "hidden": {"$ne": True}}, {"_id": 0, "id": 1})}
        if set(cards) - live:
            bad.append(f"live_source: dead card ids {sorted(set(cards) - live)[:3]}")
    qs = x.get("source_question_ids") or []
    if qs:
        live = {q["id"] for q in db["content_cards"].find({"id": {"$in": qs}, "wc.served": True, "verified": 1}, {"_id": 0, "id": 1})}
        if set(qs) - live:
            bad.append(f"live_source: dead question ids {sorted(set(qs) - live)[:3]}")
    k = lint.akey(x["anchor"]["text"])
    if chapter_anchors.get(k, sid) != sid:
        bad.append(f"dedup: anchor duplicates {chapter_anchors[k]}")
    fk = [lint.akey(f["text"]) for f in facts]  # full text: "n = 0: Diamagnetic" and "N₂: Diamagnetic" are two facts
    if len(set(fk)) != len(fk):
        bad.append("dedup: two facts in the set say the same thing")
    return bad


def import_batch(sets: list, owner: str, db=None, replace: bool = False, reason: str | None = None, batch_id: str | None = None, log: bool = True) -> dict:
    """Gate every set; then countgate per chapter; then write. Returns the report (also logged to match_import_log)."""
    db = db if db is not None else sync_db()
    ensure_indexes(db)
    batch_id = batch_id or f"b-{uuid.uuid4().hex[:12]}"
    by_ch: dict = {}
    for x in sets:
        by_ch.setdefault(x.get("chapter_id"), []).append(x)
    good, rejected = [], []
    for ch, xs in by_ch.items():
        live = list(db[SETS].find({"chapter_id": ch, "status": "published"}, {"_id": 0, "set_id": 1, "anchor.text": 1}))
        batch_ids = {x.get("set_id") for x in xs}
        claimed = {lint.akey(y["anchor"]["text"]): y["set_id"] for y in live if not replace or y["set_id"] in batch_ids}
        for x in xs:
            why = gate(x, owner, db, claimed)
            if why:
                rejected.append({"set_id": x.get("set_id"), "chapter_id": ch, "reasons": why})
            else:
                claimed[lint.akey(x["anchor"]["text"])] = x["set_id"]
                good.append(x)
    alerts = []
    for ch in by_ch:
        before = db[SETS].count_documents({"chapter_id": ch, "status": "published"})
        ids = {x["set_id"] for x in good if x["chapter_id"] == ch}
        existing = set(db[SETS].distinct("set_id", {"chapter_id": ch, "status": "published"}))
        after = len(ids) if replace else len(existing | ids)  # upsert never removes; replace keeps only the batch
        if before and after < before * (1 - DROP) and not reason:
            alerts.append({"chapter_id": ch, "before": before, "after": after})
    rep = {"batch_id": batch_id, "at": now(), "owner": owner, "replace": replace, "reason": reason, "received": len(sets),
           "imported": 0 if alerts else len(good), "rejected": rejected, "countgate_alerts": alerts}
    if alerts:
        rep["status"] = "stopped_countgate"
        if log:
            db[IMPORTS].insert_one(dict(rep, kind="countgate_alert"))
        raise CountgateAlert(json.dumps(rep, ensure_ascii=False))
    for x in good:
        db[SETS].replace_one({"set_id": x["set_id"]}, dict(x, imported_at=rep["at"], batch_id=batch_id), upsert=True)
    if replace:
        for ch in by_ch:
            ids = [x["set_id"] for x in good if x["chapter_id"] == ch]
            db[SETS].update_many({"chapter_id": ch, "status": "published", "set_id": {"$nin": ids}}, {"$set": {"status": "retired", "retired_by": batch_id, "retire_reason": reason}})
    rep["chapters"] = [{k: v for k, v in refresh_chapter(db, ch).items() if k in ("chapter_id", "set_count", "content_ceiling", "content_hash")} for ch in by_ch if ch]
    rep["status"] = "ok"
    if log:
        db[IMPORTS].insert_one(dict(rep, kind="import"))
    return rep


def to_v1(x: dict) -> dict:
    """One v0 pilot set as schema v1 (ids unchanged, so W1 logs and goldens keep their meaning)."""
    from features.match.router import learned_line
    pre = x["set_id"].split("-", 1)[0]
    by = "rapid-fire-served" if pre == "mq" else "pilot-verifier-q1q2q3"
    out = {k: x[k] for k in ("set_id", "chapter_id", "subject", "exams", "kind", "anchor", "level", "level_reason", "fact_pool", "lookalike_key",
                             "source_card_ids", "source_quotes", "beyond_ncert") if k in x}  # beyond_ncert: P139 NEET-plus tag
    out["anchor"] = {k: v for k, v in x["anchor"].items() if k in ("text", "level", "why", "peek")}
    out["anchor"]["text"] = lint.notation(out["anchor"]["text"])[0]  # W3 $0 notation repair (ΔₐHᶿ -> ΔₐH°); quotes stay verbatim
    out["fact_pool"] = [dict({k: v for k, v in f.items() if k in ("fact_id", "text", "peek", "level", "level_reason", "type", "trap", "source_quote")},
                             verify={"ok": True, "by": by}) for f in x["fact_pool"]]
    for f in out["fact_pool"]:
        f["text"] = lint.notation(f["text"])[0]
    out.update(trap_key=x.get("trap_key"), learned_line=learned_line(x), version=1, status="published", owner=pre,
               migrated_from={"collection": "match_sets", "version": x.get("version", 0), "status": x.get("status"), "built_at": x.get("built_at")})
    if x.get("source_question_ids"):
        out["source_question_ids"] = x["source_question_ids"]
    return out


def migrate(db=None, report_path: str | None = "/app/memory/product/phase91/migration_report.json") -> dict:
    db = db if db is not None else sync_db()
    v0 = list(db["match_sets"].find({"status": "pilot"}, {"_id": 0}).sort("set_id", 1))
    rep = import_batch([to_v1(x) for x in v0], "*", db=db, reason=None, batch_id=f"migrate-v0-{now()[:10]}")
    per = {}
    for x in v0:
        c = per.setdefault(x["chapter_id"], {"v0_sets": 0, "v0_card_sets": 0, "v0_qa_sets": 0, "migrated": 0, "rejected": 0})
        c["v0_sets"] += 1
        c["v0_qa_sets" if x["kind"] == "question" else "v0_card_sets"] += 1
    rej = {r["set_id"] for r in rep["rejected"]}
    for x in v0:
        per[x["chapter_id"]]["rejected" if x["set_id"] in rej else "migrated"] += 1
    v1 = {ch: db[SETS].count_documents({"chapter_id": ch, "status": "published", "migrated_from.collection": "match_sets"}) for ch in per}
    out = {"at": now(), "v0_total": len(v0), "migrated": rep["imported"], "rejected": rep["rejected"], "per_chapter": per, "v1_published_from_v0": v1,
           "reconciles": all(c["migrated"] + c["rejected"] == c["v0_sets"] and v1[ch] == c["migrated"] for ch, c in per.items()) and rep["imported"] + len(rep["rejected"]) == len(v0),
           "empty_why": db[SETS].count_documents({"status": "published", "$or": [{"anchor.why": {"$in": [None, ""]}}, {"learned_line": {"$in": [None, ""]}}]}),
           "chapters": rep.get("chapters")}
    db[MIGRATIONS].insert_one(dict(out, kind="v0->v1"))
    out.pop("_id", None)
    if report_path:
        json.dump(out, open(report_path, "w"), indent=1, ensure_ascii=False)
    return out


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    if sys.argv[1] == "migrate":
        r = migrate()
        print(json.dumps({k: r[k] for k in ("v0_total", "migrated", "per_chapter", "v1_published_from_v0", "reconciles", "empty_why", "chapters")}, ensure_ascii=False))
        print("rejected", json.dumps(r["rejected"], ensure_ascii=False)[:1500])
    elif sys.argv[1] == "import":
        args = sys.argv[2:]
        reason = args[args.index("--reason") + 1] if "--reason" in args else None
        print(json.dumps(import_batch(json.load(open(args[0])), args[1], replace="--replace" in args, reason=reason), ensure_ascii=False)[:3000])
_ = CHAPTERS  # re-exported for callers
