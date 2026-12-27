"""Phase 19: All India Rapid through the API on the running server, with the QA clock (features.daily.qa_clock).

QA days are in 2020 (never a real day), every player is a "t19…" guest on the test board, and synthetic board rows use
2020-02 days on the test board only: nothing touches the real board. The clock is always switched off at the end."""
import concurrent.futures as cf
import random
import subprocess
import time
import uuid

import pymongo
import pytest
import requests
from dotenv import dotenv_values

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"
S = requests.Session()
SUBJ = {"JEE": ["Physics", "Chemistry", "Mathematics"], "NEET": ["Physics", "Chemistry", "Biology"]}


def guest():
    g = "t19" + uuid.uuid4().hex[:12]
    return {"X-Guest-Id": g}, "g:" + g


def clock(arg):
    subprocess.run(["python", "-m", "features.daily.qa_clock", arg], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.3)


@pytest.fixture(autouse=True, scope="module")
def clock_off():
    yield
    clock("off")


def key_of(exam, i, day):
    ids = M.rf_daily.find_one({"_id": f"{exam}:{day}"})["card_ids"]
    return M.content_cards.find_one({"id": ids[i]}, {"answer": 1})["answer"]


def answer(h, exam, i, choice=None, skip=False):
    return S.post(f"{B}/rf/daily/answer", headers=h, json={"exam": exam, "i": i, "choice": choice, "skip": skip})


def wait_card(t):
    time.sleep(t.get("show_in_ms", 0) / 1000 + 0.05)


def test_fairness_ten_days_two_exams():
    """Q-110: same deck for everyone, no card twice across days, the deck's shape, nothing leaks before answering."""
    seen, leaks = {"JEE": set(), "NEET": set()}, 0
    # iteration 94: ten FRESH fixture days per run (a random January of 1950-1999). Re-using 2020 meant reading decks frozen by
    # earlier runs (a card later moved to review), and deleting them fights the server's in-memory deck cache.
    import random as _r
    # P116 triage (stale): 50 years ran out - a re-drawn year read decks frozen before the P114/P115 quarantines. Use a year
    # that has no deck yet (1000-1899 too), so every day is dealt now from today's served pool.
    taken = {int(d[-10:-6]) for d in M.rf_daily.distinct("_id") if d[-10:-6].isdigit()}
    year = _r.SystemRandom().choice([y for y in range(1000, 2000) if y not in taken])
    for k in range(10):
        day = f"{year}-01-{k + 1:02d}"
        clock(f"{day}T10:00:00")
        for exam in ("JEE", "NEET"):
            (h1, _), (h2, _) = guest(), guest()
            t1 = S.post(f"{B}/rf/daily/start", headers=h1, json={"exam": exam}).json()
            t2 = S.post(f"{B}/rf/daily/start", headers=h2, json={"exam": exam}).json()
            assert t1["day"] == day and t1["card"]["prompt"] == t2["card"]["prompt"] and t1["total"] == 45
            leaks += any(x in t1["card"] for x in ("answer", "explain", "id", "card_id"))
            doc = M.rf_daily.find_one({"_id": f"{exam}:{day}"})
            ids = doc["card_ids"]
            assert len(ids) == 45 and len(set(ids)) == 45 and not (set(ids) & seen[exam]), f"repeat on {exam} {day}"
            seen[exam] |= set(ids)
            cards = {c["id"]: c for c in M.content_cards.find({"id": {"$in": ids}}, {"_id": 0})}
            assert all(c["wc"]["served"] and not c.get("diagram") for c in cards.values())
            assert len({" ".join(c["prompt"].split()).casefold() for c in cards.values()}) == 45
            subj = [M.content_cards.find_one({"id": i})["subject"] for i in ids]
            assert all(s in SUBJ[exam][n % 3] or SUBJ[exam][n % 3] in s for n, s in enumerate(subj)), subj[:6]  # interleaved P, C, M/B
            for lane in range(3):
                chs = [doc["links"][ids[n]] for n in range(lane, 45, 3)]
                assert len(set(chs)) == 15  # 15 different chapters per subject
            # early answer ignored, out of order refused, then leave at card 2: the rest stays sealed
            early = answer(h1, exam, 0, 0).json()
            assert "outcome" not in early and early["i"] == 0
            assert answer(h1, exam, 4, 0).status_code == 409
            wait_card(t1)
            a = answer(h1, exam, 0, 0).json()
            assert a["outcome"] in ("correct", "incorrect") and "answer" in a and "answer" not in a["card"]
            wait_card(a)
            answer(h1, exam, 1, None, True)
            m = S.get(f"{B}/rf/daily/misses?exam={exam}", headers=h1)
            assert m.status_code == 404 and m.json()["detail"] == "Finish this All India Rapid round first."
            S.post(f"{B}/rf/daily/finish", headers=h1, json={"exam": exam})
            mm = S.get(f"{B}/rf/daily/misses?exam={exam}", headers=h1).json()
            assert mm["sealed"] == 43 and all(x["i"] < 2 for x in mm["items"])
            S.post(f"{B}/rf/daily/finish", headers=h2, json={"exam": exam})
    assert leaks == 0


