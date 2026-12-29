"""Phase 2 checks (JRN-61..JRN-75 server side). Run: cd /app/backend && python -m pytest tests/test_phase2.py -q
Reads the reference only to compare (never writes to it)."""
import glob
import gzip
import hashlib
import json
import os
import random
import re
from pathlib import Path

import pytest
import requests
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL

BASE = os.environ.get("API_BASE", "http://localhost:8001")
SRC = Path("/app/" + "jee" + "live_reference")
DATA = Path(__file__).resolve().parent.parent / "data"
db = MongoClient(MONGO_URL)[DB_NAME]


def get(path, **kw):
    return requests.get(BASE + path, timeout=20, **kw)


def source_cards():
    out = {}
    for f in sorted(glob.glob(str(SRC / "backend/rapidfire/cards/*.json"))) + sorted(glob.glob(str(SRC / "neetlive/content/cards/*.json"))):
        for c in json.load(open(f)):
            out.setdefault(c["id"], c)  # first seen wins, as the copy does
    return out


@pytest.fixture(scope="module")
def src():
    return source_cards()


def test_copy_complete_and_unchanged(src):  # JRN-61, JRN-67, Q-18, Q-19
    # iteration 93: the reference copy only; Witcircle's own questions (provenance "Witcircle ...": expansion candidates and the
    # card factory, reviewed on their own track) are not part of it
    assert db.content_cards.count_documents({"provenance": {"$not": {"$regex": "^Witcircle"}}}) == len(src)
    rnd = random.Random(7)
    for cid in rnd.sample(sorted(src), 400):
        doc = db.content_cards.find_one({"id": cid}, {"_id": 0, "wc": 0})
        # every copied field unchanged; later pipelines may ADD fields (picture, review_status), never alter the copied ones
        # P116 triage (stale): since P114/P115 (root-approved) the verification releases own `verified` and `review_status`
        # (revertible release logs; the source values stay in the reference copy this test reads)
        own = {"verified", "review_status"} if str(doc.get("review_status") or "").startswith(("p114-", "p115-", "p124-")) else set()  # P124: p124-bitsat releases own them too
        assert {k: doc.get(k) for k in src[cid] if k not in own} == {k: v for k, v in src[cid].items() if k not in own}, cid


def test_exam_tags(src):  # REQ-117, REQ-117b, JRN-75
    for c in db.content_cards.find({}, {"id": 1, "subject": 1, "wc": 1, "syllabus": 1, "provenance": 1}).limit(60000):
        wc = c["wc"]
        assert wc["exam"] in ("JEE", "NEET", "BITSAT")
        assert wc["exams"][0] == wc["exam"]
        if wc["exam"] == "JEE" and c["subject"] in ("Physics", "Chemistry"):
            assert wc["exams"] == ["JEE", "NEET"] and len(wc["links"]) == 2 and wc["links"][1].startswith("neet-")
        else:
            assert wc["exams"] == [wc["exam"]]
        if not wc["served"] and not str(c.get("provenance") or "").startswith("Witcircle"):  # a Witcircle card is unserved while in review, not as a duplicate
            assert wc.get("held") or (wc["exam"] == "NEET" and wc["duplicate_of"] and wc["links"] == []) \
                or str((wc.get("removed") or {}).get("reason") or "").startswith(("p110 quarantine", "p114-", "p115-", "p133 orphan fix", "p124"))  # P133: copies of P114-quarantined cards  # P116 triage: + the P114/P115 quarantines  # a duplicate, on the source hold list, or quarantined (Phase 110)


def test_duplicates_are_same_question():
    norm = lambda v: " ".join(str(v).split()).lower()  # noqa: E731
    for d in db.content_cards.find({"wc.served": False, "wc.duplicate_of": {"$ne": None}, "provenance": {"$not": {"$regex": "^Witcircle"}}}).limit(300):
        j = db.content_cards.find_one({"id": d["wc"]["duplicate_of"]})
        assert norm(d["prompt"]) == norm(j["prompt"]) and [norm(o) for o in d["options"]] == [norm(o) for o in j["options"]] and d["answer"] == j["answer"]


def test_every_card_linked():  # REQ-128, Q-21
    assert db.content_cards.count_documents({"wc.chapter_id": None}) == 0
    r = get("/api/content/report").json()
    assert r["linkage"]["unlinked"] == 0 and r["unlinked"] == []


def test_rerun_adds_nothing():  # REQ-119, JRN-62
    meta = db.content_meta.find_one({"_id": "copy"})
    assert meta["runs"] >= 2 and meta["last_write"]["upserted"] == 0


def test_rank_files_identical():  # REQ-120, JRN-63
    files = [f for f in (SRC / "backend/rank_data").rglob("*") if f.is_file()]
    assert files
    for f in files:
        ours = DATA / "rank" / f.relative_to(SRC / "backend/rank_data")
        assert hashlib.sha256(ours.read_bytes()).hexdigest() == hashlib.sha256(f.read_bytes()).hexdigest()


