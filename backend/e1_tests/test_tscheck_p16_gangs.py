"""Phase 16: gangs (name rules, joining, leadership, page), watching privacy, Gang War — all on throwaway accounts."""
import time, uuid, httpx, pytest
from acc_helpers import make, c as client, DB, H

A = "http://localhost:8001/api"
LOM = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
FORBIDDEN = ("question", "options", "answer_index", "explanation", "correct_option", "cards")


import random
def acct(exam="JEE"):
    cl = client()
    for _ in range(50):
        ph = f"600007{random.randint(0, 9999):04d}"
        if not DB.accounts.find_one({"phone": ph, "deleted_at": None}):
            break
    r = cl.post("/account/create", json={"name": "Tscheck User", "phone": ph, "pin": "5172", "pin2": "5172"})
    assert r.status_code == 201, r.text[:200]
    DB.accounts.update_one({"phone": ph, "deleted_at": None}, {"$set": {"is_test": True}})
    d = r.json()
    h = H(d["token"])
    cl.put("/me/exam", json={"exam": exam}, headers=h)
    pid = httpx.get(A + "/rf/friends/code", headers=h).json()
    return {"h": h, "code": pid.get("code"), "pid": pid.get("pid")}


def befriend(a, b):
    r = httpx.post(A + "/rf/friends", headers=a["h"], json={"code": b["code"]})
    assert r.status_code == 200, r.text[:200]
    if not b.get("pid"):
        b["pid"] = next(f["pid"] for f in httpx.get(A + "/rf/friends", headers=a["h"]).json()["items"])


def mk_gang(a, name=None, pids=(), kind="gang"):
    r = httpx.post(A + "/rf/gangs", headers=a["h"], json={"name": name or "tscheck " + uuid.uuid4().hex[:6], "emblem": "dragon", "kind": kind, "pids": list(pids)})
    assert r.status_code == 200, r.text[:200]
    return r.json()


@pytest.fixture(scope="module")
def P():
    p = {k: acct() for k in ("a", "b", "c", "s")}
    befriend(p["a"], p["b"]); befriend(p["a"], p["c"])
    for k in p:
        if not p[k].get("pid"):
            fr = httpx.get(A + "/rf/friends", headers=p["a"]["h"]).json()["items"]
    return p


def test_create_with_friends_and_my_gangs(P):
    fr = httpx.get(A + "/rf/friends", headers=P["a"]["h"]).json()["items"]
    pids = [f["pid"] for f in fr][:2]
    assert len(pids) == 2, fr
    g = mk_gang(P["a"], "Toppers", pids)
    assert g["added"] == 2, g
    for k in ("a", "b", "c"):
        items = httpx.get(A + "/rf/gangs", headers=P[k]["h"]).json()["items"]
        row = next(x for x in items if x["id"] == g["id"])
        assert row["members"] == 3 and row["leader"] == (k == "a")


@pytest.mark.parametrize("name,msg", [("A", "Gang names are 2 to 20 characters."), ("X" * 21, "Gang names are 2 to 20 characters."),
                                      ("M.C. Squad", "Please pick a different gang name."), ("F*ck Gang", "Please pick a different gang name."),
                                      ("Ch00t1ya Squad", "Please pick a different gang name."), ("Mdrchod", "Please pick a different gang name."), ("Fvck Gang", "Please pick a different gang name."), ("B*tch Gang", "Please pick a different gang name."), ("Ch*tiya", "Please pick a different gang name.")])
def test_bad_names(P, name, msg):
    r = httpx.post(A + "/rf/gangs", headers=P["s"]["h"], json={"name": name, "emblem": "lion"})
    assert r.status_code == 400 and msg in r.text, (name, r.status_code, r.text[:200])


@pytest.mark.parametrize("name", ["Kshitij Squad", "Scunthorpe", "Therapists", "Kuttappan Crew", "Night Owls", "Peacock"])
def test_clean_names_ok(name):
    u = acct()
    assert httpx.post(A + "/rf/gangs", headers=u["h"], json={"name": name, "emblem": "lion"}).status_code == 200


def test_eleventh_gang():
    u = acct()
    for i in range(10):
        mk_gang(u)
    r = httpx.post(A + "/rf/gangs", headers=u["h"], json={"name": "tscheck eleven", "emblem": "lion"})
    assert r.status_code == 409 and "You're already in 10 gangs. Leave one to start another." in r.text


