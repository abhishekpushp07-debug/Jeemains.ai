# P124 root fix 2: no live RF give-aways (formula waits; stem give-aways quarantined, reviewed)
import json
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]


def test_formula_rhs_in_key_waits():
    from features.rapid.router import gives_away
    c = DB.content_cards.find_one({"id": "8a7d5bfe-d90a-449d-b87a-2b57b51b4a3c"})
    assert gives_away(c)
    assert gives_away({"formula": "E = ρd/3ε₀", "options": ["Uniform, ρd/3ε₀", "Zero", "Radial", "ρr/3ε₀ radial"], "answer": 0})
    assert gives_away({"formula": "ΔL = FL/(AY)", "options": ["FL/AY", "AY/FL", "F/AY", "FY/AL"], "answer": 0})  # iteration_127
    assert gives_away({"formula": "dis + appear", "options": ["disappear", "unappear", "misappear", "inappear"], "answer": 0})
    assert not gives_away({"formula": "v = u + at", "options": ["10 m/s", "20 m/s", "5 m/s", "0"], "answer": 0})


def test_stem_giveaways_quarantined_and_none_unreviewed():
    from content_build.giveaway124 import scan
    rv = json.load(open("/app/memory/product/phase124/work/giveaway_review.json"))
    q = [x["id"] for x in rv["quarantine"]]
    assert len(q) == 10 and DB.content_cards.count_documents({"id": {"$in": q}, "wc.served": True}) == 0
    assert DB.content_cards.count_documents({"id": {"$in": q}}) == 10  # kept, never deleted
    kept = {x["id"] for x in rv["kept_reviewed"]}
    assert {c["id"] for c in scan(DB)} <= kept  # every code flag still live was reviewed and kept
