# Phase 124 bucket 1 (neet-rf-gap): new NEET RF questions only from verified NEET Wit Cards; quarantine never dealt; budget guard
import json
import os
import re
import unicodedata
import uuid

import requests
from content_build.rfgap124 import card_text
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME'].strip('"')]
REL = "/app/memory/product/phase110/releases/p124-neet-rf-gap"
TARGETS = json.load(open("/app/memory/product/phase124/work/targets.json"))
H = {"X-Guest-Id": "TEST_p124_" + uuid.uuid4().hex[:12]}


def sq(s):
    return re.sub(r"[^0-9a-zα-ω]+", "", unicodedata.normalize("NFKC", str(s or "")).casefold())


def test_budget_buckets():
    from features.witcards.engine import core
    assert core.LAUNCH_BUCKETS["launch-neet-rf-gap"] == 13.41 and sum(core.LAUNCH_BUCKETS.values()) == 100.0
    assert core.Run.spent_bucket("launch-neet-rf-gap") <= 21.63
    assert core.LAUNCH_BUCKETS["launch-reserve"] == 10.0


def test_every_new_question_is_from_its_verified_card():
    on = json.load(open(REL + ".json"))["on"]
    assert len(on) == 1020
    docs = list(DB.content_cards.find({"id": {"$in": on}}, {"_id": 0}))
    cards = {c["id"]: c for c in DB.witcards.find({"id": {"$in": [d["source_card_id"] for d in docs]}}, {"_id": 0, "glyphs": 0, "formula_svg": 0})}
    for d in docs:
        c = cards[d["source_card_id"]]
        assert d["wc"]["served"] and d["verified"] == 1 and d["wc"]["exam"] == "NEET"
        assert d["wc"]["chapter_id"] in c["links"] and "NEET" in c["exams"] and not c.get("hidden")
        assert len(d["options"]) == 4 and len({o.casefold() for o in d["options"]}) == 4 and 0 <= d["answer"] < 4 and d["explain"]
        assert sq(d["source_quote"]) in sq(card_text(c))  # the same card text the generator saw (field labels included)


def test_all_targets_reach_20_verified_of_their_own():
    for t in TARGETS:
        n = DB.content_cards.count_documents({"wc.served": True, "wc.exam": "NEET", "wc.links": t["id"], "verified": 1})
        assert n >= 20, (t["id"], n)


def test_quarantine_kept_and_never_dealt():
    q = {d["id"] for d in DB.content_cards.find({"wc.source": "p124-witcards", "wc.removed.reason": {"$regex": "^p124 quarantine"}}, {"_id": 0, "id": 1})}
    assert q and DB.content_cards.count_documents({"id": {"$in": list(q)}, "wc.served": True}) == 0
    for t in TARGETS[:3]:
        body = {"exam": "NEET", "picks": [{"subject": t["subject"], "chapter": t["id"]}], "count": 30, "request_id": uuid.uuid4().hex}
        r = requests.post(f"{BASE_URL}/api/rf/sessions", json=body, headers=H, timeout=60)
        assert r.status_code == 200, r.text[:200]
        ids = [c["id"] for c in r.json()["cards"]]
        assert ids and len(ids) == len(set(ids)) and not (set(ids) & q)


def test_neet_own_first_in_thin_chapter_rounds():  # P124 root follow-up: NEET-own verified first, then the shared/JEE pool
    for t in TARGETS[:6]:
        own = {d["id"] for d in DB.content_cards.find({"wc.served": True, "wc.exam": "NEET", "verified": 1, "wc.links": t["id"]}, {"_id": 0, "id": 1})}
        if len(own) < 20:
            continue
        body = {"exam": "NEET", "picks": [{"subject": t["subject"], "chapter": t["id"]}], "count": 30, "request_id": uuid.uuid4().hex}
        r = requests.post(f"{BASE_URL}/api/rf/sessions", json=body, headers={"X-Guest-Id": "TEST_p124own_" + uuid.uuid4().hex[:10]}, timeout=60)
        ids = [c["id"] for c in r.json()["cards"]]
        assert len(ids) == 30 and len(set(ids)) == 30
        assert sum(1 for i in ids if i in own) >= min(20, len(own)), (t["id"], sum(1 for i in ids if i in own))


def test_jee_pool_has_no_own_flag():
    import asyncio
    from features.rapid import router
    rows = asyncio.run(router.pool("JEE"))
    assert not any(len(r) > 3 and r[3] for g in list(rows.values())[:40] for r in g)
