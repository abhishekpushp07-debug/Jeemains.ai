"""For each state with cut-offs that carry no page: which source documents those come from, and what the documents are."""
import collections
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
d = MongoClient(os.environ["MONGO_URL"])[os.environ.get("DB_NAME", "test_database")]
for a in ("Gujarat", "Karnataka", "Rajasthan", "Punjab", "Uttar Pradesh"):
    b = d.wc_college_builds.find_one({"authority": a, "ok": True}, sort=[("at", -1)])
    docs = collections.Counter()
    for r in d.wc_college_cutoffs.find({"build": b["_id"]}, {"src": 1}):
        s = r.get("src") or {}
        if not (s.get("page") or s.get("page_of_close")):
            docs[s.get("doc") or s.get("url")] += 1
    print("==", a, b["_id"])
    for doc, n in docs.most_common(8):
        k = d.wc_college_docs.find_one({"_id": doc}, {"kind": 1, "url": 1, "name": 1, "via": 1}) or {}
        print(f"  {n:5} {doc}  kind={k.get('kind')}  {str(k.get('url'))[:110]}  {str(k.get('name'))[:60]}")
    if len(docs) > 8:
        print(f"  ... {len(docs)} documents in all")
