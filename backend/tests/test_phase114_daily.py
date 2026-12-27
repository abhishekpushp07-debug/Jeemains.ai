"""Phase 114 (root 26 Dec): regression for the /api/rf/daily 500 - P110 made the RF pool rows [id, fingerprint, verified],
and the daily deal unpacked only 2 fields. The deal must accept the 3-field rows (and the old 2-field ones)."""
import pytest
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import MONGO_URL
from features.daily import daily
from features.rapid.router import chapters_for

PYDB = "pytest_daily_p114"


@pytest.mark.asyncio
@pytest.mark.parametrize("width", [2, 3])
async def test_daily_deal_accepts_pool_rows_with_the_verified_flag(monkeypatch, width):
    MongoClient(MONGO_URL).drop_database(PYDB)
    mdb = AsyncIOMotorClient(MONGO_URL)[PYDB]
    chs = chapters_for("JEE")
    groups = {ch: [[f"{ch}-{i}", f"fp-{ch}-{i}", True][:width] for i in range(6)] for ch in chs}

    async def fake_pool(exam):
        return groups

    async def qa_off():
        return False
    monkeypatch.setattr(daily, "db", lambda: mdb)
    monkeypatch.setattr(daily, "pool", fake_pool)
    monkeypatch.setattr(daily, "qa_on", qa_off)
    try:
        out = await daily.deal("JEE", "2026-12-27")
        assert out and len(set(out)) == len(out)
    finally:
        MongoClient(MONGO_URL).drop_database(PYDB)


def test_phone_bank_cards_carry_the_verified_mark():
    """REQ-11405: the phone deals verified-first like the server, so its bank part marks verified cards"""
    from features.rapid.router import _build_parts
    chs = chapters_for("JEE")
    ch = next(iter(chs))
    docs = [{"id": f"c{i}", "prompt": f"q{i}", "options": ["a", "b", "c", "d"], "answer": 0, "explain": "", "subject": chs[ch]["subject"],
             "wc": {"links": [ch]}, **({"verified": 1} if i % 2 else {})} for i in range(4)]
    parts = _build_parts(docs, chs)
    import json
    body = json.loads(next(iter(parts.values()))["body"])
    assert {c["id"]: c.get("v") for c in body["cards"]} == {"c0": None, "c1": 1, "c2": None, "c3": 1}
