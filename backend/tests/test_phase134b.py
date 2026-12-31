# Phase 134b: the NEET Match writer pipeline (Emergent key since the owner's 29 Dec change) on a MOCKED client (no network, no spend),
# in a scratch database.
import asyncio
import json
import os
from types import SimpleNamespace

import pytest
from pymongo import MongoClient

from features.llm import provider
from features.match import neet134b as W

CH = "neet-bio-11-cell-the-unit-of-life"


@pytest.fixture()
def scratch(monkeypatch, tmp_path):
    real = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    name = os.environ["DB_NAME"] + "_pytest_p134b"
    MongoClient(os.environ["MONGO_URL"]).drop_database(name)
    d = MongoClient(os.environ["MONGO_URL"])[name]
    cs = [c for c in W.cards(real, CH)][:3]
    assert len(cs) == 3
    d["witcards"].insert_many([dict(c) for c in cs])
    monkeypatch.setattr(W, "db", lambda: d)
    monkeypatch.setattr(W, "WORK", tmp_path)
    monkeypatch.setattr(W, "chapters", lambda: {CH: "Botany"})
    monkeypatch.setenv("EMERGENT_LLM_KEY", "sk-emergent-test-not-real")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-proj-test-not-real")  # Change 2: round 2 runs on OpenAI directly

    async def no_network(*a, **k):
        raise AssertionError("a test must never reach the network")
    monkeypatch.setattr(W, "call", no_network)
    for f in ("complete", "anthropic_text"):  # never via the Anthropic -> OpenAI -> Emergent router chain
        monkeypatch.setattr(provider, f, lambda *a, **k: (_ for _ in ()).throw(AssertionError("Anthropic/router path must never run")))
    yield d, cs
    MongoClient(os.environ["MONGO_URL"]).drop_database(name)


def _quote(c, n=6):
    for k in ("gist", "core", "shortcut", "insight"):
        if c.get(k) and len(c[k].split()) >= n:
            return " ".join(c[k].split()[:n])
    raise AssertionError("card without text")


