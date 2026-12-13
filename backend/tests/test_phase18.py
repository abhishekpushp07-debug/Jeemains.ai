"""Phase 18: Knockout Cups, Cup Night (QA clock), crowns and Cheer Squads, through the API on the running server.

Match results are set on the match documents (scores, time, a forfeit) and then the real settle path decides the match and
moves the cup, so every advancer, bye, round and payout is the server's own. Guests are throwaway "t18…" ids; the fixed TEST
accounts are only used for Friends cups and always leave no open cup behind."""
import asyncio
import concurrent.futures as cf
import os
import subprocess
import time
import uuid

import pymongo
import requests
from dotenv import dotenv_values

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"
S = requests.Session()
PHY = [{"subject": "Physics", "chapter": None}]
DONE = {"ms": 0}


def guest():
    g = "t18" + uuid.uuid4().hex[:12]
    return {"X-Guest-Id": g}, "g:" + g


def sign(phone, pin):
    return {"Authorization": "Bearer " + S.post(f"{B}/account/signin", json={"phone": phone, "pin": pin}).json()["token"]}


def create(h, size=4, kind="open", picks=PHY, **kw):
    return S.post(f"{B}/rf/cups", headers=h, json={"kind": kind, "size": size, "exam": "JEE", "picks": picks, **kw})


def view(cid, h):
    return S.get(f"{B}/rf/cups/{cid}", headers=h).json()


def close_lobby(cid):
    M.rf_cups.update_one({"id": cid}, {"$set": {"expires_ts": time.time() - 1}})


def wait(cid, h, ok, secs=20):
    end = time.time() + secs
    while time.time() < end:
        v = view(cid, h)
        if ok(v):
            return v
        time.sleep(0.4)
    raise AssertionError(f"cup {cid} stuck: {v['status']} round {v['round']}")


def force(did, results):
    """results: uid -> (score, ms, forfeit). Every human is marked done, so the next look closes the match."""
    for uid, (score, ms, gone) in results.items():
        M.rf_duels.update_one({"id": did, "players.uid": uid}, {"$set": {"players.$.score": score, "players.$.ms": ms, "players.$.forfeit": gone, "players.$.done": True,
                                                                         "players.$.answers": [{"i": i, "outcome": "skipped", "ms": 0} for i in range(15)]}})


def expected(did):
    d = M.rf_duels.find_one({"id": did})
    ps = d["players"]
    if d.get("winner") in [p["uid"] for p in ps]:
        return d["winner"]
    return min(ps, key=lambda p: (bool(p.get("forfeit")), bool(p.get("bot")), p["ms"]))["uid"]


def play_out(cid, h, plan):
    """Plays every round: plan(round, humans_in_match) -> results for force(). Checks each advancer against the rule."""
    wrong = 0
    for _ in range(6):
        c = M.rf_cups.find_one({"id": cid})
        if c["status"] == "finished":
            return c, wrong
        rnd = c["round"]
        rows = c["rounds"][rnd] if len(c.get("rounds") or []) > rnd else []
        for row in rows:
            if row["duel_id"] and not row["winner"]:
                d = M.rf_duels.find_one({"id": row["duel_id"]})
                humans = [p["uid"] for p in d["players"] if not p.get("bot")]
                force(row["duel_id"], plan(rnd, humans))
        t0 = time.time()
        v = wait(cid, h, lambda v: v["status"] == "finished" or v["round"] > rnd, 30)
        assert time.time() - t0 < 30
        c = M.rf_cups.find_one({"id": cid})
        for row in c["rounds"][rnd]:
            if row["duel_id"]:
                wrong += row["winner"] != expected(row["duel_id"])
            elif not (row["a"] and row["b"]):
                wrong += row["winner"] != (row["a"] or row["b"])  # a bye goes through
    raise AssertionError("cup did not finish")


def wallet(uid):
    p = M.rf_profiles.find_one({"uid": uid}) or {}
    return p.get("coins", 0), dict(p.get("diamonds") or {}), p.get("cups_won", 0), p.get("paid_refs", [])


