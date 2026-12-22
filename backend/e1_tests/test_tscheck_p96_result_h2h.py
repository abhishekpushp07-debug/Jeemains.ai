"""JRN-9605/9611/9607 API: verified result + winner rule, h2h both sides, rematch fresh deck, forfeit."""
import pytest
from p96_helpers import D, c, guest, track, cleanup, pair_code, log_for, wait_wall


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def test_both_finish_result_h2h_rematch():
    a, b = guest("ha"), guest("hb")
    v = pair_code(a, b)
    did = v["duel_id"]
    la, ra = log_for(v, seed=1, mistake=0.0)
    lb, rb = log_for(v, seed=2, mistake=0.5)
    wait_wall(v, max(sum(la["ms"]), sum(lb["ms"])))
    with c() as x:
        fa = x.post(f"{D}/{did}/finish", json={"log": la}, headers=a)
        assert fa.status_code == 200, fa.text
        fb = x.post(f"{D}/{did}/finish", json={"log": lb}, headers=b)
        assert fb.status_code == 200, fb.text
        res = fb.json()
        assert res["status"] == "settled"
        R = res["result"]
        assert R["seats"][0]["score"] == ra["score"] and R["seats"][1]["score"] == rb["score"]
        assert R["seats"][0]["from"] == "finish" == R["seats"][1]["from"]
        exp = next((k for k in ("cleared", "score", "stars", "elapsed_ms") if ra[k] != rb[k]), "tie")
        assert R["reason"] == exp, (R, ra, rb)
        ha, hb = x.get(f"{D}/{did}/h2h", headers=a).json(), x.get(f"{D}/{did}/h2h", headers=b).json()
        assert ha["played"] == hb["played"] == 1 and ha["wins"] == hb["losses"]
        rm = x.post(f"{D}/{did}/rematch", headers=a)
        assert rm.status_code == 201, rm.text
        nid = track(rm.json()["duel_id"])
        assert nid != did
        inbox = x.get(D + "/inbox", headers=b).json()["invites"]
        j = x.post(D + "/join", json={"code": [i for i in inbox if i["duel_id"] == nid][0]["code"]}, headers=b).json()
        assert j["config_hash"] != v["config_hash"] and j["config"]["seed"] != v["config"]["seed"]
        x.post(f"{D}/{nid}/forfeit", headers=a)
        ha2 = x.get(f"{D}/{nid}/h2h", headers=b).json()
        assert ha2["played"] == 2, ha2


def test_forfeit_opponent_wins():
    a, b = guest("xa"), guest("xb")
    v = pair_code(a, b)
    with c() as x:
        r = x.post(f"{D}/{v['duel_id']}/forfeit", headers=b).json()
        assert r["status"] == "settled" and r["result"]["reason"] == "forfeit" and r["result"]["winner_seat"] == 0