@pytest.mark.skip(reason="superseded by Phase 136: round 3 runs on the Emergent key only (tests/test_phase136.py)")
def test_pauses_without_a_key_and_books_nothing(scratch, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY")
    with pytest.raises(W.Paused):
        W.ask(W.HAIKU, "x", 10, "t")
    st = W.status()
    assert st["state"] == "paused" and "not set" in st["reason"] and st["spent"] == 0 and st["anthropic_usd"] == 0


def test_run_refuses_before_calibration(scratch):
    assert W.run()["state"] == "blocked"


@pytest.mark.skip(reason="superseded by Phase 136: round 3 runs on the Emergent key only (tests/test_phase136.py)")
def test_out_of_credit_pauses_cleanly(scratch, monkeypatch):
    class RateLimitError(Exception):
        pass
    n = []

    async def broke(*a, **k):
        n.append(1)
        raise RateLimitError("Error code: 429 - You exceeded your current quota (insufficient_quota)")
    monkeypatch.setattr(W, "call", broke)
    with pytest.raises(W.Paused):
        W.ask(W.HAIKU, "x", 10, "t")
    assert "OpenAI credit / quota" in W.status()["reason"] and n == [1] and W.spent() == 0  # quota: no retry, nothing booked

    class APITimeoutError(Exception):
        pass

    async def slow(*a, **k):
        n.append(2)
        raise APITimeoutError("Request timed out.")
    monkeypatch.setattr(W, "call", slow)
    real_sleep = W.asyncio.sleep
    monkeypatch.setattr(W.asyncio, "sleep", lambda s: real_sleep(0))
    with pytest.raises(W.Paused):
        W.ask(W.HAIKU, "x", 10, "t")
    assert n.count(2) == 3 and W.status()["reason"] == "OpenAI call failed (APITimeoutError)"  # 2 retries, then a clean pause


@pytest.mark.skip(reason="superseded by Phase 136: round 3 runs on the Emergent key only (tests/test_phase136.py)")
def test_mocked_chapter_writes_checks_imports_and_reverts(scratch, monkeypatch):
    d, cs = scratch
    a, b, c = cs
    writer = {"anchors": ["Alpha organelle", "Beta organelle"], "sets": [
        {"anchor": "Alpha organelle", "kind": "structure", "card_id": a["id"], "level": "easy", "level_reason": "direct line",
         "facts": [{"tile": "Contains own circular DNA", "source_quote": _quote(a)}, {"tile": "Produces 2 ATP per glucose", "source_quote": _quote(a, 5)},
                   {"tile": "is like a light bulb", "source_quote": _quote(a)},
                   {"tile": "Produces 2 ATP net per glucose", "source_quote": _quote(a, 5)}], "learned_line": "Alpha organelle has DNA."},
        {"anchor": "Criteria", "kind": "concept", "card_id": b["id"], "level": "easy", "level_reason": "x",
         "facts": [{"tile": "Two membranes enclose the lumen", "source_quote": _quote(b)}, {"tile": "Ribosomes are 70S type here", "source_quote": "NOT IN THE CARD"}]}]}
    calls = []

    async def fake(model, system, messages, max_tokens, *, with_usage=False, temperature=None):
        p = messages[0]["content"][-1]["text"]
        calls.append(model)
        if "content designer" in p:
            out = json.dumps(writer)
        elif "You fix Match tiles" in p:  # rescue pass: the fragment "is like a light bulb" is form-only -> no faithful rewrite
            out = json.dumps({"tiles": []})
        else:
            sets = json.loads(p.split("SETS:\n", 1)[1])
            out = json.dumps({"verdicts": [{"set": s["set"], "anchor_ok": "yes", "facts": [dict(i=f["i"], correct="yes", grounded="yes", only_here="yes",
                              standalone="yes", no_giveaway="yes", also_fits=None, why="ok") for f in s["facts"]]} for s in sets]})
        return out, SimpleNamespace(input_tokens=1000, output_tokens=500)
    monkeypatch.setattr(W, "call", fake)
    (W.WORK / f"calibration_{W.HAIKU}.json").write_text(json.dumps({"pass": True}))
    st = W.run([CH])
    assert st["state"] == "done" and st["chapters_done"] == 1 and st["anthropic_usd"] == 0 and st["openai_usd"] == st["spent"] > 0
    live = list(d["match_v1_sets"].find({"chapter_id": CH, "status": "published"}, {"_id": 0}))
    assert [x["set_id"] for x in live] == ["mf-neetw-" + a["id"]] and live[0]["exams"] == ["NEET"]
    assert [f["text"] for f in live[0]["fact_pool"]] == ["Contains own circular DNA", "Produces 2 ATP per glucose"]
    assert all(f["verify"]["ok"] and f["fact_id"].startswith("mf-neetw-") for f in live[0]["fact_pool"])
    g = [q for r in d[W.SIDE].find({"guard_quarantine": {"$exists": True}}) for q in r["guard_quarantine"]]
    assert any("guard tile" in q["why"] for q in g) and any("guard anchor" in q["why"] for q in g)  # fragment + generic anchor
    assert any(q.get("tile") == "Produces 2 ATP net per glucose" and "too long" in q["why"] for q in g)  # board limit: <= 28 visible chars
    assert calls[0] == W.SONNET and W.HAIKU in calls  # writer Sonnet; checker Haiku first
    sp = list(d[W.SPEND].find({}, {"_id": 0}))
    assert sp and abs(sum(r["usd"] for r in sp) - sum((1000 * W.PRICE[r["model"]][0] + 500 * W.PRICE[r["model"]][1]) / 1e6 for r in sp)) < 1e-9
    assert W._flip("retired", "published") == 1 and d["match_v1_sets"].count_documents({"chapter_id": CH, "status": "published"}) == 0
    assert W._flip("published", "retired") == 1
    n = len(calls)
    assert W.run([CH])["chapters_done"] == 1 and len(calls) == n  # checkpointed: a re-run calls nothing new


def test_packs_prebuild_and_estimate_without_any_model_call(scratch, monkeypatch):
    d, cs = scratch

    async def never(*a, **k):
        raise AssertionError("packs must not call a model")
    monkeypatch.setattr(W, "call", never)
    tot = W.packs()
    rec = json.loads((W.WORK / "packs" / f"{CH}.json").read_text())
    assert tot["chapters"] == 1 and rec["cards"] == 3 and rec["chunks"] == [[c["id"] for c in sorted(cs, key=lambda c: (len(c.get("title") or ""), c["id"]))]]
    assert 0 < rec["first_chunk_usd"] == rec["all_chunks_usd"] and W.status()["estimate"]["first_chunk_per_chapter_usd"] == round(rec["first_chunk_usd"], 2)
    assert W.estimate(40000, 40)["usd"] > W.estimate(4000, 4)["usd"]


def test_breadth_order_spreads_chunk_one_across_subtopics_in_proportion():
    def c(i, sub, title):
        return {"id": f"wc-{i:03d}", "subtopic_id": sub, "title": title}
    cs = [c(i, "s1", f"Mitochondrion {i}") for i in range(60)] + [c(100 + i, "s2", f"Ribosome {i}") for i in range(30)] \
        + [c(200 + i, "s3", f"Nucleolus {i}") for i in range(9)] + [c(300, "s4", "Centriole")]
    o = W.breadth_order(cs)
    head = [x["subtopic_id"] for x in o[:W.CHUNK]]
    assert sorted(x["id"] for x in o) == sorted(x["id"] for x in cs) and len(head) == 40
    assert {k: head.count(k) for k in ("s1", "s2", "s3", "s4")} == {"s1": 24, "s2": 12, "s3": 3, "s4": 1}


@pytest.mark.skip(reason="superseded by Phase 136: round 3 runs on the Emergent key only (tests/test_phase136.py)")
def test_round2_calls_openai_directly_with_exact_ids_and_list_prices(scratch, monkeypatch):
    seen = []

    async def oa(model, system, messages, max_tokens=2048, *, with_usage=False, model_id=None):
        seen.append((model, model_id, max_tokens))
        return '{"ok": true}', SimpleNamespace(input_tokens=1000, output_tokens=100, cache_read_input_tokens=200, provider="openai")
    monkeypatch.setattr(provider, "openai_text", oa)
    monkeypatch.setattr(W, "call", W.openai_call)
    assert W.ask(W.HAIKU, "x", 10, "t") == '{"ok": true}' and W.ask(W.SONNET, "x", 10, "t") == '{"ok": true}'
    assert seen == [("gpt-6.2-sol", "gpt-6.2-sol", 10)] * 2  # owner order: Sol for writer, first pass and strict checker
    sol = (800 * 2.0 + 200 * 0.10 + 100 * 10.0) / 1e6  # $2 in / $0.10 cached / $10 out per 1M
    assert W.spent() == round(2 * sol, 4) and W.BUCKET == "neet-match-openai" and W.R1_BUCKET == "neet-match-emergent"
    assert W.PRICE["gpt-5.5"] == (5.0, 30.0, 0.50)  # pre-switch round-2 rows keep their price


@pytest.mark.skip(reason="superseded by Phase 136: round 3 runs on the Emergent key only (tests/test_phase136.py)")
def test_round2_writer_prompt_has_lessons_and_siblings(scratch, monkeypatch):
    d, cs = scratch
    got = []
    monkeypatch.setattr(W, "ask", lambda model, p, mt, tag: got.append((model, p)) or '{"sets": []}')
    W.write_chunk(CH, "Botany", "T", "11", cs[:1], ["Alpha organelle"])
    model, p = got[0]
    assert model == "gpt-6.2-sol" and "No non-NCERT trivia" in p and "worked-exercise anchors" in p and "SIBLING ANCHOR PAIRS" in p
    assert "at most 28 characters" in p and "anchor is at most 24 characters" in p


def test_round2_order_botany_zoology_then_6_to_8():
    import features.match.neet134b as M
    order = [c for c, _ in M.chapter_order()]
    subj = M.chapters()
    first_non_bot = next(i for i, c in enumerate(order) if subj[c] != "Botany")
    assert all(subj[c] == "Botany" for c in order[:first_non_bot]) and subj[order[first_non_bot]] == "Zoology"


def test_composer_prefers_3_tile_sets_on_neet_only():
    """root 30 Dec: NEET decks prefer 3+ tile sets when the window holds a full deck of them; JEE decks are unchanged."""
    from features.match.rounds import rich_ids, rotate
    pool = [{"set_id": f"s{i}", "fact_pool": [{}] * (3 if i % 2 else 2)} for i in range(10)]
    win = [x["set_id"] for x in pool]
    rich = rich_ids(pool, win, 3, ["neet-bio-11-x"])
    assert rich == {"s1", "s3", "s5", "s7", "s9"} and rich_ids(pool, win, 3, ["jee-phy-11-x"]) is None
    assert rich_ids(pool, win, 6, ["neet-bio-11-x"]) is None  # not enough 3-tile sets for a full deck: plain rotation
    deck = rotate(win, 3, {}, "p", "neet-bio-11-x", 20, 0, rich=rich)
    assert set(deck) <= rich
    seen = {s: {"last_round": 0} for s in deck}
    assert rich - set(deck) <= set(rotate(win, 3, seen, "p", "neet-bio-11-x", 20, 1, rich=rich))  # unseen 3-tile sets before 2-tile ones
    assert rotate(win, 3, {}, "p", "k", 20, 0) == rotate(win, 3, {}, "p", "k", 20, 0, rich=None)  # JEE: exactly as before


def test_neet_sibling_pairs_never_share_a_board():
    """root 30 Dec (iteration_140): reviewed NEET sibling anchors are active conflict pairs, so no deck (solo, revise, duels,
    rooms) deals both; JEE pairs are untouched and w10's rebuild cannot deactivate them."""
    from features.match.conflicts import CONFLICTS, compatible
    from content_build.quality import db as sdb
    d = sdb()
    sib = list(d[CONFLICTS].find({"sources": "p134b:sibling", "active": True}, {"_id": 0}))
    assert len(sib) >= 80 and all(p["chapter_id"].startswith("neet-") and p["a"].startswith("mf-neetw-") for p in sib)
    for pair in [("phy12-roaoi-v3-043", "phy12-roaoi-v3-070"), ("phy12-ac-v3-019", "phy12-ac-v3-026")]:
        a, b = sorted("mf-neetw-wc-" + x for x in pair)
        assert any(p["a"] == a and p["b"] == b for p in sib), pair
    p = sib[0]
    cmap = {p["a"]: {p["b"]}, p["b"]: {p["a"]}}  # what conflict_map returns for these ids
    assert compatible([p["a"], p["b"], "x"], cmap) == [p["a"], "x"]  # the greedy pick skips the sibling
    assert d[CONFLICTS].count_documents({"sources": "p134b:sibling", "chapter_id": {"$regex": "^jee-"}}) == 0
    src = open("features/match/w10.py").read()
    assert '"sources": {"$ne": "p134b:sibling"}' in src


def test_recheck_sol_summary_rebuilt_from_stored_reasons_without_model_calls(scratch):
    d, _ = scratch
    (W.WORK / "r1_published.json").write_text(json.dumps(["mf-neetw-r1"]))
    (W.WORK / "release.json").write_text(json.dumps({"release": W.REL, "published": ["mf-neetw-r1", "mf-neetw-q", "mf-neetw-k"], "quarantined": []}))
    d[W.SETS].insert_many([
        {"set_id": "mf-neetw-r1", "chapter_id": CH, "status": "published"},
        {"set_id": "mf-neetw-k", "chapter_id": CH, "status": "published"},
        {"set_id": "mf-neetw-q", "chapter_id": CH, "status": "quarantined",
         "quarantine": {"at": "2026-12-30T09:02:41+00:00", "why": ["recheck-sol: anchor not confirmed"]}}])
    assert W.recheck_sol_log() == {"checked": 2, "quarantine": 1, "kept live": 1}
    e = d[W.SIDE].find_one({"kind": "recheck-sol"})
    assert {x["set_id"]: x["action"] for x in e["log"]} == {"mf-neetw-q": "quarantine", "mf-neetw-k": "kept live"}
    rel = json.loads((W.WORK / "release.json").read_text())
    assert rel["published"] == ["mf-neetw-r1", "mf-neetw-k"] and rel["quarantined"] == ["mf-neetw-q"]
    assert W.recheck_sol_log()["skipped"] == "already logged"  # idempotent

