"""Phase 47 (CTO decision 6): live engine campus photos of engineering 1-100. Writes the before / after json; with
--list writes /tmp/rr47d.list = the colleges with fewer than 2 photos (the re-pick set).
    cd /app/backend && python3 /app/memory/product/phase47/proof/photo_yield_47.py before|after [--list]"""
import json, re, sys, urllib.request
L = json.load(open("/app/backend/data/colleges/lists/engineering_top200.json"))["colleges"]
out, todo = {}, []
for n in range(1, 101):
    cid = L[n - 1].get("id")
    if not cid:
        continue
    try:
        d = json.load(urllib.request.urlopen(f"http://localhost:8001/api/colleges/{cid}", timeout=60))
    except Exception:
        continue
    st = (d.get("stories") or [{}])[0]
    if not st or st.get("key", "campus") != "campus" and "pictures" not in st:
        continue
    t = re.findall(r'"title": "File:([^"]+?)\.\w+"', json.dumps(st.get("pictures") or []))
    if not d.get("stories"):
        continue
    out[n] = [cid, len(t), t]
    if len(t) < 2:
        todo.append(n)
json.dump(out, open(f"/app/memory/product/phase47/proof/yield_{sys.argv[1]}.json", "w"), indent=0)
if "--list" in sys.argv:
    open("/tmp/rr47d.list", "w").write("".join(f"engineering_top200 {n}\n" for n in todo))
print({"colleges": len(out), "photos": sum(v[1] for v in out.values()), "under_2": len(todo), "zero": sum(1 for v in out.values() if not v[1])})
