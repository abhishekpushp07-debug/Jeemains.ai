"""Phase 71 collision recovery: HTTP checks + read-only live Mongo uniqueness."""
import os
import random
import re
from collections import defaultdict

import httpx
import pytest
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
API = "http://localhost:8001/api"
LIVE = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def cards(ch):
    r = httpx.get(f"{API}/witcards/chapter/{ch}", timeout=60)
    assert r.status_code == 200, r.text[:200]
    return r.json()["cards"]


def text(c):
    return " ".join(str(c.get(k) or "") for k in ("title", "core", "formula", "hook", "memory_hook")).lower()


EVO = r"darwin|hardy|weinberg|speciation|origin of life|miller|natural selection|homolog|analogous organ"
ECO = r"ecosystem|productivity|decompos|energy flow|pyramid|succession|nutrient|food chain|food web|trophic|ecological|services|biomass|sere|carbon|phosph"
SETS_W = r"\bsets?\b|subset|power set|union|intersection|venn|complement|de morgan|element|interval|cardinal|universal|disjoint|roster|empty"
STAT = r"mean deviation|variance|standard deviation|median|coefficient of variation|\bsd\b|σ"


@pytest.mark.parametrize("ch,n,good,bad", [
    ("neet-bio-12-ecosystem", 84, ECO, EVO),
    ("neet-bio-12-evolution", 107, EVO + r"|evolution|fossil|adaptive|mutation|hominid|homo|gene|population|variation|species", r"ecological pyramid|primary productivity|ecological succession|decomposition|ecosystem services|10 per cent law|detritus"),
    ("jee-math-11-sets", 73, SETS_W, r"mean deviation|standard deviation|coefficient of variation"),
    ("jee-math-11-statistics", 35, STAT + r"|deviation|dispersion|mean|range|frequency|data", r"power set|venn|de morgan|subset"),
])
def test_chapter_counts_and_content(ch, n, good, bad):
    cs = cards(ch)
    assert len(cs) >= n, (ch, len(cs))  # P71 counts; later Wit Cards releases add cards (the topic checks below cover them all)
    assert all(c["chapter_id"] == ch for c in cs)
    off = [c["id"] + ":" + c["title"] for c in cs if re.search(bad, text(c))]
    weak = [c["id"] + ":" + c["title"] for c in cs if not re.search(good, text(c))]
    print(ch, "offtopic", off[:8], "weak", len(weak), weak[:8])
    assert not off, off[:10]
    assert len(weak) <= max(2, len(cs) // 10), weak[:10]


def test_ids_unique_and_aliases_resolve():
    owner = defaultdict(set)
    for d in LIVE["witcards"].find({}, {"id": 1, "chapter_id": 1}):
        owner[d["id"]].add(d.get("chapter_id"))
    total = LIVE["witcards"].count_documents({})
    assert len(owner) == total, ("duplicate ids", total - len(owner))
    assert not [i for i, s in owner.items() if len(s) > 1]
    pairs = []
    for d in LIVE["witcards"].find({"hidden": {"$ne": True}, "aliases.0": {"$exists": True}}, {"id": 1, "aliases": 1, "chapter_id": 1}):
        pairs += [(a, d["id"], d["chapter_id"]) for a in d["aliases"] if isinstance(a, str)]
    assert pairs
    sample = random.sample(pairs, min(10, len(pairs)))
    r = httpx.post(f"{API}/witcards/resolve", json={"ids": [a for a, _, _ in sample]}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    m = r.json()
    m = m.get("map", m) if isinstance(m, dict) else m
    bad = []
    for a, cid, ch in sample:
        got = m.get(a)
        if got != cid and not (got and LIVE["witcards"].find_one({"id": got, "chapter_id": ch, "hidden": {"$ne": True}})):
            bad.append((a, cid, got))
    assert not bad, (bad, str(m)[:300])
