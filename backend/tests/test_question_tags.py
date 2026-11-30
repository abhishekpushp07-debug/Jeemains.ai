"""Question tags, the server's side (backend/question_tags.py): the website's answer for a paper shaped into the five
shapes the phone draws. The shaping is checked on plain dicts; the route is only read. Nothing is written anywhere."""
import asyncio
import os
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import question_tags as qt  # noqa: E402

BASE = os.environ["EXPO_BACKEND_URL"].rstrip("/") + "/api"
IDS = [f"question-{i:04d}" for i in range(1, 101)]
JEE = {"text": "A JEE question", "options": ["1", "2", "3", "4"], "correct": "B", "solution": "Because."}


def q(i, tags=None, **more):
    return {"question_id": IDS[i], "tags": tags or {}, **more}


def test_a_questions_tags_are_words_or_left_out():
    row = {"tags": {"topic": " Projectile   motion ", "Type": "Formula based", "skill": ["Calculation", "Graph", "Calculation", 7, "", "A", "B", "C"],
                    "NCERT line": "NCERT ki line", "chapter": "Kinematics", "difficulty": "tough", "level": "x", "subject": "Physics",
                    "weight": 4, "flag": True, "nested": {"a": 1}, "empty": "", "9bad": "x", "long": "x" * 90, "topic ": "again"}}
    rows = dict(qt.tag_rows(row))
    assert rows == {"topic": ["Projectile motion"], "type": ["Formula based"], "skill": ["Calculation", "Graph"], "ncert_line": ["NCERT ki line"], "long": ["x" * 40]}
    for bad in ({}, {"tags": None}, {"tags": ["topic"]}, {"tags": "topic"}):
        assert qt.tag_rows(bad) == []
    assert qt.title_of("ncert_line") == "Ncert line" and qt.table_title("ncert_line") == "Ncert line-wise" and qt.table_title("topic") == "Topic-wise"


def test_the_websites_named_fields_on_the_row_itself():
    """The website's door (30 Nov 2026): topic, subtopic, concept, type, skill, source; read under `tags` or on the row."""
    row = {"question_id": IDS[0], "topic": "Projectile motion", "subtopic": "Range", "concept": "Max height", "type": "Numerical",
           "skill": "Calculation", "source": "NCERT", "chapter": "Kinematics", "level": "hard", "notes": [{"title": "Trap", "text": "Units."}],
           "matched": [{"shift": "2027-01-21-s1", "n": 4, "tag": "Same idea"}]}
    assert dict(qt.tag_rows(row)) == {"topic": ["Projectile motion"], "subtopic": ["Range"], "concept": ["Max height"], "type": ["Numerical"],
                                      "skill": ["Calculation"], "source": ["NCERT"]}, "the six fields, nothing else of the row"
    both = dict(qt.tag_rows({**row, "tags": {"topic": "Optics"}}))
    assert both["topic"] == ["Optics"] and both["skill"] == ["Calculation"], "`tags` wins for its own names, the row's other fields stay"
    assert dict(qt.tag_rows({**row, "tags": {}})) == dict(qt.tag_rows(row)), "an empty `tags` hides nothing"
    s = qt.shape({"questions": [row]})
    assert [c["key"] for c in s["questions"][IDS[0]]["chips"]] == ["topic", "subtopic", "concept", "type", "skill", "source"]
    assert s["questions"][IDS[0]]["notes"] == [{"title": "Trap", "text": "Units."}]


def test_chips_come_in_the_owners_order_then_the_new_names():
    data = {"updated_at": 1800000000, "questions": [q(0, {"zeta": "Z", "type": "Numerical", "topic": "Optics", "alpha": "A"}), q(1, {"topic": "Optics"})]}
    s = qt.shape(data)
    assert s["updated_at"] == 1800000000
    assert [(c["key"], c["text"], c["name"]) for c in s["questions"][IDS[0]]["chips"]] == [("topic", "Optics", "Topic"), ("type", "Numerical", "Type"), ("zeta", "Z", "Zeta"), ("alpha", "A", "Alpha")]
    tones = {c["key"]: c["tone"] for c in s["questions"][IDS[0]]["chips"]}
    assert tones["topic"] == "info" and tones["zeta"] == qt.TONES[0] and tones["alpha"] == qt.TONES[1] and all(t in qt.ALL_TONES for t in tones.values())
    many = qt.shape({"questions": [q(0, {"skill": ["a", "b", "c", "d"], "topic": "T", "type": "Y", "concept": "C", "source": "S"})]})
    assert len(many["questions"][IDS[0]]["chips"]) == qt.MAX_CHIPS


