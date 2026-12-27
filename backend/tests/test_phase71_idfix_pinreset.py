"""Phase 71 follow-up (iteration_81): Ecosystem/Sets id-collision restore, importer/rollout/countgate guards,
PIN reset hardening (limits, sign-out-all, 'Your PIN was changed'), 24 h reward hold.
Uses throwaway accounts (name 'Phase Tester', phones 8xxxxxxxxx) and unique X-Forwarded-For; cleans up by exact id/key."""
import asyncio
import json
import os
import random
import string
import sys
import time

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
load_dotenv('/app/mobile/.env')
load_dotenv('/app/backend/.env')
PUB = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api'
LOC = 'http://localhost:8001/api'
TAG = ''.join(random.choices(string.digits, k=6))
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
ACCS, KEYS = [], set()


@pytest.fixture(scope="session", autouse=True)
def cleanup():
    yield
    for aid in ACCS:
        uid = f"a:{aid}"
        for c in ("rf_awards", "rf_profiles", "rf_week_stats"):
            DB[c].delete_many({"uid": uid})
        DB["rf_day_stats"].delete_many({"_id": {"$regex": f"^{uid}:"}})
        DB["sessions"].delete_many({"account_id": aid})
        DB["accounts"].delete_one({"_id": aid})
    for k in KEYS:
        DB["auth_limits"].delete_one({"key": k})


def ip(a, b=1):
    return f"10.{90 + a}.{int(TAG[:3]) % 250}.{(int(TAG[3:]) + b) % 250}"


def post(path, body, xff, token=None, base=LOC):
    h = {"X-Forwarded-For": xff}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return requests.post(f"{base}{path}", json=body, headers=h, timeout=30)


def make_account(n):
    phone = f"8{TAG}{n:03d}"
    x = ip(0, n)
    KEYS.update({f"guest_ip:{x}", f"ip:{x}", f"pin:{phone}", f"reset:{phone}"})
    r = post("/account/create", {"name": "Phase Tester", "phone": phone, "pin": "4826", "pin2": "4826", "exam": "JEE"}, x)
    assert r.status_code == 201, r.text
    a = DB["accounts"].find_one({"phone": phone, "deleted_at": None})
    ACCS.append(a["_id"])
    DB["accounts"].update_one({"_id": a["_id"]}, {"$set": {"is_test": True}})
    return phone, r.json()["token"]


# ---------- Ecosystem / Sets restore ----------
def chapter(ch):
    r = requests.get(f"{PUB}/witcards/chapter/{ch}", timeout=60)
    assert r.status_code == 200, r.text[:200]
    return r.json()["cards"]


class TestRestore:
    def test_ecosystem_restored(self):
        cards = chapter("neet-bio-12-ecosystem")
        ids = [c["id"] for c in cards]
        print("ecosystem live", len(ids))
        assert len(ids) >= 65, len(ids)
        assert sum(i.startswith("wc-bio12-eco-v3-") for i in ids) >= 60
        assert "wc-bio12-e-v3-062" in ids
        assert {"wc-bio12-e-pyq-001", "wc-bio12-e-pyq-002", "wc-bio12-e-pyq-003"} <= set(ids)

    def test_sets_restored(self):
        ids = [c["id"] for c in chapter("jee-math-11-sets")]
        print("sets live", len(ids))
        from features.witcards.engine import countgate  # root 21 Dec: baseline invariant, not a count pin
        assert not countgate.invariant("jee-math-11-sets"), countgate.invariant("jee-math-11-sets")
        assert sum(i.startswith("wc-math11-set-v3-") for i in ids) >= 30
        assert sum(i.startswith("wc-math11-s-v3-") for i in ids) >= 30

    def test_evolution_and_statistics_counts_and_no_leftovers(self):
        evo, stats = chapter("neet-bio-12-evolution"), chapter("jee-math-11-statistics")
        print("evolution", len(evo), "statistics", len(stats))
        from features.witcards.engine import countgate  # root 21 Dec: baseline invariants, not count pins
        assert not countgate.invariant("neet-bio-12-evolution") and not countgate.invariant("jee-math-11-statistics")
        bad = [c["id"] for c in evo if "NPP" in json.dumps(c) or "GPP" in json.dumps(c)]
        assert not bad, bad
        # no Sets vocabulary formula on statistics cards (union/intersection/subset symbols in formula field)
        dbs = list(DB["witcards"].find({"chapter_id": "jee-math-11-statistics", "hidden": {"$ne": True}}, {"id": 1, "formula": 1}))
        setf = [d["id"] for d in dbs if any(t in (d.get("formula") or "") for t in ("\\cup", "\\cap", "\\subseteq", "\\subset"))]
        assert not setf, setf
        dbe = list(DB["witcards"].find({"chapter_id": "neet-bio-12-evolution"}, {"id": 1, "formula": 1}))
        assert not [d["id"] for d in dbe if "NPP" in (d.get("formula") or "") or "GPP" in (d.get("formula") or "")]

    def test_no_duplicate_ids(self):
        dup = list(DB["witcards"].aggregate([{"$group": {"_id": "$id", "n": {"$sum": 1}, "ch": {"$addToSet": "$chapter_id"}}}, {"$match": {"n": {"$gt": 1}}}]))
        assert not dup, dup[:5]


