"""JRN-9710/9711: Match cups (open list, private by code, rivals, bracket to champion, leave advances opponent, prize once) + Cup Night card data."""
import time, subprocess
import pytest
from p97_helpers import *

CU = M + "/cups"


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def _get(x, cid, h):
    return x.get(f"{CU}/{cid}", headers=h).json()


def _play_my_duel(x, h, did, mistake=0.0):
    v = x.get(f"{D}/{did}", headers=h).json()
    log, _ = botlog(v["config"], did, mistake)
    backdate_duel(did, sum(log["ms"]) / 1000 + 400)
    f = x.post(f"{D}/{did}/finish", json={"log": log}, headers=h)
    assert f.status_code == 200, f.text


def _run_cup(H, J):
    with c() as x:
        cr = x.post(CU, json={"chapter_ids": [CH], "level": 20, "kind": "open", "size": 4}, headers=H)
        assert cr.status_code in (200, 201), cr.text
        cid = cr.json()["cup_id"]; MADE["cups"].append(cid)
        op = x.get(CU + "/open", params={"size": 4}, headers=J).json()
        assert "server_now" in op and any(o["cup_id"] == cid for o in op["cups"]), op
        assert x.post(f"{CU}/{cid}/join", json={}, headers=J).status_code == 200
        db["match_cups"].update_one({"cup_id": cid}, {"$set": {"lobby_ends_ts": time.time() - 1}})  # own cup: skip the 40 s lobby
        v = _get(x, cid, H)
        assert v["status"] == "live" and sum(1 for p in v["players"] if p["bot"]) == 2, v["players"]
        assert isinstance(v["server_now"], (int, float))
        left = False
        for _ in range(60):
            v = _get(x, cid, H)
            if v["status"] == "finished":
                break
            if not left and _get(x, cid, J).get("my_duel"):  # J leaves mid-cup -> J's opponent goes through
                jd = _get(x, cid, J)["my_duel"]
                assert x.post(f"{CU}/{cid}/leave", headers=J).status_code == 200
                left = True
                vv = _get(x, cid, H)
                m = [m for m in vv["rounds"][-1]["matches"] if m.get("duel_id") == jd][0]
                jseat = next(p["seat"] for p in vv["players"] if p["name"] and not p["bot"] and p["seat"] != next(q["seat"] for q in _get(x, cid, H)["players"] if q.get("you")))
                for _ in range(10):
                    m = [m for m in _get(x, cid, H)["rounds"][0]["matches"] if m.get("duel_id") == jd][0]
                    if m["winner"] is not None:
                        break
                    time.sleep(0.5)
                assert m["winner"] is not None and m["winner"] != jseat, m
            if v.get("my_duel"):
                dv = x.get(f"{D}/{v['my_duel']}", headers=H).json()
                if dv["status"] == "live" and not dv["seats"][dv["you_seat"]]["finished"]:
                    _play_my_duel(x, H, v["my_duel"])
            db["match_cups"].update_one({"cup_id": cid, "next_round_ts": {"$ne": None}}, {"$set": {"next_round_ts": time.time() - 1}})
            time.sleep(0.5)
        return cid, _get(x, cid, H), left


def test_open_cup_to_champion_paid_once():
    for attempt in range(4):  # H may lose to a practice rival; retry with a fresh cup
        H, J = guest("uh"), guest("uj")
        cid, v, left = _run_cup(H, J)
        assert v["status"] == "finished" and left, v["status"]
        me = next(p["seat"] for p in v["players"] if p.get("you"))
        if v["champion"] == me:
            break
    else:
        pytest.skip("host never won in 4 cups (bot strength); champion pay not reached")
    rw = v["reward"]
    assert rw["coins"] == 30 + 40 * (2 - 1) and rw["xp"] == 0, rw
    with c() as x:
        again = _get(x, cid, H)
    assert again["reward"]["coins"] == rw["coins"]
    assert db["match_payouts"].count_documents({"uid": uid(H), "ref": f"match:cup:{cid}"}) == 1
    print("CUP", rw["coins"], rw["diamonds"])


