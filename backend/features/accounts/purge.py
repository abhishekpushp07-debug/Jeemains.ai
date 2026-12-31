"""Phase 109 (REQ-10906): erase a deleted student's personal data everywhere it is keyed to them.

Ids covered: the account uid `a:<id>`, every guest uid merged into it `g:<guest>`, and the ids other modules map them to through PURGE_ID_HOOKS (Match registers its player ids `mp_…`).
Removed: docs whose owner field (uid / user_id / account_id / player_id / fid / bid) is one of those ids, and docs whose
string _id is the uid or starts with `<uid>:` (per-day / per-week stats, dream, rank details, story seen…).
Kept (anonymous aggregates / other people's history): content, fact stats, shared duel records (seats keep only an opaque
id; the profile name behind it is gone), perf beacons and crash counts.
"""
import secrets
import re

SKIP = {"accounts", "sessions", "guest_merges", "content_cards", "witcards", "colleges", "college_stories", "story_rings", "story_svgs", "story_svg_cache",
        "match_sets", "match_sets_v1", "match_v1_sets", "match_v1_packs", "match_v1_chapters", "match_fact_stats", "perf_beacons",
        "perf_crashes", "wc_harvest", "wc_cache_probe", "wc_spend", "webimg_cache", "webimg_ncert", "webimg_os", "storage_objects"}
SHARED_ARRAYS = ("players", "seats", "members")
SHARED_SCALARS = ("leader_uid", "owner", "owner_uid", "host", "creator", "by")
FIELDS = ("uid", "user_id", "account_id", "player_id", "fid", "bid", "guest_id")


async def purge_personal(db, account_id) -> dict:
    from features.accounts.router import PURGE_ID_HOOKS
    aid = str(account_id)
    uids, guests = [f"a:{aid}"], []
    async for m in db["guest_merges"].find({"account_id": {"$in": [aid, account_id]}}, {"guest_id": 1}):
        if m.get("guest_id"):
            uids.append(f"g:{m['guest_id']}")
            guests.append(m["guest_id"])
    ids = uids + [h(u) for h in PURGE_ID_HOOKS for u in uids] + [aid, account_id] + guests
    rx = re.compile("^(" + "|".join(re.escape(u) for u in uids) + ")(:|$)")
    out = {}
    for name in await db.list_collection_names():
        if name in SKIP or name.startswith("system."):
            continue
        q = {"$or": [{f: {"$in": ids}} for f in FIELDS] + [{"_id": {"$in": uids}}, {"_id": rx}]}
        r = await db[name].delete_many(q)
        if r.deleted_count:
            out[name] = r.deleted_count
    # P117 (REQ-11709): shared records (other players' duels, cups, rooms, gangs) are kept for the others, but the deleted
    # student's seat becomes an opaque tombstone: no uid, no guest id, no name that leads back to them.
    tomb = "gone:" + secrets.token_hex(6)  # random per deletion: nothing links it back to the account id
    for name in await db.list_collection_names():
        if name in SKIP or name.startswith("system."):
            continue
        n = 0
        for arr in SHARED_ARRAYS:
            for key in ("uid", "by", "player_id"):
                face = {} if key == "by" else {f"{arr}.$[p].{f}": v for f, v in (("name", "Deleted player"), ("pid", tomb), ("avatar", None),
                                                                                    ("frame", None), ("crown", None), ("code", None))}
                r = await db[name].update_many({f"{arr}.{key}": {"$in": ids}}, {"$set": {f"{arr}.$[p].{key}": tomb, **face}},
                                               array_filters=[{f"p.{key}": {"$in": ids}}])
                n += r.modified_count
        for f in SHARED_SCALARS:
            r = await db[name].update_many({f: {"$in": ids}}, {"$set": {f: tomb}})
            n += r.modified_count
        if n:
            out[f"{name}:tombstoned"] = n
    await db["guest_merges"].delete_many({"account_id": {"$in": [aid, account_id]}})
    return out


async def late_purge(account_id, delays=(3, 30)) -> None:
    """iteration_151 (privacy): a request already in flight when the student deleted the account (a reward payment, a guest
    merge, a profile name write) can upsert its rf_profiles row a moment AFTER the purge. Run the same purge again shortly
    after, so nothing personal is re-created behind the deletion."""
    import asyncio
    import logging
    from core.db import get_db
    for wait in delays:
        await asyncio.sleep(wait)
        try:
            removed = await purge_personal(get_db(), account_id)
            if removed:
                logging.getLogger("accounts").info("late purge removed %s", sum(v for k, v in removed.items() if ":" not in k))
        except Exception:  # noqa: BLE001
            logging.getLogger("accounts").exception("late purge failed")


async def purge_orphans(db) -> int:
    """iteration_151 (privacy), idempotent startup sweep: an rf_profiles row of an account uid (`a:<id>`) whose account is
    deleted or no longer exists is personal data left behind; run that account's full purge. Production-safe: it only acts
    on rows with no live account (guest rows `g:` are never touched) and logs only the count."""
    from bson import ObjectId
    keys = {p["uid"][2:] async for p in db["rf_profiles"].find({"uid": {"$regex": "^a:"}}, {"uid": 1, "_id": 0})}
    live = set()
    oids = [ObjectId(k) for k in keys if ObjectId.is_valid(k)]
    for i in range(0, len(oids), 5000):
        async for a in db["accounts"].find({"_id": {"$in": oids[i:i + 5000]}, "deleted_at": None}, {"_id": 1}):
            live.add(str(a["_id"]))
    gone = sorted(keys - live)
    for k in gone:
        await purge_personal(db, ObjectId(k) if ObjectId.is_valid(k) else k)
    return len(gone)