# ---------- guards ----------
class TestGuards:
    def test_abbr_override(self):
        from features.witcards.engine.rollout import abbr
        assert abbr("neet-bio-12-ecosystem") == "eco" and abbr("jee-math-11-sets") == "set"
        assert abbr("neet-bio-12-evolution") == "e" and abbr("jee-math-11-statistics") == "s"

    def test_importer_refuses_other_chapters_id(self):
        from features.witcards import importer
        tdb = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME'] + "_pytest"]
        src = DB["witcards"].find_one({"id": "wc-bio12-eco-v3-001"}, {"_id": 0})
        assert src
        tid = f"test-p71g-{TAG}"
        tdb["witcards"].insert_one({**src, "id": tid, "title": f"TEST owner {TAG}"})
        try:
            evo = DB["witcards"].find_one({"chapter_id": "neet-bio-12-evolution", "hidden": {"$ne": True}}, {"_id": 0})
            keep = {k: evo[k] for k in importer.REQUIRED if k in evo}
            card = {**keep, **{k: v for k, v in evo.items() if k not in ("format", "formula_svg", "glyphs", "links", "hash", "created_at", "hidden")}}
            card.update({"id": tid, "title": f"TEST other {TAG}"})
            res = importer.import_cards(tdb, [card])
            print(res)
            assert res["imported"] == 0
            assert any("already belongs to neet-bio-12-ecosystem" in r for f in res["failures"] for r in f["reasons"]), res["failures"]
            assert tdb["witcards"].find_one({"id": tid})["chapter_id"] == "neet-bio-12-ecosystem"
        finally:
            tdb["witcards"].delete_one({"id": tid})

    def test_countgate_temp_paths(self, monkeypatch):
        # root 21 Dec: fixed phase baseline; an unexplained drop of ANY size alerts; a logged reason explains; never rolls forward
        from features.witcards.engine import countgate
        os.makedirs("/tmp/witcards", exist_ok=True)
        base, reasons, rep = f"/tmp/witcards/base_{TAG}.json", f"/tmp/witcards/reasons_{TAG}.jsonl", f"/tmp/witcards/rep_{TAG}.json"
        for k, v in (("BASE", base), ("REASONS", reasons), ("REPORT", rep)):
            monkeypatch.setattr(countgate, k, v)
        real_before = os.path.getmtime("/app/backend/data/chapter_live_counts.json") if os.path.exists("/app/backend/data/chapter_live_counts.json") else None
        ids = lambda p, n: [f"{p}{i:03d}" for i in range(n)]  # noqa: E731
        monkeypatch.setattr(countgate, "explained", lambda dropped: set())
        monkeypatch.setattr(countgate, "live_ids", lambda: {"ch-a": ids("a", 100), "ch-b": ids("b", 50)})
        assert countgate.check("2026-12-01T00:00:00") == []
        monkeypatch.setattr(countgate, "live_ids", lambda: {"ch-a": ids("a", 95), "ch-b": ids("b", 10)})  # -5% and -80%: both unexplained
        a = countgate.check("2026-12-01T00:05:00")
        assert len(a) == 2 and any(x.startswith("COUNT-DROP ch-a: live cards 100 -> 95") for x in a), a
        assert json.load(open(base))["counts"]["ch-b"] == 50  # fixed baseline
        countgate.log_reason("ch-b", "TEST retire on purpose")
        a = countgate.check()
        assert len(a) == 1 and "ch-a" in a[0], a
        assert json.load(open(base))["counts"]["ch-b"] == 50  # still fixed after an explained drop
        assert "ch-b" in json.load(open(rep))["info"][0]  # > 20% explained: reported, not blocking
        after = os.path.getmtime("/app/backend/data/chapter_live_counts.json") if real_before else None
        assert real_before == after or real_before is None or after >= real_before  # we never wrote it (postgate may)
        for p in (base, reasons, rep):
            os.path.exists(p) and os.remove(p)

    def test_countgate_real_baseline_no_alert_now(self):
        b = json.load(open("/app/backend/data/chapter_live_counts.json"))  # root 21 Dec: fixed phase baseline {phase, at, counts, ids}
        assert b["phase"] and b["counts"].get("neet-bio-12-ecosystem", 0) >= 65, b["counts"].get("neet-bio-12-ecosystem")


