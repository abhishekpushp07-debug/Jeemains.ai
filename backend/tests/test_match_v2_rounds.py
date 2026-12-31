"""Phase 94c: rules 2.0.0 timed rounds - goldens (TS == Python), timer integrity, rotation."""
import json
import os

import pytest

from features.match import parity
from features.match.engine.v1 import MatchError
from features.match.engine.v2 import replay_round, time_limit_ms
from features.match.rounds import rotate

G = "/app/frontend/src/match/engine/test/golden_rules_v2.json"


@pytest.mark.skipif(not os.path.exists(G), reason="goldens not recorded")
def test_goldens_replay_exactly_in_python():
    g = json.load(open(G))
    r = parity.v2_check(g)
    assert r["vectors"] >= 80 and r["match"] == r["vectors"], r
    assert len({v["cat"] for v in g}) >= 8


@pytest.mark.skipif(not os.path.exists(G), reason="goldens not recorded")
def test_timer_integrity():
    g = json.load(open(G))
    v = next(x for x in g if len(x["log"]["moves"]) > 3)
    C = parity.CONTENT[v["content"]]
    for bad in ({**v["log"], "ms": [79] + v["log"]["ms"][1:]}, {**v["log"], "timeouts": v["log"]["timeouts"] + [0]}, {**v["log"], "ms": v["log"]["ms"][:-1]}):
        with pytest.raises(MatchError) as e:
            replay_round(bad, C, keep_events=False)
        assert e.value.code in ("bad_timer", "bad_moves")
    to = next(x for x in g if x["cat"] == "timeout")
    r, _, tos = replay_round(to["log"], parity.CONTENT[to["content"]], keep_events=False)
    assert tos == to["log"]["timeouts"] and r["limitMs"] == r["baseMs"] + 15000 * len(tos)
    assert time_limit_ms(1, "2.0.0") == 30000 and time_limit_ms(100, "2.0.0") == 129000 and time_limit_ms(1) == 300000  # phase 140: 3.0.0 = 300 s


def test_rotation_unseen_first_then_lru_and_failed_return():
    ids = [f"s{i}" for i in range(8)]
    d0 = rotate(ids, 3, {}, "p", "ch", 10, 0)
    assert len(d0) == 3 and d0 == rotate(ids, 3, {}, "p", "ch", 10, 0)  # deterministic
    seen = {s: {"last_round": 0, "failed_round": None} for s in d0}
    d1 = rotate(ids, 3, seen, "p", "ch", 10, 1)
    assert not set(d1) & set(d0)  # unseen first
    seen.update({s: {"last_round": 1, "failed_round": 1} for s in d1})
    d2 = rotate(ids, 3, seen, "p", "ch", 10, 2)
    assert not set(d2) & set(d1)  # a failure is not due the very next round
    d3 = rotate(ids, 3, seen, "p", "ch", 10, 3)
    assert set(d3) == set(d1)  # ... and returns within 3 rounds


def test_tv6_opening_fill_deck_cap_and_budget():
    """root 21 Dec re-tune: the opening seats every deck anchor + facts (ice tops up) to 55-70%; 4 facts/set from L31; budget."""
    import math
    from features.match.engine.core import TV6, cap_for, invariants, new_game
    from features.match.engine.v2 import make_round_config, deck_content
    from features.match.rounds import rotate
    for key, C in parity.CONTENT.items():
        ids = sorted(x["set_id"] for x in C)
        for L in (5, 31, 55, 80, 100):
            for seed in range(1, 8):
                deck = rotate(ids, cap_for(L), {}, "p", key, L, seed)
                cfg = make_round_config(seed, L, key, deck, seed)
                s, _ = new_game(deck_content(cfg, C), L, seed, tuning=6)
                n = sum(1 for t in s["board"] if t)
                assert 0.55 <= n / len(s["board"]) <= 0.70, (key, L, seed, n)
                assert not invariants(s, C)
                anchors = {t["set"] for t in s["board"] if t and t["kind"] == "anchor"}
                by = {x["set_id"]: x for x in C}
                keys = {by[a].get("lookalike_key") for a in anchors} - {None}
                texts = {f["text"].lower() for a in anchors for f in by[a]["fact_pool"]}
                for w in set(s["pool"]) - anchors:  # a deck anchor waits only for a look-alike / identical-text clash
                    assert by[w].get("lookalike_key") in keys or {f["text"].lower() for f in by[w]["fact_pool"]} & texts, (key, L, w)
                assert all(len(f) <= (4 if L >= 31 else 5) for f in s["facts"].values())
                mins = sum(1 if next(x for x in C if x["set_id"] == i).get("kind") == "question" else 2 for i in s["facts"])
                assert sum(len(f) for f in s["facts"].values()) <= max(mins, math.floor(TV6["budgetPerS"] * (29 + L)))