def test_one_try_and_pay_once():
    """Q-111: parallel starts make one run; a replayed answer counts once; parallel finishes pay once."""
    clock("2020-01-15T11:00:00")
    h, uid = guest()
    with cf.ThreadPoolExecutor(8) as ex:
        rs = list(ex.map(lambda _: requests.post(f"{B}/rf/daily/start", headers=h, json={"exam": "JEE"}).json(), range(8)))
    assert M.rf_daily_plays.count_documents({"uid": uid}) == 1 and len({r["card"]["prompt"] for r in rs}) == 1
    wait_card(rs[0])
    right = key_of("JEE", 0, "2020-01-15")
    with cf.ThreadPoolExecutor(5) as ex:
        out = list(ex.map(lambda _: requests.post(f"{B}/rf/daily/answer", headers=h, json={"exam": "JEE", "i": 0, "choice": right}).json(), range(5)))
    p = M.rf_daily_plays.find_one({"uid": uid})
    assert p["i"] == 1 and p["correct"] == 1 and len(p["rows"]) == 1 and sum("outcome" in o for o in out) == 1
    with cf.ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda _: requests.post(f"{B}/rf/daily/finish", headers=h, json={"exam": "JEE"}), range(5)))
    assert M.rf_awards.count_documents({"uid": uid, "ref": "daily:JEE:2020-01-15"}) == 1
    prof = M.rf_profiles.find_one({"uid": uid})
    r = S.post(f"{B}/rf/daily/finish", headers=h, json={"exam": "JEE"}).json()["result"]
    assert r["reward"]["xp"] > 0 and M.rf_profiles.find_one({"uid": uid})["xp"] == prof["xp"]
    again = S.post(f"{B}/rf/daily/start", headers=h, json={"exam": "JEE"}).json()
    assert again["status"] == "done"  # one try a day
    assert M.rf_sessions.find_one({"id": f"daily:JEE:2020-01-15:{uid}", "mode": "daily"})  # misses go to Revision cards


def test_board_order_and_places():
    """Q-112 (+JRN-207): 2,000 synthetic runs on the test board; top 100 and sampled places match a reference sort."""
    day = "2020-02-01"
    M.rf_daily_plays.delete_many({"day": day, "exam": "JEE", "test": True, "synthetic": True})  # only this test's own synthetic rows
    rng, rows = random.Random(19), []
    for n in range(2000):
        rows.append({"exam": "JEE", "day": day, "uid": f"g:t19syn{n:05d}", "test": True, "synthetic": True, "status": "done", "i": 45, "rows": [],
                     "correct": rng.randint(20, 32), "ms": rng.randint(300, 340) * 1000, "finished_ts": 1580500000 + rng.randint(0, 5000) + n / 1000})
    M.rf_daily_plays.insert_many(rows)
    ref = sorted(rows, key=lambda x: (-x["correct"], x["ms"], x["finished_ts"]))
    place = {x["uid"]: k + 1 for k, x in enumerate(ref)}
    b = S.get(f"{B}/rf/daily/board?exam=JEE&day={day}", headers={"X-Guest-Id": "t19syn00000"}).json()
    assert b["players"] == 2000 and len(b["items"]) == 100
    wrong = sum(b["items"][k]["correct"] != ref[k]["correct"] or b["items"][k]["ms"] != ref[k]["ms"] for k in range(100))
    for n in rng.sample(range(2000), 60):
        me = S.get(f"{B}/rf/daily/board?exam=JEE&day={day}", headers={"X-Guest-Id": f"t19syn{n:05d}"}).json()["you"]
        wrong += me["rank"] != place[f"g:t19syn{n:05d}"]
    assert wrong == 0
    real = S.get(f"{B}/rf/daily/board?exam=JEE&day={day}", headers={"X-Guest-Id": "realplayer" + uuid.uuid4().hex[:8]}).json()
    assert real["players"] == 0  # the real board never shows test rows


@pytest.mark.timeout(240)  # P116 triage: it used to hang a full run; a hung clock wait now fails in 4 min, never blocks
def test_midnight():
    """Q-114 / JRN-208: a run that began at 23:59:30 finishes after midnight on its own day; the new day opens a fresh deck."""
    d0 = f"2020-{random.randint(4, 12):02d}-{random.randint(1, 27):02d}"  # a fresh QA day each run: its board starts empty
    d1 = f"{d0[:8]}{int(d0[8:]) + 1:02d}"
    # Own data: an earlier run may have drawn these two QA days in another order, so their decks start from nothing.
    M.rf_daily.delete_many({"_id": {"$in": [f"{x}:{d}" for x in ("JEE", "NEET") for d in (d0, d1)]}})
    M.rf_daily_plays.delete_many({"day": {"$in": [d0, d1]}})
    clock(f"{d0}T23:59:30")
    h, uid = guest()
    t = S.post(f"{B}/rf/daily/start", headers=h, json={"exam": "JEE"}).json()
    assert t["day"] == d0
    st = S.get(f"{B}/rf/daily?exam=JEE", headers=h).json()
    assert 25 <= st["ends_in"] <= 31
    wait_card(t)
    a = answer(h, "JEE", 0, key_of("JEE", 0, d0)).json()
    assert a["outcome"] == "correct"
    time.sleep(30)  # past 00:00 IST
    st = S.get(f"{B}/rf/daily?exam=JEE", headers=h).json()
    assert st["day"] == d1 and st["ends_in"] > 86000 and st["you"]["status"] == "new"
    old = M.rf_daily.find_one({"_id": f"JEE:{d0}"})["card_ids"]
    new = M.rf_daily.find_one({"_id": f"JEE:{d1}"})["card_ids"]
    assert not set(old) & set(new)
    fin = S.post(f"{B}/rf/daily/finish", headers=h, json={"exam": "JEE"}).json()["result"]
    assert fin["day"] == d0 and fin["correct"] == 1
    st = S.get(f"{B}/rf/daily?exam=JEE", headers=h).json()
    assert st["yesterday"][0]["you"] and st["yesterday"][0]["correct"] == 1  # "Yesterday's champion: You · 1/45"
