# T1 iteration_135: read-only verification of the P134b close fix (char limits, chapter dups, giveaways, quarantines, counts) + 40 sample dump
import json, os, random, re
from collections import defaultdict, Counter
from pathlib import Path
from pymongo import MongoClient

d = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
SHY = "\u00ad"
vis = lambda t: t.replace(SHY, "")
key = lambda t: re.sub(r"\W+", "", vis(t).casefold())
W = Path("/app/memory/product/phase134b")
cf = json.loads((W / "close_fix.json").read_text())
rel = json.loads((W / "work/release.json").read_text())

live = list(d.match_v1_sets.find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0}))
mine = [s for s in live if s["set_id"].startswith("mf-neetw-")]
print("live NEET", len(live), "mf-neetw", len(mine), "other", len(live) - len(mine))
print("prefixes", Counter(s["set_id"].split("-wc-")[0] if "-wc-" in s["set_id"] else s["set_id"][:10] for s in live))
long_t = [(s["set_id"], f["text"], len(vis(f["text"]))) for s in mine for f in s["fact_pool"] if len(vis(f["text"])) > 28]
long_a = [(s["set_id"], s["anchor"]["text"]) for s in mine if len(vis(s["anchor"]["text"])) > 24]
print("tiles>28", long_t); print("anchors>24", long_a)
# all live NEET (incl P134) for info
print("P134 tiles>28 (info)", [(s["set_id"], f["text"]) for s in live if s not in mine for f in s["fact_pool"] if len(vis(f["text"])) > 28][:10])
print("P134 anchors>24 (info)", [(s["set_id"], s["anchor"]["text"]) for s in live if s not in mine and len(vis(s["anchor"]["text"])) > 24][:10])
seen = defaultdict(set)
for s in live:
    for f in s["fact_pool"]:
        seen[(s["chapter_id"], key(f["text"]))].add(s["set_id"])
print("dup tiles in chapter", {k: v for k, v in seen.items() if len(v) > 1})
# giveaway: tile contains another live set's anchor (same chapter)
by = defaultdict(list)
for s in live: by[s["chapter_id"]].append(s)
give = []
for ch, ss in by.items():
    for s in ss:
        for f in s["fact_pool"]:
            for o in ss:
                a = key(o["anchor"]["text"])
                if o is not s and len(a) >= 6 and a in key(f["text"]):
                    give.append((s["set_id"], f["text"], o["set_id"], o["anchor"]["text"]))
print("cross-anchor giveaways", give)
# dup anchors in chapter
an = Counter((s["chapter_id"], key(s["anchor"]["text"])) for s in live)
print("dup anchors in chapter", [k for k, v in an.items() if v > 1])
# quarantined 7
for q in cf["quarantined"]:
    x = d.match_v1_sets.find_one({"set_id": q["set_id"]}, {"_id": 0, "status": 1, "quarantine": 1, "fact_pool": 1})
    print("Q", q["set_id"], x and x["status"], x and x.get("quarantine", {}).get("why"), x and len(x["fact_pool"]))
# dropped facts gone from live sets
for dr in cf["dropped"]:
    x = d.match_v1_sets.find_one({"set_id": dr["set_id"]}, {"_id": 0, "status": 1, "fact_pool.fact_id": 1})
    print("D", dr["fact_id"], x["status"], dr["fact_id"] in [f["fact_id"] for f in x["fact_pool"]])
print("log close-fix entries", d.match_neet_p134b_log.count_documents({"kind": "close-fix"}))
# release
pub, qua = rel["published"], rel["quarantined"]
print("release pub", len(pub), len(set(pub)), "quar", len(qua), len(set(qua)), "overlap", len(set(pub) & set(qua)))
print("live mf-neetw not in release.published", [s["set_id"] for s in mine if s["set_id"] not in set(pub)][:5])
print("NEET quarantined total", d.match_v1_sets.count_documents({"chapter_id": {"$regex": "^neet-"}, "status": "quarantined"}))
per = Counter(s["chapter_id"] for s in live)
print("chapters>=6", sum(v >= 6 for v in per.values()), "playable>=9", sum(v >= 9 for v in per.values()))
tc = Counter(len(s["fact_pool"]) for s in mine)
print("mf-neetw tile counts", dict(sorted(tc.items())))
print("P134 tile counts", dict(sorted(Counter(len(s["fact_pool"]) for s in live if s not in mine).items())))
# chapters with close-fix changes: check chapter docs refreshed
random.seed(1351)
for s in random.sample(sorted(mine, key=lambda s: s["set_id"]), 40):
    print("\nS", s["set_id"], "|", s["chapter_id"], "| A:", vis(s["anchor"]["text"]))
    for f in s["fact_pool"]:
        print("   -", vis(f["text"]), " <<", f["source_quote"][:90].replace("\n", " "))
