# Phase 74 — MongoDB `compact` on wc_harvest (PREPARED, NOT RUN)

Run only after: 7 days of clean Supabase reads (REQ-7419) + the owner's OK to delete local page text (REQ-7420).
MongoDB 7.0.48, dbPath /data/db (same disk as /app). Deleted space is NOT returned to the disk until `compact` rewrites the
collection; WiredTiger compact needs little extra space but heavy IO, and it blocks writes to wc_harvest while it runs.

## 0. Before
```
df -m /app ; du -sm /data/db
mongosh "$MONGO_URL" --quiet --eval 'db.getSiblingDB(process.env.DB_NAME).wc_harvest.stats({scale:1048576})' | grep -E "storageSize|freeStorageSize|size"
python -m features.storage.migrate74 verify          # must report fetch_bad 0, fetch_missing 0
```

## 1. Pause the content lanes (watchdog holds survive restarts)
```
for L in depthbio jeefill jeefillm vrepass postgate; do touch /app/backend/data/lane_hold/$L; done
# wait until no lane child is running:
ps -eo args | grep -E "features.witcards.engine.(depth_lane|jeefill104|vrepass|postgate)$" | grep -v grep   # -> empty
```

## 2. Remove the local page text (owner-approved step only; rows keep url + supa path + SHA-256; Commons rows keep spans)
```
python - <<'PY'
import os; from pymongo import MongoClient
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
q = {"kind": "fetch", "supa.sha256": {"$exists": True}, "value": {"$exists": True},
     "url": {"$not": {"$regex": "^https://commons.wikimedia.org/wiki/File:"}}}
print(db.wc_harvest.update_many(q, {"$unset": {"value": ""}, "$set": {"remote_only": True}}).modified_count)
PY
```

## 3. Compact (blocks wc_harvest writes; the app's student APIs do not use wc_harvest)
```
mongosh "$MONGO_URL" --quiet --eval 'printjson(db.getSiblingDB(process.env.DB_NAME).runCommand({compact: "wc_harvest"}))'
# expected: { bytesFreed: <n>, ok: 1 }
```

## 4. Resume
```
for L in depthbio jeefill jeefillm vrepass postgate; do rm -f /app/backend/data/lane_hold/$L; done
# relaunch any lane whose watchdog is not running (WC_CONTENT_LANES_PREVIEW=1 TMPDIR=/tmp/witcards setsid ... watchdog <lane> -- ...)
df -m /app ; du -sm /data/db            # record after
python -m features.storage.migrate74 verify 2000   # spot check reads after compact
```
Rollback: none needed for compact (no data change). Step 2 is the only destructive step; the pages are in research-cache
(verified) and in the daily backup manifest's research-cache pointers.
