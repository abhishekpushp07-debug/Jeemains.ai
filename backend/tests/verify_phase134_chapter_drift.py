# Phase 134: which chapter fields differ between data/match_release chapters lines and the DB (read-only)
import sys
from collections import Counter
sys.path.insert(0, "/app/backend")
from bson import json_util
import json
from pymongo import MongoClient
from features.match import release as R
from dotenv import load_dotenv
import os
load_dotenv("/app/backend/.env")
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
norm = lambda d: json.loads(json_util.dumps(d, sort_keys=True, json_options=json_util.RELAXED_JSON_OPTIONS))
rm = json.loads((R.DIR / "manifest.json").read_text())
lines = [d for _s, d in R._docs("chapters", rm["files"]["chapters"])]
diff, ex, exams = Counter(), {}, Counter()
for x in lines:
    d = db[R.CHAPTERS].find_one({"chapter_id": x["chapter_id"]}, {"_id": 0})
    a, b = norm(x), norm(d)
    if a != b:
        exams[x["chapter_id"].split("-")[0]] += 1
        for k in set(a) | set(b):
            if a.get(k) != b.get(k):
                diff[k] += 1
                ex.setdefault(k, (x["chapter_id"], a.get(k), b.get(k)))
print("differing chapters by prefix", dict(exams))
print("fields", dict(diff))
for k, v in ex.items():
    print(k, str(v)[:300])
