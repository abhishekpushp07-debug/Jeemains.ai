"""Phase 42a (Q-409): snapshot every college's API answer (engineering + medical index, then each college's full page),
so a later run can be diffed against it.  python3 api_snapshot.py OUT.jsonl.gz [--full]  (--full asks ?full=1)."""
import gzip, json, sys, urllib.request
API = "http://localhost:8001/api/colleges/"
out, full = sys.argv[1], "--full" in sys.argv
get = lambda u: json.loads(urllib.request.urlopen(u, timeout=60).read())
ids = [c["id"] for s in ("engineering", "medical") for c in get(API + "index?stream=" + s)["colleges"]]
with gzip.open(out, "wt") as f:
    for s in ("engineering", "medical"):
        f.write(json.dumps({"index": s, "body": get(API + "index?stream=" + s)}, sort_keys=True) + "\n")
    for i in ids:
        f.write(json.dumps({"id": i, "body": get(API + i + ("?full=1" if full else ""))}, sort_keys=True) + "\n")
print(len(ids), "colleges ->", out)
