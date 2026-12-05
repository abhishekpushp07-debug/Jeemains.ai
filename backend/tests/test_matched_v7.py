"""Matched's new look from the website's whole database (plan.md, Phase 1, pockets 1-3). Pure functions of matched.py:
nothing is read or written. The website's own sample (pack v7, sample 34) and harder made-up shifts."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matched  # noqa: E402

SAMPLE = json.load(open(Path(__file__).resolve().parents[2] / "plan/website_pack_v7/samples/34_matched_whole_database_shift.json"))["response"]["data"]
NEW = {**SAMPLE, "_id": SAMPLE["id"]}


def q(text, **more):
    return {"text": text, "options": ["1", "2", "3", "4"], "correct": 2, "solution": "Because.", **more}


OLD = {"_id": "2027-01-22-s2", "asked": 75, "paper_id": "paper-old-aits-1",
       "items": [{"n": 7, "subject": "Physics", "chapter": "Optics", "jee": q("JEE Q7"), "ours": [q("Ours", source="AITS Day 12 · Q 7", tag="Same concept", question_id="mq-b1")]}]}


# Pocket 1: the headline
def test_headline_is_the_websites_own_words():
    assert matched.shape_shift(NEW)["headline"] == "4 mein se 2 sawaalon ki aatma pehle se hamare app par thi"


def test_a_shift_published_the_old_way_has_no_headline():
    assert matched.shape_shift(OLD)["headline"] == ""
    for odd in (None, 7, True, {"text": "x"}, ["x"], "   "):
        assert matched.shape_shift({**OLD, "headline": odd})["headline"] == ""


def test_headline_is_kept_short_and_clean():
    s = matched.shape_shift({**OLD, "headline": "  a\x00b " + "x" * 400})
    assert s["headline"].startswith("ab ") and len(s["headline"]) == 160


def test_the_copy_from_the_website_keeps_the_headline():
    assert "headline" in matched.SITE_FIELDS


def test_the_list_carries_the_headline_too():
    rows = {k: v for k, v in matched.shape_shift(NEW).items() if k != "items"}
    assert rows["headline"] and "items" not in rows


# Pocket 2: up to 4 matches, in the website's order, each with its score
def test_the_websites_sample_keeps_its_names_and_scores():
    s = matched.shape_shift(NEW)
    assert [[(o["tag"], o["score"]) for o in i["ours"]] for i in s["items"]] == [[("Twin", 100), ("Twin", 100)], [("Twin", 100)]]


def test_only_the_first_four_in_the_websites_order():
    six = [q(f"Ours {i}", source=f"Place {i}", tag="Twin", score=90 - i, question_id=f"mq-c{i}") for i in range(6)]
    s = matched.shape_shift({**OLD, "items": [{**OLD["items"][0], "ours": six}]})
    assert [(o["source"], o["score"]) for o in s["items"][0]["ours"]] == [("Place 0", 90), ("Place 1", 89), ("Place 2", 88), ("Place 3", 87)]


def test_a_score_is_a_whole_number_from_0_to_100_or_nothing():
    def score(v):
        return matched.shape_shift({**OLD, "items": [{**OLD["items"][0], "ours": [q("Ours", tag="Twin", score=v)]}]})["items"][0]["ours"][0]["score"]
    assert [score(v) for v in (92.4, 92.6, 92.5, 93.5, 0, 100, 64)] == [92, 93, 93, 94, 0, 100, 64]
    assert [score(v) for v in (None, -1, 100.5, 140, "92", True, float("nan"), [92])] == [None] * 8


def test_an_old_shift_keeps_its_name_without_a_score():
    o = matched.shape_shift(OLD)["items"][0]["ours"][0]
    assert o["tag"] == "Same concept" and o["score"] is None


# Pocket 3: "Yeh sawaal yahan bhi hai", every place a question of ours appears in
def place(section, label, n=1):
    return {"section": section, "label": label, "set_id": f"set-{n}", "question_id": f"q-{n}", "number": n}


def places(value):
    return matched.shape_shift({**OLD, "items": [{**OLD["items"][0], "ours": [q("Ours", tag="Twin", locations=value)]}]})["items"][0]["ours"][0]["locations"]


def test_the_websites_sample_place():
    s = matched.shape_shift(NEW)
    assert [o["locations"] for i in s["items"] for o in i["ours"]] == [[{"section": "Chapter-wise", "label": "Kinematics 1 · Q 1"}],
                                                                       [{"section": "High Chance", "label": "High Chance Physics PHY-045"}],
                                                                       [{"section": "AITS", "label": "AITS Mock 12 · Q 5"}]]


def test_places_keep_the_websites_order_and_come_once():
    got = places([place("PYQ", "JEE Main 2025 · 22 Jan S1 · Q 12"), place("AITS", "AITS Mock 3 · Q 9"), place("AITS", "AITS Mock 3 · Q 9", 2),
                  place("Bloodline", "Bloodline Mock 04 · Q 31")])
    assert got == [{"section": "PYQ", "label": "JEE Main 2025 · 22 Jan S1 · Q 12"}, {"section": "AITS", "label": "AITS Mock 3 · Q 9"},
                   {"section": "Bloodline", "label": "Bloodline Mock 04 · Q 31"}]


def test_every_one_of_the_seven_sections_and_nothing_else():
    good = [place(s, f"{s} label") for s in ("AITS", "PYQ", "High Chance", "Chapter-wise", "Bloodline", "Wing Fire", "Mocks")]
    assert [p["section"] for p in places(good)] == ["AITS", "PYQ", "High Chance", "Chapter-wise", "Bloodline", "Wing Fire", "Mocks"]
    bad = [place("Somewhere", "x"), place("aits", "x"), place("AITS", ""), place("AITS", "   "), place("AITS", 7), {"label": "x"}, "AITS", None, 5]
    assert places(bad) == []


def test_no_places_or_not_a_list_is_an_empty_list():
    for value in (None, [], "AITS", {"section": "AITS", "label": "x"}, 7):
        assert places(value) == []
    assert matched.shape_shift(OLD)["items"][0]["ours"][0]["locations"] == []


def test_places_are_short_and_at_most_twenty():
    got = places([place("AITS", f"AITS Mock {i} · Q 1 " + "x" * 200, i) for i in range(30)])
    assert len(got) == matched.MAX_PLACES == 20 and all(len(p["label"]) <= 80 for p in got)
    assert set(got[0]) == {"section", "label"}  # the website's ids are not sent: nothing opens from a place
