# P124 follow-ups 2 (T1): NEET-own first RF deal, recent-seen kept, bank o:1 flag, p124 card slips (public API + Mongo checks)
import os
import uuid

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/frontend/.env")
load_dotenv("/app/backend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
S = requests.Session()


def own_ids(chapter):
    return {c["id"] for c in db.content_cards.find({"wc.links": chapter, "wc.exam": "NEET", "verified": 1, "wc.served": True}, {"id": 1})}


def session(exam, subject, chapter, gid):
    r = S.post(f"{BASE}/rf/sessions", headers={"X-Guest-Id": gid}, json={
        "exam": exam, "picks": [{"subject": subject, "chapter": chapter}], "count": 30, "request_id": uuid.uuid4().hex})
    assert r.status_code == 200, r.text
    return r.json()["cards"]


# NEET-own first for a new player, Chemistry + Physics
@pytest.mark.parametrize("subject,chapter", [("Chemistry", "neet-chem-12-biomolecules"), ("Physics", "neet-phy-12-atoms")])
def test_neet_own_first(subject, chapter):
    own = own_ids(chapter)
    cards = session("NEET", subject, chapter, "TEST_" + uuid.uuid4().hex[:12])
    assert len(cards) == 30
    assert len({c["id"] for c in cards}) == 30
    n_own = sum(c["id"] in own for c in cards)
    print(chapter, "own in chapter", len(own), "own dealt", n_own)
    assert n_own >= min(20, len(own))


# JEE unaffected: no 'o' field
def test_jee_no_o():
    cards = session("JEE", "Physics", "jee-phy-11-oscillations", "TEST_" + uuid.uuid4().hex[:12])
    assert len(cards) == 30
    assert all("o" not in c for c in cards)


# Recent-seen kept: round 2 has no round-1 card while fresh remain
def test_recent_seen_kept():
    ch = "neet-chem-12-biomolecules"
    gid = "TEST_" + uuid.uuid4().hex[:12]
    r1 = session("NEET", "Chemistry", ch, gid)
    r2 = session("NEET", "Chemistry", ch, gid)
    total = db.content_cards.count_documents({"wc.links": ch, "wc.served": True})
    overlap = {c["id"] for c in r1} & {c["id"] for c in r2}
    own = own_ids(ch)
    print("chapter served", total, "own", len(own), "overlap", len(overlap), "r2 own", sum(c["id"] in own for c in r2))
    if total >= 60:
        assert not overlap


# Bank: o:1 only for verified NEET-own; JEE bank has no o
def test_bank_o_flag():
    body = S.get(f"{BASE}/rf/bank/part", params={"exam": "NEET", "subject": "Chemistry"}).json()
    ids = [c["id"] for c in body["cards"]]
    docs = {d["id"]: d for d in db.content_cards.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "verified": 1, "wc.exam": 1})}
    o = [c for c in body["cards"] if c.get("o") == 1]
    assert o
    bad = [c["id"] for c in body["cards"] if (c.get("o") == 1) != (docs[c["id"]].get("verified") == 1 and docs[c["id"]]["wc"].get("exam") == "NEET")]
    print("NEET chem bank", len(ids), "o", len(o), "mismatch", len(bad))
    assert not bad
    for subj in ("Physics", "Chemistry"):
        jb = S.get(f"{BASE}/rf/bank/part", params={"exam": "JEE", "subject": subj}).json()
        assert jb["cards"] and all("o" not in c for c in jb["cards"])


# Card slips: Big Bang ~20 billion years, text_history keeps 13.8
def test_cardslip_bigbang():
    w = db.witcards.find_one({"id": "wc-bio12-e-v3-001"}, {"_id": 0})
    assert w
    ch = next(l for l in w["links"] if l.startswith("neet-"))
    r = S.get(f"{BASE}/witcards/chapter/{ch}")
    assert r.status_code == 200
    import json
    txt = json.dumps(r.json(), ensure_ascii=False)
    assert "wc-bio12-e-v3-001" in txt
    card = next(c for c in r.json()["cards"] if c["id"] == "wc-bio12-e-v3-001") if "cards" in r.json() else None
    blob = json.dumps(card or {}, ensure_ascii=False)
    print(ch, blob[:600])
    assert "20 billion" in blob
    assert "13.8" in json.dumps(w.get("text_history"), ensure_ascii=False)


@pytest.mark.parametrize("cid", ["wc-chem11-sbc-06", "wc-chem12-pbe-v3-002", "wc-chem12-cc-v3-004"])
def test_cardslip_formula_svg(cid):
    w = db.witcards.find_one({"id": cid}, {"_id": 0})
    assert w and w.get("text_history")
    svg = w.get("formula_svg") or ""
    print(cid, repr(w.get("formula"))[:120], len(svg))
    assert svg.startswith("<svg") or "<svg" in svg[:200] or svg.startswith("/") or svg.startswith("http")
