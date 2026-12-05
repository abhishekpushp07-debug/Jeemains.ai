"""Matched, whole bank (Dec 2026): the website may soon match JEE Main questions with ANY part of our bank (50 Mocks,
Wing Fire, Bloodline, Chapter-wise, High Chance, Student Choice), not only AITS. This checks, with NO change to the server,
that today's `shape_shift` carries such a shift to phones as it is: every "source" line, up to 4 of ours in the
website's order, each question's id inside the real paper, the counts. Pure function: nothing is read or written."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matched  # noqa: E402

PLACES = ["50 Mocks · Mock 12 · Q 31", "Wing Fire · Mock 7 · Q 12", "Bloodline · Mock 3 · Q 44", "Chapter-wise · Kinematics · Q 14",
          "High Chance · Physics · Q 9", "Student Choice · 29 Nov · Q 3"]


def q(text, **more):
    return {"text": text, "options": ["1", "2", "3", "4"], "correct": 2, "solution": "Because.", **more}


def ours(i, place):
    return q(f"Our question {i}", source=place, tag="Same concept", question_id=f"qid-{i:04d}",
             places=[{"key": "wing_fire", "label": "Wing Fire"}], bank_id=f"bank-{i}")  # future fields: not sent today


DOC = {"_id": "2027-01-27-s1", "published": True, "asked": 75, "updated_at": 1800000000, "paper_id": "paper-whole-bank-01",
       "items": [
           {"n": 12, "subject": "Physics", "chapter": "Kinematics", "jee": q("JEE Q12"), "ours": [ours(i, p) for i, p in enumerate(PLACES[:5])]},
           {"n": 40, "subject": "Chemistry", "chapter": "Mole Concept", "jee": q("JEE Q40"), "ours": [ours(10, PLACES[5]), ours(11, PLACES[2])]},
           {"n": 61, "subject": "Mathematics", "chapter": "Limits", "jee": q("JEE Q61"), "ours": [ours(12, "AITS Day 12 · Q 7")]},
           {"n": 70, "subject": "Mathematics", "chapter": "Limits", "jee": q("JEE Q70"), "ours": [ours(13, "x" * 120)]},
       ]}


def test_whole_bank_shift_reaches_phones_as_it_is():
    s = matched.shape_shift(DOC)
    assert s and s["matched"] == 4 and s["asked"] == 75
    first = s["items"][0]["ours"]
    assert [o["source"] for o in first] == PLACES[:4], "4 of ours, in the website's order; the 5th is left out"
    assert [o["qid"] for o in first] == [f"qid-{i:04d}" for i in range(4)]
    assert [o["source"] for o in s["items"][1]["ours"]] == [PLACES[5], PLACES[2]]
    assert s["items"][2]["ours"][0]["source"] == "AITS Day 12 · Q 7", "today's AITS line unchanged"
    assert len(s["items"][3]["ours"][0]["source"]) == 80, "a source line is cut at 80 characters"
    assert s["paper_id"] == "paper-whole-bank-01" and s["paper_questions"] == 4 + 2 + 1 + 1
    assert s["subjects"] == [{"name": "Physics", "n": 1}, {"name": "Chemistry", "n": 1}, {"name": "Mathematics", "n": 2}]


def test_future_fields_do_not_reach_old_phones():
    s = matched.shape_shift(DOC)
    for it in s["items"]:
        for o in it["ours"]:
            assert set(o) == {"text", "options", "images", "correct", "answer", "solution", "solution_images", "source", "tag", "qid", "score", "locations"}


if __name__ == "__main__":
    test_whole_bank_shift_reaches_phones_as_it_is()
    test_future_fields_do_not_reach_old_phones()
    print("2 passed")
