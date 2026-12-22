"""JRN-9708: Match room of up to 5 - invites, block check, code join, rivals, shared config, ranking, pay once, too few players, strip delay."""
import json, statistics, time
import pytest
from websockets.sync.client import connect
from p97_helpers import *

R = M + "/rooms"


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def _room(h):
    with c() as x:
        r = x.post(R, json={"chapter_ids": [CH], "level": 20}, headers=h)
    assert r.status_code == 201, r.text
    MADE["rooms"].append(r.json()["room_id"])
    return r.json()


def test_room_flow_rank_pay_once_and_strip_delay():
    H, F1, F2, X, N = (guest(t) for t in ("rh", "r1", "r2", "rx", "rn"))
    for f in (F1, F2, X):
        befriend(H, f)
    with c() as x:
        assert x.post(BASE + "/rf/blocks", json={"pid": pid_of(X)}, headers=F1).status_code in (200, 201)
        v = _room(H); rid, code = v["room_id"], v["code"]
        for f in (F1, F2, X):
            r = x.post(f"{R}/{rid}/invite", json={"friend_pid": pid_of(f)}, headers=H)
            assert r.status_code == 201, (f, r.text)
        assert x.post(R + "/join", json={"code": code}, headers=F1).status_code == 200
        # X was invited before F1 sat; now F1 is seated, re-inviting / joining X must be refused (block with a seated player)
        bx = x.post(f"{R}/{rid}/invite", json={"friend_pid": pid_of(X)}, headers=H)
        jx = x.post(R + "/join", json={"code": code}, headers=X)
        assert bx.status_code >= 400 and jx.status_code >= 400, (bx.text, jx.text)
        jn = x.post(R + "/join", json={"code": code}, headers=N)  # not invited, holds the code
        assert jn.status_code == 200, jn.text
        assert x.post(f"{R}/{rid}/decline", headers=F2).status_code == 200
        lob = x.get(f"{R}/{rid}", headers=H).json()
        st = {i["status"] for i in lob["invites"]}
        assert "joined" in st and "declined" in st and all(i.get("name") for i in lob["invites"]), lob["invites"]
        assert "uid" not in json.dumps(lob["invites"])
        assert x.post(f"{R}/{rid}/rivals", json={"seats": 1}, headers=H).status_code == 200
        s = x.post(f"{R}/{rid}/start", headers=H)
        assert s.status_code == 200, s.text
        views = [x.get(f"{R}/{rid}", headers=h).json() for h in (H, F1, N)]
        assert len({vv["config_hash"] for vv in views}) == 1 and len({vv["start_at"] for vv in views}) == 1
        assert len(views[0]["seats"]) == 4 and any(se["bot"] for se in views[0]["seats"])
        # strip delay: F1's progress -> H's WebSocket frame
        lat = []
        with connect(f"ws://localhost:8001/api/match/v1/rooms/{rid}/ws") as ws:
            ws.send(json.dumps({"guest": H["X-Guest-Id"]}))
            ws.recv(timeout=10)
            time.sleep(3.2)  # countdown
            for k in range(14):
                sc = 10 + k
                t0 = time.time()
                x.post(f"{R}/{rid}/progress", json={"score": sc, "tiles_left": 25 - k, "lives": 5, "moves": k + 1, "elapsed_ms": 1000 * k}, headers=F1)
                while time.time() - t0 < 5:
                    m = json.loads(ws.recv(timeout=5))
                    seat = [se for se in m.get("room", {}).get("seats", []) if se.get("progress") and se["progress"].get("score") == sc]
                    if seat:
                        lat.append(time.time() - t0); break
                time.sleep(0.6)
        assert len(lat) >= 12, lat
        p95 = sorted(lat)[int(0.95 * (len(lat) - 1))]
        print(f"ROOM_STRIP n={len(lat)} p50={statistics.median(lat):.3f}s p95={p95:.3f}s")
        assert p95 <= 1.5
        log, _ = botlog(views[0]["config"], "room", 0.0)
        backdate_room(rid, sum(log["ms"]) / 1000 + 400)
        for h in (H, F1):  # identical logs -> a shared 1st place
            f = x.post(f"{R}/{rid}/finish", json={"log": log}, headers=h)
            assert f.status_code == 200, f.text
        x.post(f"{R}/{rid}/forfeit", headers=N)
        for _ in range(20):
            g = x.get(f"{R}/{rid}", headers=H).json()
            if g["status"] == "settled":
                break
            time.sleep(0.5)
        assert g["status"] == "settled", g["status"]
        pl = g["result"]["places"]
        seats = g["seats"]
        assert pl[0] == pl[1], pl  # identical results share the place
        assert len(set(pl)) < len(pl)
        assert pl[2] == len(seats), pl  # forfeit last
        rw = g["result"]["reward"]
        exp = (160 + 475, 96) if pl[0] == 1 else (160, 0)  # 2nd pays only with >= 4 humans (3 here)
        assert (rw["xp"], rw["coins"]) == exp, (pl, rw)
        print("ROOM_PLACES", pl, rw["xp"], rw["coins"])
        g2 = x.get(f"{R}/{rid}", headers=H).json()  # reload: same, paid once
        for h in (H, F1, N):
            assert db["match_payouts"].count_documents({"uid": uid(h), "ref": f"match:room:{rid}"}) == 1


def test_too_few_players():
    H, N = guest("th"), guest("tn")
    with c() as x:
        v = _room(H); rid = v["room_id"]
        assert x.post(R + "/join", json={"code": v["code"]}, headers=N).status_code == 200
        x.post(f"{R}/{rid}/rivals", json={"seats": 1}, headers=H)
        x.post(f"{R}/{rid}/start", headers=H)
        cfg = x.get(f"{R}/{rid}", headers=H).json()["config"]
        log, _ = botlog(cfg, "few", 0.0)
        backdate_room(rid, sum(log["ms"]) / 1000 + 400)
        x.post(f"{R}/{rid}/forfeit", headers=N)
        assert x.post(f"{R}/{rid}/finish", json={"log": log}, headers=H).status_code == 200
        for _ in range(20):
            g = x.get(f"{R}/{rid}", headers=H).json()
            if g["status"] == "settled":
                break
            time.sleep(0.5)
        assert g["result"]["reward"]["zero_reason"] == "too few players", g["result"]["reward"]
