"""Which src keys each authority's latest good build keeps (does every cut-off carry the closing row's page?)."""
import collections
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
d = MongoClient(os.environ["MONGO_URL"])[os.environ.get("DB_NAME", "test_database")]
for a in sorted(d.wc_college_builds.distinct("authority")):
    b = d.wc_college_builds.find_one({"authority": a, "ok": True}, sort=[("at", -1)])
    if not b:
        continue
    keys, paged, n = collections.Counter(), 0, 0
    for r in d.wc_college_cutoffs.find({"build": b["_id"]}, {"src": 1}):
        s = r.get("src") or {}
        n += 1
        keys[tuple(sorted(s))] += 1
        paged += bool(s.get("page") or s.get("page_of_close"))
    print(f"{a:34} {b['_id']:24} {n:6} paged {paged:6}  {[list(k) for k, _ in keys.most_common(2)]}")
