"""Seed two TEST gangs for testers (update-only: never deletes, never touches other gangs).
Preview only. Run: cd /app/backend && WC_ALLOW_TEST_SEED=1 python -m features.duels.seed_gangs
Members are named by TEST account number (test-4 and so on); their phones come from the untracked accounts file."""
import asyncio
import sys
import time

from bson import ObjectId

from core.db import get_db
from features.accounts.test_accounts import T, allowed
from features.duels.social import profile

GANGS = [
    {"id": "G7E5700000A", "name": "Wit Toppers", "emblem": "lion", "invite_code": "7E570A0A", "leader": 4, "members": [4, 5]},
    {"id": "G7E5700000B", "name": "Formula Force", "emblem": "rocket", "invite_code": "7E570B0B", "leader": 6, "members": [6, 1]},
]


async def main():
    if not allowed():
        sys.exit("Refused: TEST gangs are preview-only. Set WC_ALLOW_TEST_SEED=1 to create them (never in production).")
    db = get_db()
    for g in GANGS:
        uids = {}
        for phone in g["members"]:
            acc = await db["accounts"].find_one({"phone": T.phone(phone), "is_test": True, "deleted_at": None}, {"_id": 1})
            uids[phone] = f"a:{acc['_id']}" if isinstance(acc["_id"], ObjectId) else f"a:{acc['_id']}"
            await profile(uids[phone])
        now = time.time()
        await db["rf_gangs"].update_one({"id": g["id"]}, {"$set": {"name": g["name"], "emblem": g["emblem"], "kind": "gang", "leader_uid": uids[g["leader"]], "closed": False,
                                                                   "invite_code": g["invite_code"], "is_test": True,
                                                                   "members": [{"uid": uids[p], "ts": now + k, "by": uids[g["leader"]]} for k, p in enumerate(g["members"])]},
                                                          "$setOnInsert": {"created_ts": now, "wins": 0, "losses": 0, "ties": 0}}, upsert=True)
    print("TEST gangs ready:", ", ".join(f"{g['name']} {g['id']}" for g in GANGS))


if __name__ == "__main__":
    asyncio.run(main())
