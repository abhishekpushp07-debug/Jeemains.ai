"""Phase 99 (W10): anchor-conflict pairs never share a round (root 22 Dec, step 2).
1) every JEE chapter of the live content (read only): 1,000 random decks each through the real window + rotate -> 0 pairs,
   deck size unchanged; 2) on the isolated DB (_pytest_match98, the phase-98 fixtures): solo, revise and every
   D.make_round deck obey the pairs, and a round dealt with pairs replays and verifies."""
import random
from collections import defaultdict

import pytest
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.match import conflicts as CF
from features.match.engine.core import cap_for, content_ceiling, level_window
from features.match.rounds import rotate, spare_ids
from tests.test_match_phase98 import CH, H, D, LR, SETS, env, pack, pydb, queue, solo  # noqa: F401  (fixtures reused)


def test_1000_random_decks_per_chapter_have_no_conflicting_pair_and_keep_their_size():
    live = MongoClient(MONGO_URL)[DB_NAME]
    sets = list(live[SETS].find({"status": "published", "exams": "JEE"}, {"_id": 0}))
    pairs = list(live[CF.CONFLICTS].find({"active": True}, {"_id": 0, "a": 1, "b": 1}))
    assert len(pairs) >= 100, "build the pairs first: python -m features.match.w10 conflicts"
    cmap = defaultdict(set)
    for p in pairs:
        cmap[p["a"]].add(p["b"])
        cmap[p["b"]].add(p["a"])
    by_ch = defaultdict(list)
    for x in sets:
        by_ch[x["chapter_id"]].append(x)
    rnd, decks, short, hit = random.Random(99), 0, 0, 0
    for ch, pool in sorted(by_ch.items()):
        ceil = content_ceiling(pool)
        for _ in range(1000):
            level = rnd.randint(1, 100)
            cap = cap_for(level)
            window = sorted(x["set_id"] for x in level_window(pool, min(level, ceil), cap)["sets"])
            seen = {s: {"last_round": rnd.randint(0, 30)} for s in rnd.sample(window, rnd.randint(0, len(window)))}
            plain = rotate(window, cap, seen, f"p{decks}", "k", level, decks % 40)
            spare = spare_ids(pool, window, level)
            near = set(window) | set(spare)
            got = rotate(window, cap, seen, f"p{decks}", "k", level, decks % 40, {k: v & near for k, v in cmap.items() if k in near}, (), spare)
            decks += 1
            hit += sum(1 for a in got for b in got if a < b and b in cmap.get(a, ()))
            short += len(got) < len(plain)
    assert decks == 1000 * len(by_ch) and hit == 0
    assert short == 0, f"{short} decks came out smaller than before"


@pytest.mark.asyncio
async def test_every_deck_builder_obeys_pairs_and_the_round_still_replays(env, monkeypatch):
    c, db = env
    monkeypatch.setattr(CF, "get_db", D.get_db)
    ids = sorted(x["set_id"] for x in pack(db))
    pairs = [(ids[i], ids[i + 1]) for i in range(0, len(ids) - 1, 2)]  # every set paired with its neighbour: dense on purpose
    db[CF.CONFLICTS].delete_many({})
    db[CF.CONFLICTS].insert_many([{"pair_id": CF.pair_id(a, b), "chapter_id": CH, "a": a, "b": b, "reasons": ["test"], "sources": ["test"], "active": True} for a, b in pairs])
    bad = {frozenset(p) for p in pairs}

    def clean(deck):
        return not any(frozenset((a, b)) in bad for a in deck for b in deck if a < b)
    for n in range(20):  # solo over the ladder
        s = (await c.post("/sessions", json={"chapter_id": CH, "level": 1 + n * 5, "rules_version": "2.0.0"}, headers=H["E"])).json()
        assert clean(s["deck_set_ids"]) and len(s["deck_set_ids"]) == len(set(s["deck_set_ids"]))
    for n in range(40):  # duels, rooms, gang wars, cups and Cup Night all deal through D.make_round
        rd = await D.make_round(f"md_cf{n}", [CH], 1 + (n * 13) % 100)
        assert rd["config"]["deck_set_ids"] and clean(rd["config"]["deck_set_ids"])
    db["match_v2_seen"].delete_many({})
    db["match_sessions"].delete_many({})
    queue(db, "F", [(i, "2026-12-20") for i in ids[:6]])  # six due sets, three conflicting pairs among them
    s = (await c.post("/sessions", json={"chapter_id": CH, "level": 40, "rules_version": "2.0.0", "revise": True}, headers=H["F"])).json()
    assert clean(s["deck_set_ids"]) and clean(s["revise_set_ids"])
    s, log = await solo(c, db, "G", level=30, seed="cf")  # a round dealt under pairs replays and verifies
    r = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log}, headers=H["G"])
    row = db["match_sessions"].find_one({"session_id": s["session_id"]})
    assert r.status_code == 200 and row["status"] == "finished" and row["verified"]["score"] is not None, r.text
    assert clean(row["config"]["deck_set_ids"])
    db[CF.CONFLICTS].delete_many({})

