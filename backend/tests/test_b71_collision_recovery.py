"""Root b) collision-recovery check (idfix71). Live DB: READ-ONLY queries. Every write goes to the isolated <DB_NAME>_pytest DB.
1. Ecosystem (eco prefix), Sets (set prefix), Evolution and Statistics each hold only their own content: no formula, alias or
   figure that belongs to the paired chapter's saved output (memory/product/phase62/<chapter>.json) and not to their own.
2. importer.import_cards rejects a card whose id already belongs to another chapter (pytest DB).
3. countgate fires COUNT-DROP on a simulated > 20% drop and stays quiet on <= 20% (pytest DB + temp files)."""
import json
import os
import random
import string

import pytest
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
LIVE = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
TDB_NAME = os.environ["DB_NAME"] + "_pytest"
P62 = "/app/memory/product/phase62"
TAG = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
PAIRS = [("neet-bio-12-ecosystem", "neet-bio-12-evolution"), ("jee-math-11-sets", "jee-math-11-statistics")]
PREFIX = {"neet-bio-12-ecosystem": ("wc-bio12-eco-v3-", "wc-bio12-e-v3-062", "wc-bio12-e-pyq-"),
          "neet-bio-12-evolution": ("wc-bio12-e-v3-", "wc-bio12-e-pyq-", "wc-bio12-evo-"),
          "jee-math-11-sets": ("wc-math11-set-v3-", "wc-math11-s-v3-0"),
          "jee-math-11-statistics": ("wc-math11-s-v3-",)}  # P116 triage (stale): Statistics grew past 99 cards (v3-100+, 21 Dec)


def saved(ch):
    return {c["id"]: c for c in json.load(open(f"{P62}/{ch}.json"))["cards"]}


def fig_keys(f):
    return {str(f.get(k)) for k in ("url", "src", "key", "path", "file") if isinstance(f, dict) and f.get(k)}


def live(ch, hidden=False):
    q = {"chapter_id": ch} if hidden else {"chapter_id": ch, "hidden": {"$ne": True}}
    return list(LIVE["witcards"].find(q, {"_id": 0}))


@pytest.mark.parametrize("a,b", PAIRS + [(y, x) for x, y in PAIRS])
def test_chapter_holds_only_its_own_content(a, b):
    mine, other = saved(a), saved(b)
    own_f = {c.get("formula") for c in mine.values() if c.get("formula")}
    foreign_f = {c.get("formula") for c in other.values() if c.get("formula")} - own_f
    own_fig = set().union(*(fig_keys(c.get("figure")) for c in mine.values()))
    foreign_fig = set().union(*(fig_keys(c.get("figure")) for c in other.values())) - own_fig
    other_ids = {d["id"] for d in LIVE["witcards"].find({"chapter_id": b}, {"id": 1})}
    cards = live(a, hidden=True)
    assert cards, a
    bad = []
    for c in cards:
        if c.get("formula") in foreign_f:
            bad.append((c["id"], "foreign formula", c["formula"]))
        if fig_keys(c.get("figure")) & foreign_fig:
            bad.append((c["id"], "foreign figure"))
        if c.get("alias_of") in other_ids:
            bad.append((c["id"], "alias to other chapter", c["alias_of"]))
        if not c["id"].startswith(PREFIX[a]):
            bad.append((c["id"], "unexpected prefix"))
        if c["id"] in mine and c["title"].strip() != mine[c["id"]]["title"].strip() and c["id"] in other and c["title"].strip() == other[c["id"]]["title"].strip():
            bad.append((c["id"], "other chapter's title"))
    assert not bad, bad[:10]


def test_ids_unique_and_counts():
    ids = [d["id"] for d in LIVE["witcards"].find({"chapter_id": {"$in": [x for p in PAIRS for x in p]}}, {"id": 1})]
    assert len(ids) == len(set(ids))
    n = {ch: len(live(ch)) for p in PAIRS for ch in p}
    print("live counts", n)
    assert n["neet-bio-12-ecosystem"] >= 70 and n["jee-math-11-sets"] >= 73
    assert n["neet-bio-12-evolution"] >= 100 and n["jee-math-11-statistics"] >= 35


@pytest.fixture()
def tdb():
    d = MongoClient(os.environ["MONGO_URL"])[TDB_NAME]
    yield d
    d["witcards"].delete_many({"id": {"$regex": f"^test-b71-{TAG}"}})