def test_hub_rules_and_watch():
    (h, uid), (h2, _) = guest(), guest()
    r = create(h, 4)
    c = r.json()
    assert r.status_code == 200 and c["kind"] == "open" and c["cards"] == 15 and len(c["code"]) == 6
    assert create(h2, 4).json()["id"] == c["id"]  # REQ-370: the second student joins the first's cup
    again = create(h, 8)
    assert again.status_code == 409 and again.json()["detail"] == "Finish the cup you are in first."
    short = S.post(f"{B}/rf/cups/watch", headers=h2, json={"code": "AB"})
    assert short.status_code == 400 and short.json()["detail"] == "Enter the cup’s 6-letter watch code."
    early = S.post(f"{B}/rf/cups/{c['id']}/start", headers=h)
    assert early.status_code == 403  # an Open Cup never starts early
    bad = S.post(f"{B}/rf/cups/watch", headers=h2, json={"code": "ZZZZZZ"})
    assert bad.status_code == 404 and bad.json()["detail"].startswith("No cup has this code")
    (h3, _) = guest()
    w = S.post(f"{B}/rf/cups/watch", headers=h3, json={"code": c["code"]}).json()
    assert w["spectating"] and w["id"] == c["id"] and "cards" not in str(w["rounds"])
    lv = S.post(f"{B}/rf/cups/{c['id']}/leave", headers=h2)
    assert lv.json() == {"ok": True}
    close_lobby(c["id"])
    v = wait(c["id"], h, lambda v: v["status"] == "live" and v["my_duel"])
    assert v["rounds"][0]["name"] == "Semi-finals" and sum(p["bot"] for p in v["players"]) == 3
    assert len({p["name"] for p in v["players"]}) == 4  # no two practice rivals share a name
    left = S.post(f"{B}/rf/cups/{c['id']}/leave", headers=h)
    assert left.status_code == 409 and left.json()["detail"] == "The cup has started. Leaving a match now counts as a loss."
    S.post(f"{B}/rf/duels/{v['my_duel']}/forfeit", headers=h)  # leaving counts as a loss (REQ-382)
    v = wait(c["id"], h, lambda v: v["status"] == "finished" or v["players"][[p["you"] for p in v["players"]].index(True)]["out"])
    me = next(p for p in v["players"] if p["you"])
    assert me["out"]


def test_cups_correctness_many():
    """Q-100: 4/8/16 open cups (alone, several humans, ties by time, a forfeit) + friends cups with byes. Zero wrong advancers."""
    wrong = 0
    for size in (4, 8, 16, 4, 8, 16):  # alone: champion pays 30 coins + 1 red, once
        h, uid = guest()
        c = create(h, size).json()
        close_lobby(c["id"])
        wait(c["id"], h, lambda v: v["status"] == "live")
        before = wallet(uid)
        cup, w = play_out(c["id"], h, lambda rnd, hs: {u: (12, 40000, False) for u in hs})
        wrong += w
        after = wallet(uid)
        assert cup["champion"] == uid and after[0] - before[0] == 30 and after[1].get("red", 0) - before[1].get("red", 0) == 1 and after[2] == before[2] + 1
        assert after[3].count("cup:" + c["id"]) == 1
    for size, n in ((8, 3), (16, 5), (4, 2), (8, 4), (16, 3), (4, 4)):  # several humans; ties decided by time; one forfeit
        guests = [guest() for _ in range(n)]
        c = create(guests[0][0], size).json()
        for g, _ in guests[1:]:
            assert create(g, size).json()["id"] == c["id"]
        close_lobby(c["id"])
        wait(c["id"], guests[0][0], lambda v: v["status"] == "live")
        rank = {u: k for k, (_, u) in enumerate(guests)}
        plan = lambda rnd, hs: {u: (10, 30000 + rank[u] * 1000, rank[u] == n - 1 and rnd == 0) for u in hs}  # noqa: E731
        befores = {u: wallet(u) for _, u in guests}
        cup, w = play_out(c["id"], guests[0][0], plan)
        wrong += w
        champ = cup["champion"]
        if not champ.startswith("bot-"):
            assert wallet(champ)[0] - befores[champ][0] == 30 + 40 * (n - 1)
            final = cup["rounds"][-1][0]
            runner = final["b"] if final["a"] == champ else final["a"]
            if runner in befores and n > 2:
                assert wallet(runner)[0] - befores[runner][0] == 15 * (n - 1)
        for _, u in guests:
            assert wallet(u)[3].count("cup:" + c["id"]) <= 1
    assert wrong == 0, wrong
    DONE["cups"] = 12


