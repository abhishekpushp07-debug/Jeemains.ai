"""T1's extra pytest for backend/question_tags.py — edge cases the main tests do not cover.
Monkeypatches read_site; never calls the real website. No writes. No deletes. Pure shaping asserts."""
import asyncio
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import question_tags as qt  # noqa: E402
import workspace  # noqa: E402

IDS = [f"question-{i:04d}" for i in range(1, 501)]


def q(i, tags=None, **more):
    return {"question_id": IDS[i], "tags": tags or {}, **more}


# ---------------- tag_rows / _values / _line edge cases ----------------
def test_tag_rows_nan_inf_bool_nested_hidden_odd_names_are_left_out():
    row = {"tags": {
        "topic": "Projectile motion",
        "ratio": float("nan"),
        "big": float("inf"),
        "neg": float("-inf"),
        "flag": True,
        "nested": {"deep": "x"},
        "plain": 3.14,
        "subject": "Physics", "chapter": "Kinematics", "difficulty": "tough", "level": "x",  # HIDDEN
        "Subject": "Physics", "SUBJECT": "Physics", " subject ": "Physics",  # still hidden after normalise
        "9bad": "x", "": "y", "-weird": "z",
        "topic ": "duplicate",  # same key normalised = kept only once
        "unicode_name": "रसायन · 化学 · 🧪",
        "chain": ["a", "b", {"deep": 1}, True, None, 7, "c", "d", "e"],  # keeps strings only, up to MAX_VALUES
        "very_long": " x " * 400,
        "dup_values": ["same", "same", "SAME", "same"],
    }}
    rows = dict(qt.tag_rows(row))
    assert "topic" in rows and rows["topic"] == ["Projectile motion"]
    assert "ratio" not in rows and "big" not in rows and "neg" not in rows and "flag" not in rows and "nested" not in rows and "plain" not in rows
    for h in qt.HIDDEN:
        assert h not in rows
    # odd/invalid names are left out
    for bad in ("9bad", "", "-weird"):
        assert bad not in rows
    # unicode allowed only if name matches NAME regex: unicode value kept
    assert rows.get("unicode_name") == ["रसायन · 化学 · 🧪"]
    # chain -> up to MAX_VALUES text values
    assert len(rows["chain"]) <= qt.MAX_VALUES and all(isinstance(v, str) for v in rows["chain"])
    # same values (case preserved) dedupe (case-sensitive by _values)
    assert rows["dup_values"].count("same") == 1
    # long -> trimmed to 40 chars
    assert len(rows["very_long"]) <= 40


def test_tag_rows_dedupe_by_normalised_name_keeps_first():
    rows = dict(qt.tag_rows({"tags": {"topic": "First", "Topic": "Second", " TOPIC ": "Third", "ncert-line": "A", "NCERT line": "B"}}))
    assert rows["topic"] == ["First"]
    # first "ncert_line" wins
    assert rows["ncert_line"] == ["A"]


# ---------------- shape / NaN updated_at ----------------
def test_shape_updated_at_strict_number_only():
    for bad in (float("nan"), float("inf"), True, False, None, "2024", -1, 10 ** 12):
        assert qt.shape({"updated_at": bad, "questions": []})["updated_at"] == 0
    assert qt.shape({"updated_at": 1_800_000_000, "questions": []})["updated_at"] == 1_800_000_000
    assert qt.shape({"updated_at": 1_800_000_000.7, "questions": []})["updated_at"] == 1_800_000_000


def test_shape_handles_300_plus_questions_and_cap():
    # MAX_QUESTIONS cap: anything beyond is dropped.
    rows = [q(i, {"topic": f"T{i % 20}"}) for i in range(qt.MAX_QUESTIONS + 50)]
    s = qt.shape({"questions": rows})
    assert len(s["questions"]) <= qt.MAX_QUESTIONS
    # tables honour MAX_ROWS: max distinct values = MAX_ROWS or table is skipped
    for t in s["tables"]:
        assert len(t["rows"]) <= qt.MAX_ROWS


def test_shape_duplicate_question_ids_keep_first_only():
    rows = [q(0, {"topic": "A"}), q(0, {"topic": "B"}), q(1, {"topic": "C"}), q(1)]
    s = qt.shape({"questions": rows})
    assert IDS[0] in s["questions"] and IDS[1] in s["questions"]
    chips0 = [c["text"] for c in s["questions"][IDS[0]]["chips"]]
    assert chips0 == ["A"]  # duplicate ignored


