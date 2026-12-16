"""Phase 47: what happened to each Wikidata P18 image in the re-pick set (/tmp/rr47d.list). Read-only.
    cd /app/backend && python3 /app/memory/product/phase47/proof/p18_tally_47.py"""
import collections, json, sys
sys.path.insert(0, "/app/backend")
from features.colleges import pocket as P  # noqa: E402
from features.colleges.research import wikidata as W, commons as C  # noqa: E402
L = [int(x.split()[1]) for x in open("/tmp/rr47d.list") if x.strip()]
t, rows = collections.Counter(), []
for n in L:
    e = P._entry("engineering_top200", n)
    try:
        r = P.find_wikidata(e, None)
        if r.get("status") != "ok":
            t["no_wikidata_item"] += 1; continue
        m = W.media(r["wikidata"].rsplit("/", 1)[1])
    except Exception:
        t["error"] += 1; continue
    if not m.get("p18"):
        t["no_p18"] += 1; continue
    c = {"name": e["name"], "short": e.get("short") or e["name"], "city": e["city"], **m}
    res = C.candidates(c, 30); k = [x for x in res.get("candidates", []) if x.get("trusted")]
    if not k:
        t["p18_dropped_by_research_rules"] += 1; rows.append((n, m["p18"], "research rules (size / panorama / licence / event)")); continue
    why = C.weak(k[0], k[0]["title"][5:].rsplit(".", 1)[0], c, [])
    got = any(x.get("trusted") for x in C.pick(res["candidates"], c)["picked"])
    key = "p18_picked" if got else f"p18_dropped_{why or 'pick_rules'}"
    t[key] += 1; rows.append((n, m["p18"], key))
json.dump({"tally": t, "rows": rows}, open("/app/memory/product/phase47/proof/p18_47.json", "w"), indent=0)
print(dict(t))
