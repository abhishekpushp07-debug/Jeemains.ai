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