def test_friends_cup_rules_and_byes():
    a, b, c3, g7 = sign(T.phone(4), T.pin(4)), sign(T.phone(5), T.pin(5)), sign(T.phone(3), T.pin(3)), sign(T.phone(7), T.pin(7))
    pid = lambda h: S.get(f"{B}/rf/friends/code/{S.get(f'{B}/rf/friends/code', headers=h).json()['code']}", headers=h).json()["pid"]  # noqa: E731
    for h in (a, b, c3):  # nothing open or live from an earlier run
        for x in S.get(f"{B}/rf/cups", headers=h).json()["items"]:
            if x["status"] == "open":
                S.post(f"{B}/rf/cups/{x['id']}/leave", headers=h)
            elif x["status"] == "live":
                play_out(x["id"], h, lambda rnd, hs: {u: (5, 50000, False) for u in hs})
    r = create(a, 8, "private", pids=[pid(g7)])
    assert r.status_code == 403 and r.json()["detail"] == "Add this player with their Friend Code first."
    r = create(a, 8, "private", pids=[])
    assert r.status_code == 400 and r.json()["detail"] == "Pick friends or a gang for your cup."
    cup = create(a, 8, "private", pids=[pid(b), pid(c3)]).json()
    assert S.post(f"{B}/rf/cups/{cup['id']}/join", headers=b).status_code == 200
    s = S.post(f"{B}/rf/cups/{cup['id']}/start", headers=b)
    assert s.status_code == 403 and s.json()["detail"] == "Only the player who opened the cup can start it."
    assert S.post(f"{B}/rf/cups/{cup['id']}/start", headers=a).status_code == 200
    v = wait(cup["id"], a, lambda v: v["status"] == "live")
    assert v["size"] == 2 and v["rounds"][0]["name"] == "Final"  # 2 players: straight to the final
    did = v["my_duel"]
    d = M.rf_duels.find_one({"id": did})
    force(did, {p["uid"]: (9, 50000 if k else 40000, False) for k, p in enumerate(d["players"])})
    v = wait(cup["id"], a, lambda v: v["status"] == "finished")
    assert v["champion"] is not None
    # three players in an 8-cup: 4 slots, one bye that goes straight through
    cup = create(a, 8, "private", pids=[pid(b), pid(c3)]).json()
    S.post(f"{B}/rf/cups/{cup['id']}/join", headers=b)
    S.post(f"{B}/rf/cups/{cup['id']}/join", headers=c3)
    S.post(f"{B}/rf/cups/{cup['id']}/start", headers=a)
    v = wait(cup["id"], a, lambda v: v["status"] == "live")
    row = M.rf_cups.find_one({"id": cup["id"]})["rounds"][0]
    assert v["size"] == 4 and sum(1 for m in row if not (m["a"] and m["b"])) == 1 and all(m["winner"] for m in row if not (m["a"] and m["b"]))
    c, w = play_out(cup["id"], a, lambda rnd, hs: {u: (8, 45000 + k * 10, False) for k, u in enumerate(hs)})
    assert w == 0 and c["status"] == "finished"
    # nobody joins: after the lobby, "Not enough players"
    cup = create(a, 4, "private", pids=[pid(b)]).json()
    assert cup["expires_in"] >= 295
    close_lobby(cup["id"])
    assert wait(cup["id"], a, lambda v: v["status"] == "expired")["status"] == "expired"