def test_shape_garbage_inputs_never_crash():
    for bad in (None, "", 0, [], {"questions": None}, {"questions": "x"}, {"questions": [1, "a", None, {}]}, {"questions": [{"question_id": None}]}):
        s = qt.shape(bad)
        assert s == {"updated_at": 0, "questions": {}, "tables": [], "cards": []} or (s["questions"] == {} and s["tables"] == [] and s["cards"] == [])


# ---------------- _cards / _notes / _jee limits ----------------
def test_cards_max_and_dedupe_ids():
    cards = [{"title": f"Card {i}", "text": "a line", "question_ids": [IDS[0], IDS[0], IDS[1], None, 5, IDS[2]]} for i in range(10)]
    out = qt._cards(cards)
    assert len(out) <= qt.MAX_CARDS
    for c in out:
        # dedupe + drop non-strings
        assert c["ids"] == [IDS[0], IDS[1], IDS[2]]
        assert c["tone"] == qt.CARD_TONE


def test_cards_garbage_safe():
    for bad in (None, "x", {}, [None, 5, True, {"title": ""}, {"title": "ok"}]):
        out = qt._cards(bad)
        assert isinstance(out, list)


def test_notes_cap_and_require_text():
    v = [{"title": f"t{i}", "text": f"body {i}"} for i in range(10)]
    v += [{"title": "no body"}, {}, None]
    out = qt._notes(v)
    assert len(out) == qt.MAX_NOTES
    assert all(n["text"] for n in out)


def test_jee_cap_and_skips_bad_shift():
    shifts = {"2027-01-22-s1": {"items": [{"n": 4, "jee": {"text": "Q4 jee"}}]}}
    v = [
        {"shift": "2027-01-22-s1", "n": 4, "tag": "Same concept"},
        {"shift": "2027-13-99-s1", "n": 4, "tag": "bad date"},
        {"shift": "not-a-shift", "n": 4},
        {"shift": "2027-01-22-s1", "n": 2, "jee": {"text": "inline"}},
        {"shift": "2027-01-22-s1", "n": 5, "jee": {"text": "another"}},
        None,
    ]
    out = qt._jee(v, shifts)
    assert len(out) <= qt.MAX_JEE
    assert all(r["jee"] for r in out)


def test_matched_paper_gets_no_jee():
    data = {"questions": [q(0, {"topic": "Optics"}, matched=[{"shift": "2027-01-22-s1", "n": 4, "jee": {"text": "Q"}}])]}
    s = qt.shape(data, shifts={}, jee=False)
    assert s["questions"][IDS[0]].get("jee") == []


# ---------------- wanted() ----------------
def test_wanted_lists_unique_shifts_capped_and_skips_inline():
    rows = []
    for i in range(30):
        rows.append(q(i, matched=[{"shift": f"2027-01-{(i % 28)+1:02d}-s{(i%2)+1}", "n": i}]))
    rows.append(q(50, matched=[{"shift": "2027-01-22-s1", "n": 4, "jee": {"text": "inline, not wanted"}}]))
    out = qt.wanted({"questions": rows})
    assert len(out) <= qt.MAX_SHIFTS
    assert len(out) == len(set(out))
    # garbage safe
    assert qt.wanted(None) == [] and qt.wanted({"questions": "x"}) == [] and qt.wanted({"questions": [None, 5]}) == []


# ---------------- hidden names never drawn ----------------
def test_hidden_names_never_in_chips_tables_or_questions():
    rows = [q(i, {h: "shown?" for h in qt.HIDDEN}) for i in range(5)]
    s = qt.shape({"questions": rows})
    for qd in s["questions"].values():
        for c in qd["chips"]:
            assert c["key"] not in qt.HIDDEN
    assert all(t["key"] not in qt.HIDDEN for t in s["tables"])


# ---------------- MAX limits ----------------
def test_chip_cap_and_tag_table_cap():
    row_tags = {f"tag{i}": f"v{i}" for i in range(20)}
    s = qt.shape({"questions": [q(0, row_tags)]})
    assert len(s["questions"][IDS[0]]["chips"]) == qt.MAX_CHIPS
    # Many tag names: tables capped at MAX_TABLES
    data = {"questions": [q(i, {f"name{k}": f"v{i % 3}" for k in range(qt.MAX_TABLES + 4)}) for i in range(qt.MAX_TABLES + 4)]}
    s2 = qt.shape(data)
    assert len(s2["tables"]) <= qt.MAX_TABLES


