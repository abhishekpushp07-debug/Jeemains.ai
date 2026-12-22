"""JRN-9812..9815: report 201/dup/limit, 3 real reporters pause, test players don't, paused not dealt, CLI keep un-pauses."""
import subprocess
import pytest
from e1_tests.p98_helpers import guest, pid, start, db, LR, cleanup, c, M, CH, sets_of


@pytest.fixture(scope="module", autouse=True)
def _clean():
    yield
    cleanup()
    db[LR.AUDIT].delete_many({"by": "tester: e2e"})


def tiles():
    s = start(guest("x"), level=40).json()
    out = []
    for x in sorted(sets_of(s["config"]), key=lambda x: x["set_id"]):
        out += [(x["set_id"], f["fact_id"]) for f in x["fact_pool"]]
    return out


def rep(h, sid, fid, reason="unclear"):
    with c() as x:
        return x.post(M + "/learning/report", json={"set_id": sid, "fact_id": fid, "reason": reason, "note": "tscheck p98 please ignore"}, headers=h)


def test_report_dup_limit():
    t = tiles()[-25:]
    h = guest("r")
    r = rep(h, *t[0])
    assert r.status_code == 201 and r.json()["message"] == "Thanks — we'll check this tile."
    r = rep(h, *t[0])
    assert r.status_code == 409 and r.json()["error"]["message"] == "You already reported this tile"
    for sid, fid in t[1:20]:
        assert rep(h, sid, fid).status_code == 201
    r = rep(h, *t[20])
    assert r.status_code == 429 and r.json()["error"]["message"] == "Report limit reached for today"
    assert db[LR.PAUSED].count_documents({"set_id": {"$in": [x[0] for x in t]}, "status": "paused"}) == 0  # one test player never pauses


def test_three_real_reporters_pause_and_cli_keep():
    t = tiles()
    sid, fid = t[3]
    assert not db[LR.PAUSED].find_one({"set_id": sid, "status": "paused"}), "pre-paused set; pick another"
    for i in range(3):  # test players
        assert rep(guest("t"), sid, fid).status_code in (201,)
    assert not db[LR.PAUSED].find_one({"set_id": sid, "status": "paused"})
    reals = [guest("", prefix="e2e98-") for _ in range(3)]
    assert rep(reals[0], sid, fid).status_code == 201
    assert rep(reals[0], sid, fid).status_code == 409  # repeat reporter
    assert rep(reals[1], sid, fid).status_code == 201
    assert not db[LR.PAUSED].find_one({"set_id": sid, "status": "paused"})
    assert rep(reals[2], sid, fid).status_code == 201
    assert db[LR.PAUSED].find_one({"set_id": sid, "status": "paused"})
    h = guest("d")
    for lv in (10, 40, 70, 95, 25, 55):
        s = start(h, level=lv).json()
        assert sid not in s["config"]["deck_set_ids"]
    with c() as x:
        for lv in (20, 60):
            v = x.post(M + "/duels/quick-match", json={"chapter_ids": [CH], "level": lv, "rival": True}, headers=h).json()
            d = db["match_duels"].find_one({"duel_id": v["duel_id"]})
            assert sid not in d["config"]["deck_set_ids"]
            db["match_duels"].delete_one({"duel_id": v["duel_id"]})
    out = subprocess.run(["python", "-m", "features.match.reports", "resolve", sid, "keep", "--by", "tester: e2e"], cwd="/app/backend", capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert db[LR.PAUSED].find_one({"set_id": sid})["status"] == "kept"
    db[LR.PAUSED].delete_one({"set_id": sid, "status": "kept"})
    db[LR.REPORTS].delete_many({"set_id": sid, "note": "tscheck p98 please ignore"})