def test_a_table_needs_values_that_questions_share():
    rows = [q(i, {"topic": "Optics" if i < 5 else "Waves" if i < 8 else "Heat", "type": "MCQ", "solo": f"v{i}"}) for i in range(10)]
    s = qt.shape({"questions": rows})
    assert [t["key"] for t in s["tables"]] == ["topic"]  # "type" is the same on every question, "solo" is shared by no two
    table = s["tables"][0]
    assert table["title"] == "Topic-wise" and table["kicker"] == qt.TABLE_KICKER and table["note"] == qt.TABLE_NOTE
    assert [(r["name"], len(r["ids"])) for r in table["rows"]] == [("Optics", 5), ("Waves", 3), ("Heat", 2)] and table["rows"][0]["ids"] == IDS[:5]
    # More values than a phone can list: chips only.
    wide = qt.shape({"questions": [q(i, {"topic": f"T{i // 2}"}) for i in range(2 * qt.MAX_ROWS + 2)]})
    assert wide["tables"] == [] and len({c["text"] for x in wide["questions"].values() for c in x["chips"]}) == qt.MAX_ROWS + 1
    assert [t["key"] for t in qt.shape({"questions": [q(i, {"topic": f"T{i}", "type": "A" if i % 2 else "B"}) for i in range(60)]})["tables"]] == ["type"]
    capped = qt.shape({"questions": [q(i, {f"name{k}": f"v{i % 3}" for k in range(9)}) for i in range(9)]})
    assert len(capped["tables"]) == qt.MAX_TABLES
    old = qt.NAMES["type"].get("table")
    try:
        qt.NAMES["type"]["table"] = False
        assert all(t["key"] != "type" for t in qt.shape({"questions": [q(i, {"type": "A" if i % 2 else "B"}) for i in range(6)]})["tables"])
    finally:
        qt.NAMES["type"]["table"] = old


def test_notes_cards_and_the_jee_question():
    shifts = {"2027-01-22-s1": {"items": [{"n": 4, "jee": {"text": "From Matched", "options": [], "images": [], "correct": None, "answer": "", "solution": "", "solution_images": []}}]}}
    data = {"questions": [
        q(0, notes=[{"title": "Common   mistake", "text": "x" * 700}, {"text": ""}, "junk", {"title": "B", "text": "b"}, {"text": "c"}, {"text": "d"}]),
        q(1, matched=[{"shift": "2027-01-22-s1", "n": 4, "tag": "Same concept"}, {"shift": "2027-01-22-s1", "n": 9}, {"shift": "2027-02-30-s1", "n": 1, "jee": JEE},
                      {"shift": "2027-01-23-s2", "jee": JEE}, {"shift": "2027-01-24-s1", "n": 2, "jee": JEE}, "junk"])],
        "cards": [{"title": "NCERT se seedhe", "text": "8 sawaal", "question_ids": [IDS[0], IDS[0], "x", 7, IDS[1]]}, {"text": "no title"}, {"title": "B"}, {"title": "C"}]}
    s = qt.shape(data, shifts)
    notes = s["questions"][IDS[0]]["notes"]
    assert len(notes) == qt.MAX_NOTES and notes[0] == {"title": "Common mistake", "text": "x" * 600} and notes[1]["title"] == "B"
    jee = s["questions"][IDS[1]]["jee"]
    assert len(jee) == qt.MAX_JEE
    assert jee[0]["head"] == "JEE MAIN 2027 MEIN AAYA" and jee[0]["where"] == "22 Jan · Shift 1 · Q4" and jee[0]["tag"] == "Same concept" and jee[0]["jee"]["text"] == "From Matched"
    assert jee[1]["where"] == "23 Jan · Shift 2" and jee[1]["jee"]["correct"] == 1 and jee[1]["jee"]["options"] == ["1", "2", "3", "4"]  # sent with the row
    assert s["cards"] == [{"title": "NCERT se seedhe", "text": "8 sawaal", "tone": qt.CARD_TONE, "ids": [IDS[0], IDS[1]]}, {"title": "B", "text": "", "tone": qt.CARD_TONE, "ids": []}]
    assert qt.shape(data, shifts, jee=False)["questions"].get(IDS[1]) is None  # a Matched paper shows them itself
    assert qt.wanted(data) == ["2027-01-22-s1"]  # only the shifts whose question is not sent along
    crowd = qt.shape({"questions": [q(i, matched=[{"shift": "2027-01-23-s2", "jee": JEE}, {"shift": "2027-01-24-s1", "jee": JEE}]) for i in range(50)]})
    assert sum(len(x["jee"]) for x in crowd["questions"].values()) == qt.MAX_JEE_PAPER


