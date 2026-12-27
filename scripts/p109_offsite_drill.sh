#!/bin/sh
# Phase 109: prove the Object Storage copy restores. Throwaway mongod on /tmp with a small cache (the first drill's default
# cache plus the live mongod ran the pod out of memory and it restarted). Never touches /app or the live DB.
set -e
NAME=$1
cd /app/backend
python3 /app/scripts/p109_backup_offsite.py fetch "$NAME" /tmp/restore_offsite.archive.gz
mkdir -p /tmp/drilldb3
mongod --dbpath /tmp/drilldb3 --port 27021 --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.25 --fork --logpath /tmp/drill3.log > /dev/null
mongorestore --uri=mongodb://127.0.0.1:27021 --archive=/tmp/restore_offsite.archive.gz --gzip --numParallelCollections 1 --numInsertionWorkersPerCollection 1 --quiet
python3 - <<'PY'
from pymongo import MongoClient
from dotenv import dotenv_values
e = dotenv_values("/app/backend/.env")
a = MongoClient(e["MONGO_URL"])[e["DB_NAME"]]; b = MongoClient("mongodb://127.0.0.1:27021")[e["DB_NAME"]]
names = sorted(a.list_collection_names()); churn = ("perf_", "app_slow", "client_err", "auth_limits", "sessions", "wc_cache", "guests", "invite_state")
bad = [(n, a[n].count_documents({}), b[n].count_documents({})) for n in names if not n.startswith(churn) and a[n].count_documents({}) != b[n].count_documents({})]
print("OFFSITE DRILL collections", len(b.list_collection_names()), "docs", sum(b[n].estimated_document_count() for n in b.list_collection_names()), "mismatch", bad)
PY
mongod --dbpath /tmp/drilldb3 --shutdown > /dev/null
rm -f /tmp/restore_offsite.archive.gz
echo DRILL DONE