def test_join_rules_leader_handover_close(P):
    a, b, s = P["a"], P["b"], P["s"]
    g = mk_gang(a)
    d = httpx.get(f"{A}/rf/gangs/{g['id']}", headers=a["h"]).json()
    code = d["invite_code"]
    assert d["record"] is not None and "board" in d and d["recent"] == []
    # stranger
    r = httpx.post(f"{A}/rf/gangs/{g['id']}/join", headers=s["h"], json={"code": code})
    assert r.status_code == 403 and "Become friends with a member first" in r.text
    # friend of member joins
    assert httpx.post(f"{A}/rf/gangs/{g['id']}/join", headers=b["h"], json={"code": code}).status_code == 200
    # non-leader edit/close/new-link
    for m, p, body in (("PATCH", "", {"name": "tscheck new"}), ("DELETE", "", None), ("POST", "/new-link", None)):
        r = httpx.request(m, f"{A}/rf/gangs/{g['id']}{p}", headers=b["h"], json=body)
        assert r.status_code == 403 and "Only the gang leader can do this." in r.text, (m, p, r.text[:150])
    # stale link
    new = httpx.post(f"{A}/rf/gangs/{g['id']}/new-link", headers=a["h"]).json()["invite_code"]
    assert new != code
    r = httpx.post(f"{A}/rf/gangs/{g['id']}/join", headers=P["c"]["h"], json={"code": code})
    assert r.status_code == 404 and "This invite link no longer works. Ask for a new one." in r.text
    # report stored
    assert httpx.post(f"{A}/rf/gangs/{g['id']}/report", headers=b["h"], json={"reason": "tscheck"}).status_code == 200
    assert DB.rf_gang_reports.find_one({"gang_id": g["id"]})
    # leader leaves -> b leads; b leaves -> closed
    r = httpx.post(f"{A}/rf/gangs/{g['id']}/leave", headers=a["h"]).json()
    assert r["closed"] is False and r["leader"]
    assert httpx.get(f"{A}/rf/gangs/{g['id']}", headers=b["h"]).json()["is_leader"] is True
    assert httpx.post(f"{A}/rf/gangs/{g['id']}/leave", headers=b["h"]).json()["closed"] is True


def test_full_gang_and_batch():
    owner = acct()
    others = [acct() for _ in range(20)]
    for o in others:
        befriend(owner, o)
    fr = [f["pid"] for f in httpx.get(A + "/rf/friends", headers=owner["h"]).json()["items"]]
    g = mk_gang(owner, pids=fr[:19])
    assert g["added"] == 19
    code = httpx.get(f"{A}/rf/gangs/{g['id']}", headers=owner["h"]).json()["invite_code"]
    left = [o for o in others if not any(True for _ in [])][-1]
    r = httpx.post(f"{A}/rf/gangs/{g['id']}/join", headers=left["h"], json={"code": code})
    # 20 friends, 19 added -> the remaining friend hits the cap
    assert r.status_code in (200, 409)
    if r.status_code == 200:  # was already a member; find the outsider
        mem = {m["pid"] for m in httpx.get(f"{A}/rf/gangs/{g['id']}", headers=owner["h"]).json()["members"]}
        out = [o for o in others if o.get("pid") not in mem]
        r = httpx.post(f"{A}/rf/gangs/{g['id']}/join", headers=out[0]["h"], json={"code": code})
    assert r.status_code == 409 and "This gang is full." in r.text
    b = mk_gang(owner, kind="batch")
    bc = httpx.get(f"{A}/rf/gangs/{b['id']}", headers=owner["h"]).json()["invite_code"]
    stranger = acct()
    assert httpx.post(f"{A}/rf/gangs/{b['id']}/join", headers=stranger["h"], json={"code": bc}).status_code == 200


def qm(h):
    r = httpx.post(A + "/rf/duels", headers=h, json={"exam": "JEE", "picks": LOM, "mode": "random", "count": 30, "request_id": "tscheck-" + uuid.uuid4().hex})
    assert r.status_code == 200, r.text[:300]
    return r.json()