def test_the_websites_highlight_cards_as_it_sends_them():
    """The website's own answer (its note of 30 Nov 2026, tejas/question_tags.py highlight): with its tags switch Off a
    paper still brings its Matched pointers and up to 2 cards, under `tags: {}`. Both cards reach the phone whole."""
    one = "Is test ka 1 sawaal 25 Jan · Shift 1 mein aaya"
    rest = "Is test ke 3 aur sawaal 2 aur shift mein aaye"
    data = {"updated_at": 7, "questions": [q(0, {}, matched=[{"shift": "2027-01-25-s1", "n": 3, "tag": "Same concept"}]), q(1, {})],
            "cards": [{"title": "JEE Main 2027 mein aaya", "text": one, "question_ids": [IDS[0]]},
                      {"title": "JEE Main mein aaye", "text": rest, "question_ids": [IDS[1], IDS[0], IDS[1]]}]}
    s = qt.shape(data, {"2027-01-25-s1": {"items": [{"n": 3, "jee": JEE}]}})
    assert s["cards"] == [{"title": "JEE Main 2027 mein aaya", "text": one, "tone": qt.CARD_TONE, "ids": [IDS[0]]},
                          {"title": "JEE Main mein aaye", "text": rest, "tone": qt.CARD_TONE, "ids": [IDS[1], IDS[0]]}]
    assert s["questions"][IDS[0]]["chips"] == [] and s["questions"][IDS[0]]["jee"][0]["where"] == "25 Jan · Shift 1 · Q3"
    assert IDS[1] not in s["questions"] and s["updated_at"] == 7
    long = qt.shape({"questions": [q(0, {})], "cards": [{"title": "x" * 60, "text": "y" * 200, "question_ids": [IDS[0]]}]})["cards"][0]
    assert len(long["title"]) == 40 and len(long["text"]) == 120  # the website's own limits, also the phone's
    # A card leaves the phones about 90 seconds after "Wapas lo": the website keeps its answer 60 s, this server 30 s.
    assert qt.SITE_EVERY <= 30 and qt.PUBLIC["Cache-Control"] == "public, max-age=30"



def test_bad_answers_never_break_anything():
    for bad in (None, [], "x", 7, {}, {"questions": "x"}, {"questions": [None, "x", 7, [], {"question_id": "x"}, {"question_id": IDS[0], "tags": "x", "notes": "x", "matched": 9}]},
                {"questions": [q(0, {"topic": {"a": 1}})], "cards": "x", "updated_at": "soon"}, {"questions": [q(0), q(0, {"topic": "second copy"})]}):
        s = qt.shape(bad)
        assert s == {"updated_at": 0, "questions": {}, "tables": [], "cards": []}, bad
    assert qt.shape({"updated_at": float("inf"), "questions": []})["updated_at"] == 0 and qt.wanted(None) == [] and qt.wanted({"questions": [7]}) == []


class _Find:
    def __init__(self, doc=None):
        self.doc = doc

    async def find_one(self, query, *_, **__):
        return self.doc if self.doc and all(self.doc.get(k) == v for k, v in query.items()) else None


class _Db:
    def __init__(self, sample=None):
        self.question_tags, self.matched_shifts, self.matched_mocks = _Find(sample), _Find(), _Find()


