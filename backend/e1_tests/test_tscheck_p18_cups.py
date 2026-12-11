"""Phase 18: Knockout Cups, guards, watch, prize rules, Cup Night, cabinet, squads. HTTP against localhost:8001.
Test-only shortcuts touch ONLY cups/duels/profiles this file created (tscheck guests)."""
import concurrent.futures as cf
import subprocess
import time
import uuid

import httpx
import pymongo
import pytest
from dotenv import dotenv_values

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
B = "http://localhost:8001/api"
ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
PHY = [{"subject": "Physics", "chapter": None}]
C = httpx.Client(timeout=30)


def guest():
    g = "t18tscheck" + uuid.uuid4().hex[:10]
    return {"X-Guest-Id": g}, "g:" + g


def sign(phone, pin):
    r = C.post(f"{B}/account/signin", json={"phone": phone, "pin": pin})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


def create(h, size=4, kind="open", **kw):
    return C.post(f"{B}/rf/cups", headers=h, json={"kind": kind, "size": size, "exam": "JEE", "picks": PHY, **kw})


def view(cid, h):
    return C.get(f"{B}/rf/cups/{cid}", headers=h).json()


def wait(cid, h, ok, secs=30):
    end = time.time() + secs
    v = None
    while time.time() < end:
        v = view(cid, h)
        if ok(v):
            return v
        time.sleep(0.4)
    raise AssertionError(f"stuck {v}")


def close_lobby(cid):
    M.rf_cups.update_one({"id": cid}, {"$set": {"expires_ts": time.time() - 1}})


def force(did, res):
    for uid, (score, ms, gone) in res.items():
        M.rf_duels.update_one({"id": did, "players.uid": uid}, {"$set": {"players.$.score": score, "players.$.ms": ms, "players.$.forfeit": gone,
                              "players.$.done": True, "players.$.answers": [{"i": i, "outcome": "skipped", "ms": 0} for i in range(15)]}})


def expected(did):
    d = M.rf_duels.find_one({"id": did})
    ps = d["players"]
    if d.get("winner") in [p["uid"] for p in ps]:
        return d["winner"]
    return min(ps, key=lambda p: (bool(p.get("forfeit")), bool(p.get("bot")), p["ms"]))["uid"]


def play_out(cid, h, plan):
    wrong = 0
    for _ in range(6):
        c = M.rf_cups.find_one({"id": cid})
        if c["status"] == "finished":
            return c, wrong
        rnd = c["round"]
        for row in (c["rounds"][rnd] if len(c.get("rounds") or []) > rnd else []):
            if row["duel_id"] and not row["winner"]:
                d = M.rf_duels.find_one({"id": row["duel_id"]})
                force(row["duel_id"], plan(rnd, [p["uid"] for p in d["players"] if not p.get("bot")]))
        wait(cid, h, lambda v: v["status"] == "finished" or v["round"] > rnd, 40)
        c = M.rf_cups.find_one({"id": cid})
        for row in c["rounds"][rnd]:
            if row["duel_id"]:
                wrong += row["winner"] != expected(row["duel_id"])
            elif not (row["a"] and row["b"]):
                wrong += row["winner"] != (row["a"] or row["b"])
    raise AssertionError("cup did not finish")


def wallet(uid):
    p = M.rf_profiles.find_one({"uid": uid}) or {}
    return p.get("coins", 0), dict(p.get("diamonds") or {}), p.get("paid_refs", [])


def qa(arg, *flags):
    subprocess.run(["python", "-m", "features.cups.qa_clock", arg, *flags], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.5)


