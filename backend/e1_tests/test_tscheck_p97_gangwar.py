"""JRN-9709: Gang War with throwaway tscheck gangs - choose gang, inbox + open wars, 2v2 mean-score winner, record, RF gang untouched, pay."""
import time, uuid
import pytest
from p97_helpers import *

G = M + "/gangwars"


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def _gang(leader, members, tag):
    with c() as x:
        r = x.post(BASE + "/rf/gangs", json={"name": f"tscheck-p97 {tag}{uuid.uuid4().hex[:4]}", "emblem": "wolf"}, headers=leader)
        assert r.status_code == 200, r.text
        gid = r.json()["id"]; MADE["gangs"].append(gid)
        code = db["rf_gangs"].find_one({"id": gid})["invite_code"]
        for m in members:
            befriend(leader, m)
            j = x.post(f"{BASE}/rf/gangs/{gid}/join", json={"code": code}, headers=m)
            assert j.status_code == 200, j.text
    return gid


def _rf(gid):
    d = db["rf_gangs"].find_one({"id": gid}, {"_id": 0})
    return d


def test_gang_war_2v2():
    A1, A2, B1, B2 = guest("ga1"), guest("ga2"), guest("gb1"), guest("gb2")
    GA, GC = _gang(A1, [A2], "A"), _gang(A1, [], "C")
    GB = _gang(B1, [B2], "B")
    rf0 = {g: _rf(g) for g in (GA, GB, GC)}
    with c() as x:
        mine = x.get(G + "/my-gangs", headers=A1).json()["gangs"]
        assert {GA, GC} <= {g["id"] for g in mine}
        bad = x.post(G, json={"chapter_ids": [CH], "level": 20, "gang_id": GA, "my_gang_id": GB}, headers=A1)
        assert bad.status_code == 403, bad.text
        w = x.post(G, json={"chapter_ids": [CH], "level": 20, "gang_id": GB, "my_gang_id": GA}, headers=A1)
        assert w.status_code == 201, w.text
        wid = w.json()["room_id"]; MADE["rooms"].append(wid)
        assert w.json()["gangs"]["A"]["id"] == GA
        for h, g in ((A2, GA), (B1, GB), (B2, GB)):
            inbox = x.get(D + "/inbox", headers=h).json()
            items = [i for k in inbox.values() if isinstance(k, list) for i in k if i.get("room_id") == wid]
            assert items and items[0]["kind"] == "gangwar", inbox
            ow = x.get(G + "/open", params={"gang_id": g}, headers=h).json()["wars"]
            assert any(o["room_id"] == wid for o in ow), ow
            j = x.post(f"{G}/{wid}/join", headers=h)
            assert j.status_code == 200, j.text
        assert x.post(f"{G}/{wid}/start", headers=A1).status_code == 200
        v = x.get(f"{G}/{wid}", headers=A1).json()
        cfg = v["config"]
        good, _ = botlog(cfg, "gw-good", 0.0)
        weak, _ = botlog(cfg, "gw-weak", 0.7)
        backdate_room(wid, max(sum(good["ms"]), sum(weak["ms"])) / 1000 + 10)
        side = {h["X-Guest-Id"]: None for h in (A1, A2, B1, B2)}
        for h, lg in ((A1, good), (A2, good), (B1, weak), (B2, weak)):
            f = x.post(f"{G}/{wid}/finish", json={"log": lg}, headers=h)
            assert f.status_code == 200, f.text
        for _ in range(20):
            g = x.get(f"{G}/{wid}", headers=A1).json()
            if g["status"] == "settled":
                break
            time.sleep(0.5)
        res = g["result"]
        sa, sb = res["sides"]["A"], res["sides"]["B"]
        exp = "A" if (sa["mean"], sa["cleared"]) > (sb["mean"], sb["cleared"]) else "B" if (sb["mean"], sb["cleared"]) > (sa["mean"], sa["cleared"]) else None
        assert res["winner_side"] == exp, res
        print("GW", sa, sb, res["winner_side"], res["reason"])
        ra, rb = x.get(G + f"/record/{GA}").json(), x.get(G + f"/record/{GB}").json()
        if exp == "A":
            assert ra["w"] == 1 and rb["l"] == 1, (ra, rb)
        for h in (A1, A2, B1, B2):
            rw = x.get(f"{G}/{wid}", headers=h).json()["result"]["reward"]
            me = "A" if h in (A1, A2) else "B"
            want = (160 + 315, 72) if me == exp else (160, 0)
            assert rw["zero_reason"] == "too short" or (rw["xp"], rw["coins"]) == want, (me, rw)
            assert db["match_payouts"].count_documents({"uid": uid(h), "ref": f"match:gangwar:{wid}"}) == 1
    for gg in (GA, GB, GC):
        assert _rf(gg) == rf0[gg], gg  # RF rf_gangs W/L and everything else byte-identical
