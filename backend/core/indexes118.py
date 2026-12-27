"""P118 REQ-11802: indexes for the query shapes that scanned whole collections under the launch-day load mix.
Indexes only: no document is read-modified-written; create_index is a no-op when the index already exists."""
from pymongo import ASCENDING, DESCENDING

INDEXES = {
    # Match round start/finish: seen sets + personal best per (player, chapter). Both were COLLSCAN (profiler, P118 load).
    "match_v2_seen": [[("player_id", ASCENDING), ("chapter_key", ASCENDING), ("set_id", ASCENDING)]],
    "match_v2_best": [[("player_id", ASCENDING), ("chapter_key", ASCENDING)]],
    # Guest -> account merge (features/accounts/guest_social.py) looks these up by owner id alone: full scans seen in the soak.
    "rf_daily_plays": [[("uid", ASCENDING)]],
    "rf_cups": [[("host_uid", ASCENDING)]],
    "rf_friends_ended": [[("fid", ASCENDING)]],
    "rf_gang_reports": [[("uid", ASCENDING)]],
    "rf_night_seats": [[("uid", ASCENDING)]],
    # Spend guard reads the latest priced rows per model (146 ms scan at 78k rows).
    "wc_spend": [[("model", ASCENDING), ("at", DESCENDING)]],
}


async def ensure_indexes(db) -> None:
    for coll, specs in INDEXES.items():
        for keys in specs:
            await db[coll].create_index(keys, background=True)
