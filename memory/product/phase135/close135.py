"""Phase 135 close: delete every perf135 account and its data, plus the harnesses' own guests. Touches no other account.
    cd /app/backend && python3 /app/memory/product/phase135/close135.py [--apply]   (dry run without --apply)
1. Seeded docs: every document marked perf135: true (accounts, sprints, battles, stats, favourites, dreams, profiles).
2. Each perf135 account through the app's own Delete-account purge (features.accounts.purge.purge_personal: uid, merged
   guests, Match player ids), then its sessions / guest merges and the account record itself (hard delete: test accounts).
3. Harness guests (guest ids p135* / perf135*: j135, wf135, cov135, screens135, body135, shots135, guard135, load135,
   diff135): the same owner-field sweep as the purge (uid / user_id / account_id / player_id / fid / bid / guest_id,
   _id = uid or uid:*), with their Match ids; then the guest records. Probe sprints with request_id perf135-*."""
import asyncio
import json
import os
import re
import sys

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402

load_dotenv("/app/backend/.env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

from features.accounts.purge import FIELDS, SKIP, purge_personal  # noqa: E402
from features.colleges import mode  # noqa: E402
from features.match.identity import _mp  # noqa: E402

APPLY = "--apply" in sys.argv
GRX = re.compile(r"^(p135|perf135)")


async def main():
    assert not mode.production()
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    out = {"seeded_marked": {}, "accounts": {}, "harness": {}}
    accs = [a async for a in db.accounts.find({"perf135": True}, {"_id": 1, "phone": 1})]
    guests = set()
    for name in await db.list_collection_names():
        for f in ("guest_id", "uid", "user_id"):
            for v in await db[name].distinct(f, {f: {"$regex": "^(g:)?(p135|perf135)"}}):
                if isinstance(v, str):
                    guests.add(v[2:] if v.startswith("g:") else v)
    guests = {g for g in guests if GRX.match(g)}
    out["plan"] = {"accounts": [a["phone"] for a in accs], "harness_guests": len(guests)}
    if not APPLY:
        print(json.dumps(out, indent=1))
        return
    for name in await db.list_collection_names():
        if name.startswith("system."):
            continue
        r = await db[name].delete_many({"perf135": True, **({} if name != "accounts" else {"_id": {"$in": [a["_id"] for a in accs]}})}) if name != "accounts" else None
        if r and r.deleted_count:
            out["seeded_marked"][name] = r.deleted_count
    for a in accs:
        rm = await purge_personal(db, a["_id"])
        rm["sessions"] = (await db.sessions.delete_many({"account_id": a["_id"]})).deleted_count
        rm["guest_merges"] = (await db.guest_merges.delete_many({"account_id": {"$in": [a["_id"], str(a["_id"])]}})).deleted_count
        rm["account"] = (await db.accounts.delete_one({"_id": a["_id"], "perf135": True})).deleted_count
        out["accounts"][a["phone"]] = {k: v for k, v in rm.items() if v}
    uids = [f"g:{g}" for g in guests]
    ids = uids + [_mp(u) for u in uids] + list(guests)
    rx = re.compile("^(" + "|".join(re.escape(u) for u in uids) + ")(:|$)") if uids else re.compile("^$x")
    for name in await db.list_collection_names():
        if name in (SKIP - {"sessions", "guest_merges"}) or name.startswith("system."):
            continue
        q = {"$or": [{f: {"$in": ids}} for f in FIELDS] + [{"_id": {"$in": uids + list(guests)}}, {"_id": rx}]}  # guest_trials keys the bare guest id
        n = (await db[name].delete_many(q)).deleted_count
        if name == "rf_sessions":
            n += (await db[name].delete_many({"request_id": {"$regex": "^perf135-"}})).deleted_count
        if n:
            out["harness"][name] = n
    left = {"accounts": await db.accounts.count_documents({"perf135": True}),
            "marked": sum([await db[c].count_documents({"perf135": True}) for c in await db.list_collection_names() if not c.startswith("system.")]),
            "harness_guest_docs": await db.guests.count_documents({"guest_id": {"$regex": "^(p135|perf135)"}}),
            "rf_sessions": await db.rf_sessions.count_documents({"$or": [{"user_id": {"$regex": "^g:(p135|perf135)"}}, {"request_id": {"$regex": "^perf135-"}}]})}
    out["left"] = left
    json.dump(out, open("/app/memory/product/phase135/runs/close_deleted.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


asyncio.run(main())
