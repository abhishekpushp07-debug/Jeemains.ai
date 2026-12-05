"""Matched pipeline, ready for the website's new details (Dec 2026): when the website adds places and a bank id to each of
ours, our server's copy (matched.sync_site) must already KEEP them, so nothing is lost the day they come, while phones still
get only today's fields (matched.shape_shift). Run on the in-memory stand-ins of test_matched_sync: nothing is read from the
website and nothing is written to any real collection.

What it also pins down: only the details INSIDE `items` are kept as they come; a new top-level field of a shift is not kept
(SITE_FIELDS), so a future shift-level field needs a one-line change, made only when the website sends it."""
import asyncio
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matched  # noqa: E402
from test_matched_sync import Db, website  # noqa: E402

S1 = "2027-01-27-s1"
PLACES = [{"key": "wing_fire", "label": "Wing Fire", "paper": "Mock 7", "n": 12},
          {"key": "chapter", "label": "Chapter-wise", "paper": "Kinematics", "n": 14}]


def ours(i, **more):
    return {"text": f"Our question {i}", "options": ["1", "2", "3", "4"], "correct": 2, "solution": "Because.",
            "source": "Wing Fire · Mock 7 · Q 12", "question_id": f"qid-{i:04d}", **more}


def shift(stamp, **top):
    return {"id": S1, "asked": 75, "updated_at": stamp, "paper_id": "paper-whole-bank-01", **top,
            "items": [{"n": 12, "subject": "Physics", "chapter": "Kinematics", "jee": {"text": "JEE Q12", "bank_id": "jee-2027-q12"},
                       "ours": [ours(1, places=PLACES, bank_id="bank-0001"), ours(2)]}]}


def test_new_details_inside_items_are_kept_as_they_come(monkeypatch):
    website(monkeypatch, {"matched": {"shifts": [{"id": S1, "updated_at": 7}]},
                          f"matched/{S1}": shift(7, version=3, places_count={"wing_fire": 1})})
    db = Db()
    assert asyncio.run(matched.sync_site(db, None)) is True
    doc = db.matched_shifts.docs[S1]
    first = doc["items"][0]["ours"][0]
    assert first["places"] == PLACES and first["bank_id"] == "bank-0001", "kept exactly as the website sent them"
    assert doc["items"][0]["jee"]["bank_id"] == "jee-2027-q12"
    assert "bank_id" not in doc["items"][0]["ours"][1], "a question without the new details stays as it is"
    assert "version" not in doc and "places_count" not in doc, "new top-level fields are not kept (SITE_FIELDS)"


def test_old_phones_still_get_only_todays_fields(monkeypatch):
    website(monkeypatch, {"matched": {"shifts": [{"id": S1, "updated_at": 7}]}, f"matched/{S1}": shift(7)})
    db = Db()
    asyncio.run(matched.sync_site(db, None))
    sent = matched.shape_shift(copy.deepcopy(db.matched_shifts.docs[S1]))
    for o in sent["items"][0]["ours"]:  # today's fields, the score and the places (5 Dec 2026): an old phone does not read them
        assert set(o) == {"text", "options", "images", "correct", "answer", "solution", "solution_images", "source", "tag", "qid", "score", "locations"}
    assert [o["source"] for o in sent["items"][0]["ours"]] == ["Wing Fire · Mock 7 · Q 12"] * 2
    assert "bank_id" not in sent["items"][0]["jee"]


def test_a_changed_place_list_replaces_the_old_one_never_deletes_the_shift(monkeypatch):
    answers = {"matched": {"shifts": [{"id": S1, "updated_at": 7}]}, f"matched/{S1}": shift(7)}
    website(monkeypatch, answers)
    db = Db()
    asyncio.run(matched.sync_site(db, None))
    later = shift(8)
    later["items"][0]["ours"][0]["places"] = PLACES[:1]
    answers["matched"]["shifts"][0]["updated_at"] = 8
    answers[f"matched/{S1}"] = later
    asyncio.run(matched.sync_site(db, None))
    doc = db.matched_shifts.docs[S1]
    assert doc["published"] is True and doc["updated_at"] == 8
    assert doc["items"][0]["ours"][0]["places"] == PLACES[:1]


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-q"]))