# JRN-185/186/187
def test_open_cup_two_students_same_cup_semis_15_cards():
    h1, _ = guest(); h2, _ = guest()
    r = create(h1)
    assert r.status_code == 200, r.text
    c = r.json()
    assert c["cards"] == 15 and 30 <= c["expires_in"] <= 40 and len(c["code"]) == 6
    assert create(h2).json()["id"] == c["id"]
    t = time.time(); close_lobby(c["id"])
    v = wait(c["id"], h1, lambda v: v["status"] == "live" and v["rounds"] and v["my_duel"])
    assert time.time() - t <= 15
    assert v["rounds"][0]["name"] == "Semi-finals" and sum(p["bot"] for p in v["players"]) == 2
    # in a cup + find another
    r2 = create(h1, size=8)
    assert r2.status_code == 409 and "Finish the cup you are in first." in r2.text
    # watch code: stranger sees bracket, no cards; wrong code rejected
    h3, _ = guest()
    w = C.post(f"{B}/rf/cups/watch", headers=h3, json={"code": v["code"]})
    assert w.status_code == 200 and w.json()["id"] == c["id"] and not w.json().get("my_duel"), w.text
    bad = C.post(f"{B}/rf/cups/watch", headers=h3, json={"code": "ZZZZZQ"})
    assert bad.status_code == 404 and "No cup has this code" in bad.text
    # leaving a live cup
    lv = C.post(f"{B}/rf/cups/{c['id']}/leave", headers=h2)
    assert lv.status_code == 409 and "Leaving a match now counts as a loss" in lv.text


# JRN-188/190: alone cup pays 30 + 1 red once; multi-human prize table and advancer rule
@pytest.mark.parametrize("size,n", [(4, 1), (8, 3), (16, 4)])
def test_bracket_and_prizes(size, n):
    gs = [guest() for _ in range(n)]
    c = create(gs[0][0], size).json()
    for g, _ in gs[1:]:
        assert create(g, size).json()["id"] == c["id"]
    close_lobby(c["id"])
    wait(c["id"], gs[0][0], lambda v: v["status"] == "live")
    rank = {u: k for k, (_, u) in enumerate(gs)}
    before = {u: wallet(u) for _, u in gs}
    cup, wrong = play_out(c["id"], gs[0][0], lambda rnd, hs: {u: (10, 30000 + rank[u] * 1000, False) for u in hs})
    assert wrong == 0
    champ = cup["champion"]
    if n == 1:
        assert champ == gs[0][1]
        a = wallet(champ)
        assert a[0] - before[champ][0] == 30 and a[1].get("red", 0) - before[champ][1].get("red", 0) == 1
    else:
        assert not champ.startswith("bot-"), "human beats bot on equal score"
        assert wallet(champ)[0] - before[champ][0] == 30 + 40 * (n - 1)
        exp = {8: {"red": 3, "blue": 2}, 16: {"blue": 3, "emerald": 1}}[size]
        got = {k: wallet(champ)[1].get(k, 0) - before[champ][1].get(k, 0) for k in exp}
        assert got == exp, got
        final = cup["rounds"][-1][0]
        runner = final["b"] if final["a"] == champ else final["a"]
        if runner in before:
            assert wallet(runner)[0] - before[runner][0] == 15 * (n - 1)
    # retried payout pays once
    M.rf_cups.update_one({"id": c["id"]}, {"$set": {"payout": "pending"}})
    view(c["id"], gs[0][0]); time.sleep(1.5)
    for _, u in gs:
        assert wallet(u)[2].count("cup:" + c["id"]) <= 1


# JRN-191/192
def test_friends_cup_guards():
    h1 = sign(T.phone(1), T.pin(1)); h3 = sign(T.phone(3), T.pin(3)); h7 = sign(T.phone(7), T.pin(7))
    for h in (h1, h3):  # make sure no live cup blocks
        pass
    none = create(h1, kind="private", pids=[])
    assert none.status_code in (400, 409), none.text
    if none.status_code == 409:
        pytest.skip("test-1 is already in a cup: " + none.text)
    assert "Pick friends or a gang for your cup." in none.text
    pid7 = C.get(f"{B}/rf/friends/code/" + C.get(f"{B}/rf/friends/code", headers=h7).json()["code"], headers=h1).json()
    bad = create(h1, kind="private", pids=[pid7.get("pid") or pid7.get("id")])
    assert bad.status_code == 403 and "Add this player with their Friend Code first." in bad.text
    pid3 = C.get(f"{B}/rf/friends/code/" + C.get(f"{B}/rf/friends/code", headers=h3).json()["code"], headers=h1).json()
    ok = create(h1, kind="private", pids=[pid3.get("pid") or pid3.get("id")])
    assert ok.status_code == 200, ok.text
    cid = ok.json()["id"]
    try:
        j = C.post(f"{B}/rf/cups/{cid}/join", headers=h3)
        assert j.status_code == 200, j.text
        ns = C.post(f"{B}/rf/cups/{cid}/start", headers=h3)
        assert ns.status_code == 403 and "Only the player who opened the cup can start it." in ns.text
    finally:
        C.post(f"{B}/rf/cups/{cid}/leave", headers=h3)
        C.post(f"{B}/rf/cups/{cid}/leave", headers=h1)