def test_importer_rejects_cross_chapter_id(tdb):
    from features.witcards import importer
    eco = LIVE["witcards"].find_one({"chapter_id": "neet-bio-12-ecosystem", "hidden": {"$ne": True}}, {"_id": 0})
    evo = LIVE["witcards"].find_one({"chapter_id": "neet-bio-12-evolution", "hidden": {"$ne": True}}, {"_id": 0})
    tid = f"test-b71-{TAG}-001"
    tdb["witcards"].insert_one({**eco, "id": tid})
    card = {k: v for k, v in evo.items() if k not in ("format", "formula_svg", "glyphs", "links", "hash", "created_at", "hidden", "alias_of")}
    card.update({"id": tid, "title": f"TEST cross {TAG}"})
    res = importer.import_cards(tdb, [card])
    assert res["imported"] == 0
    assert any("already belongs to neet-bio-12-ecosystem" in r for f in res["failures"] for r in f["reasons"]), res["failures"]
    assert tdb["witcards"].find_one({"id": tid})["chapter_id"] == "neet-bio-12-ecosystem"
    # same id, same chapter: still a normal update path (not refused by the guard)
    same = {**card, "chapter_id": "neet-bio-12-ecosystem", "subject": eco.get("subject"), "exam": eco.get("exam")}
    res2 = importer.import_cards(tdb, [same])
    assert not any("already belongs" in r for f in res2["failures"] for r in f["reasons"]), res2["failures"]


def test_countgate_fires_on_simulated_drop(tdb, monkeypatch, tmp_path):
    # root 21 Dec: fixed phase baseline; unexplained drops of any size alert; hidden_reason + alias_of to a live keeper explains
    from features.witcards.engine import countgate
    real = "/app/backend/data/chapter_live_counts.json"
    real_m = os.path.getmtime(real) if os.path.exists(real) else None
    monkeypatch.setattr(countgate, "db", lambda: tdb)
    for k, v in (("BASE", "base.json"), ("REASONS", "reasons.jsonl"), ("REPORT", "rep.json")):
        monkeypatch.setattr(countgate, k, str(tmp_path / v))
    ch_a, ch_b = f"test-b71-{TAG}-cha", f"test-b71-{TAG}-chb"
    tdb["witcards"].insert_many([{"id": f"test-b71-{TAG}-a{i:03d}", "chapter_id": ch_a} for i in range(50)] +
                                [{"id": f"test-b71-{TAG}-b{i:03d}", "chapter_id": ch_b} for i in range(50)])
    try:
        assert not [a for a in countgate.check(now="2026-12-20T00:00:00") if TAG in a]
        tdb["witcards"].update_many({"chapter_id": ch_a, "id": {"$lte": f"test-b71-{TAG}-a014"}}, {"$set": {"hidden": True}})  # -30%
        tdb["witcards"].update_many({"chapter_id": ch_b, "id": {"$lte": f"test-b71-{TAG}-b004"}}, {"$set": {"hidden": True}})  # -10%
        alerts = [a for a in countgate.check(now="2026-12-20T00:05:00") if TAG in a]
        assert len(alerts) == 2 and any(ch_a in a and "50 -> 35" in a for a in alerts) and any(ch_b in a and "50 -> 45" in a for a in alerts), alerts
        countgate.log_reason(ch_a, "test: planned retire")
        keeper = f"test-b71-{TAG}-b049"
        hid = [f"test-b71-{TAG}-b{i:03d}" for i in range(5)]
        tdb["witcards"].update_many({"id": {"$in": hid}}, {"$set": {"hidden_reason": "test dedup", "alias_of": keeper}})
        now_alerts = [a for a in countgate.check(now="2026-12-20T00:10:00") if TAG in a]
        assert len(now_alerts) == 1 and ch_b in now_alerts[0], now_alerts  # ch_a explained by its log; ch_b: alias_of alone is not enough
        tdb["witcards"].update_one({"id": keeper}, {"$set": {"aliases": hid}})
        assert not [a for a in countgate.check() if TAG in a]
        assert any(ch_a in x for x in json.load(open(tmp_path / "rep.json"))["info"])  # -30% explained: reported
    finally:
        tdb["witcards"].delete_many({"chapter_id": {"$in": [ch_a, ch_b]}})
    assert (os.path.getmtime(real) if os.path.exists(real) else None) == real_m  # the live baseline was never touched
