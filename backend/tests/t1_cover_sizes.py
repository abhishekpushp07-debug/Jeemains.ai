# T1 Phase 42a: max light-cover gzip size across every college (both streams), localhost
import gzip
import requests

L = "http://localhost:8001/api/colleges"
ids = []
for st in ("engineering", "medical"):
    ids += [c["id"] for c in requests.get(f"{L}/index?stream={st}").json()["colleges"]]
sizes = []
for i in ids:
    r = requests.get(f"{L}/{i}?cover=1")
    if r.status_code != 200:
        print("FAIL", i, r.status_code)
        continue
    d = r.json()
    if "sections" in d or not all(s.get("lazy") for s in d["stories"]):
        print("NOT LIGHT", i)
    sizes.append((len(gzip.compress(r.content)), len(r.content), i))
sizes.sort()
print("count", len(sizes), "max", sizes[-3:], "min", sizes[:1])
r = requests.get(f"{L}/iit-bombay", headers={"Accept-Encoding": "gzip"})
print("content-encoding", r.headers.get("content-encoding"))
