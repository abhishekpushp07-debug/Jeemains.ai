# Read-only snapshot of live college collections (counts + latest-update marker) for dry-run proof
import os, sys, json
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/backend/.env')
db = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
names = [n for n in db.list_collection_names() if 'college' in n.lower()]
snap = {n: db[n].estimated_document_count() for n in sorted(names)}
snap['aiims-delhi_exists'] = db.colleges.count_documents({'id': 'aiims-delhi'})
json.dump(snap, open(sys.argv[1], 'w'), indent=1, sort_keys=True)
print(json.dumps(snap))
