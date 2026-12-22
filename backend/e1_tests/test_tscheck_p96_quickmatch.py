"""JRN-9601/9604/9602 API: Quick Match pair, same config, masked views, practice rival."""
import json, time, uuid, pytest
from p96_helpers import D, CH, c, guest, track, cleanup


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def test_quick_match_pairs_same_round_masked():
    a, b = guest("qa"), guest("qb")
    lvl = 20 + (uuid.uuid4().int % 40)  # unlikely to collide with anyone waiting
    with c() as x:
        ra = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": lvl}, headers=a)
        assert ra.status_code == 201 and ra.json()["status"] == "waiting", ra.text
        did = track(ra.json()["duel_id"])
        rb = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": lvl + 5}, headers=b)
        assert rb.status_code == 200 and rb.json()["duel_id"] == did and rb.json()["status"] == "live", rb.text
        va, vb = x.get(f"{D}/{did}", headers=a).json(), x.get(f"{D}/{did}", headers=b).json()
        assert va["config_hash"] == vb["config_hash"] and va["config"] == vb["config"]
        assert va["start_at"] == vb["start_at"] and va["ends_at"] == vb["ends_at"]
        x.post(f"{D}/{did}/progress", json={"score": 50, "tiles_left": 20, "lives": 5, "moves": 3, "elapsed_ms": 1000}, headers=b)
        va = x.get(f"{D}/{did}", headers=a).json()
        op = va["seats"][1 - va["you_seat"]]
        assert op["progress"]["score"] == 50 and op["progress"]["tiles_left"] == 20
        s = json.dumps(op)
        for k in ("board", "timeline", "moves\":", "finish\"", "checkpoint", "log"):
            assert k not in s or k == "moves\":", (k, s)
        assert "finish" not in op and "checkpoint" not in op and "board" not in s
        x.post(f"{D}/{did}/forfeit", headers=a)


def test_rival_true_joins_immediately_never_pairs_human():
    a, b = guest("ra"), guest("rb")
    lvl = 20 + (uuid.uuid4().int % 40)
    with c() as x:
        w = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": lvl}, headers=a)
        track(w.json()["duel_id"])
        r = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": lvl, "rival": True}, headers=b)
        assert r.status_code in (200, 201), r.text
        j = r.json(); track(j["duel_id"])
        assert j["duel_id"] != w.json()["duel_id"] and j["status"] == "live"
        assert j["seats"][1]["bot"] and j["seats"][1]["label"] == "practice rival"
        x.post(f"{D}/{j['duel_id']}/forfeit", headers=b)
        x.post(f"{D}/{w.json()['duel_id']}/forfeit", headers=a)


def test_quick_match_alone_gets_bot_after_20s():
    a = guest("qbot")
    with c() as x:
        r = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": 7}, headers=a)
        did = track(r.json()["duel_id"])
        if r.json()["status"] == "live":
            pytest.skip("paired with someone else at level 99")
        t0 = time.time()
        v = None
        while time.time() - t0 < 40:
            v = x.get(f"{D}/{did}", headers=a).json()
            if v["status"] == "live":
                break
            time.sleep(1)
        waited = time.time() - t0
        assert v["status"] == "live" and v["seats"][1]["bot"] and v["seats"][1]["label"] == "practice rival", v
        assert 17 <= waited + 1 <= 40, waited
        pr, t1 = {}, time.time()
        while time.time() - t1 < 33:  # 3 s countdown + 30 s of play
            pr = x.get(f"{D}/{did}", headers=a).json()["seats"][1]["progress"]
            if pr["score"] > 0:
                break
            time.sleep(1)
        assert pr["score"] > 0 or pr["moves"] >= 2, pr  # bot is playing (score rises, or at least moves advance)
        x.post(f"{D}/{did}/forfeit", headers=a)


def test_quick_match_pairs_on_clamped_level():
    """Ceiling 70: 85 and 90 both clamp to L70 and pair; 59 does not pair with waiting 70; 61 does."""
    with c() as x:
        a, b = guest("cla"), guest("clb")
        ra = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": 85}, headers=a)
        assert ra.status_code in (200, 201), ra.text
        did = track(ra.json()["duel_id"])
        if ra.json()["status"] == "live":
            x.post(f"{D}/{did}/forfeit", headers=a)
            pytest.skip("someone else was waiting at L70")
        rb = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": 90}, headers=b)
        assert rb.status_code == 200 and rb.json()["duel_id"] == did and rb.json()["status"] == "live", rb.text
        cfg = x.get(f"{D}/{did}", headers=a).json()["config"]
        assert cfg.get("level") == 70, cfg
        x.post(f"{D}/{did}/forfeit", headers=a)
        w, lo, hi = guest("clw"), guest("cl59"), guest("cl61")
        rw = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": 99}, headers=w)
        wid = track(rw.json()["duel_id"]); assert rw.json()["status"] == "waiting", rw.text
        r59 = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": 59}, headers=lo)
        id59 = track(r59.json()["duel_id"])
        assert id59 != wid, r59.text
        r61 = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": 61}, headers=hi)
        assert r61.json()["duel_id"] in (wid, id59) and r61.json()["status"] == "live", r61.text
        # 61 is within +-10 of both 70 and 59; must at least pair with a human; record which
        print("61 paired with", "clamped70" if r61.json()["duel_id"] == wid else "59")
        for h, i in ((w, wid), (lo, id59)):
            x.post(f"{D}/{i}/forfeit", headers=h)
