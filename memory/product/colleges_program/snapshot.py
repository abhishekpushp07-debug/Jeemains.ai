"""Before a batch writes: every college's public answer + both indexes, one gzip JSONL (the API diff's "before").
    cd /app/backend && python3 /app/memory/product/colleges_program/snapshot.py /app/memory/product/phase45/proof/before_45.jsonl.gz"""
import gzip, json, sys, urllib.request

API = "http://localhost:8001/api/colleges/"
out = sys.argv[1]
with gzip.open(out, "wt") as f:
    ids = []
    for stream in ("engineering", "medical"):
        body = json.loads(urllib.request.urlopen(API + "index?stream=" + stream, timeout=60).read())
        f.write(json.dumps({"index": stream, "body": body}) + "\n")
        ids += [c["id"] for c in body["colleges"]]
    for cid in dict.fromkeys(ids):
        f.write(json.dumps({"id": cid, "body": json.loads(urllib.request.urlopen(API + cid, timeout=60).read())}) + "\n")
print(out, len(ids))
