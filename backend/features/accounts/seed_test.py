"""Pocket w: fixed TEST accounts (is_test). Creates them, or resets them by update (never deletes).
Preview only. Run: cd /app/backend && WC_ALLOW_TEST_SEED=1 python -m features.accounts.seed_test
The phones, PINs and recovery codes come from the untracked backend/.test_accounts.json (features/accounts/test_accounts.py),
never from code. Without WC_ALLOW_TEST_SEED=1 (never set in production) it refuses and creates nothing."""
import sys
import asyncio
from datetime import datetime, timezone

from bson import ObjectId

from core.db import get_db
from features.accounts.router import ensure_indexes
from features.accounts.security import hash_secret, norm_code
from features.accounts.test_accounts import accounts, allowed



async def seed() -> None:
    if not allowed():
        sys.exit("Refused: TEST accounts are preview-only. Set WC_ALLOW_TEST_SEED=1 to create them (never in production).")
    TEST_ACCOUNTS = accounts()
    db = get_db()
    await ensure_indexes(db)
    now = datetime.now(timezone.utc)
    for t in TEST_ACCOUNTS:
        # a throwaway account a test made on this number (e.g. after deleting the TEST account) is erased by update
        await db["accounts"].update_many({"phone": t["phone"], "test_key": {"$ne": t["test_key"]}},
                                         {"$set": {"deleted_at": now}, "$unset": {"name": "", "phone": "", "pin_hash": "", "code_hash": ""}})
        await db["accounts"].update_one({"test_key": t["test_key"]}, {
            "$set": {"phone": t["phone"], "name": t["name"], "pin_hash": hash_secret(t["pin"]), "code_hash": hash_secret(norm_code(t["code"])),
                     "exam": t["exam"], "deleted_at": None, "is_test": True},
            "$unset": {"pin_reset_at": "", "delete_blocked_until": ""},  # P118: a test's reset by number would otherwise pause deletion for 7 days
            "$setOnInsert": {"_id": ObjectId(), "created_at": now}}, upsert=True)
        for kind in ("pin", "code"):
            await db["auth_limits"].update_one({"key": f"{kind}:{t['phone']}"}, {"$set": {"count": 0}})
    await db["auth_limits"].update_many({"key": {"$regex": "^ip:"}}, {"$set": {"count": 0}})
    print("TEST accounts ready:", ", ".join(t["test_key"] for t in TEST_ACCOUNTS))


if __name__ == "__main__":
    asyncio.run(seed())