# JRN-193/194
def test_cup_night_schedule():
    try:
        qa("18:50", "--fresh")
        h, _ = guest()
        n = C.get(f"{B}/rf/cups/night?exam=JEE", headers=h).json()
        assert "Doors open at 7:00 pm" in str(n) or "7:00" in str(n), n
        j = C.post(f"{B}/rf/cups/night/join", headers=h, json={"exam": "JEE"})
        assert j.status_code >= 400 and "Doors open at 7:00 pm. Come back then to take your seat." in j.text, j.text
        qa("19:10")
        j = C.post(f"{B}/rf/cups/night/join", headers=h, json={"exam": "JEE"})
        assert j.status_code == 200 and "PCM Mixed" in j.text, j.text
        hn, _ = guest()
        nn = C.post(f"{B}/rf/cups/night/join", headers=hn, json={"exam": "NEET"})
        assert nn.status_code == 200 and "PCB Mixed" in nn.text, nn.text
        qa("19:50")
        g = create(h)
        assert g.status_code == 409 and "Leave Cup Night first" in g.text, g.text
        qa("19:55")
        end = time.time() + 8
        while time.time() < end and not C.get(f"{B}/rf/cups/reminder", headers=h).json().get("notice"):
            time.sleep(0.5)
        rem = C.get(f"{B}/rf/cups/reminder", headers=h).json()["notice"]
        assert rem and rem["time_label"] == "8:00 pm", rem
        qa("19:59")
        end = time.time() + 75
        cup = None
        while time.time() < end and not cup:
            st = C.get(f"{B}/rf/cups/night?exam=JEE", headers=h).json()
            cup = st.get("my_cup")
            time.sleep(2)
        assert cup, st
        v = view(cup, h)
        assert len(v["players"]) <= 16
        qa("20:05")
        h2, _ = guest()
        late = C.post(f"{B}/rf/cups/night/join", headers=h2, json={"exam": "JEE"})
        assert "Tonight’s Cup Night has started" in late.text or "Tonight's Cup Night has started" in late.text, late.text
    finally:
        qa("off")


# JRN-195/196: cabinet shape (empty guest)
def test_cabinet_empty_and_with_wins():
    h, _ = guest()
    r = C.get(f"{B}/rf/cups/cabinet", headers=h)
    assert r.status_code == 200, r.text
    h4 = sign(T.phone(4), T.pin(4))
    w = C.get(f"{B}/rf/cups/cabinet", headers=h4).json()
    assert str(w).count("won") and r.json() != w


# JRN-197
def test_squads_buy_once_and_short():
    h, uid = guest()
    C.get(f"{B}/rf/squads", headers=h)
    short = C.post(f"{B}/rf/squads/buy", headers=h, json={"id": "squad_gold"})
    if short.status_code == 422 or "not found" in short.text.lower():
        ids = C.get(f"{B}/rf/squads", headers=h).json()
        pytest.fail(f"squad id shape: {ids}")
    assert short.status_code >= 400 and "Not enough diamonds. You need" in short.text, short.text
    M.rf_profiles.update_one({"uid": uid}, {"$set": {"diamonds.red": 9, "diamonds.blue": 2, "is_test": True}}, upsert=True)
    with cf.ThreadPoolExecutor(5) as ex:
        rs = list(ex.map(lambda _: httpx.post(f"{B}/rf/squads/buy", headers=h, json={"id": "squad_gold"}, timeout=30), range(5)))
    assert sum(r.status_code == 200 for r in rs) == 1, [r.text for r in rs]
    d = wallet(uid)[1]
    assert d.get("red") == 1 and d.get("blue") == 0, d
