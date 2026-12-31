"""JRN-9701/9702/9704: solo + duel rewards paid once, match the calibrated table, RF stats untouched."""
import concurrent.futures as cf
import pytest
from p97_helpers import *


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def test_solo_clear_pays_table_once_rf_untouched():
    a = guest("rw")
    pid_of(a)
    before, rf0 = prof(a), rf_snapshot(a)
    s, body, res, sid = solo(a, 40, 0.0)  # P140 tv7: level 40 (a perfect level-20 clear can be < 6 moves = "too short")
    assert s == 200, body
    rw, v = body["reward"], body["result"]
    assert v["cleared"] and v["elapsed_ms"] >= 20000
    assert rw["xp"] == 40 + 160 + 80 * v["stars"] and rw["coins"] == 5 * v["stars"], (rw, v)
    after = prof(a)
    assert after.get("xp", 0) - before.get("xp", 0) == rw["xp"]
    assert after.get("coins", 0) - before.get("coins", 0) == rw["coins"]
    assert rf_snapshot(a) == rf0
    with c() as x:  # replay: refused, still one award
        again = x.post(f"{M}/sessions/{sid}/finish", json={"log": {}}, headers=a)
    assert again.status_code == 409
    assert db["rf_awards"].count_documents({"uid": uid(a), "ref": f"match:solo:{sid}"}) == 1


def test_short_round_pays_nothing():
    a = guest("rs")
    p0 = prof(a)
    with c() as x:  # a fast bot round, not stretched: < 20 s
        ss = x.post(M + "/sessions", json={"chapter_id": CH, "level": 20, "rules_version": "2.0.0"}, headers=a).json()
        MADE["sessions"].append(ss["session_id"])
        from features.match.duels import bot
        log = bot.play(ss["config"], sets_of(ss["config"]), "fast", 0.0, 150, jitter_ms=50)["log"]
        db["match_sessions"].update_one({"session_id": ss["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=60)}})
        r = x.post(f"{M}/sessions/{ss['session_id']}/finish", json={"log": log}, headers=a)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["result"]["elapsed_ms"] < 20000 or body["result"].get("moves", 99) < 6
    assert body["reward"]["zero_reason"] == "too short" and body["reward"]["xp"] == 0 and body["reward"]["coins"] == 0
    assert prof(a).get("xp", 0) == p0.get("xp", 0)


def test_duel_settled_20x_concurrently_pays_each_human_once():
    a, b = guest("da"), guest("db")
    v = pair(a, b)
    did = v["duel_id"]
    la, _ = botlog(v["config"], "s1", 0.0)
    lb, _ = botlog(v["config"], "s2", 0.6)
    backdate_duel(did, max(sum(la["ms"]), sum(lb["ms"])) / 1000 + 8)
    with c() as x:
        assert x.post(f"{D}/{did}/finish", json={"log": la}, headers=a).status_code == 200

    def hit(i):
        with c() as y:
            if i == 0:
                return y.post(f"{D}/{did}/finish", json={"log": lb}, headers=b).status_code
            return y.get(f"{D}/{did}", headers=a if i % 2 else b).status_code
    with cf.ThreadPoolExecutor(20) as ex:
        codes = list(ex.map(hit, range(20)))
    assert codes[0] == 200 and all(cd == 200 for cd in codes), codes
    with c() as x:  # reload on the result
        ga, gb = x.get(f"{D}/{did}", headers=a).json(), x.get(f"{D}/{did}", headers=b).json()
    assert ga["status"] == "settled"
    for h, g in ((a, ga), (b, gb)):
        n = db["match_payouts"].count_documents({"uid": uid(h), "ref": f"match:duel:{did}"})
        assert n == 1, (uid(h), n)
        rw = g["result"]["reward"]
        assert rw["xp"] in (160, 160 + 475), rw
