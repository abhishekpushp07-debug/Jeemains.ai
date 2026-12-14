import time, uuid, httpx, pytest
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
A = "http://localhost:8001/api"
LOM = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
ACC = {"t1": (T.phone(1), T.pin(1)), "t4": (T.phone(4), T.pin(4)), "t5": (T.phone(5), T.pin(5)), "t6": (T.phone(6), T.pin(6))}


@pytest.fixture(scope="module")
def H():
    out = {}
    for k, (p, pin) in ACC.items():
        r = httpx.post(A + "/account/signin", json={"phone": p, "pin": pin})
        assert r.status_code == 200, r.text[:200]
        out[k] = {"Authorization": "Bearer " + r.json()["token"]}
    return out


def qm(h, count=30, picks=LOM, mode="random", exam="JEE"):
    r = httpx.post(A + "/rf/duels", headers=h, json={"exam": exam, "picks": picks, "mode": mode, "count": count, "request_id": "tscheck-" + uuid.uuid4().hex})
    assert r.status_code == 200, r.text[:300]
    return r.json()


def wait_start(d):
    dt = (d["start_at"] or 0) - d["server_now"]
    if dt > 0:
        time.sleep(dt + 0.3)


def test_pair_anticheat_masking_forfeit(H):
    a = qm(H["t4"]); b = qm(H["t5"])
    assert a["id"] == b["id"] and b["status"] == "ready" and not b["vs_bot"]
    for c in b["cards"]:
        assert not ({"answer", "explanation", "formula"} & set(c))
    wait_start(b)
    did = b["id"]
    r = httpx.post(f"{A}/rf/duels/{did}/answer", headers=H["t4"], json={"index": 2, "choice": 0, "outcome": "answer"})
    assert r.status_code >= 400 and "Answer cards in order." in r.text, r.text[:200]
    r = httpx.post(f"{A}/rf/duels/{did}/answer", headers=H["t4"], json={"index": 0, "choice": 0, "outcome": "answer"})
    assert r.status_code == 200, r.text[:200]
    r2 = httpx.post(f"{A}/rf/duels/{did}/answer", headers=H["t4"], json={"index": 0, "choice": 1, "outcome": "answer"})
    g = httpx.get(f"{A}/rf/duels/{did}", headers=H["t5"]).json()
    opp = [p for p in g["players"] if not p["you"]][0]
    assert opp["answered"] == 1  # duplicate ignored, opponent sees progress
    f = httpx.post(f"{A}/rf/duels/{did}/forfeit", headers=H["t4"])
    assert f.status_code == 200, f.text[:200]
    r = httpx.post(f"{A}/rf/duels/{did}/answer", headers=H["t4"], json={"index": 1, "choice": 0, "outcome": "answer"})
    assert r.status_code >= 400
    httpx.post(f"{A}/rf/duels/{did}/forfeit", headers=H["t5"])


def test_different_count_not_paired(H):
    a = qm(H["t4"], count=30); b = qm(H["t5"], count=50)
    try:
        assert a["id"] != b["id"] and b["status"] == "waiting"
    finally:
        httpx.post(f"{A}/rf/duels/{a['id']}/cancel", headers=H["t4"])
        httpx.post(f"{A}/rf/duels/{b['id']}/cancel", headers=H["t5"])


def test_friends_code_errors(H):
    c = httpx.get(A + "/rf/friends/code", headers=H["t4"])
    assert c.status_code == 200, c.text[:200]
    code = c.json().get("code") or c.json().get("friend_code")
    r = httpx.post(A + "/rf/friends", headers=H["t4"], json={"code": code})
    assert r.status_code >= 400 and "That's your own code! Share it with a friend." in r.text, r.text[:200]
    r = httpx.post(A + "/rf/friends", headers=H["t4"], json={"code": "ZZZZ9999"})
    assert r.status_code >= 400, r.text[:200]


def test_code_duel_errors_and_join(H):
    r = httpx.post(A + "/rf/duels/join", headers=H["t5"], json={"code": "ZZZZZZ", "exam": "JEE"})
    assert r.status_code >= 400 and "This code is invalid, already used, or expired." in r.text, r.text[:200]
    d = qm(H["t4"], mode="invite")
    code = d["code"]
    assert len(code) == 6 and "O" not in code and "I" not in code
    j = httpx.post(A + "/rf/duels/join", headers=H["t5"], json={"code": code, "exam": "JEE"})
    assert j.status_code == 200 and j.json()["id"] == d["id"], j.text[:200]
    httpx.post(f"{A}/rf/duels/{d['id']}/forfeit", headers=H["t4"])
    httpx.post(f"{A}/rf/duels/{d['id']}/forfeit", headers=H["t5"])


def test_room_challenge_banner_decline(H):
    me = httpx.get(A + "/rf/friends", headers=H["t4"]).json()
    fr = me["items"]
    pids = [f["pid"] for f in fr if f.get("name") in ("Test Esha", "Test Farhan")]
    assert len(pids) == 2, str(fr)[:300]
    r = httpx.post(A + "/rf/challenges", headers=H["t4"], json={"exam": "JEE", "pids": pids, "picks": LOM})
    assert r.status_code == 200, r.text[:300]
    cid = r.json()["id"]
    inbox = httpx.get(A + "/rf/inbox", headers=H["t5"]).text
    assert cid in inbox and "Test Dev" in inbox, inbox[:300]
    for k in ("t5", "t6"):
        assert httpx.post(f"{A}/rf/challenges/{cid}/decline", headers=H[k]).status_code == 200
    s = httpx.get(f"{A}/rf/challenges/{cid}", headers=H["t4"]).json()
    assert s["status"] == "declined", str(s)[:300]
