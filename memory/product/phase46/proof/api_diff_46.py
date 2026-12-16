"""Phase 43b pocket h (Q-425, REQ-1076): the API before / after the pilot. Every non-pilot college's plain page must be
EXACTLY the answer in before_46.jsonl.gz (taken before any 43b write), and both indexes must be equal row for row apart
from the 5 pilot rows (and the 3 new pilot colleges, which were not there before). Writes api_diff_46.json.
    python3 /app/memory/product/phase43b/proof/api_diff_43b.py"""
import gzip, json, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "http://localhost:8001/api/colleges/"
HERE = Path(__file__).parent
PILOT = {r["college"] for r in json.load(open("/app/backend/data/colleges/drafts/batch_engineering_top200_51-75.json"))["rows"] if r["status"] == "done"}
PILOT |= {"graphic-era-university-dehradun", "manipal-institute-of-technology-manipal", "sathyabama-institute-of-science-and-technology-chennai",
          "international-institute-of-information-technology-bangalore", "banasthali-vidyapith-banasthali"}  # imported singly
REPICK = {v[0] for v in json.load(open("/app/memory/product/phase45/proof/photos_before_mandi.json")).values()}  # the Mandi-fix re-pick (1-50 + pilots)
PILOT |= REPICK
PILOT = {({e["id"]: e["public_id"] for e in json.load(open("/app/backend/data/colleges/lists/engineering_top200.json"))["colleges"] if e.get("public_id")}).get(c, c) for c in PILOT}
get = lambda u: json.loads(urllib.request.urlopen(u, timeout=120).read())
rows = [json.loads(l) for l in gzip.open(HERE / "before_46.jsonl.gz", "rt")]
out = {"non_pilot_colleges": 0, "non_pilot_equal": 0, "changed": [], "index": {}}


def one(r):
    return r["id"], get(API + r["id"]) == r["body"]


with ThreadPoolExecutor(4) as ex:
    for cid, same in ex.map(one, [r for r in rows if "id" in r and r["id"] not in PILOT]):
        out["non_pilot_colleges"] += 1
        out["non_pilot_equal"] += same
        if not same:
            out["changed"].append(cid)
for r in [r for r in rows if "index" in r]:
    now = {c["id"]: c for c in get(API + "index?stream=" + r["index"])["colleges"]}
    old = {c["id"]: c for c in r["body"]["colleges"]}
    out["index"][r["index"]] = {"rows_before": len(old), "rows_now": len(now), "new_ids": sorted(set(now) - set(old)), "gone": sorted(set(old) - set(now)),
                                "non_pilot_changed": sorted(i for i in old if i not in PILOT and i in now and now[i] != old[i]),
                                "pilot_changed": sorted(i for i in old if i in PILOT and now.get(i) != old[i])}
out["q425_non_pilot_changed"] = len(out["changed"]) + sum(len(v["non_pilot_changed"]) + len(v["gone"]) for v in out["index"].values()) + \
    sum(len(set(v["new_ids"]) - PILOT) for v in out["index"].values())
(HERE / "api_diff_46.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))
