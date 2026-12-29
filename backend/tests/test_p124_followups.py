# P124 root follow-ups: (a) misfiled AP question quarantined, (b) chapter Retry, (c) letter->number map waits, (d) NEET per-chapter subtopics
import json
import os
import urllib.request

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
API = "http://127.0.0.1:8001/api"


def test_a_misfiled_ap_question_quarantined():
    c = DB.content_cards.find_one({"id": "c3bf200d-c1ca-4f4b-a2cd-d20819fa7378"})
    assert c and c["wc"]["served"] is False and c["wc"]["removed"]["reason"].startswith("p124-followups quarantine")


def test_b_chapter_page_has_retry_on_timeout():
    page = open("/app/frontend/app/chapter/[id].tsx").read()
    assert 'testID="chapter-cards-retry"' in page and "loaded && offline" in page


def test_c_letter_map_formula_waits():
    from features.rapid.router import gives_away
    assert gives_away(DB.content_cards.find_one({"id": {"$regex": "^9dae9c50"}}))
    assert not gives_away({"formula": "A=1, B=2, C=3", "options": ["7", "8", "9", "10"], "answer": 0})


def test_d_neet_subtopics_mapped_jee_unchanged():
    for ch, key, n in (("neet-phy-11-thermodynamics", "s01", 9), ("neet-phy-11-system-of-particles-and-rotational-motion", "s02", 10)):
        neet = json.loads(urllib.request.urlopen(f"{API}/witcards/chapter/{ch}", timeout=120).read())["cards"]
        assert all(c.get("subtopic_key") != ("s10" if "thermo" in ch else "s11") for c in neet)
        assert sum(1 for c in neet if c.get("subtopic_key") == key) >= n
        jee = json.loads(urllib.request.urlopen(f"{API}/witcards/chapter/{ch.replace('neet-', 'jee-')}", timeout=120).read())["cards"]
        assert sum(1 for c in jee if c.get("subtopic_key") == ("s10" if "thermo" in ch else "s11")) >= n