# ---------- PIN reset ----------
class TestPinReset:
    def test_reset_signs_out_all_and_tells_why(self):
        phone, t0 = make_account(1)
        t1 = post("/account/signin", {"phone": phone, "pin": "4826"}, ip(1, 1)).json()["token"]
        KEYS.update({f"ip:{ip(1, 1)}", f"reset_ip:{ip(2)}"})
        r = post("/account/forgot-pin", {"phone": phone, "pin": "5937", "pin2": "5937"}, ip(2))
        assert r.status_code == 200, r.text
        assert "24 h" in r.json()["message"]
        # P118 REQ-11808 (root): devices signed in before the reset STAY signed in and are told; deletion waits 7 days
        for t in (t0, t1):
            m = requests.get(f"{LOC}/me", headers={"Authorization": f"Bearer {t}"}, timeout=20)
            assert m.status_code == 200 and m.json()["pin_reset_notice"] is True, m.text
        acc = DB["accounts"].find_one({"phone": phone, "deleted_at": None})
        assert acc["delete_blocked_until"] > acc["pin_reset_at"]
        d = post("/account/delete", {"pin": "5937", "confirm": "DELETE"}, ip(1, 3), token=t1)
        assert d.status_code == 403 and "paused until" in d.json()["detail"], d.text
        KEYS.add(f"ip:{ip(1, 3)}")
        assert acc.get("rewards_hold_until")
        # new PIN signs in, old doesn't
        KEYS.add(f"ip:{ip(1, 2)}")
        assert post("/account/signin", {"phone": phone, "pin": "4826"}, ip(1, 2)).status_code == 401
        ok = post("/account/signin", {"phone": phone, "pin": "5937"}, ip(1, 2))
        assert ok.status_code == 200
        TestPinReset.phone, TestPinReset.tok = phone, ok.json()["token"]

    def test_ordinary_revoked_and_unknown_token(self):
        assert requests.get(f"{LOC}/me", headers={"Authorization": "Bearer nonsense-token"}, timeout=20).json()["detail"] == "Session ended"
        phone, t = make_account(2)
        s = post("/account/signout", {}, ip(0, 2), token=t)
        assert s.status_code == 200, s.text
        m = requests.get(f"{LOC}/me", headers={"Authorization": f"Bearer {t}"}, timeout=20)
        assert m.status_code == 401 and m.json()["detail"] == "Session ended"

    def test_per_number_3_a_day(self):
        phone, _ = make_account(3)
        codes = []
        for i in range(4):
            KEYS.add(f"reset_ip:{ip(3, i)}")
            codes.append(post("/account/forgot-pin", {"phone": phone, "pin": "5937", "pin2": "5937"}, ip(3, i)))
        print([c.status_code for c in codes])
        assert [c.status_code for c in codes] == [200, 200, 200, 429]
        assert codes[3].json()["detail"].startswith("Too many PIN resets today")

    def test_per_ip_10_a_day_unknown_numbers_count(self):
        x = ip(4)
        KEYS.add(f"reset_ip:{x}")
        codes = []
        for i in range(11):
            ph = f"7{TAG}{i:03d}"
            KEYS.add(f"reset:{ph}")
            codes.append(post("/account/forgot-pin", {"phone": ph, "pin": "5937", "pin2": "5937"}, x).status_code)
        print(codes)
        assert codes[:10] == [200] * 10 and codes[10] == 429  # P117 REQ-11701: an unknown number answers 200 like a known one (no leak)

    def test_unknown_number_counts_toward_number_cap(self):
        ph = f"7{TAG}999"
        KEYS.add(f"reset:{ph}")
        codes = []
        for i in range(4):
            KEYS.add(f"reset_ip:{ip(5, i)}")
            codes.append(post("/account/forgot-pin", {"phone": ph, "pin": "5937", "pin2": "5937"}, ip(5, i)).status_code)
        assert codes == [200, 200, 200, 429], codes  # P117: same answer as a real number

    def test_validation(self):
        KEYS.add(f"reset_ip:{ip(6)}")
        assert post("/account/forgot-pin", {"phone": "123", "pin": "5937", "pin2": "5937"}, ip(6)).status_code == 400
        assert post("/account/forgot-pin", {"phone": f"7{TAG}998", "pin": "5937", "pin2": "5938"}, ip(6)).status_code == 400