def test_live_and_watch_privacy(P):
    x, y, fan, s = acct(), acct(), acct(), acct()
    befriend(fan, x); befriend(x, y)
    # code duel between x and y
    r = httpx.post(A + "/rf/duels", headers=x["h"], json={"exam": "JEE", "picks": LOM, "mode": "invite", "count": 30, "request_id": "tscheck-" + uuid.uuid4().hex})
    assert r.status_code == 200, r.text[:200]
    did, code = r.json()["id"], r.json()["code"]
    j = httpx.post(A + "/rf/duels/join", headers=y["h"], json={"code": code, "exam": "JEE"})
    assert j.status_code == 200, j.text[:200]
    live = httpx.get(A + "/rf/duels/live", headers=fan["h"]).json()["items"]
    assert did in [i["id"] for i in live], live
    assert did not in [i["id"] for i in httpx.get(A + "/rf/duels/live", headers=x["h"]).json()["items"]]
    w = httpx.get(f"{A}/rf/duels/{did}/watch", headers=fan["h"])
    assert w.status_code == 200 and w.json()["watchers"] == 1
    low = (w.text + str(live)).lower()
    for k in FORBIDDEN:
        assert f'"{k}"' not in low, k
    # players are not counted
    httpx.get(f"{A}/rf/duels/{did}/watch", headers=x["h"])
    assert httpx.get(f"{A}/rf/duels/{did}/watch", headers=fan["h"]).json()["watchers"] == 1
    r = httpx.get(f"{A}/rf/duels/{did}/watch", headers=s["h"])
    assert r.status_code == 404 and "This match is not open to watch." in r.text
    httpx.post(f"{A}/rf/duels/{did}/forfeit", headers=x["h"]); httpx.post(f"{A}/rf/duels/{did}/forfeit", headers=y["h"])


def test_gang_war_1v1_records_once():
    a, b = acct(), acct()
    ga, gb = mk_gang(a), mk_gang(b)
    ge = mk_gang(a)  # rival gang whose only member is the challenger: nobody to battle
    r = httpx.post(A + "/rf/challenges", headers=a["h"], json={"exam": "JEE", "picks": LOM, "gang_id": ga["id"], "rival_gang_id": ge["id"]})
    assert r.status_code == 400 and "That gang has nobody to battle yet." in r.text
    s = httpx.get(A + "/rf/gangs/search", params={"q": gb["id"]}, headers=a["h"]).json()["items"]
    assert [x["id"] for x in s] == [gb["id"]]
    assert httpx.get(A + "/rf/gangs/search", params={"q": "G0000000000"}, headers=a["h"]).json()["items"] == []
    r = httpx.post(A + "/rf/challenges", headers=a["h"], json={"exam": "JEE", "picks": LOM, "gang_id": ga["id"], "rival_gang_id": gb["id"]})
    assert r.status_code == 200, r.text[:300]
    cid = r.json()["id"]
    assert httpx.post(f"{A}/rf/challenges/{cid}/accept", headers=b["h"]).status_code == 200
    v = httpx.post(f"{A}/rf/challenges/{cid}/start", headers=a["h"]).json()
    for _ in range(20):
        if v.get("duel_id"):
            break
        time.sleep(0.5); v = httpx.get(f"{A}/rf/challenges/{cid}", headers=a["h"]).json()
    did = v["duel_id"]; assert did
    d = httpx.get(f"{A}/rf/duels/{did}", headers=a["h"]).json()
    dt = (d.get("start_at") or 0) - d["server_now"]
    if dt > 0:
        time.sleep(dt + 0.3)
    n = len(d["cards"])
    for i in range(n):
        httpx.post(f"{A}/rf/duels/{did}/answer", headers=a["h"], json={"index": i, "choice": 0, "outcome": "answer"})
    for i in range(n):
        httpx.post(f"{A}/rf/duels/{did}/answer", headers=b["h"], json={"index": i, "choice": 0, "outcome": "skipped"})
    for _ in range(3):
        httpx.get(f"{A}/rf/duels/{did}", headers=a["h"]); httpx.get(f"{A}/rf/duels/{did}", headers=b["h"])
    w = httpx.get(f"{A}/rf/duels/{did}/watch", headers=a["h"]).json()
    assert w["status"] == "finished" and w["team_mode"] and w["teams"]["a"]["counted"] == 1
    ra = DB.rf_gangs.find_one({"id": ga["id"]}); rb = DB.rf_gangs.find_one({"id": gb["id"]})
    tot = lambda g: g.get("wins", 0) + g.get("losses", 0) + g.get("ties", 0)
    assert tot(ra) == 1 and tot(rb) == 1, (ra.get("wins"), ra.get("losses"), rb.get("wins"))
    aw = list(DB.rf_awards.find({"ref": "duel:" + did}, {"uid": 1}))
    assert len(aw) == 2 and len({x["uid"] for x in aw}) == 2, aw
