"""JRN-9608 API: replay-only scoring, bad_timer, too_late, not_your_duel, progress display-only."""
import copy, time, pytest
from datetime import datetime, timedelta, timezone
from p96_helpers import D, c, guest, cleanup, pair_code, log_for, wait_wall, _db


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def test_integrity_rules():
    a, b, z = guest("ia"), guest("ib"), guest("iz")
    v = pair_code(a, b)
    did = v["duel_id"]
    log, real = log_for(v, seed=3)
    with c() as x:
        # move before start_at (we are inside the 3 s countdown)
        early = x.post(f"{D}/{did}/checkpoint", json={"log": dict(log, moves=log["moves"][:3], ms=log["ms"][:3])}, headers=a)
        assert early.status_code == 422 and early.json()["error"]["code"] == "bad_timer", early.text
        # someone else's duel
        nz = x.post(f"{D}/{did}/finish", json={"log": log}, headers=z)
        assert nz.status_code == 403 and nz.json()["error"]["code"] == "not_your_duel", nz.text
        # progress is display only
        p = x.post(f"{D}/{did}/progress", json={"score": 99999, "tiles_left": 0, "lives": 5, "moves": 1, "elapsed_ms": 1}, headers=b)
        assert p.status_code == 200
        # log clock longer than the wall clock
        fast = x.post(f"{D}/{did}/finish", json={"log": log}, headers=a)
        if sum(log["ms"]) > 5000:
            assert fast.status_code == 422 and fast.json()["error"]["code"] == "bad_timer", fast.text
        wait_wall(v, sum(log["ms"]))
        infl = copy.deepcopy(log)
        infl["summary"] = {"score": 99999, "stars": 3, "cleared": True}
        f = x.post(f"{D}/{did}/finish", json={"log": infl}, headers=a)
        if f.status_code == 200:
            mine = f.json()["seats"][f.json()["you_seat"]]["finish"]
            assert mine["score"] == real["score"] != 99999
        else:
            assert f.status_code in (400, 422), f.text
            f = x.post(f"{D}/{did}/finish", json={"log": log}, headers=a)
            assert f.status_code == 200 and f.json()["seats"][0]["finish"]["score"] == real["score"]
        # B tampered: different config
        bad = copy.deepcopy(log); bad["config"]["level"] = 99
        assert x.post(f"{D}/{did}/finish", json={"log": bad}, headers=b).json()["error"]["code"] == "config_mismatch"
        # force ends_at into the past on OUR duel, then a finish is too late
        _db["match_duels"].update_one({"duel_id": did}, {"$set": {"ends_at": datetime.now(timezone.utc) - timedelta(seconds=1)}})
        late = x.post(f"{D}/{did}/finish", json={"log": log}, headers=b)
        assert late.status_code == 409 and late.json()["error"]["code"] == "too_late", late.text
        fin = x.get(f"{D}/{did}", headers=a).json()
        assert fin["status"] == "settled" and fin["result"]["seats"][1]["score"] != 99999