def test_names_with_odd_characters_fall_back_to_title_case():
    # Underscore to space, capitalize
    assert qt.title_of("ncert_line") == "Ncert line"
    assert qt.title_of("ultra_rare_thing") == "Ultra rare thing"
    assert qt.table_title("ultra_rare_thing") == "Ultra rare thing-wise"


# ---------------- unicode in values ----------------
def test_unicode_values_kept():
    s = qt.shape({"questions": [
        q(0, {"topic": "रसायन · प्रक्षेप्य गति · 化学 · 🧪"}),
        q(1, {"topic": "रसायन · प्रक्षेप्य गति · 化学 · 🧪"}),
        q(2, {"topic": "Other"}),
    ]})
    chips = [c["text"] for qd in s["questions"].values() for c in qd["chips"]]
    assert any("रसायन" in c for c in chips)
    assert any(r["name"].startswith("रसायन") for r in s["tables"][0]["rows"])


# ---------------- Route: TAGS off + production never reads a sample ----------------
def test_route_off_answers_on_false(monkeypatch):
    """With TAGS='off' and workspace.own()==False, the route must answer {on:false}."""
    monkeypatch.setattr(qt, "TAGS", "off")
    monkeypatch.setattr(workspace, "own", lambda: False)
    assert qt.on() is False


def test_production_never_reads_sample(monkeypatch):
    """When workspace.own() is False and the website returns no data, load() must raise Busy, never read Mongo sample."""
    monkeypatch.setattr(workspace, "own", lambda: False)

    async def no_site(client, set_id):
        return 0, None

    monkeypatch.setattr(qt, "read_site", no_site)

    class FakeFind:
        def __init__(self):
            self.called = False

        async def find_one(self, *a, **kw):
            self.called = True
            return {"_id": "x", "sample": True, "listed": True, "body": {"questions": [], "updated_at": 0}}

    class FakeDB:
        def __init__(self):
            self.question_tags = FakeFind()

    db = FakeDB()

    async def run():
        try:
            await qt.load(db, lambda: None, "832b6608-0575-545a-b906-cf7beecccbee")
            return False, db.question_tags.called
        except qt.Busy:
            return True, db.question_tags.called

    busy, called = asyncio.run(run())
    assert busy is True
    assert called is False, "Production must never read the preview sample"


def test_preview_reads_sample_when_site_has_none(monkeypatch):
    """workspace.own()==True: when the website has no answer, the preview reads the sample from Mongo."""
    monkeypatch.setattr(workspace, "own", lambda: True)

    async def no_site(client, set_id):
        return 404, None  # 404 would normally short-circuit; use 0 to ensure sample path

    async def busy_site(client, set_id):
        return 0, None

    monkeypatch.setattr(qt, "read_site", busy_site)

    sample_body = {"updated_at": 1_800_000_000, "questions": [{"question_id": IDS[0], "tags": {"topic": "Redox"}}]}

    class FakeFind:
        async def find_one(self, *a, **kw):
            return {"_id": "x", "sample": True, "listed": True, "body": sample_body}

    class FakeMatched:
        async def get_or_load(self, key, loader, ttl):
            return (None, 0)  # own=None for non-Matched paper

    class FakeDB:
        question_tags = FakeFind()

    import matched as m
    monkeypatch.setattr(m, "cache", FakeMatched())

    async def run():
        return await qt.load(FakeDB(), lambda: None, "832b6608-0575-545a-b906-cf7beecccbee")

    out = asyncio.run(run())
    assert out["updated_at"] == 1_800_000_000
    assert IDS[0] in out["questions"]


# ---------------- Route 404 keeps NONE ----------------
def test_site_404_returns_none_payload(monkeypatch):
    monkeypatch.setattr(workspace, "own", lambda: False)

    async def not_found(client, set_id):
        return 404, None

    monkeypatch.setattr(qt, "read_site", not_found)

    class FakeMatched:
        async def get_or_load(self, key, loader, ttl):
            return (None, 0)

    import matched as m
    monkeypatch.setattr(m, "cache", FakeMatched())

    async def run():
        return await qt.load(None, lambda: None, "832b6608-0575-545a-b906-cf7beecccbee")

    out = asyncio.run(run())
    assert out == qt.NONE
