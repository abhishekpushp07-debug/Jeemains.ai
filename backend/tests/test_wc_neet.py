# Witcircle part 4, NEET in the Quiz (wc_neet.py, the NEET gate in exam_groups.py, rapid_deck.py, card_bank.py), on its
# own test database: NEET opens only for a Witcircle build while NEET is on and safe mode off; each chapter only once the
# owner approves it; Botany and Zoology are Biology's cards; JEE is answered exactly as before.
import asyncio
import hashlib
import os
import sys
from datetime import datetime, timedelta, timezone

import pytest
from dotenv import dotenv_values
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # run from /app too (tests/regress_all.sh)
import card_bank  # noqa: E402
import exam_groups  # noqa: E402
import rapid_deck  # noqa: E402
import scope  # noqa: E402
import wc_neet  # noqa: E402
import witcircle as wc  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_wc_neet"
assert NAME.endswith("_t_wc_neet") and NAME != ENV["DB_NAME"]  # only its own test database
sync = MongoClient(ENV["MONGO_URL"])[NAME]
TOKEN = "owner-test-session-token-wcneet-0123456789"
WRITE = {"X-Owner-Panel": "1"}
MARK = {"X-WC-Build": "1"}
CHAPTERS = [("JEE", "Physics", "Kinematics"), ("JEE", "Physics", "Optics"), ("NEET", "Physics", "Kinematics"), ("NEET", "Physics", "Gravitation"),
            ("NEET", "Chemistry", "Mole Concept"), ("NEET", "Biology", "Plant Kingdom"), ("NEET", "Biology", "Ecosystem"), ("NEET", "Biology", "Animal Kingdom")]


def card(exam, subject, chapter, k):
    return {"id": f"{exam[0]}-{subject[:3]}-{chapter[:6]}-{k}", "exam": exam, "subject": subject, "chapter": chapter, "topic": chapter,
            "prompt": f"{exam} {subject} {chapter} question number {k}?", "options": ["a", "b", "c", "d"], "answer": 0, "explain": "", "diagram": None}


@pytest.fixture(scope="module")
def db():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    sync.rf_cards.insert_many([card(e, s, c, k) for e, s, c in CHAPTERS for k in range(40)])
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(TOKEN.encode()).hexdigest(), "who": "ow***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(hours=1)})
    wc._cache["value"], wc_neet._cache["value"] = None, None
    yield AsyncMongoClient(ENV["MONGO_URL"])[NAME]
    wc._cache["value"], wc_neet._cache["value"] = None, None
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


@pytest.fixture(scope="module")
def c(db):
    app = FastAPI()
    app.include_router(card_bank.make_router(db), prefix="/api")
    app.include_router(wc_neet.make_router(db), prefix="/api")
    app.add_middleware(wc.Mark, db=db)
    with TestClient(app, base_url="https://testserver") as tc:
        yield tc


def switches(**s):
    sync.wc_settings.update_one({"_id": "switches"}, {"$set": {"safe": False, "neet": False, **s}}, upsert=True)
    wc._cache["value"] = None


def approve(*chapters, on=True):
    for subject, chapter in chapters:
        sync.wc_neet_chapters.update_one({"_id": wc_neet.key_of(subject, chapter)}, {"$set": {"subject": subject, "chapter": chapter, "on": on}}, upsert=True)
    wc_neet._cache["value"] = None


def only(*chapters):
    """Exactly these NEET chapters open, every other one closed (every chapter is open until the owner closes it)."""
    keep = set(chapters)
    for s, chs in wc_neet.ORDER.items():
        for ch in chs:
            sync.wc_neet_chapters.update_one({"_id": wc_neet.key_of(s, ch)}, {"$set": {"subject": s, "chapter": ch, "on": (s, ch) in keep}}, upsert=True)
    wc_neet._cache["value"] = None


def owner(**h):
    return {"Cookie": f"jl_owner={TOKEN}", **h}


def run(make):
    """A direct call with its own client, opened and closed in its own loop (the module's client stays the TestClient's)."""
    async def go():
        client = AsyncMongoClient(ENV["MONGO_URL"])
        try:
            return await make(client[NAME])
        finally:
            await client.close()
    return asyncio.run(go())


def as_call(marked: bool, **s):
    """The gate as it stands inside a call: the build mark noted, the owner's switches as last read."""
    wc._marked.set(marked)
    wc._cache["value"] = {**wc.DEFAULTS, **s}


