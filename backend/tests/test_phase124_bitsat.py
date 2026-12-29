# Phase 124 bucket 2 (bitsat): every pending BITSAT item checked; pass -> verified, fault -> quarantined (kept); budget guard
import json
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
REL = json.load(open("/app/memory/product/phase110/releases/p124-bitsat.json"))


def test_no_pending_bitsat_left_and_counts():
    q = {"wc.exam": "BITSAT", "wc.served": True}
    assert DB.content_cards.count_documents({**q, "verified": {"$ne": 1}}) == 0
    assert DB.content_cards.count_documents({**q, "verified": 1}) == 5371  # 5,372 after p124-bitsat; p124-followups (a) quarantined c3bf200d
    assert len(REL["fixes"]) == 3044 and len(REL["quarantine"]) == 50 and not REL["held"]


def test_quarantine_kept_unserved():
    ids = [x["id"] for x in REL["quarantine"]]
    assert DB.content_cards.count_documents({"id": {"$in": ids}}) == 50
    assert DB.content_cards.count_documents({"id": {"$in": ids}, "wc.served": True}) == 0


def test_bitsat_budget_guard():
    from features.witcards.engine import core
    assert core.LAUNCH_BUCKETS["launch-bitsat"] == 6.04 and core.Run.spent_bucket("launch-bitsat") <= 6.04  # P134 carved the rest
