#!/usr/bin/env python3
"""Phase 1, pocket K: every collection of this app's database, with its number of records, written down so that a later
check can prove nothing was deleted. Read-only: it only counts.

    cd /app/plan/witcircle/phase1 && python3 tools/db_counts.py            writes K_db_counts.md + K_db_counts.json
    cd /app/plan/witcircle/phase1 && python3 tools/db_counts.py --check    compares today's counts with K_db_counts.json

A count may grow (students play every day). A count that is lower than the yardstick's is reported as a failure."""
import asyncio
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
BACKEND = Path("/app/backend")
sys.path.insert(0, str(BACKEND))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
# Records a student's own action removes (the app's design, before Witcircle): never a Witcircle deletion.
BY_ACTION = {
    "rf_friends": "a student removes a friend (social.py)",
    "rf_blocks": "a student unblocks someone (social.py)",
    "rf_night_seats": "a player leaves a Cup Night seat (cups.py)",
    "jl_jars": "signing out ends this phone's website session (jl_proxy.py); a deleted account's sessions go (account_deletion.py)",
    "mission_visits": "a deleted account's visits go (account_deletion.py, the stores' account deletion)",
}


async def counts():
    client = AsyncIOMotorClient(os.environ["MONGO_URL"])
    db = client[os.environ["DB_NAME"]]
    # MongoDB's own system.* collections are kept by MongoDB itself (capped, they shrink on their own): not ours to count.
    names = sorted(n for n in await db.list_collection_names() if not n.startswith("system."))
    out, ttl = {}, {}
    for name in names:
        out[name] = await db[name].count_documents({})
        for idx in (await db[name].index_information()).values():
            if "expireAfterSeconds" in idx:
                ttl[name] = f"expires by itself: TTL index on `{idx['key'][0][0]}` ({idx['expireAfterSeconds']} s after it)"
    client.close()
    return os.environ["DB_NAME"], out, ttl


def write(db_name, rows, ttl):
    now = datetime.now(IST)
    (HERE / "K_db_counts.json").write_text(json.dumps({"database": db_name, "at": now.isoformat(timespec="seconds"), "counts": rows}, indent=1) + "\n")
    total = sum(rows.values())
    why = {**{n: f"by a student's action: {w}" for n, w in BY_ACTION.items()}, **ttl}
    lines = [f"# K. The database's record counts (yardstick, {now:%d %b %Y %H:%M} IST)", "",
             f"Database `{db_name}` on this preview: {len(rows)} collections, {total:,} records. Counted with `count_documents({{}})`, read-only.",
             "Later phases run `python3 tools/db_counts.py --check`: every count must be the same or higher; a lower count stops the work.",
             f"Except {len(why)} collections whose records go by the app's own design, from before Witcircle (column \"Goes by design\"): sign-in "
             "sessions, passes, locks and wrong-PIN counters expire by themselves (TTL indexes), and a few go only when a student acts (removes a "
             "friend, signs out, deletes the account). A lower count there is written as \"by design\", not a failure. Witcircle adds no TTL index "
             "and deletes nothing (pocket Y).",
             "Production has its own database and its own counts; this is the preview's yardstick.", "",
             "| Collection | Records | Goes by design |", "| --- | ---: | --- |"]
    lines += [f"| `{n}` | {c:,} | {why.get(n, '')} |" for n, c in rows.items()]
    (HERE / "K_db_counts.md").write_text("\n".join(lines) + "\n")
    print(f"wrote K_db_counts.md: {len(rows)} collections, {total:,} records, {len(why)} going by design")


def check(rows, ttl):
    base = json.loads((HERE / "K_db_counts.json").read_text())["counts"]
    base = {n: c for n, c in base.items() if not n.startswith("system.")}
    why = {**{n: f"by a student's action: {w}" for n, w in BY_ACTION.items()}, **ttl}
    lower = {n: (c, rows.get(n, 0)) for n, c in base.items() if rows.get(n, 0) < c}
    bad = {n: v for n, v in lower.items() if n not in why}
    for n, (was, now) in lower.items():
        print(f"{'by design' if n in why else 'FAIL'} {n}: {was} -> {now}{'  (' + why[n] + ')' if n in why else ''}")
    print(f"RESULT {len(base) - len(bad)}/{len(base)} collections kept, grown or going by design; {len(bad)} lower without a reason; "
          f"{len(set(rows) - set(base))} new")
    return 1 if bad else 0


if __name__ == "__main__":
    name, rows, ttl = asyncio.run(counts())
    sys.exit(check(rows, ttl) if "--check" in sys.argv else write(name, rows, ttl) or 0)
