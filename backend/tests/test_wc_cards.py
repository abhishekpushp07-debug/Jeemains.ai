# Witcircle v6 Part 2, NEET cards a student can trust (wc_cards.py, wc_neet.held), on its own test database: reports
# (one per student per card; 3 students hold a NEET card, never a JEE card), the owner's release / keep held / fix (the
# old card kept), the review list, chapter health and the spot-check sample. Nothing is deleted, no expiry index made.
import hashlib
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import pytest
from dotenv import dotenv_values
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # run from /app too (tests/regress_all.sh)
import wc_cards  # noqa: E402
import wc_neet  # noqa: E402
from rf_access import rf_user  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_wc_cards"
assert NAME.endswith("_t_wc_cards") and NAME != ENV["DB_NAME"]  # only its own test database
sync = MongoClient(ENV["MONGO_URL"])[NAME]
TOKEN = "owner-test-session-token-cards-0123456789"
WRITE = {"X-Owner-Panel": "1"}
NEET_ID, NEET_2, JEE_ID, NEET_3 = "t-neet-card-0001", "t-neet-card-0002", "t-jee-card-00001", "t-neet-card-0003"


def card(cid, exam, subject, chapter, answer=2):
    return {"id": cid, "exam": exam, "subject": subject, "chapter": chapter, "prompt": f"Question {cid}?", "options": ["A1", "B1", "C1", "D1"],
            "answer": answer, "explain": f"Because of C1 ({cid}).", "diagram": None}


@pytest.fixture(scope="module")
def c():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(TOKEN.encode()).hexdigest(), "who": "ow***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(hours=1)})
    sync.rf_cards.insert_many([card(NEET_ID, "NEET", "Biology", "Plant Kingdom"), card(NEET_2, "NEET", "Biology", "Plant Kingdom"),
                               card(JEE_ID, "JEE", "Physics", "Kinematics"), card(NEET_3, "NEET", "Biology", "Animal Kingdom")])
    db = AsyncMongoClient(ENV["MONGO_URL"])[NAME]
    app = FastAPI()
    app.include_router(wc_cards.make_router(db, rf_user), prefix="/api")

    @app.on_event("startup")
    async def indexes():
        await wc_cards.ensure_indexes(db)
    wc_neet.forget_held()
    with TestClient(app, base_url="https://testserver") as tc:
        yield tc
    wc_neet.forget_held()
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


def as_(uid):
    return {"X-RF-User": uid}


def owner(**h):
    return {"Cookie": f"jl_owner={TOKEN}", **h}


def report(c, uid, cid=NEET_ID, reason="wrong_answer", note=""):
    return c.post("/api/rf/cards/report", headers=as_(uid), json={"card_id": cid, "reason": reason, "note": note})


def held_now():
    async def go():
        return await wc_neet.held(AsyncMongoClient(ENV["MONGO_URL"])[NAME], fresh=True)
    import asyncio
    return asyncio.run(go())


def test_held_list_is_the_reviewed_list_and_the_checks():
    assert wc_neet.HELD <= held_now()  # the 59 reviewed cards stay held
    assert wc_neet.FINDING_HOLDS <= held_now()
    review_only = {cid for cid, fs in wc_neet.FINDINGS.items() if all(f["check"] in wc_neet.REVIEW_ONLY for f in fs)}
    assert not (review_only & wc_neet.FINDING_HOLDS)  # a formula's spelling alone never holds a card
    assert wc_neet.class_of("Biology", "Plant Kingdom") == "11" and wc_neet.class_of("Chemistry", "Biomolecules") == "12"
    assert all(wc_neet.class_of(s, ch) for s, chs in wc_neet.ORDER.items() for ch in chs)  # every NEET chapter has its NCERT class


def test_report_needs_a_player_and_a_card(c):
    assert c.post("/api/rf/cards/report", json={"card_id": NEET_ID, "reason": "typo"}).status_code == 401
    assert report(c, "player-cards-0001", cid="t-no-such-card-99").status_code == 404
    assert report(c, "player-cards-0001", reason="spam").status_code == 422
    assert c.post("/api/rf/cards/report", headers=as_("player-cards-0001"), json={"card_id": NEET_ID, "reason": "typo", "x": 1}).status_code == 422


def test_three_students_hold_a_neet_card_one_student_counts_once(c):
    for _ in range(3):
        assert report(c, "player-cards-0001", note="  key   is B ").json() == {"ok": True}
    assert sync.wc_card_reports.count_documents({"card": NEET_ID}) == 1
    assert sync.wc_card_reports.find_one({"card": NEET_ID})["note"] == "key is B"
    assert NEET_ID not in held_now()
    report(c, "player-cards-0002")
    assert NEET_ID not in held_now()
    report(c, "player-cards-0003", reason="wrong_explanation")
    assert NEET_ID in held_now()
    h = sync.wc_card_holds.find_one({"_id": NEET_ID})
    assert h["held"] is True and h["by"] == "students" and "reported by 3 students" in h["history"][-1]["why"]