def test_what_the_website_says_is_kept_and_a_silence_is_not(monkeypatch):
    said = {"status": 404, "data": None, "calls": 0}

    async def site(client, set_id):
        said["calls"] += 1
        if said["status"] == "down":
            raise asyncio.TimeoutError()
        return said["status"], said["data"]
    monkeypatch.setattr(qt, "read_site", site)
    monkeypatch.setattr(qt.workspace, "own", lambda url=None: False)
    sample = {"_id": "paper-sample", "sample": True, "listed": True, "body": {"questions": [q(0, {"topic": "Sample"})]}}

    async def run():
        db = _Db(sample)
        assert await qt.tags_of(db, None, "paper-none") == qt.NONE and await qt.tags_of(db, None, "paper-none") == qt.NONE
        assert said["calls"] == 1  # the website's plain "no" is kept
        assert await qt.tags_of(db, None, "paper-sample") == qt.NONE  # production never reads a sample
        for silence in (503, 500, 200, "down"):  # busy, broken, a page that is not the door's answer, no answer
            said.update(status=silence, data=None)
            before = said["calls"]
            assert await qt.tags_of(db, None, f"paper-busy-{silence}") == qt.NONE and await qt.tags_of(db, None, f"paper-busy-{silence}") == qt.NONE
            assert said["calls"] == before + 1  # not asked again at once
            qt._failed.clear()
            assert await qt.tags_of(db, None, f"paper-busy-{silence}") == qt.NONE and said["calls"] == before + 2  # and not kept
        said.update(status=200, data={"updated_at": 5, "questions": [q(0, {"topic": "Optics"}), q(1, {"topic": "Optics"}), q(2, {"topic": "Heat"})]})
        got = await qt.tags_of(db, None, "paper-real")
        assert got["updated_at"] == 5 and got["tables"][0]["rows"][0] == {"name": "Optics", "ids": IDS[:2]} and len(got["questions"]) == 3
        # The website stops answering after that: the copy this server still holds keeps being shown.
        qt._failed["paper-real"] = qt.time.monotonic()
        assert await qt.tags_of(db, None, "paper-real") == got
        qt._failed.clear()
        monkeypatch.setattr(qt.workspace, "own", lambda url=None: True)
        said.update(status=404, data=None)
        assert list((await qt.tags_of(db, None, "paper-sample"))["questions"]) == []  # still the kept "no" of a moment ago
        await qt.cache.invalidate_prefix("paper:")
        assert (await qt.tags_of(db, None, "paper-sample"))["questions"][IDS[0]]["chips"][0]["text"] == "Sample"  # the preview's own server
        assert "levels" not in await qt.tags_of(db, None, "paper-sample")  # a sample without levels lends none
        await qt.cache.invalidate_prefix("paper:")
        # A sample may lend the four levels (the owner's look); a level of any other spelling or kind is left out.
        db.question_tags.doc = {"_id": "paper-levels", "sample": True, "listed": True, "body": {"questions": [
            q(0, {"topic": "Sample"}, level="hard"), q(1, level="extreme"), q(2, level="Hard"), q(3, level=["easy"]), q(4, level=3), q(5)]}}
        lent = await qt.tags_of(db, None, "paper-levels")
        assert lent["levels"] == {IDS[0]: "hard", IDS[1]: "extreme"} and lent["levels_look"] is True and list(lent["questions"]) == [IDS[0]]
        await qt.cache.invalidate_prefix("paper:")
        # The website's own answer never lends levels through this door (its `level` stays hidden here).
        said.update(status=200, data={"questions": [q(0, {"topic": "Optics", "level": "hard"}, level="hard")]})
        real = await qt.tags_of(db, None, "paper-levels")
        assert "levels" not in real and "levels_look" not in real and [c["key"] for c in real["questions"][IDS[0]]["chips"]] == ["topic"]
        said.update(status=404, data=None)
        monkeypatch.setattr(qt.workspace, "own", lambda url=None: False)
        await qt.cache.invalidate_prefix("paper:")
        assert await qt.tags_of(db, None, "paper-levels") == qt.NONE  # and production never reads the sample
        await qt.cache.invalidate_prefix("paper:")
        qt._failed.clear()
        # More papers in a minute than the website may be asked about: the rest wait, the website is not pressed.
        monkeypatch.setattr(qt.workspace, "own", lambda url=None: False)
        monkeypatch.setattr(qt, "SITE_PER_MINUTE", 3)
        qt._asked.clear()
        before = said["calls"]
        for i in range(8):
            assert await qt.tags_of(db, None, f"paper-crowd-{i}") == qt.NONE
        assert said["calls"] == before + 3
        qt._asked.clear()
        qt._failed.clear()
        await qt.cache.invalidate_prefix("paper:")
    asyncio.run(run())


def test_the_switch(monkeypatch):
    assert qt.TAGS in ("on", "off")
    assert qt.on() is True  # this test runs on the preview: always on there
    monkeypatch.setattr(qt.workspace, "own", lambda url=None: False)
    monkeypatch.setattr(qt, "TAGS", "off")
    assert qt.on() is False
    monkeypatch.setattr(qt, "TAGS", "on")
    assert qt.on() is True


def test_the_door_as_the_app_asks():
    assert requests.get(f"{BASE}/app/switches", timeout=30).json()["tags"] is True  # the preview
    assert requests.get(f"{BASE}/tags/paper/x", timeout=30).status_code == 422
    r = requests.get(f"{BASE}/tags/paper/paper-nobody-has-0001", timeout=60)
    assert r.status_code == 200 and r.json() == {"on": True, "set_id": "paper-nobody-has-0001", "updated_at": 0, "questions": {}, "tables": [], "cards": []}
    # The preview's ingress writes its own Cache-Control on the way out; the server's own answer says public.
    assert "public" in requests.get("http://localhost:8001/api/tags/paper/paper-nobody-has-0001", timeout=30).headers.get("cache-control", "")