def test_the_gate():
    as_call(False, neet=True)
    with pytest.raises(HTTPException) as e:
        exam_groups.require_active_exam("NEET")  # an old JEELIVE build never reaches NEET
    assert e.value.status_code == 410
    assert exam_groups.require_active_exam("JEE") == "JEE" and exam_groups.require_active_exam(None) == "JEE"
    as_call(True, neet=False)
    with pytest.raises(HTTPException):
        exam_groups.require_active_exam("NEET")  # NEET off
    as_call(True, neet=True, safe=True)
    with pytest.raises(HTTPException):
        exam_groups.require_active_exam("NEET")  # safe mode wins
    as_call(True, neet=True)
    assert exam_groups.require_active_exam("NEET") == "NEET"
    assert exam_groups.resolve_exam("NEET", "Botany") == "NEET" and exam_groups.resolve_exam("NEET", "Biology") == "NEET"
    with pytest.raises(HTTPException) as e:
        exam_groups.resolve_exam("JEE", "Botany")
    assert e.value.status_code == 422
    as_call(False)


def test_lists_and_labels():
    assert sum(len(v) for v in wc_neet.ORDER.values()) == 84 and len(wc_neet.BOTANY) == 17 and len(wc_neet.ZOOLOGY) == 15
    assert sum(n for *_, n in wc_neet.DAILY_LANES) == 45 and [n for *_, n in wc_neet.DAILY_LANES] == [11, 11, 12, 11]
    assert wc_neet.part_of("Biology", "Ecosystem") == "Botany" and wc_neet.part_of("Biology", "Animal Kingdom") == "Zoology"
    assert wc_neet.part_of("Physics", "Ecosystem") is None and wc_neet.real_subject("Zoology") == "Biology" and wc_neet.real_subject("Physics") == "Physics"
    whole = scope.normalise([{"subject": s} for s in ("Zoology", "Botany", "Chemistry", "Physics")])
    assert [p["subject"] for p in whole] == ["Physics", "Chemistry", "Botany", "Zoology"] and scope.label_of(whole) == "PCB Mixed"
    assert scope.label_of(scope.normalise([{"subject": s} for s in ("Physics", "Chemistry", "Mathematics")])) == "PCM Mixed"  # as before
    assert scope.Pick(subject="Botany", chapter="Ecosystem").subject == "Botany"


def test_pools_keep_neet_to_approved_chapters(db):
    assert "Plant Kingdom" in run(lambda d: rapid_deck.selection_pool(d, "NEET", "Botany"))  # every chapter open by default
    only()
    jee = run(lambda d: rapid_deck.selection_pool(d, "JEE", "Physics"))
    assert sorted(jee) == ["Kinematics", "Optics"] and len(jee["Kinematics"]) == 40  # JEE: every chapter, as always
    assert run(lambda d: rapid_deck.selection_pool(d, "NEET", "Physics")) == {}  # every chapter closed by the owner
    only(("Physics", "Kinematics"), ("Biology", "Ecosystem"))
    assert sorted(run(lambda d: rapid_deck.selection_pool(d, "NEET", "Physics"))) == ["Kinematics"]
    assert sorted(run(lambda d: rapid_deck.selection_pool(d, "NEET", "Botany"))) == ["Ecosystem"]
    assert run(lambda d: rapid_deck.selection_pool(d, "NEET", "Zoology")) == {}  # Animal Kingdom not approved
    deck = run(lambda d: rapid_deck.fresh_deck(d, "NEET", None, count=30, picks=[{"subject": "Botany", "chapter": None}]))
    assert len(deck) == 30 and {(d["subject"], d["chapter"]) for d in deck} == {("Biology", "Ecosystem")}
    lanes = run(wc_neet.daily_lanes)
    assert lanes == [("Physics", ["Kinematics"], 11), ("Chemistry", [], 11), ("Biology", ["Ecosystem"], 12), ("Biology", [], 11)]


def test_catalog(c):
    switches(neet=True)
    assert c.get("/api/rf/catalog?exam=NEET").status_code == 410  # no build mark: an old build
    assert c.get("/api/rf/catalog?exam=JEE").json()["exam"] == "JEE"
    switches(neet=False)
    assert c.get("/api/rf/catalog?exam=NEET", headers=MARK).status_code == 410  # NEET off
    switches(neet=True)
    only(("Physics", "Kinematics"), ("Biology", "Ecosystem"), ("Biology", "Animal Kingdom"))
    got = c.get("/api/rf/catalog?exam=NEET", headers=MARK).json()
    assert got["exam"] == "NEET" and got["review_status"] == "pilot_review_pending"
    shown = {s["name"]: [(ch["name"], ch["count"]) for ch in s["chapters"]] for s in got["subjects"]}
    assert shown == {"Physics": [("Kinematics", 40)], "Botany": [("Ecosystem", 40)], "Zoology": [("Animal Kingdom", 40)]}  # Chemistry: none approved
    switches(neet=True, safe=True)
    assert c.get("/api/rf/catalog?exam=NEET&x=1", headers=MARK).status_code == 410  # safe mode wins
    switches(neet=False)