def test_jee_reports_are_kept_and_never_hold(c):
    for i in range(4):
        report(c, f"player-cards-j00{i}", cid=JEE_ID)
    assert sync.wc_card_reports.count_documents({"card": JEE_ID}) == 4
    assert JEE_ID not in held_now() and sync.wc_card_holds.find_one({"_id": JEE_ID}) is None


def test_guest_reports_are_kept_and_never_hold(c):
    for i in range(4):
        assert report(c, f"guest-00000000000{i}", cid=NEET_3).json() == {"ok": True}
    assert sync.wc_card_reports.count_documents({"card": NEET_3, "guest": True}) == 4
    assert NEET_3 not in held_now() and sync.wc_card_holds.find_one({"_id": NEET_3}) is None


def test_owner_routes_need_the_owner_and_writes_the_panel_mark(c):
    for path in ("/api/owner/witcircle/cards/review", "/api/owner/witcircle/cards/health", "/api/owner/witcircle/cards/sample?subject=Biology&chapter=Plant%20Kingdom"):
        assert c.get(path).status_code == 401
        assert c.get(path, headers=as_("player-cards-0001")).status_code == 401  # a student is not the owner
    assert c.post(f"/api/owner/witcircle/cards/{NEET_ID}/release", headers=owner(), json={"why": "x"}).status_code == 403  # no panel mark
    assert c.post(f"/api/owner/witcircle/cards/{NEET_ID}/release", json={"why": "x"}, headers=WRITE).status_code == 401
    assert NEET_ID in held_now()


def test_review_lists(c):
    held = c.get("/api/owner/witcircle/cards/review?what=held", headers=owner()).json()
    mine = [x for x in held["cards"] if x["id"] == NEET_ID]
    assert held["total"] >= 1 and mine and mine[0]["held"] and mine[0]["reports"] == 3 and mine[0]["report_reasons"]["wrong_explanation"] == 1
    assert mine[0]["part"] == "Botany" and mine[0]["notes"] == ["key is B"]
    rep = c.get("/api/owner/witcircle/cards/review?what=reported", headers=owner()).json()
    ids, counts = [x["id"] for x in rep["cards"]], [x["reports"] for x in rep["cards"]]
    assert counts == sorted(counts, reverse=True) and {JEE_ID, NEET_ID, NEET_3} <= set(ids)  # most reported first, JEE and guests included
    assert c.get("/api/owner/witcircle/cards/review?what=all", headers=owner()).status_code == 422


def test_release_keeps_history_and_new_reports_count_again(c):
    r = c.post(f"/api/owner/witcircle/cards/{NEET_ID}/release", headers=owner(**WRITE), json={"why": "checked against NCERT"})
    assert r.status_code == 200 and r.json()["held"] is False
    assert NEET_ID not in held_now()
    h = sync.wc_card_holds.find_one({"_id": NEET_ID})
    assert [x["held"] for x in h["history"]] == [True, False] and h["history"][-1]["by"] == "ow***@test"
    time.sleep(0.01)
    report(c, "player-cards-0001")  # reported before the release: counts again now
    report(c, "player-cards-0004")
    assert NEET_ID not in held_now()
    report(c, "player-cards-0005")
    assert NEET_ID in held_now()
    assert sync.wc_card_reports.count_documents({"card": NEET_ID}) == 5  # every report kept
    assert c.post(f"/api/owner/witcircle/cards/{JEE_ID}/release", headers=owner(**WRITE), json={}).status_code == 404  # JEE cards are never held


def test_fix_keeps_the_old_card(c):
    bad = [({}, 422), ({"why": "x"}, 422), ({"answer": 5, "why": "checked"}, 422), ({"answer": 1, "why": "checked", "extra": 1}, 422)]
    for body, code in bad:
        assert c.post(f"/api/owner/witcircle/cards/{NEET_2}/fix", headers=owner(**WRITE), json=body).status_code == code, body
    assert c.post(f"/api/owner/witcircle/cards/{JEE_ID}/fix", headers=owner(**WRITE), json={"answer": 1, "why": "checked"}).status_code == 409
    r = c.post(f"/api/owner/witcircle/cards/{NEET_2}/fix", headers=owner(**WRITE), json={"answer": 1, "why": "checked against NCERT"})
    assert r.status_code == 200 and r.json()["answer"] == 1 and r.json()["versions"] == 1
    r = c.post(f"/api/owner/witcircle/cards/{NEET_2}/fix", headers=owner(**WRITE), json={"explain": "Because B1 is right.", "why": "clearer"})
    assert r.json()["explain"] == "Because B1 is right." and r.json()["versions"] == 2
    now = sync.rf_cards.find_one({"id": NEET_2})
    assert now["answer"] == 1 and isinstance(now["answer"], int) and now["fixed_by"] == "ow***@test" and isinstance(now["fixed_at"], str)
    was = [v["was"] for v in sync.wc_card_versions.find({"card": NEET_2}).sort("version", 1)]
    assert was[0]["answer"] == 2 and was[0]["explain"] == f"Because of C1 ({NEET_2})." and was[1]["answer"] == 1
    assert [x["did"] for x in sync.wc_card_log.find({"card": NEET_2}).sort("at", 1)] == ["fixed", "fixed"]


