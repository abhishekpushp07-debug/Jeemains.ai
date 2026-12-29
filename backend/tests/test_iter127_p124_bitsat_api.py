# Iteration 127: Phase 124 bucket 2 (BITSAT) + giveaway quarantine + formula_after, via the public API
import json
import os
import random
import uuid

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]

BITSAT_Q = {x['id'] for x in json.load(open('/app/memory/product/phase110/releases/p124-bitsat.json'))['quarantine']}
GIVE_Q = {x['id'] for x in json.load(open('/app/memory/product/phase124/work/giveaway_review.json'))['quarantine']}
CAVITY = '8a7d5bfe-d90a-449d-b87a-2b57b51b4a3c'


def deal(exam, subject, chapter, count=30):
    r = requests.post(f"{BASE_URL}/api/rf/sessions", headers={"X-Guest-Id": f"TEST_p124b_{random.randint(1, 10**9)}"},
                      json={"exam": exam, "picks": [{"subject": subject, "chapter": chapter}], "count": count, "request_id": str(uuid.uuid4())}, timeout=60)
    assert r.status_code == 200, r.text
    return r.json()


# BITSAT sessions: 30 unique, verified, no quarantined
@pytest.mark.parametrize("subject,chapter", [("English", "bitsat-eng-grammar"), ("Logical Reasoning", "bitsat-lr-verbal-reasoning"),
                                             ("English", "bitsat-eng-vocabulary"), ("Logical Reasoning", "bitsat-lr-non-verbal-reasoning")])
def test_bitsat_session(subject, chapter):
    for _ in range(3):
        s = deal("JEE", subject, chapter)
        ids = [c['id'] for c in s['cards']]
        assert len(ids) == 30 and len(set(ids)) == 30
        assert len({c['prompt'] for c in s['cards']}) == 30
        assert not (set(ids) & BITSAT_Q) and not (set(ids) & GIVE_Q)
        assert all(c['chapter_id'] == chapter for c in s['cards'])
        docs = list(DB.content_cards.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "verified": 1, "wc.served": 1}))
        assert len(docs) == 30
        assert all(d.get('verified') == 1 and d['wc']['served'] is True for d in docs), [d for d in docs if d.get('verified') != 1]


# Mongo state of the 50 BITSAT + 10 giveaway quarantines
def test_quarantine_state_in_mongo():
    assert len(BITSAT_Q) == 50 and len(GIVE_Q) == 10
    for ids, tag in ((BITSAT_Q, "p124-bitsat quarantine"), (GIVE_Q, "p124-giveaway quarantine")):
        docs = list(DB.content_cards.find({"id": {"$in": list(ids)}}, {"_id": 0, "id": 1, "wc": 1}))
        assert len(docs) == len(ids), "quarantined docs deleted?"
        for d in docs:
            assert d['wc']['served'] is False
            assert tag in (d['wc'].get('removed') or {}).get('reason', ''), d['wc'].get('removed')


def test_bitsat_pending_zero():
    links = [c for c in DB.content_cards.distinct("wc.links") if str(c).startswith("bitsat-")]
    served = DB.content_cards.count_documents({"wc.served": True, "wc.links": {"$in": links}})
    pend = DB.content_cards.count_documents({"wc.served": True, "wc.links": {"$in": links}, "verified": {"$ne": 1}})
    assert served > 5000 and pend == 0, (served, pend)


# bank parts: no quarantined ids, cavity question formula_after
@pytest.mark.parametrize("exam,subject", [("JEE", "English"), ("JEE", "Logical Reasoning"), ("NEET", "Physics"), ("NEET", "Chemistry"),
                                          ("NEET", "Biology"), ("JEE", "Chemistry"), ("JEE", "Physics")])
def test_bank_parts_exclude_quarantine(exam, subject):
    r = requests.get(f"{BASE_URL}/api/rf/bank/part", params={"exam": exam, "subject": subject}, timeout=90)
    assert r.status_code == 200
    body = r.text
    leaked = [i for i in BITSAT_Q | GIVE_Q if i in body]
    assert not leaked, leaked
    if (exam, subject) == ("NEET", "Physics"):
        assert CAVITY in body
        d = r.json()
        cards = d.get('cards') if isinstance(d, dict) else d
        hit = [c for c in cards if c.get('id') == CAVITY]
        assert hit and hit[0]['formula_after'] is True, hit


def test_cavity_in_session_formula_after():
    for _ in range(40):
        s = deal("NEET", "Physics", "neet-phy-12-electric-charges-and-fields")
        hit = [c for c in s['cards'] if c['id'] == CAVITY]
        if hit:
            assert hit[0]['formula_after'] is True
            return
    pytest.skip("cavity question not dealt in 40 sessions")


# Quick Match (duel) on BITSAT uses the same pool: no quarantined ids
def test_bitsat_duel_deal():
    r = requests.post(f"{BASE_URL}/api/rf/duels", headers={"X-Guest-Id": f"TEST_p124b_{random.randint(1, 10**9)}"},
                      json={"exam": "JEE", "picks": [{"subject": "English", "chapter": "bitsat-eng-grammar"}], "mode": "random", "count": 30,
                            "request_id": str(uuid.uuid4())}, timeout=60)
    assert r.status_code == 200, r.text
    d = r.json()
    ids = DB.rf_duels.find_one({"id": d['id']}, {"_id": 0, "card_ids": 1})['card_ids']  # the deck is kept server-side
    assert len(ids) == 30 and len(set(ids)) == 30, list(d.keys())
    assert not (set(ids) & (BITSAT_Q | GIVE_Q))
    requests.post(f"{BASE_URL}/api/rf/duels/{d['id']}/cancel", headers={"X-Guest-Id": r.request.headers['X-Guest-Id']}, json={}, timeout=30)
