"""Phase 107 (REQ-10701): compare per-collection counts of the live DB and the restore-drill scratch DB, then drop the scratch."""
import sys
from dotenv import dotenv_values
from pymongo import MongoClient
e = dotenv_values("/app/backend/.env")
c = MongoClient(e["MONGO_URL"]); a = c[e["DB_NAME"]]; b = c[sys.argv[1] if len(sys.argv) > 1 else "restore_drill_p107"]
names = sorted(a.list_collection_names()); have = set(b.list_collection_names()); bad = []
for n in names:
    x = a[n].estimated_document_count(); y = b[n].estimated_document_count() if n in have else -1
    if x != y and not n.startswith("perf_"):
        bad.append((n, x, y))
print("collections", len(names), "restored", len(have & set(names)), "mismatch", bad)
c.drop_database(b.name); print("scratch dropped")
