"""Phase 19 All India Rapid: one test per API-bearing criterion. QA days in 2020-05 (test board only); clock off at end."""
import concurrent.futures as cf
import random
import time

import httpx
import pytest

from p19_helpers import B, C, M, answer, clock, finish, guest, key, start, wait

DAY = f"2020-05-{random.randint(1, 26):02d}"


@pytest.fixture(autouse=True, scope="module")
def _clock():
    clock(f"{DAY}T10:00:00")
    yield
    clock("off")


def test_one_try_resume_anticheat():
    h, uid = guest()
    with cf.ThreadPoolExecutor(6) as ex:
        rs = list(ex.map(lambda _: httpx.post(f"{B}/rf/daily/start", headers=h, json={"exam": "JEE"}, timeout=30).json(), range(6)))
    assert M.rf_daily_plays.count_documents({"uid": uid}) == 1
    t = rs[0]
    assert t["total"] == 45 and t["seconds"] == 20 and "answer" not in t["card"] and "explain" not in t["card"]
    early = answer(h, 0, 0).json()
    assert "outcome" not in early, early
    assert answer(h, 3, 0).status_code == 409
    wait(t)
    k = key("JEE", DAY, 0)
    with cf.ThreadPoolExecutor(4) as ex:
        out = list(ex.map(lambda _: httpx.post(f"{B}/rf/daily/answer", headers=h, json={"exam": "JEE", "i": 0, "choice": k}, timeout=30).json(), range(4)))
    assert sum("outcome" in o for o in out) == 1
    # resume: status shows playing at card 2 (i=1)
    st = C.get(f"{B}/rf/daily?exam=JEE", headers=h).json()
    assert st["you"]["status"] == "playing" and st["you"]["i"] == 1 and st["you"]["correct"] == 1
    # leave card 1 for > 22.5 s -> timed out
    time.sleep(2.4 + 23)
    r = start(h).json()
    assert r["i"] >= 2, r
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda _: httpx.post(f"{B}/rf/daily/finish", headers=h, json={"exam": "JEE"}, timeout=30), range(4)))
    assert M.rf_awards.count_documents({"uid": uid, "ref": f"daily:JEE:{DAY}"}) == 1
    assert start(h).json()["status"] == "done"
    mi = C.get(f"{B}/rf/daily/misses?exam=JEE", headers=h).json()
    assert any(x["i"] == 1 and x["outcome"] in ("timeout", "timed_out", "timedout") for x in mi["items"]), mi["items"]


def test_result_and_board_order():
    a, ua = guest()
    b, ub = guest()
    for h, right in ((a, True), (b, False)):
        t = start(h).json(); wait(t)
        k = key("JEE", DAY, 0)
        answer(h, 0, k if right else (k + 1) % 4)
        finish(h)
    ra = finish(a).json()["result"]
    rb = finish(b).json()["result"]
    assert ra["rank"] < rb["rank"] and ra["correct"] == 1 and rb["correct"] == 0
    assert "xp" in ra["reward"] and ra["reward"]["won"] is False
    bd = C.get(f"{B}/rf/daily/board?exam=JEE&day={DAY}", headers=a).json()
    assert bd["you"]["rank"] == ra["rank"]
    corr = [x["correct"] for x in bd["items"]]
    assert corr == sorted(corr, reverse=True)
    real = C.get(f"{B}/rf/daily/board?exam=JEE&day={DAY}", headers={"X-Guest-Id": "realcheck" + ua[-8:]}).json()
    assert real["players"] == 0


def test_misfires_sealing():
    h, _ = guest()
    t = start(h).json(); wait(t)
    m0 = C.get(f"{B}/rf/daily/misses?exam=JEE", headers=h)
    assert m0.status_code == 404 and m0.json()["detail"] == "Finish this All India Rapid round first."
    k = key("JEE", DAY, 0)
    a = answer(h, 0, (k + 1) % 4).json(); wait(a)
    answer(h, 1, None, True)
    r = finish(h)
    body = C.get(f"{B}/rf/daily/misses?exam=JEE", headers=h)
    mi = body.json()
    assert mi["sealed"] == 43 and {x["i"] for x in mi["items"]} == {0, 1}
    # sealed answers never in any response
    ids = M.rf_daily.find_one({"_id": f"JEE:{DAY}"})["card_ids"]
    c5 = M.content_cards.find_one({"id": ids[5]})
    assert c5["explain"] not in body.text + r.text
    for x in mi["items"]:
        assert {"subject", "chapter", "prompt", "answer", "explain", "outcome"} <= set(x)


def test_same_deck_and_neet():
    (h1, _), (h2, _) = guest(), guest()
    t1, t2 = start(h1).json(), start(h2).json()
    assert t1["card"]["prompt"] == t2["card"]["prompt"]
    finish(h1); finish(h2)
    n, _ = guest()
    tn = start(n, "NEET").json()
    assert tn["total"] == 45 and tn["card"]["subject"] == "Physics"
    ids = M.rf_daily.find_one({"_id": f"NEET:{DAY}"})["card_ids"]
    subs = [M.content_cards.find_one({"id": i})["subject"] for i in ids[:3]]
    assert "Biology" in subs[2] or subs[2] in ("Botany", "Zoology"), subs
    finish(n, "NEET")
    bn = C.get(f"{B}/rf/daily/board?exam=NEET&day={DAY}", headers=n).json()
    assert bn["you"]["rank"] is not None


def test_midnight_zz():
    d0 = f"2020-06-{random.randint(1, 27):02d}"
    d1 = f"2020-06-{int(d0[-2:]) + 1:02d}"
    # QA days are reused across runs (27 random dates): clear earlier runs' plays on them so 'yesterday' is this run's board
    M.rf_daily_plays.delete_many({"exam": "JEE", "day": {"$in": [d0, d1]}})
    clock(f"{d0}T23:59:30")
    h, _ = guest()
    t = start(h).json(); assert t["day"] == d0
    wait(t)
    assert answer(h, 0, key("JEE", d0, 0)).json()["outcome"] == "correct"
    time.sleep(30)
    st = C.get(f"{B}/rf/daily?exam=JEE", headers=h).json()
    assert st["day"] == d1 and st["ends_in"] > 86000
    old = set(M.rf_daily.find_one({"_id": f"JEE:{d0}"})["card_ids"])
    new = set(M.rf_daily.find_one({"_id": f"JEE:{d1}"})["card_ids"])
    assert not old & new
    fin = finish(h).json()["result"]
    assert fin["day"] == d0 and fin["correct"] == 1
    st = C.get(f"{B}/rf/daily?exam=JEE", headers=h).json()
    assert st["yesterday"][0]["you"]
