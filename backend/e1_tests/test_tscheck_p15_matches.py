import time, uuid, httpx, pytest
from acc_helpers import make, c as client, DB
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
A = "http://localhost:8001/api"
LOM = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
ACC = {"t4": (T.phone(4), T.pin(4)), "t5": (T.phone(5), T.pin(5)), "t6": (T.phone(6), T.pin(6))}


@pytest.fixture(scope="module")
def H():
    out = {}
    for k, (p, pin) in ACC.items():
        r = httpx.post(A + "/account/signin", json={"phone": p, "pin": pin})
        assert r.status_code == 200, r.text[:200]
        out[k] = {"Authorization": "Bearer " + r.json()["token"]}
    return out


def qm(h):
    r = httpx.post(A + "/rf/duels", headers=h, json={"exam": "JEE", "picks": LOM, "mode": "random", "count": 30, "request_id": "tscheck-" + uuid.uuid4().hex})
    assert r.status_code == 200, r.text[:300]
    return r.json()


def wait_start(d):
    dt = (d["start_at"] or 0) - d["server_now"]
    if dt > 0:
        time.sleep(dt + 0.3)


def ans(h, did, i, choice=0):
    r = httpx.post(f"{A}/rf/duels/{did}/answer", headers=h, json={"index": i, "choice": choice, "outcome": "answer"})
    assert r.status_code == 200, r.text[:200]
    return r.json()


def paired(H, a="t4", b="t5"):
    x = qm(H[a]); y = qm(H[b])
    assert x["id"] == y["id"] and not y["vs_bot"], "not paired human-vs-human"
    wait_start(y)
    return y["id"], len(y["cards"])


def awards(did):
    return list(DB.rf_awards.find({"ref": "duel:" + did}, {"_id": 0, "uid": 1}))


def test_tiebreak_faster_wins_and_finish_guard(H):
    did, n = paired(H)
    for i in range(n):  # t4 fast, same choices -> same score
        ans(H["t4"], did, i)
    # t4 answered every card; forfeiting now must not cost the finished result
    assert httpx.post(f"{A}/rf/duels/{did}/forfeit", headers=H["t4"]).status_code == 200
    g = httpx.get(f"{A}/rf/duels/{did}", headers=H["t4"]).json()
    me = [p for p in g["players"] if p["you"]][0]
    assert not me["forfeit"] and g["status"] == "ready", str(me)[:200]
    for i in range(n):
        time.sleep(0.05)
        ans(H["t5"], did, i)
    g4 = httpx.get(f"{A}/rf/duels/{did}", headers=H["t4"]).json()
    g5 = httpx.get(f"{A}/rf/duels/{did}", headers=H["t5"]).json()
    assert g4["status"] == "finished"
    s = [p["score"] for p in g4["players"]]
    assert s[0] == s[1] and g4["tie_break"] is True and g4["you_won"] is True and g5["you_won"] is False, str(g4["players"])[:300]
    httpx.get(f"{A}/rf/duels/{did}", headers=H["t5"])
    aw = awards(did)
    assert len(aw) == 2 and len({a["uid"] for a in aw}) == 2, aw
    for k in ("t4", "t5"):
        items = httpx.get(A + "/rf/duels", params={"exam": "JEE"}, headers=H[k]).json()["items"]
        assert did in [x["id"] for x in items], k


def test_room_accept_start_result_rematch(H):
    fr = httpx.get(A + "/rf/friends", headers=H["t4"]).json()["items"]
    pids = [f["pid"] for f in fr if f.get("name") in ("Test Esha", "Test Farhan")]
    assert len(pids) == 2
    r = httpx.post(A + "/rf/challenges", headers=H["t4"], json={"exam": "JEE", "pids": pids, "picks": LOM})
    assert r.status_code == 200, r.text[:300]
    cid = r.json()["id"]
    inbox = httpx.get(A + "/rf/inbox", headers=H["t5"]).json()
    assert "Test Dev" in str(inbox) and "seats" in str(inbox), str(inbox)[:300]
    for k in ("t5", "t6"):
        assert httpx.post(f"{A}/rf/challenges/{cid}/accept", headers=H[k]).status_code == 200
    s = httpx.get(f"{A}/rf/challenges/{cid}", headers=H["t4"]).json()
    assert s["status"] == "started" and s["duel_id"], str(s)[:300]
    did = s["duel_id"]
    d = httpx.get(f"{A}/rf/duels/{did}", headers=H["t4"]).json()
    assert len(d["players"]) == 3
    wait_start(d)
    for k in ("t4", "t5", "t6"):
        for i in range(d["total"]):
            ans(H[k], did, i, choice={"t4": 0, "t5": 1, "t6": 2}[k])
    g = httpx.get(f"{A}/rf/duels/{did}", headers=H["t4"]).json()
    assert g["status"] == "finished" and sorted(p["rank"] for p in g["players"]) == [1, 2, 3]
    assert len(awards(did)) == 3
    re = httpx.post(A + "/rf/challenges", headers=H["t5"], json={"exam": "JEE", "pids": [], "rematch_of": did})
    assert re.status_code == 200, re.text[:300]
    rv = re.json()
    assert rv["status"] == "open" and rv["id"] != cid
    row = DB.rf_challenges.find_one({"id": rv["id"]})
    assert len(row["invites"]) == 2
    httpx.post(f"{A}/rf/challenges/{rv['id']}/cancel", headers=H["t5"])


def test_rematch_non_friend_rejected(H):
    cl = client()
    _, acc = make(cl, pin="5172")
    hx = {"Authorization": "Bearer " + acc["token"]}
    httpx.put(A + "/me/exam", headers=hx, json={"exam": "JEE"})
    did, n = paired({"t4": H["t4"], "x": hx}, "t4", "x")
    httpx.post(f"{A}/rf/duels/{did}/forfeit", headers=hx)
    httpx.post(f"{A}/rf/duels/{did}/forfeit", headers=H["t4"])
    r = httpx.post(A + "/rf/challenges", headers=H["t4"], json={"exam": "JEE", "pids": [], "rematch_of": did})
    assert r.status_code == 403 and "Rematches are for friends. Add this player with their Friend Code first." in r.text, r.text[:200]


def test_room_expires_after_180s(H):
    fr = httpx.get(A + "/rf/friends", headers=H["t6"]).json()["items"]
    pid = [f["pid"] for f in fr if f.get("name") == "Test Esha"][0]
    r = httpx.post(A + "/rf/challenges", headers=H["t6"], json={"exam": "JEE", "pids": [pid], "picks": LOM})
    cid = r.json()["id"]
    time.sleep(182)
    s = httpx.get(f"{A}/rf/challenges/{cid}", headers=H["t6"]).json()
    assert s["status"] == "expired" and not s.get("duel_id"), str(s)[:200]
