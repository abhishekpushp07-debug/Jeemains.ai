"""TEST-ONLY (Phase 21 JRN-178, T1): READ-ONLY look at the preview DB exam records (find only, no writes)."""
import os, json
from pymongo import MongoClient
ENV = {k: v.strip().strip('"') for k, v in (l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l)}
db = MongoClient(ENV['MONGO_URL'])[ENV['DB_NAME']]
names = db.list_collection_names()
out = {'exams': [], 'section_colls': [c for c in names if 'section' in c or 'series' in c]}
for e in db.tejas_catalog_exams.find({}, {'_id': 0}):
    out['exams'].append({k: e.get(k) for k in ('slug', 'name', 'shown', 'subjects', 'builtin', 'color')} | {'keys': sorted(e.keys())})
for c in out['section_colls']:
    try:
        docs = list(db[c].find({}, {'_id': 0, 'exam': 1, 'exam_slug': 1, 'slug': 1, 'id': 1, 'key': 1}).limit(200))
        out[c] = docs
    except Exception as x:  # noqa
        out[c] = str(x)
print(json.dumps(out, indent=1, default=str)[:9000])