def test_rf_tables():  # REQ-121, JRN-64
    names = {d["_id"] for d in db.content_tables.find({}, {"_id": 1})}
    assert {"store_items", "avatars", "rewards", "bot_players", "art_manifest"} <= names
    shop = db.content_tables.find_one({"_id": "store_items"})["data"]
    assert len(shop["coins"]) > 5 and db.content_tables.find_one({"_id": "bot_players"})["data"]["names"]


def test_syllabus_shape():  # REQ-122..127, REQ-130, JRN-65, JRN-66
    for exam, subjects in (("JEE", ["Physics", "Chemistry", "Mathematics"]), ("NEET", ["Physics", "Chemistry", "Biology"])):
        r = get(f"/api/content/syllabus?exam={exam}")
        assert r.status_code == 200
        d = r.json()
        assert [s["name"] for s in d["subjects"]] == subjects
        ids = set()
        for s in d["subjects"]:
            blocks = [c for g in s["groups"] for c in g["classes"]] if s["name"] == "Biology" else s["classes"]
            if s["name"] == "Biology":
                assert [g["name"] for g in s["groups"]] == ["Botany", "Zoology"]
            for c in blocks:
                assert c["name"] in ("Class 11", "Class 12")
                for ch in c["chapters"]:
                    assert ch["id"] not in ids
                    ids.add(ch["id"])
                    assert ch["source"]["publisher"] and ch["source"]["year"] and ch["source"]["checked"] == "2026-12-10"
                    assert ch["subtopics"] and all(t["id"].startswith(ch["id"]) for t in ch["subtopics"])
                    assert isinstance(ch["card_count"], int)
        assert d["chapter_count"] == len(ids)


def test_jee_maths_leaves_out_non_syllabus():
    d = get("/api/content/syllabus?exam=JEE").json()
    names = [ch["name"] for s in d["subjects"] if s["name"] == "Mathematics" for c in s["classes"] for ch in c["chapters"]]
    assert "Linear Inequalities" not in names and "Linear Programming" not in names and len(names) == 25


def test_errors():  # REQ-131, JRN-68
    for q in ("", "?exam=", "?exam=jee", "?exam=BITSAT"):
        r = get("/api/content/syllabus" + q)
        assert r.status_code == 400 and r.json() == {"detail": "exam must be JEE or NEET"}
    r = get("/api/content/chapters/not-a-chapter")
    assert r.status_code == 404 and r.json() == {"detail": "chapter not found"}


def test_chapter_and_shared_count():  # REQ-132, JRN-69, JRN-75
    r = get("/api/content/chapters/neet-phy-11-laws-of-motion").json()
    assert r["exam"] == "NEET" and r["class_name"] == "Class 11"
    shared = db.content_cards.count_documents({"wc.links": "neet-phy-11-laws-of-motion", "wc.exam": "JEE", "wc.served": True})
    own = db.content_cards.count_documents({"wc.links": "neet-phy-11-laws-of-motion", "wc.exam": "NEET", "wc.served": True})
    assert shared > 0 and r["card_count"] == own + shared


def test_etag_304_gzip():  # Q-22, Q-23, JRN-70
    r = get("/api/content/syllabus?exam=NEET", headers={"Accept-Encoding": "gzip"}, stream=True)
    raw = r.raw.read()
    assert r.headers["Content-Encoding"] == "gzip" and len(raw) < 80 * 1024
    assert json.loads(gzip.decompress(raw))["exam"] == "NEET"
    r2 = get("/api/content/syllabus?exam=NEET", headers={"If-None-Match": r.headers["ETag"]})
    assert r2.status_code == 304


def test_report_counts_match():  # REQ-133, JRN-71
    r = get("/api/content/report").json()
    assert r["copy"]["complete"] and all(x["equal"] for x in r["copy"]["by_subject"])
    neet = {x["subject"]: x for x in r["serving"]["by_subject"] if x["exam"] == "NEET"}
    assert neet["Physics"]["shared"] > 0 and neet["Chemistry"]["shared"] > 0 and neet["Biology"]["shared"] == 0


def test_no_brand_in_answers():  # REQ-118, JRN-74
    for p in ("/api/content/syllabus?exam=JEE", "/api/content/syllabus?exam=NEET", "/api/content/report", "/api/app/home", "/api/openapi.json"):
        assert not re.search(r"(jee|neet)\s?live", get(p).text, re.I), p


def test_stories_row():  # REQ-136..138, JRN-72
    s = get("/api/app/home").json()["stories"]
    assert s["layout"] == "scroll"
    assert [(x["subject"], x["cls"]) for x in s["by_exam"]["JEE"]] == [(a, c) for a in ("Physics", "Chemistry", "Maths") for c in ("11", "12")]
    assert [(x["subject"], x["cls"]) for x in s["by_exam"]["NEET"]] == [(a, c) for a in ("Physics", "Chemistry", "Botany", "Zoology") for c in ("11", "12")]
    assert all(x["state"] == "soon" for v in s["by_exam"].values() for x in v)


def test_openapi_lists_routes():
    paths = get("/api/openapi.json").json()["paths"]
    assert {"/api/content/syllabus", "/api/content/chapters/{chapter_id}", "/api/content/report"} <= set(paths)