def qa(arg, *flags):
    subprocess.run(["python", "-m", "features.cups.qa_clock", arg, *flags], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.3)


def qa_at(hh, mm, ss):
    """Like `qa_clock HH:MM` but to the second, on the same epoch (the QA row the backend reads within 1 s). Returns the
    real time at which the QA clock reaches the next whole minute."""
    from datetime import datetime, timedelta, timezone
    ist = timezone(timedelta(hours=5, minutes=30))
    now = time.time()
    target = datetime.fromtimestamp(now, ist).replace(hour=hh, minute=mm, second=ss, microsecond=0).timestamp()
    M.rf_qa.update_one({"_id": "cup_clock"}, {"$set": {"on": True, "offset": target - now, "set_ts": now, "is_test": True}}, upsert=True)
    return now + (60 - ss)


def test_cup_night_with_qa_clock():
    """Q-101 / JRN-193-194: doors, seat, guard, 7:55 reminder, the 8 pm draw with no app open, late join."""
    try:
        qa("18:50", "--fresh")
        (h1, u1), (h2, u2), (h3, u3), (h4, _) = guest(), guest(), guest(), guest()
        r = S.post(f"{B}/rf/cups/night/join", headers=h1, json={"exam": "JEE"})
        assert r.status_code == 409 and r.json()["detail"] == "Doors open at 7:00 pm. Come back then to take your seat."
        assert S.get(f"{B}/rf/cups/night?exam=JEE", headers=h1).json()["phase"] == "soon"
        qa("19:10")
        for h in (h1, h2):
            n = S.post(f"{B}/rf/cups/night/join", headers=h, json={"exam": "JEE"}).json()
            assert n["joined"] and n["phase"] == "doors" and n["label"] == "PCM Mixed"
        n = S.post(f"{B}/rf/cups/night/join", headers=h3, json={"exam": "NEET"}).json()
        assert n["joined"] and n["label"] == "PCB Mixed"
        qa("19:51")
        g = create(h1, 4)
        assert g.status_code == 409 and g.json()["detail"] == "Cup Night starts at 8:00 pm and your seat is waiting. Leave Cup Night first to play another cup now."
        qa("19:55")
        end = time.time() + 8
        while time.time() < end and not S.get(f"{B}/rf/cups/reminder", headers=h1).json()["notice"]:
            time.sleep(0.5)
        rem = S.get(f"{B}/rf/cups/reminder", headers=h1).json()["notice"]
        assert rem and rem["time_label"] == "8:00 pm"
        t8 = qa_at(19, 59, 57)  # Phase 34d: 3 s before 8 pm, to the second (no 60 s wall-clock wait in a busy suite)
        # 8:00 pm with no app open: nobody calls the API; the server's own tick must draw within 10 s
        while time.time() < t8 + 12:
            nid = M.rf_cup_nights.find_one({"_id": {"$regex": "-JEE$"}, "status": {"$in": ["seated"]}, "start_ts": {"$gt": t8 - 5}})
            if nid:
                break
            time.sleep(0.5)
        assert nid and nid["seated_ts"] - nid["start_ts"] < 10, "Cup Night not drawn within 10 s"
        cups = list(M.rf_cups.find({"night": nid["_id"]}))
        assert len(cups) == 1 and cups[0]["status"] == "live" and len(cups[0]["players"]) == 4 and sum(p.get("bot", False) for p in cups[0]["players"]) == 2
        assert M.rf_cups.find_one({"night": {"$regex": "-NEET$"}, "night_no": 1, "label": "PCB Mixed", "created_ts": {"$gt": t8 - 5}})
        n = S.get(f"{B}/rf/cups/night?exam=JEE", headers=h1).json()
        assert n["my_cup"] == cups[0]["id"] and n["status"] == "seated"
        late = S.post(f"{B}/rf/cups/night/join", headers=h4, json={"exam": "JEE"})
        assert late.status_code == 409 and late.json()["detail"] == "Tonight's Cup Night has started. The next one is tomorrow at 8:00 pm."
        # the night pays its bonus: champion +1 gold +1 emerald
        before = wallet(u1)
        c, w = play_out(cups[0]["id"], h1, lambda rnd, hs: {u: (14, 30000 if u == u1 else 60000, False) for u in hs})
        assert w == 0 and c["champion"] == u1
        g = c["gems"][u1]
        assert g.get("gold") == 1 and g.get("emerald") == 1 and g.get("red") == 3  # 4-cup, 2 humans: red 3 + the night bonus
        assert wallet(u1)[1].get("gold", 0) - before[1].get("gold", 0) == 1
        v = view(c["id"], h1)
        assert v["first_title"] and v["title_no"] == 1 and v["my_crown"] == {"won": 1, "real": 1}
        for x in (h1, h2, h3):
            S.get(f"{B}/rf/cups/night?exam=JEE", headers=x)
    finally:
        qa("off")