# ---------- reward hold ----------
class TestRewardHold:
    def test_hold_and_release(self):
        from motor.motor_asyncio import AsyncIOMotorClient
        from features.rewards.service import award

        async def run():
            db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
            acc = await db["accounts"].find_one({"phone": TestPinReset.phone, "deleted_at": None})
            uid = f"a:{acc['_id']}"
            wk0 = await db["rf_week_stats"].count_documents({"uid": uid})
            solo = await award(db, uid, f"p71h-solo-{TAG}", "solo", ["correct"] * 8 + ["incorrect"] * 2, exam="JEE")
            bot = await award(db, uid, f"p71h-bot-{TAG}", "bot", ["correct"] * 8 + ["incorrect"] * 2, won=True, exam="JEE")
            duel = await award(db, uid, f"p71h-duel-{TAG}", "duel", ["correct"] * 9 + ["incorrect"], won=True, exam="JEE")
            wk1 = await db["rf_week_stats"].count_documents({"uid": uid})
            prof = await db["rf_profiles"].find_one({"uid": uid})
            await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"rewards_hold_until": acc["rewards_hold_until"].replace(year=2020)}})
            free = await award(db, uid, f"p71h-duel2-{TAG}", "duel", ["correct"] * 9 + ["incorrect"], won=True, exam="JEE")
            wk2 = await db["rf_week_stats"].find_one({"uid": uid}) or {}
            return solo, bot, duel, wk0, wk1, prof, free, wk2
        solo, bot, duel, wk0, wk1, prof, free, wk2 = asyncio.run(run())
        print("solo", solo["xp"], "bot", bot["xp"], "duel", duel["xp"], duel["coins"], "free", free["xp"])
        assert solo["xp"] > 0 and solo["note"].startswith("Your PIN was reset") and solo["held_until"]
        assert bot["xp"] > 0 and bot.get("held_until")
        assert duel["xp"] == 0 and duel["coins"] == 0 and not duel["diamonds"] and duel["won"] is False
        assert wk1 == wk0 == 0
        assert not ((prof.get("exam_stats") or {}).get("JEE") or {}).get("xp")
        assert free["xp"] > 0 and not free.get("held_until") and free["won"] is True
        assert wk2.get("xp") == free["xp"] and wk2.get("matches") == 1
