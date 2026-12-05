"""The website's own answers (its sync pack of 30 Nov 2026, handoff/website_to_app/namuna/, made by the website's code
in a test database) read by this server's shapers exactly as they come. Nothing is read from any server."""
import json
from pathlib import Path

import matched
import question_tags as qt

PACK = Path(__file__).resolve().parents[2] / "handoff" / "website_to_app" / "namuna"


def namuna(name: str) -> dict:
    return json.loads((PACK / name).read_text())


def test_tags_on_every_kind_of_paper_come_through_whole():
    """Chapter test, Student Choice and Misfire Mock: all six named tags, the three notes and the highlight card."""
    for name in ("01_tags_chapter_test.json", "02_tags_student_choice.json", "03_tags_misfire_mock.json"):
        data = namuna(name)
        qid = data["questions"][0]["question_id"]
        s = qt.shape(data, {})
        mine = s["questions"][qid]
        assert {c["key"] for c in mine["chips"]} | {t["key"] for t in s["tables"]} >= {"topic", "concept"}, name
        assert dict(qt.tag_rows(data["questions"][0])) == {"topic": ["Werner theory"], "subtopic": ["Ionizable counterions, silver nitrate"],
                                                          "concept": ["Outer-sphere chloride precipitates"], "type": ["Numerical"],
                                                          "skill": ["Calculation"], "source": ["AITS Mock 03 · Q 26"]}, name
        assert [n["title"] for n in mine["notes"]] == ["Trap", "Shortcut", "Nirnayak kadam"], name
        assert s["cards"] == [{"title": "JEE Main 2026 mein aaya", "text": "Is test ka 1 sawaal 21 Jan · Shift 1 mein aaya", "tone": qt.CARD_TONE, "ids": [qid]}], name
        assert s["updated_at"] == data["updated_at"], name
        # The JEE question of its matched shift: the sample's shift is a 2026 PYQ, which Matched never treats as a real
        # paper (the owner, 5 Dec 2026: only 2027 and later), so nothing is asked for.
        assert qt.wanted(data) == [], name


def test_high_chance_paper_shows_its_concept():
    data = namuna("04_tags_high_chance.json")
    s = qt.shape(data, {})
    assert [dict(qt.tag_rows(q)) for q in data["questions"]] == [{"concept": ["TEST repeated concept of rotational"]}, {"concept": ["TEST second tag"]}]
    assert all(qid in s["questions"] for qid in (q["question_id"] for q in data["questions"])) and s["cards"] == []


def test_a_matched_shift_comes_through_with_ours_under_it():
    data = namuna("07_matched_shift.json")
    # As sync_site copies it: a field the website does not send (this older sample has no headline) is None.
    shift = matched.shape_shift({"_id": data["id"], **{k: data.get(k) for k in matched.SITE_FIELDS}})
    assert shift["id"] == "2027-01-22-s1" and shift["day"] == "2027-01-22" and shift["shift"] == 1 and shift["asked"] == 12 and shift["matched"] == 1
    item = shift["items"][0]
    assert item["n"] == 2 and item["subject"] == "Mathematics" and item["chapter"] == "Matrices"
    assert item["jee"]["options"] == ["1", "2", "3", "4"] and item["jee"]["correct"] == 1 and item["jee"]["solution"] == "TEST"
    ours = item["ours"][0]
    assert ours["source"] == "AITS Mock 01 · Q 51" and ours["tag"] == "46% match" and ours["qid"] == "mq-83f07e7fa2770d4548110112" and ours["correct"] == 1
    assert shift["paper_id"] == "matched-2027-01-22-s1" and shift["paper_questions"] == 1 and shift["updated_at"] == data["updated_at"]
