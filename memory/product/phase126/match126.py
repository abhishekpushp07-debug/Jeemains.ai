"""Phase 126 REQ-12613: match the Bihar + Kerala state-file college names to our medical college ids (Mongo `colleges`).
A match needs the same state, a shared place word and >= 0.5 token overlap; everything else stays under its official name
and is listed (unmatched.json). Writes the ids into BR.json.gz / KL.json.gz.  cd /app/backend && python3 match126.py"""
import gzip
import json
import os
import re

from pymongo import MongoClient

db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
STOP = {"medical", "college", "hospital", "govt", "government", "institute", "of", "and", "the", "sciences", "science", "research", "centre", "dental",
        "mch", "m", "c", "h", "s", "&", "gmc", "ltd", "trust", "private", "self", "finance", "financing"}
tok = lambda s: {t for t in re.findall(r"[a-z]+", s.lower()) if len(t) > 2} | ({"gmc"} if re.search(r"\\bgmc\\b", s.lower()) else set())
out = {}
for st, name in (("BR", "Bihar"), ("KL", "Kerala")):
    p = f"/app/backend/data/rank/neet_state/{st}.json.gz"
    d = json.loads(gzip.open(p, "rt").read())
    ours = [c for c in db.colleges.find({"state": name}, {"_id": 0, "id": 1, "name": 1, "city": 1, "type": 1}) if c.get("type") in ("Govt Medical", "AIIMS", "Deemed", "Private Medical", "Medical", "Dental")]
    miss = []
    for code, v in d["colleges"].items():
        a = tok(v["official"] + " " + (v.get("mcc_name") or ""))
        best, score = None, 0.0
        for c in ours:
            b = tok(c["name"] + " " + (c.get("city") or ""))
            place = (a - STOP) & (b - STOP)
            dental = ("dental" in a) == ("dental" in b)
            gov = lambda t: bool(t & {"govt", "government", "gmc"}) or "pariyaram" in t
            dental = dental and gov(a) == gov(b)  # a private college never takes a government college's id
            sc = len(a & b) / max(1, len(b)) if place and dental else 0
            if sc > score:
                best, score = c, sc
        if best and score >= 0.5:
            v["id"] = best["id"]
        else:
            v["id"] = None
            miss.append(v["official"])
    with gzip.GzipFile(p, "wb", compresslevel=9, mtime=0) as g:
        g.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode())
    out[st] = {"matched": {k: v["id"] for k, v in d["colleges"].items() if v["id"]}, "unmatched_shown_under_official_name": miss}
    print(st, "matched", len(out[st]["matched"]), "of", len(d["colleges"]), "| our medical colleges in the state:", len(ours))
json.dump(out, open("/app/memory/product/phase126/college_match.json", "w"), indent=1, ensure_ascii=False)
