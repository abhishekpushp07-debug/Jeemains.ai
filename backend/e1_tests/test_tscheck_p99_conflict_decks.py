"""JRN-9908 (API): conflict-aware decks for the 5 JEE chapters with the most active conflict pairs. tscheck-p99t guests only."""
import uuid
from collections import Counter
from datetime import datetime, timezone, timedelta
import pytest
from e1_tests.p97_helpers import db, c, M, D, botlog
from features.match.ceiling import cap_for
from features.match import identity

GUESTS = []
LEVELS = [5, 15, 25, 35, 45, 55, 65, 75, 85, 95]


def guest(tag):
    g = f"tscheck-p99t{tag}-{uuid.uuid4().hex[:8]}"
    GUESTS.append(g)
    return {"X-Guest-Id": g}


@pytest.fixture(scope="module", autouse=True)
def _cleanup():
    yield
    ids = [identity.mp_of("g:" + g) for g in GUESTS]
    uids = ["g:" + g for g in GUESTS]
    for n in db.list_collection_names():
        if n.startswith("match"):
            db[n].delete_many({"player_id": {"$in": ids}})
    for n in ("rf_profiles", "rf_awards", "rf_week_stats"):
        db[n].delete_many({"uid": {"$in": uids}})


def top5():
    cnt = Counter(p["chapter_id"] for p in db["match_conflicts"].find({"active": True}, {"chapter_id": 1}) if p["chapter_id"].startswith("jee-"))
    return [ch for ch, _ in cnt.most_common(5)]


def pairs(ch):
    return {frozenset((p["a"], p["b"])) for p in db["match_conflicts"].find({"active": True, "chapter_id": ch}, {"a": 1, "b": 1})}


def bad(deck, pr):
    return [tuple(p) for p in pr if p <= set(deck)]


def test_solo_decks_conflict_free_sizes_and_no_retired():
    chs = top5()
    assert len(chs) == 5
    retired = {x["set_id"] for x in db["match_v1_sets"].find({"status": "retired"}, {"set_id": 1})}
    viol, sizes, ret, verified = [], [], [], 0
    with c() as x:
        for ch in chs:
            pr = pairs(ch)
            h = guest("s")
            for i in range(20):
                lv = LEVELS[i % 10] + (i // 10)
                r = x.post(M + "/sessions", json={"chapter_id": ch, "level": lv, "rules_version": "2.0.0"}, headers=h)
                if r.status_code == 404:
                    continue
                assert r.status_code == 201, (ch, lv, r.text)
                s = r.json(); deck = s["deck_set_ids"]
                viol += [(ch, lv, b) for b in bad(deck, pr)]
                ret += [(ch, d) for d in deck if d in retired]
                if len(deck) != cap_for(lv):
                    sizes.append((ch, lv, len(deck), cap_for(lv)))
                if i % 5 == 0:  # finish a sample of rounds and check they verify
                    log, _ = botlog(s["config"], uuid.uuid4().hex, 0.0, 900)
                    back = sum(log["ms"]) / 1000 + 10
                    db["match_sessions"].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=back)}})
                    f = x.post(f"{M}/sessions/{s['session_id']}/finish", json={"log": log}, headers=h)
                    assert f.status_code == 200, f.text
                    assert f.json().get("verified", True) is not False, f.text[:300]
                    verified += 1
    assert not viol, viol[:5]
    assert not ret, ret[:5]
    assert not sizes, sizes[:5]
    assert set(cap_for(l) for l in LEVELS) == {3, 4, 5}
    assert verified >= 15


def test_duels_vs_practice_rival_conflict_free():
    chs = top5()
    with c() as x:
        for i in range(5):
            ch = chs[i]; h = guest("d")
            r = x.post(D + "/quick-match", json={"chapter_ids": [ch], "level": 20 + i * 15, "rival": True}, headers=h)
            assert r.status_code in (200, 201), r.text
            j = r.json()
            assert j["seats"][1]["bot"]
            deck = j["config"]["deck_set_ids"]
            assert not bad(deck, pairs(ch)), (ch, deck)
            x.post(f"{D}/{j['duel_id']}/forfeit", headers=h)


def test_revise_round_if_due():
    ch = top5()[0]
    h = guest("r")
    with c() as x:
        r = x.post(M + "/sessions", json={"chapter_id": ch, "level": 40, "rules_version": "2.0.0", "revise": True}, headers=h)
        if r.status_code == 409:
            pytest.skip("nothing due for a fresh guest (expected 409 nothing_due)")
        assert r.status_code == 201, r.text
        assert not bad(r.json()["deck_set_ids"], pairs(ch))
