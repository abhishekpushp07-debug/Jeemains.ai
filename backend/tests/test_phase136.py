# Phase 136: NEET Match round 3 on the Emergent key only (REQ-13601..13603, 13610..13618). Mocked client for the pipeline
# checks (no network, no spend, scratch DB); the release checks read the preview DB as Phase 136 left it.
import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from features.llm import provider
from features.match import neet134b as W
from tests.test_phase134b import scratch  # noqa: F401 - the P134b scratch DB fixture (W.call -> no network)

WORK = Path("/app/memory/product/phase134b/work")
P136 = Path("/app/memory/product/phase136")


def test_round3_books_every_call_in_its_own_emergent_bucket(scratch, monkeypatch):  # noqa: F811
    seen = []

    async def em(model, system, messages, max_tokens=2048, *, with_usage=False):
        seen.append(model)
        return '{"ok": true}', SimpleNamespace(input_tokens=1000, output_tokens=100, cache_read_input_tokens=0)
    monkeypatch.setattr(W, "call", em)
    assert W.ask(W.HAIKU, "x", 10, "t") == '{"ok": true}' and W.ask(W.OPUS, "x", 10, "t") == '{"ok": true}'
    assert seen == [W.HAIKU, W.OPUS] and all(m.startswith("claude-") for m in seen)
    assert W.BUCKET == "neet-match-emergent-r3" and W.CAP == 40.0
    rows = list(scratch[0][W.SPEND].find({}, {"_id": 0, "bucket": 1}))
    assert [r["bucket"] for r in rows] == ["neet-match-emergent-r3"] * 2


def test_round3_never_reaches_openai_or_the_router():
    src = Path(W.__file__).read_text()
    assert "\ncall = emergent_text" in src  # the module's client is the direct Emergent call (the fixture swaps it in tests)
    assert "openai_text" not in W.emergent_text.__code__.co_names and "complete" not in W.emergent_text.__code__.co_names


def test_balance_error_pauses_and_books_nothing(scratch, monkeypatch):  # noqa: F811
    async def broke(*a, **k):
        raise RuntimeError("Budget has been exceeded! Current cost: 41.0")
    monkeypatch.setattr(W, "call", broke)
    with pytest.raises(W.Paused):
        W.ask(W.SONNET, "x", 10, "t")
    assert W.status()["reason"] == "Universal Key balance low" and W.spent() == 0


def test_missing_key_pauses(scratch, monkeypatch):  # noqa: F811
    monkeypatch.delenv("EMERGENT_LLM_KEY")
    with pytest.raises(W.Paused):
        W.ask(W.SONNET, "x", 10, "t")
    assert W.status()["reason"] == "EMERGENT_LLM_KEY not set" and W.spent() == 0


def test_round3_spend_pilot_and_status():
    st = json.loads((WORK / "status.json").read_text())
    assert st["state"] == "stopped" and st["emergent_r3_usd"] <= 40.0 and st["anthropic_usd"] == 0.0
    pilot = json.loads((WORK / "pilot_r3.json").read_text())
    assert pilot["winner"] == W.OPUS and {r["chapter"] for r in pilot["rows"]} == {"neet-bio-11-biological-classification", "neet-bio-12-evolution"}
    assert sum(v["usd"] for v in pilot["by_writer"].values()) <= 4.0
    assert len({(r["chapter"], r["chunk"], r["writer"]) for r in pilot["rows"]}) == len(pilot["rows"])  # no re-booked chunk


def test_manual_review_covers_every_new_live_set_and_quarantines_never_delete():
    d = W.db()
    live = [s["set_id"] for s in d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "imported_at": {"$gte": "2026-12-30T04"}, "status": "published",
                                                "reviewed.by": {"$ne": "p139 r4 hand review"}}, {"set_id": 1})]  # round 4 has its own hand review
    rev = {"mf-neetw-wc-" + ln.split()[1] for ln in (P136 / "review_decisions.txt").read_text().splitlines() if ln[:2] in ("K ", "D ", "Q ")}
    assert live and not set(live) - rev
    q = [x["set_id"] for r in d["match_neet_p134b_log"].find({"kind": "p136-review"}) for x in r["decisions"] if x["action"] == "quarantine"]
    # phase 139 v2 (owner, 31 Dec) restored some NCERT-only quarantines that are in the NMC 2026 syllabus; they keep the old record
    held = d[W.SETS].count_documents({"set_id": {"$in": q}, "status": "quarantined", "quarantine.why": {"$exists": True}})
    back = d[W.SETS].count_documents({"set_id": {"$in": q}, "status": "published", "restored.release": "p139-neet-plus", "restored.was.why": {"$exists": True}})
    assert q and held + back == len(set(q))


def test_sibling_pairs_loaded_and_neet_portal_off():
    d = W.db()
    assert d["match_conflicts"].count_documents({"sources": "p134b:sibling", "active": True}) >= 156
    flags = d["match_flags"].find_one({"_id": "portal"}) or d["match_flags"].find_one({}) or {}
    assert not flags.get("allow_neet")


def test_ncert_only_guard_retired_by_phase139():
    """iteration_147's NCERT-only guard was retired by the owner (31 Dec, Phase 139 v2): NEET Match scope is the NMC 2026 syllabus.
    The classifier stays (Wit Cards use it); the card pool now admits in-syllabus beyond-NCERT cards; the import step runs the
    P139 tile check instead (tests/test_phase139.py)."""
    from features.match import neet134
    assert not neet134.ncert_only({"ncert": "Beyond NCERT - NEET 2018 question"}) and neet134.ncert_only({"ncert": "NCERT Biology XI, 4.2"})
    src = Path(W.__file__).read_text()
    assert "ncert_only(src.get(c, {}), ch)" not in src and "tilecheck139.gate(good, ch" in src
    pool = neet134.cards(W.db(), "neet-bio-11-breathing-and-exchange-of-gases")
    assert pool and not any(c.get("not_in_neet") for c in pool)