def test_private_cup_join_by_code_alone():
    H, J = guest("ph"), guest("pj")
    with c() as x:
        cr = x.post(CU, json={"chapter_ids": [CH], "level": 20, "kind": "private", "size": 4}, headers=H).json()
        MADE["cups"].append(cr["cup_id"])
        assert cr["code"]
        bad = x.post(CU + "/join-code", json={"code": "ZZZZZ9"}, headers=J)
        assert bad.status_code == 404
        j = x.post(CU + "/join-code", json={"code": cr["code"]}, headers=J)
        assert j.status_code == 200 and j.json()["cup_id"] == cr["cup_id"] and any(p.get("you") for p in j.json()["players"]), j.text
        open_ids = [o["cup_id"] for o in x.get(CU + "/open", headers=J).json()["cups"]]
        assert cr["cup_id"] not in open_ids


def test_cup_night_card_data_and_neet_closed():
    h = guest("nn")
    rf0 = (db["rf_cup_nights"].count_documents({}), db["rf_night_seats"].count_documents({}))
    with c() as x:
        n = x.get(CU + "/night", params={"exam": "JEE"}, headers=h)
        assert n.status_code == 200, n.text
        j = n.json()
        assert j["time_label"] == "9:00 pm" and "8:30" in j["doors_label"], j
        assert j["start_ts"] - j["doors_ts"] == 1800 and isinstance(j["server_now"], (int, float))
        assert j["content"]["subject"] in ("Physics", "Chemistry", "Mathematics") and len(j["content"]["chapter_ids"]) == 3
        assert j["content"]["label"].startswith(f"Tonight: {j['content']['subject']} · ")
        ne = x.get(CU + "/night", params={"exam": "NEET"}, headers=h)
        # Phase 139 (iteration_150): the NEET portal is ON, so the NEET cup night is served like JEE (it was closed while off)
        neet_on = httpx.get(f"{M}/catalog").json()["features"]["portal"]["NEET"]
        assert (ne.status_code == 200) if neet_on else (ne.status_code == 404 and "not_available" in ne.text), ne.text
    assert (db["rf_cup_nights"].count_documents({}), db["rf_night_seats"].count_documents({})) == rf0
    print("NIGHT", j["phase"], j["content"]["label"])


def _clock(arg):
    subprocess.run(["python3", "-m", "features.cups.qa_clock", *arg.split()], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.5)


def test_cup_night_qa_clock_doors_draw_round1():
    orig = db["rf_qa"].find_one({"_id": "cup_clock"})
    rf0 = (db["rf_cup_nights"].count_documents({}), db["rf_night_seats"].count_documents({}))
    h, h2 = guest("qn"), guest("qm")
    nid = None
    try:
        with c() as x:
            _clock("20:20 --fresh")
            n = x.get(CU + "/night", params={"exam": "JEE"}, headers=h).json()
            assert n["phase"] == "before", n
            cl = x.post(CU + "/night/join", json={"exam": "JEE"}, headers=h)
            assert cl.status_code == 409 and "doors_closed" in cl.text, cl.text
            _clock("20:59")
            n = x.get(CU + "/night", params={"exam": "JEE"}, headers=h).json()
            nid = n["night_id"]
            assert n["phase"] == "doors", n
            for g in (h, h2):
                j = x.post(CU + "/night/join", json={"exam": "JEE"}, headers=g)
                assert j.status_code == 200, j.text
            again = x.post(CU + "/night/join", json={"exam": "JEE"}, headers=h)
            assert again.status_code == 409 and "already_seated" in again.text
            start = n["start_ts"]
            cup, live_at = None, None
            t_end = time.time() + 120
            while time.time() < t_end:
                n = x.get(CU + "/night", params={"exam": "JEE"}, headers=h).json()
                if n.get("cup_id"):
                    cup = _get(x, n["cup_id"], h)
                    if cup["status"] == "live" and cup["rounds"] and any(m.get("duel_id") for m in cup["rounds"][0]["matches"]):
                        live_at = n["server_now"]
                        break
                time.sleep(1)
            assert cup and live_at, n
            MADE["cups"].append(cup["cup_id"])
            assert cup["kind"] == "night" and cup["size"] <= 16 and len(cup["players"]) <= 16
            print("NIGHT_R1_DELAY_S", round(live_at - start, 1), "size", cup["size"])
            assert live_at - start <= 30
    finally:
        db["rf_qa"].update_one({"_id": "cup_clock"}, {"$set": {k: orig[k] for k in ("on", "offset") if k in orig}})
        if nid:
            db["match_night_seats"].delete_many({"night_id": nid, "uid": {"$in": [uid(h), uid(h2)]}})
    assert (db["rf_cup_nights"].count_documents({}), db["rf_night_seats"].count_documents({})) == rf0
