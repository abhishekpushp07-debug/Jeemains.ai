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
    live = [s["set_id"] for s in d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "imported_at": {"$gte": "2026-12-30T04"}, "status": "published"}, {"set_id": 1})]
    rev = {"mf-neetw-wc-" + ln.split()[1] for ln in (P136 / "review_decisions.txt").read_text().splitlines() if ln[:2] in ("K ", "D ", "Q ")}
    assert live and not set(live) - rev
    q = [x["set_id"] for r in d["match_neet_p134b_log"].find({"kind": "p136-review"}) for x in r["decisions"] if x["action"] == "quarantine"]
    assert q and d[W.SETS].count_documents({"set_id": {"$in": q}, "status": "quarantined", "quarantine.why": {"$exists": True}}) == len(set(q))


def test_sibling_pairs_loaded_and_neet_portal_off():
    d = W.db()
    assert d["match_conflicts"].count_documents({"sources": "p134b:sibling", "active": True}) >= 156
    flags = d["match_flags"].find_one({"_id": "portal"}) or d["match_flags"].find_one({}) or {}
    assert not flags.get("allow_neet")


def test_ncert_only_guard_card_pool_and_live_pool():
    """iteration_147: a "Beyond NCERT" card (the PYQ cards) never feeds a NEET set; no live set comes from one."""
    from features.match import neet134
    assert not neet134.ncert_only({"ncert": "Beyond NCERT - NEET 2018 question"}) and neet134.ncert_only({"ncert": "NCERT Biology XI, 4.2"})
    d = W.db()
    pool = neet134.cards(d, "neet-bio-11-breathing-and-exchange-of-gases")
    assert pool and all(neet134.ncert_only(c) for c in pool)
    sets = list(d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"source_card_ids": 1, "chapter_id": 1, "ncert_review": 1}))
    cm = {c["id"]: c for c in d["witcards"].find({"id": {"$in": [c for s in sets for c in s["source_card_ids"]]}}, {"id": 1, "ncert": 1})}
    assert not [s for s in sets for c in s["source_card_ids"] if neet134.BEYOND.search(str(cm.get(c, {}).get("ncert") or ""))]
    # an old-edition / lab-manual card the guard would refuse is live only after the manual check, with its current location noted
    odd = [s for s in sets if not all(neet134.ncert_only(cm.get(c, {}), s["chapter_id"]) for c in s["source_card_ids"])]
    assert all((s.get("ncert_review") or {}).get("note") for s in odd), [s["_id"] for s in odd if not s.get("ncert_review")][:5]
    assert "ncert_only(src.get(c, {}), ch)" in Path(W.__file__).read_text()  # the import step refuses them too
    # root (31 Dec): the rationalised edition only, and lab-manual cards only for the NEET practical units
    assert not neet134.ncert_only({"ncert": "NCERT (pre-2023 edition), 1.1 What is 'Living'?"})
    assert not neet134.ncert_only({"ncert": "NCERT Biology Lab Manual (XI), Exercise 11"}, "neet-bio-11-morphology-of-flowering-plants")
    assert neet134.ncert_only({"ncert": "NCERT Physics Lab Manual (Class XI), Exp 1"}, "neet-phy-12-experimental-skills")
    assert neet134.ncert_only({"ncert": "NCERT Chemistry Lab Manual, 1.5"}, "neet-chem-12-principles-related-to-practical-chemistry")