def test_squads_parallel_buy_once():
    """Q-102: 5 parallel buys charge once; short diamonds give the exact message; equip changes the squad."""
    h, uid = guest()
    S.get(f"{B}/rf/squads", headers=h)
    M.rf_profiles.update_one({"uid": uid}, {"$set": {"diamonds": {"red": 9, "blue": 2}, "is_test": True}}, upsert=True)
    with cf.ThreadPoolExecutor(5) as ex:
        codes = [r.status_code for r in ex.map(lambda _: requests.post(f"{B}/rf/squads/buy", headers=h, json={"id": "squad_gold"}), range(5))]
    p = M.rf_profiles.find_one({"uid": uid})
    assert codes.count(200) == 1 and p["diamonds"]["red"] == 1 and p["diamonds"]["blue"] == 0 and p["owned"] == ["squad_gold"]
    short = S.post(f"{B}/rf/squads/buy", headers=h, json={"id": "squad_royal"})
    assert short.status_code == 409 and short.json()["detail"] == "Not enough diamonds. You need 6 more Blue, 2 more Emerald. Win them in cups and Phoenix streaks."
    s = S.get(f"{B}/rf/squads", headers=h).json()
    assert s["squad"] == {"id": "squad_gold", "level": 2, "title": "Golden Glam"} and [i["wins"] for i in s["items"]] == [1, 3, 8, 15]
    assert S.post(f"{B}/rf/squads/equip", headers=h, json={"id": "squad_legend"}).status_code == 409
    assert S.get(f"{B}/rf/art/squad3_up.webp").headers["content-type"] == "image/webp"
    assert S.get(f"{B}/rf/art/../server.py").status_code == 404


def test_cabinet_and_crown_everywhere():
    h, uid = guest()
    empty = S.get(f"{B}/rf/cups/cabinet", headers=h).json()
    assert empty["cups_won"] == 0 and empty["crown"] is None and empty["squad"]["level"] == 1
    c = create(h, 4).json()
    close_lobby(c["id"])
    wait(c["id"], h, lambda v: v["status"] == "live")
    play_out(c["id"], h, lambda rnd, hs: {u: (12, 40000, False) for u in hs})
    cab = S.get(f"{B}/rf/cups/cabinet", headers=h).json()
    assert cab["cups_won"] == 1 and cab["crown"] == {"won": 1, "real": 0} and cab["cups_played"] == 1 and cab["win_rate"] == 100 and cab["titles"]
    assert S.get(f"{B}/rf/profile", headers=h).json()["crown"] == {"won": 1, "real": 0}
    v = view(c["id"], h)
    assert v["first_title"] and next(p for p in v["players"] if p["you"])["crown"] == {"won": 1, "real": 0}  # the new crown shows in the cup it was won
    c2 = create(h, 4).json()  # the next cup shows the crown next to the name
    assert next(p for p in c2["players"] if p["you"])["crown"] == {"won": 1, "real": 0}
    S.post(f"{B}/rf/cups/{c2['id']}/leave", headers=h)
