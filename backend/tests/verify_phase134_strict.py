# Phase 134 strict source check (read-only): alias_of, check_witcard clean, quote in current (non-trap, non-history) card fields
import os, re, sys
from collections import Counter
from dotenv import load_dotenv
from pymongo import MongoClient
sys.path.insert(0, "/app/backend")
load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
from content_build.quality import check_witcard
from content_build.rfgap124 import card_text

INV = re.compile("[\u00ad\u200b\u200c\u200d\u2060\ufeff]")
n = lambda s: re.sub(r"\s+", " ", INV.sub("", str(s or ""))).strip()
pub = list(DB.match_v1_sets.find({"set_id": {"$regex": "^mf-neet-"}, "status": "published"}, {"_id": 0}))
ids = {f["source_card_id"] for x in pub for f in x["fact_pool"]} | {i for x in pub for i in x["source_card_ids"]}
cards = {c["id"]: c for c in DB.witcards.find({"id": {"$in": list(ids)}}, {"_id": 0})}
bad, ex = Counter(), {}
for x in pub:
    if set(x["source_card_ids"]) != {f["source_card_id"] for f in x["fact_pool"]}: bad["source_ids_mismatch"] += 1
    for f in x["fact_pool"]:
        c = cards[f["source_card_id"]]
        if c.get("alias_of"): bad["alias_of"] += 1
        if check_witcard(c): bad["check_witcard_dirty"] += 1; ex.setdefault("dirty", (c["id"], check_witcard(c)))
        cur = " ".join(n(c.get(k)) for k in ("title", "gist", "shortcut", "core", "insight", "example"))
        q = n(f["source_quote"])
        if q not in cur:
            if q.lower() in cur.lower(): bad["quote_case_only"] += 1
            elif q in n(c.get("trap")): bad["quote_from_trap"] += 1; ex.setdefault("trap", (x["set_id"], q))
            else: bad["quote_not_in_current_fields"] += 1; ex.setdefault("miss", (x["set_id"], c["id"], q))
        if n(f["text"]) != q: bad["text_ne_quote"] += 1; ex.setdefault("tq", (x["set_id"], f["text"], f["source_quote"]))
        try:
            if q not in n(card_text(c)): bad["quote_not_in_card_text"] += 1
        except Exception as e: bad["card_text_err"] += 1; ex.setdefault("ct", repr(e))
print("facts", sum(len(x["fact_pool"]) for x in pub), "cards", len(cards))
print("violations", dict(bad))
print("examples", ex)
print("fact count dist", Counter(len(x["fact_pool"]) for x in pub))