def test_owner_approves_chapters(c):
    assert c.get("/api/owner/witcircle/neet/chapters").status_code == 401
    rows = c.get("/api/owner/witcircle/neet/chapters", headers=owner()).json()
    assert rows["total"] == 84 and all(set(r) >= {"subject", "part", "chapter", "cards", "on"} for r in rows["chapters"])
    assert next(r for r in rows["chapters"] if r["chapter"] == "Plant Kingdom") == {**next(r for r in rows["chapters"] if r["chapter"] == "Plant Kingdom"), "part": "Botany", "cards": 40, "on": False}
    body = {"items": [{"subject": "Chemistry", "chapter": "Mole Concept", "on": True}]}
    assert c.post("/api/owner/witcircle/neet/chapters", json=body, headers=owner()).status_code in (401, 403)  # writes need the panel's mark
    assert c.post("/api/owner/witcircle/neet/chapters", json={"items": [{"subject": "Biology", "chapter": "Mole Concept", "on": True}]}, headers=owner(**WRITE)).status_code == 422
    assert c.post("/api/owner/witcircle/neet/chapters", json=body, headers=owner(**WRITE)).status_code == 200
    assert any(r["chapter"] == "Mole Concept" and r["on"] and r["by"] == "ow***@test" for r in c.get("/api/owner/witcircle/neet/chapters", headers=owner()).json()["chapters"])
    assert sync.wc_neet_chapter_log.count_documents({}) == 1
    assert c.post("/api/owner/witcircle/neet/chapters", json={"items": [{"subject": "Chemistry", "chapter": "Mole Concept", "on": False}]}, headers=owner(**WRITE)).status_code == 200
    assert sync.wc_neet_chapters.find_one({"_id": "Chemistry|Mole Concept"})["on"] is False and sync.wc_neet_chapter_log.count_documents({}) == 2  # turned off, kept


def test_rounds_take_botany_and_zoology():
    # The Solo Sprint and Duel requests name NEET's halves of Biology as students pick them (Witcircle part 4, 11 Dec).
    import duels
    import sprints
    for s in ("Botany", "Zoology", "Biology", "Physics", "Mathematics"):
        assert sprints.SessionCreate(subject=s, request_id="round-0001").subject == s
    assert duels.DuelCreate.model_fields["subject"].annotation == scope.Subject
    with pytest.raises(Exception):
        sprints.SessionCreate(subject="Astronomy", request_id="round-0001")


def test_neet_biology_cards_say_their_half():
    # A NEET Biology card goes out saying Botany or Zoology; JEE's and NEET's other cards are as before.
    base = {"id": "x", "prompt": "q?", "options": ["a", "b", "c", "d"], "answer": 0}
    assert card_bank.public_card(card_bank.Card(**base, exam="NEET", subject="Biology", chapter="Plant Kingdom"))["part"] == "Botany"
    assert card_bank.public_card(card_bank.Card(**base, exam="NEET", subject="Biology", chapter="Animal Kingdom"))["part"] == "Zoology"
    assert "part" not in card_bank.public_card(card_bank.Card(**base, exam="NEET", subject="Physics", chapter="Kinematics"))
    assert "part" not in card_bank.public_card(card_bank.Card(**base, exam="JEE", subject="Physics", chapter="Kinematics"))


def test_held_cards_stay_out_and_open_scope(db, monkeypatch):
    # Cards whose answer key and explanation disagree are held out of NEET decks and lists until checked (wc_neet_held.json).
    assert len(wc_neet.HELD) == 59
    only(("Biology", "Plant Kingdom"))
    held = card("NEET", "Biology", "Plant Kingdom", 3)["id"]
    monkeypatch.setattr(wc_neet, "HELD", frozenset({held}))
    wc_neet.forget_held()  # v6 part 2: the held list is read again within 30 s; this test changes it now
    pool = run(lambda d: rapid_deck.selection_pool(d, "NEET", "Botany"))
    ids = {r[0] for rows in pool.values() for r in rows}
    assert held not in ids and len(ids) == 39 and set(pool) == {"Plant Kingdom"}
    q = run(lambda d: wc_neet.open_scope(d, "NEET"))
    assert sync.rf_cards.count_documents({"$and": [{"exam": "NEET"}, q]}) == 39  # the approved chapter only, the held card left out
    q = run(lambda d: wc_neet.open_scope(d, "NEET", "Zoology"))
    assert sync.rf_cards.count_documents({"$and": [{"exam": "NEET"}, q]}) == 0  # Animal Kingdom not approved
    assert run(lambda d: wc_neet.open_scope(d, "JEE")) == {}
    approve(("Biology", "Plant Kingdom"), on=False)
    q = run(lambda d: wc_neet.open_scope(d, "NEET"))
    assert sync.rf_cards.count_documents({"$and": [{"exam": "NEET"}, q]}) == 0  # nothing approved: nothing shown
