"""JRN-9801/9802: srs/fact stats from server replay; tampered log writes nothing; no double count. Also JRN-9805/9806 Leitner via API."""
import copy
import pytest
from e1_tests.p98_helpers import guest, pid, start, finish, botlog, sets_of, db, LR, ist_today, plus, cleanup, c, M, CH


@pytest.fixture(scope="module", autouse=True)
def _clean():
    yield
    cleanup()


def test_outcomes_over_10_rounds_match_replay():
    today = ist_today()
    rounds = 0
    for n in range(12):
        h = guest("o")
        s = start(h, level=(40, 60, 95)[n % 3]).json()
        content = sets_of(s["config"])
        log, _ = botlog(s["config"], f"p98o{n}", 0.5 if n % 2 else 0.0)
        o = LR.outcomes(log, content)
        bad = copy.deepcopy(log); bad["ms"][0] = 79
        rb = finish(h, s, bad)
        assert rb.status_code == 422, rb.text
        assert all(db[x].count_documents({"player_id": pid(h)}) == 0 for x in (LR.SRS, LR.FACTS, LR.REFS))
        r = finish(h, s, log)
        assert r.status_code == 200, r.text
        rounds += 1
        srs = {x["set_id"]: x for x in db[LR.SRS].find({"player_id": pid(h)})}
        failed = {k for k, v in o["sets"].items() if v != "clean"}
        assert set(srs) == failed
        for x in srs.values():
            assert x["box"] == 1 and x["due_day"] == plus(today, 1) and x["last_result"] == o["sets"][x["set_id"]]
        assert db[LR.FACTS].count_documents({"player_id": pid(h)}) == len(o["facts"])
        before = list(db[LR.FACTS].find({"player_id": pid(h)}, {"_id": 0, "seen": 1, "set_id": 1, "fact_id": 1}))
        d2 = finish(h, s, log)  # P113: the same log again is an idempotent duplicate (200, duplicate: true), never a second count
        assert d2.status_code == 200 and d2.json().get("duplicate") is True, d2.text
        assert list(db[LR.FACTS].find({"player_id": pid(h)}, {"_id": 0, "seen": 1, "set_id": 1, "fact_id": 1})) == before
        assert all(f["seen"] == 1 for f in before)
    assert rounds >= 10


def test_leitner_moves_via_api():
    today = ist_today()
    h = guest("l")
    with c() as x:
        x.get(M + "/learning/due", params={"chapter_ids": CH}, headers=h)
    s = start(h, level=40).json()
    deck = s["config"]["deck_set_ids"]
    a, b = deck[0], deck[1]
    # our own srs rows: a due today (box1), b due in future (box 3)
    db[LR.SRS].insert_many([{"player_id": pid(h), "set_id": a, "chapter_id": CH, "anchor": "a", "box": 1, "due_day": today, "status": "queued", "history": []},
                            {"player_id": pid(h), "set_id": b, "chapter_id": CH, "anchor": "b", "box": 3, "due_day": plus(today, 5), "status": "queued", "history": []}])
    log, _ = botlog(s["config"], "p98clean", 0.0)
    o = LR.outcomes(log, sets_of(s["config"]))
    assert finish(h, s, log).status_code == 200
    ra, rb = db[LR.SRS].find_one({"player_id": pid(h), "set_id": a}), db[LR.SRS].find_one({"player_id": pid(h), "set_id": b})
    if o["sets"].get(a) == "clean":
        assert ra["box"] == 2 and ra["due_day"] == plus(today, 3), ra
    if o["sets"].get(b) == "clean":
        assert rb["box"] == 3 and rb["due_day"] == plus(today, 5), rb
    assert "clean" in (o["sets"].get(a), o["sets"].get(b)), o["sets"]
    # later unfinished resets to box 1
    db[LR.SRS].update_one({"player_id": pid(h), "set_id": a}, {"$set": {"box": 2}})
    for n in range(8):
        s2 = start(h, level=95).json()
        log2, _ = botlog(s2["config"], f"p98u{n}", 0.9, mean=7000)  # P140 tv7: 300 s rounds; a slow player runs out the clock
        o2 = LR.outcomes(log2, sets_of(s2["config"]))
        bad = [k for k, v in o2["sets"].items() if v == "unfinished"]
        if bad:
            db[LR.SRS].update_one({"player_id": pid(h), "set_id": bad[0]}, {"$set": {"box": 2, "due_day": plus(today, 3)}}, upsert=False)
            pre = db[LR.SRS].find_one({"player_id": pid(h), "set_id": bad[0]})
            assert finish(h, s2, log2).status_code == 200
            row = db[LR.SRS].find_one({"player_id": pid(h), "set_id": bad[0]})
            assert row["box"] == 1 and row["due_day"] == plus(today, 1), (pre, row)
            return
        db["match_sessions"].delete_many({"session_id": s2["session_id"]})
    pytest.fail("no unfinished set produced")
