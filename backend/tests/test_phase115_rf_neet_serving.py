# Phase 115: RF NEET verification - quarantine never dealt/bank, verified-first, pictures serve, release notes
import json
import os
import uuid

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME'].strip('"')]
Q = "p115-rf-neet quarantine"
GUEST = "TEST_p115_" + uuid.uuid4().hex[:12]
H = {"X-Guest-Id": GUEST}
REL = "/app/memory/product/phase110/releases/p115-rf-neet"


def neet_chapters():
    r = requests.get(f"{BASE_URL}/api/rf/catalog", params={"exam": "NEET"}, timeout=30)
    assert r.status_code == 200
    out = {}
    for t in r.json()["tabs"]:
        for s in t["subjects"]:
            for b in s["blocks"]:
                for c in b["chapters"]:
                    out[c["id"]] = s["name"]
    return out


CHS = neet_chapters()
QUAR = {d["id"] for d in DB.content_cards.find({"wc.removed.reason": {"$regex": "^" + Q}}, {"_id": 0, "id": 1})}


def verified_count(ch):
    return DB.content_cards.count_documents({"wc.served": True, "wc.links": ch, "verified": 1})


def deal(picks, count, exam="NEET"):
    body = {"exam": exam, "picks": picks, "count": count, "request_id": uuid.uuid4().hex}
    r = requests.post(f"{BASE_URL}/api/rf/sessions", json=body, headers=H, timeout=60)
    assert r.status_code == 200, r.text[:300]
    return r.json()["cards"]


# quarantine shape: 253, all unserved, none verified, none deleted (still in collection)
def test_quarantine_shape():
    assert len(QUAR) == 253
    assert DB.content_cards.count_documents({"wc.removed.reason": {"$regex": "^" + Q}, "wc.served": True}) == 0
    assert DB.content_cards.count_documents({"wc.removed.reason": {"$regex": "^" + Q}, "verified": 1}) == 0
    assert DB.content_cards.count_documents({"wc.removed.reason": {"$regex": "^" + Q}, "wc.exam": {"$ne": "NEET"}}) == 0


# release notes + json with before-images matching DB quarantine set
def test_release_files():
    assert os.path.exists(REL + ".md")
    d = json.load(open(REL + ".json"))
    assert d["release"] == "p115-rf-neet"
    ids = {q["id"] for q in d["quarantine"]}
    assert ids == QUAR
    for q in d["quarantine"]:
        assert q["why"] and "before" in q and q["before"]["wc"]["served"] is True
    assert len(d["held"]) == 15
    held = [h["id"] for h in d["held"]]
    assert DB.content_cards.count_documents({"id": {"$in": held}, "wc.served": True}) == 15


# all verified=1 NEET cards from this release
def test_verified_count():
    n = DB.content_cards.count_documents({"wc.exam": "NEET", "verified": 1, "wc.served": True})
    print("NEET verified served:", n)
    assert n >= 2939


# sessions: verified-first + no quarantine
BIO = sorted(c for c in CHS if c.startswith("neet-bio-"))


@pytest.mark.parametrize("ch", ["neet-bio-11-body-fluids-and-circulation", "neet-bio-11-plant-kingdom", "neet-bio-12-human-reproduction",
                                "neet-bio-11-animal-kingdom", "neet-chem-11-equilibrium", "neet-chem-12-amines"])
def test_session_verified_first(ch):
    assert ch in CHS, ch
    cards = deal([{"subject": CHS[ch], "chapter": ch}], 30)
    ids = [c["id"] for c in cards]
    assert ids and not (set(ids) & QUAR)
    docs = {d["id"]: d for d in DB.content_cards.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "verified": 1, "wc.served": 1})}
    vc = verified_count(ch)
    unv = [i for i in ids if docs[i].get("verified") != 1]
    print(ch, "verified:", vc, "dealt:", len(ids), "unverified dealt:", len(unv))
    assert all(docs[i]["wc"]["served"] for i in ids)
    if vc >= 20 and vc >= len(ids):
        assert not unv


def test_all_bio_chapters_sweep():
    bad = {}
    for ch in BIO:
        cards = deal([{"subject": CHS[ch], "chapter": ch}], 30)
        ids = [c["id"] for c in cards]
        if set(ids) & QUAR:
            bad[ch] = "quarantine dealt"
            continue
        vc = verified_count(ch)
        if vc >= 20 and vc >= len(ids):
            nv = DB.content_cards.count_documents({"id": {"$in": ids}, "verified": {"$ne": 1}})
            if nv:
                bad[ch] = f"{nv} unverified with {vc} verified"
    print("bio chapters", len(BIO), "bad", bad)
    assert not bad


def test_mixed_subject_round():
    cards = deal([{"subject": "Biology"}, {"subject": "Physics"}, {"subject": "Chemistry"}], 100)
    ids = [c["id"] for c in cards]
    assert len(ids) == 100 and not (set(ids) & QUAR)


# picture questions: verified ones dealt with a picture and image served
def test_pictures_serve():
    ch = "neet-bio-11-anatomy-of-flowering-plants"
    seen = 0
    for _ in range(3):
        for c in deal([{"subject": "Biology", "chapter": ch}], 30):
            if c.get("picture"):
                r = requests.get(BASE_URL + c["picture"]["url"], timeout=30)
                assert r.status_code == 200 and r.headers["content-type"].startswith("image/webp"), c["picture"]["url"]
                seen += 1
    # direct check on a sample of verified picture cards
    for d in DB.content_cards.find({"picture.id": {"$exists": True}, "verified": 1, "wc.served": True, "wc.exam": "NEET"}, {"_id": 0, "picture": 1}).limit(15):
        r = requests.get(f"{BASE_URL}/api/rf/pictures/{d['picture']['id']}", params={"v": d["picture"].get("v", "")}, timeout=30)
        assert r.status_code == 200 and r.headers["content-type"].startswith("image/webp")
    print("pictures dealt and fetched:", seen)
    assert seen > 0


# bank parts: no quarantine, v marks match DB
def test_bank_parts_neet():
    r = requests.get(f"{BASE_URL}/api/rf/bank", params={"exam": "NEET"}, headers=H, timeout=60)
    assert r.status_code == 200
    for p in r.json()["parts"]:
        pr = requests.get(f"{BASE_URL}/api/rf/bank/part", params={"exam": "NEET", "subject": p["subject"]}, headers=H, timeout=120)
        assert pr.status_code == 200
        cards = pr.json()["cards"]
        ids = [c["id"] for c in cards]
        assert not (set(ids) & QUAR), p["subject"]
        ver = {d["id"] for d in DB.content_cards.find({"id": {"$in": ids}, "verified": 1}, {"_id": 0, "id": 1})}
        marked = {c["id"] for c in cards if c.get("v") == 1}
        print("NEET", p["subject"], len(cards), "verified", len(ver), "marked", len(marked))
        assert marked == ver


def teardown_module(module):
    DB.rf_sessions.delete_many({"user_id": f"g:{GUEST}"})