def test_health_and_sample(c):
    d = c.get("/api/owner/witcircle/cards/health", headers=owner()).json()
    assert len(d["chapters"]) == sum(len(v) for v in wc_neet.ORDER.values())
    pk = next(x for x in d["chapters"] if x["subject"] == "Biology" and x["chapter"] == "Plant Kingdom")
    assert pk == {"subject": "Biology", "part": "Botany", "chapter": "Plant Kingdom", "class": "11", "cards": 2, "held": 1, "reported_cards": 1, "reports": 5}
    s = c.get("/api/owner/witcircle/cards/sample?subject=Biology&chapter=Plant%20Kingdom", headers=owner()).json()
    assert [x["id"] for x in s["cards"]] == [NEET_2]  # the held card is never in a sample


def test_nothing_deleted_no_expiry(c):
    for name in ("wc_card_reports", "wc_card_holds", "wc_card_versions", "wc_card_log"):
        assert not [i for i in sync[name].list_indexes() if "expireAfterSeconds" in i], name
    assert sync.rf_cards.count_documents({}) == 4


def test_one_time_repair_applies_once_and_keeps_the_old_card(c, tmp_path):
    import asyncio
    import json
    a, b, d, k = (card(f"t-fix-card-000{i}", "NEET", "Biology", "Plant Kingdom") for i in range(1, 5))
    sync.rf_cards.insert_many([dict(x) for x in (a, b, d, k)])
    fp = wc_cards.fingerprint
    data = {"ref": "fix-test", "editor": "anthropic/editor", "checkers": ["openai/one", "gemini/two"], "cards": [
        {"id": a["id"], "was": fp(a), "action": "fixed", "set": {"answer": 1, "explain": "Because B1 is right."}, "why": "the key was on C"},
        {"id": b["id"], "was": fp(b), "action": "retired", "set": {}, "why": "the same question as another card"},
        {"id": d["id"], "was": "changed-since", "action": "fixed", "set": {"answer": 0}, "why": "never applied"},
        {"id": k["id"], "was": fp(k), "action": "kept", "set": {}, "why": "the flag was mistaken"},
        {"id": JEE_ID, "was": "x", "action": "fixed", "set": {"answer": 0}, "why": "a JEE card is never touched"}]}
    path = tmp_path / "fixes.json"
    path.write_text(json.dumps(data))

    async def go():
        return await wc_cards.apply_fixes(AsyncMongoClient(ENV["MONGO_URL"])[NAME], path)
    for cid in (a["id"], b["id"], k["id"]):
        sync.wc_card_holds.update_one({"_id": cid}, {"$set": {"held": True}}, upsert=True)
    assert asyncio.run(go()) == 3
    assert asyncio.run(go()) == 0  # once only, at every later start
    x = sync.rf_cards.find_one({"id": a["id"]})
    assert x["answer"] == 1 and x["explain"] == "Because B1 is right." and x["fix_ref"] == "fix-test" and x["prompt"] == a["prompt"]
    assert isinstance(x["fixed_at"], str)  # plain JSON: a card goes to the app as it is kept
    was = sync.wc_card_versions.find_one({"_id": f"{a['id']}:fix-test"})
    assert was["was"]["answer"] == 2 and was["was"]["explain"] == a["explain"] and was["version"] == 1
    assert sync.rf_cards.find_one({"id": b["id"]})["retired"] is True and sync.rf_cards.count_documents({"id": b["id"]}) == 1
    assert sync.rf_cards.find_one({"id": d["id"]})["answer"] == 2 and not sync.wc_card_versions.find_one({"card": d["id"]})
    assert sync.rf_cards.find_one({"id": k["id"]})["answer"] == 2 and sync.rf_cards.find_one({"id": JEE_ID})["answer"] == 2
    for cid in (a["id"], b["id"], k["id"]):
        h = sync.wc_card_holds.find_one({"_id": cid})
        assert h["held"] is False and h["history"][-1]["by"].startswith("one-time repair"), cid
    assert sync.wc_card_holds.find_one({"_id": d["id"]}) is None
    assert {x["did"] for x in sync.wc_card_log.find({"card": {"$in": [a["id"], b["id"], k["id"]]}})} == {"fixed", "retired", "kept", "released"}
