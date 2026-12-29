# Phase 134 DB verification script (read-only): NEET match sets, sources, quotes, JEE untouched, coverage
import os, re, json, sys
from collections import Counter
from dotenv import load_dotenv
from pymongo import MongoClient
sys.path.insert(0, "/app/backend")
load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]

def norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()

def flat(o):
    if isinstance(o, str): return [o]
    if isinstance(o, dict): return [s for v in o.values() for s in flat(v)]
    if isinstance(o, list): return [s for v in o for s in flat(v)]
    return []

S = DB.match_v1_sets
pub = list(S.find({"set_id": {"$regex": "^mf-neet-"}, "status": "published"}, {"_id": 0}))
q = S.count_documents({"set_id": {"$regex": "^mf-neet-"}, "status": "quarantined"})
print("status counts:", Counter(x["status"] for x in S.find({"set_id": {"$regex": "^mf-neet-"}}, {"status": 1})))
print("published", len(pub), "quarantined", q)
print("sample keys", sorted(pub[0].keys()) if pub else None)
print("sample fact keys", sorted(pub[0]["fact_pool"][0].keys()) if pub else None)
print("owners", Counter(str(x.get("owner")) for x in pub))
bad = Counter()
ids = {i for x in pub for i in x.get("source_card_ids", [])}
ids |= {f.get("source_card_id") for x in pub for f in x["fact_pool"]}
cards = {c["id"]: c for c in DB.witcards.find({"id": {"$in": list(ids)}}, {"_id": 0})}
qmiss = []
for x in pub:
    if not x["chapter_id"].startswith("neet-"): bad["chapter"] += 1
    if x.get("owner") != "mf": bad["owner"] += 1
    if len(x["fact_pool"]) < 2: bad["lt2facts"] += 1
    for f in x["fact_pool"]:
        if not (f.get("verify") or {}).get("ok"): bad["verify"] += 1
        cid, sq = f.get("source_card_id"), f.get("source_quote")
        if not cid or not sq: bad["nosrc"] += 1; continue
        c = cards.get(cid)
        if not c: bad["card_missing"] += 1; continue
        if c.get("hidden"): bad["card_hidden"] += 1
        if c.get("alias_of") or c.get("alias") or c.get("is_alias"): bad["card_alias"] += 1
        if "NEET" not in (c.get("exams") or []): bad["card_not_neet"] += 1
        if x["chapter_id"] not in (c.get("links") or []): bad["card_not_linked"] += 1
        if c.get("quarantined") or c.get("status") == "quarantined": bad["card_quarantined"] += 1
        txt = norm(" ".join(flat({k: v for k, v in c.items() if k not in ("links", "exams", "id")})))
        if norm(sq) not in txt: bad["quote_not_found"] += 1; qmiss.append((x["set_id"], cid, sq[:80]))
print("violations", dict(bad))
print("quote misses sample", qmiss[:5])
print("card keys sample", sorted(next(iter(cards.values())).keys()) if cards else None)
print("card status values", Counter(str(c.get("status")) for c in cards.values()), Counter(str(c.get("verified")) for c in cards.values()))
# JEE
from features.match.store import CHAPTERS, syllabus_chapters
print("jee chapters", DB[CHAPTERS].count_documents({"chapter_id": {"$regex": "^jee-"}}))
print("jee published sets", S.count_documents({"chapter_id": {"$regex": "^jee-"}, "status": "published"}))
print("mf-neet with jee chapter", S.count_documents({"set_id": {"$regex": "^mf-neet-"}, "chapter_id": {"$regex": "^jee-"}}))
print("non-mf-neet sets in neet chapters", S.count_documents({"chapter_id": {"$regex": "^neet-"}, "set_id": {"$not": re.compile("^mf-neet-")}}))
neet = {k: v for k, v in syllabus_chapters().items() if v["exam"] == "NEET"}
live = Counter(x["chapter_id"] for x in pub)
n6 = sum(1 for c in neet if live[c] >= 6)
print("neet chapters", len(neet), "with>=6", n6, round(100 * n6 / len(neet), 1), "chapters with any", len(live))
print("portal flag doc", DB.match_flags.find_one({"flag": "portal"}, {"_id": 0}))
