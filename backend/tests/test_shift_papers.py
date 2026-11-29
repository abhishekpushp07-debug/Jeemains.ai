"""2027 Jan Attempt, the server's side (backend/shift_papers.py): the calendar, the website's list door shaped, the
student's own state, the tile switch. The shaping is checked on plain dicts; the routes are only read. Nothing is written
to any collection (the signed-in check uses conftest.py's throw-away grant, removed when the run ends)."""
import os
import sys
from datetime import datetime
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import shift_papers as sp  # noqa: E402
from matched import IST  # noqa: E402

BASE = os.environ["EXPO_BACKEND_URL"].rstrip("/") + "/api"
JAN = sp.SESSIONS[0]


def row(**change):
    return {"shift": "2027-01-21-s1", "set_id": "set-000001", "source": "memory", "count": 62, "of": 75, "minutes": 149, "maximum": 248,
            "updated_at": 1800000000, "attempt": None, "latest_result_id": None, "attempt_count": 0, "first": None, **change}


def when(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=IST)


def test_a_paper_row_is_shaped_or_left_out():
    sid, paper = sp.shape_paper(row(secret="x"))
    assert sid == "2027-01-21-s1" and paper == {"set_id": "set-000001", "source": "memory", "count": 62, "of": 75, "minutes": 149, "maximum": 248, "title": "", "note": "", "levels": None, "updated_at": 1800000000}
    assert sp.shape_paper(row(source="OFFICIAL", count=75.0, of=None))[1]["source"] == "official"
    assert sp.shape_paper(row(of=60))[1]["of"] is None  # "of" below the count: not shown
    for bad in (row(shift="2027-02-30-s1"), row(shift="21-01-2027-s1"), row(shift="2027-01-21-s0"), row(set_id="x"), row(source="guess"),
                row(count=0), row(count="62"), row(count=True), "junk", None):
        assert sp.shape_paper(bad) is None, bad
    assert sp.shape_paper({**row(), "shift": None, "shift_id": "2027-01-22-s2"})[0] == "2027-01-22-s2"  # another name for the field
    # NaN / Infinity get through Python's JSON reader: such a row is left out, never an error.
    for bad in (float("nan"), float("inf"), -float("inf")):
        assert sp.shape_paper(row(count=bad)) is None and sp.shape_paper(row(updated_at=bad))[1]["updated_at"] == 0
        assert sp.shape_first({"score": bad}) is None and sp.shape_first({"score": 4, "rank": bad, "n": 9})["rank"] is None
        assert sp.shape_mine(row(attempt_count=bad))["attempts"] == 0
    assert sp.site_list({"renamed": []}) is None and sp.site_list({"papers": []}) == []  # no list at all = no answer


def test_the_level_strip_of_a_card():
    """How many questions of each of the four levels a paper has: the website counts, this server only carries."""
    paper = sp.shape_paper(row(levels={"easy": 18, "Medium": 24.0, "hard": 13, "extreme": 7, "unrated": 4, "total": "x"}))[1]
    assert paper["levels"] == {"easy": 18, "medium": 24, "hard": 13, "extreme": 7}
    assert sp.shape_paper(row(levels={"Extremely hard": 2, "easy": 0}))[1]["levels"] == {"easy": 0, "medium": 0, "hard": 0, "extreme": 2}  # the long name too
    assert sp.shape_paper(row(levels={"easy": 60, "hard": 2}))[1]["levels"] == {"easy": 60, "medium": 0, "hard": 2, "extreme": 0}  # fewer than the paper: some have no level
    for bad in (None, [], "20", 7, {}, {"easy": 0, "medium": 0}, {"easy": 60, "hard": 3}, {"easy": -1, "hard": 5}, {"easy": 1.5}, {"easy": "20"}, {"easy": True},
                {"easy": float("nan")}, {"unknown": 9}, {7: 3}):
        assert sp.shape_paper(row(levels=bad))[1]["levels"] is None, bad  # the paper stays, without a strip
    again = sp.shape_paper({**paper, "shift": "2027-01-21-s1"})[1]
    assert again["levels"] == paper["levels"]  # what this server keeps reads back the same
    b = sp.build(JAN, {"2027-01-21-s1": paper, "2027-01-21-s2": sp.shape_paper(row(shift="2027-01-21-s2"))[1]}, None, {}, when("2027-01-23 10:00"))
    with_strip, without, no_paper = [s for d in b["days"] for s in d["shifts"] if s["id"] in ("2027-01-21-s1", "2027-01-21-s2", "2027-01-22-s1")]
    assert with_strip["levels"] == [{"key": "easy", "name": "Easy", "n": 18}, {"key": "medium", "name": "Medium", "n": 24}, {"key": "hard", "name": "Hard", "n": 13},
                                    {"key": "extreme", "name": "Ext. hard", "n": 7}]
    assert without["levels"] == [] and no_paper["levels"] == [] and no_paper["paper"] is None
    old = sp.LEVEL_STRIP
    try:
        sp.LEVEL_STRIP = False  # the owner's switch
        assert sp.build(JAN, {"2027-01-21-s1": paper}, None, {}, when("2027-01-23 10:00"))["days"][1]["shifts"][0]["levels"] == []
    finally:
        sp.LEVEL_STRIP = old


def test_the_students_own_state():
    assert sp.shape_mine(row()) == {"action": "start", "attempt_id": "", "result_id": "", "attempts": 0, "first": None}
    live = sp.shape_mine(row(attempt={"id": "att-000001", "status": "active", "resumable": True}, attempt_count=1))
    assert live["action"] == "resume" and live["attempt_id"] == "att-000001" and live["attempts"] == 1
    done = sp.shape_mine(row(attempt={"id": "att-000002", "status": "completed", "resumable": False, "result_available": True}, latest_result_id="att-000002",
                             attempt_count=2, first={"score": 180.5, "maximum": 248, "rank": 123, "n": 4560}))
    assert done == {"action": "result", "attempt_id": "", "result_id": "att-000002", "attempts": 2, "first": {"score": 180.5, "maximum": 248, "rank": 123, "n": 4560}}
    expired = sp.shape_mine(row(attempt={"id": "att-000003", "status": "expired", "resumable": False}))
    assert expired["action"] == "result" and expired["result_id"] == "att-000003"
    # Rank and n come together, or not at all (the leaderboard is not ready, or they make no sense).
    for first in ({"score": 40, "rank": None, "n": None}, {"score": 40, "rank": 9, "n": 5}, {"score": 40, "rank": 3}):
        assert sp.shape_first(first)["rank"] is None and sp.shape_first(first)["n"] is None
    assert sp.shape_first({"score": "40"}) is None and sp.shape_first({"score": -12})["score"] == -12


def test_the_list_keeps_the_newest_paper_of_a_shift():
    rows = sp.site_rows({"tile": "on", "papers": [row(), row(set_id="set-000002", source="official", count=75, updated_at=1800000500), row(set_id="set-000003", updated_at=1700000000), "junk"]})
    assert list(rows) == ["2027-01-21-s1"] and rows["2027-01-21-s1"][0]["set_id"] == "set-000002"
    assert sp.site_rows([row()]) and sp.site_rows({"items": [row()]}) and sp.site_rows({}) == {} and sp.site_rows(None) == {}
    assert sp.tile_word({"tile": "off"}) == "off" and sp.tile_word({"tile": "maybe"}) is None and sp.tile_word([]) is None


def test_the_calendar_of_the_january_session():
    b = sp.build(JAN, {}, None, {}, when("2026-12-01 10:00"))
    assert [d["day"] for d in b["days"]] == list(JAN["days"]) and all(len(d["shifts"]) == 2 for d in b["days"])
    first = b["days"][0]
    assert first["label"] == "20 Jan" and first["weekday"] == "Wed" and not first["today"]
    s1, s2 = first["shifts"]
    assert s1["id"] == "2027-01-20-s1" and s1["time"] == "9 AM – 12 noon" and s2["time"] == "3 – 6 PM"
    assert s1["starts_at"] == int(when("2027-01-20 09:00").timestamp()) and s1["ends_at"] == int(when("2027-01-20 12:00").timestamp())
    assert s1["state"] == "before" and s1["label"] == "Paper shift ke baad aayega" and s1["paper"] is None and s1["mine"] is None
    assert b["ribbon"] == "COMING SOON" and b["line"] == "20 Jan se" and b["ready"] == 0 and b["starts_at"] == s1["starts_at"]
    assert b["name"] == "2027 JAN ATTEMPT" and b["chip"] == "JEE MAIN"
    # On the day, after Shift 1 ended and before its paper: "jald aa raha hai"; Shift 2 still "after the shift".
    b = sp.build(JAN, {}, None, {}, when("2027-01-20 13:00"))
    s1, s2 = b["days"][0]["shifts"]
    assert b["days"][0]["today"] and s1["state"] == "waiting" and s1["label"] == "Paper jald aa raha hai" and s2["state"] == "before"


def test_papers_states_ribbon_and_line():
    papers = {"2027-01-21-s1": sp.shape_paper(row())[1], "2027-01-21-s2": sp.shape_paper(row(shift="2027-01-21-s2", source="official", count=75, of=75))[1],
              "2027-01-22-s1": sp.shape_paper(row(shift="2027-01-22-s1", count=75, of=75))[1]}
    mine = {"2027-01-21-s1": sp.shape_mine(row(latest_result_id="att-000009", first={"score": 100, "maximum": 248, "rank": 5, "n": 50})), "2027-01-23-s1": sp.shape_mine(row())}
    b = sp.build(JAN, papers, mine, {"2027-01-21-s1": 18}, when("2027-01-23 10:00"))
    day = {d["day"]: d for d in b["days"]}
    a, o = day["2027-01-21"]["shifts"]
    full = day["2027-01-22"]["shifts"][0]
    assert a["state"] == "paper" and a["label"] == "MEMORY BASED · 62 / 75 sawaal" and a["matched"] == 18 and a["mine"]["action"] == "result"
    assert o["label"] == "NTA OFFICIAL" and o["mine"] is None and full["label"] == "MEMORY BASED · 75 sawaal"
    assert day["2027-01-23"]["shifts"][0]["mine"] is None  # a state without a paper is never shown
    assert b["ready"] == 3 and b["ribbon"] == "" and b["line"] == "3 papers ready"
    assert sp.build(JAN, {"2027-01-21-s1": papers["2027-01-21-s1"]}, None, {}, when("2027-01-23 10:00"))["line"] == "1 paper ready"


def test_a_paper_outside_the_dates_adds_its_shift_and_hidden_slots_go():
    extra = {"2027-01-27-s3": sp.shape_paper(row(shift="2027-01-27-s3"))[1], "2027-06-01-s1": sp.shape_paper(row(shift="2027-06-01-s1"))[1]}
    b = sp.build(JAN, extra, None, {}, when("2027-01-27 20:00"))
    day = {d["day"]: d for d in b["days"]}
    assert "2027-06-01" not in day and [s["id"] for s in day["2027-01-27"]["shifts"]] == ["2027-01-27-s3"]  # far away: not this session
    assert day["2027-01-27"]["shifts"][0]["time"] == "" and day["2027-01-27"]["shifts"][0]["state"] == "paper"
    old = sp.HIDDEN
    try:
        sp.HIDDEN = ("2027-01-28-s2",)
        b = sp.build(JAN, {}, None, {}, when("2026-12-01 10:00"))
        assert [s["id"] for s in b["days"][-1]["shifts"]] == ["2027-01-28-s1"]
    finally:
        sp.HIDDEN = old


def test_which_session_shows_and_the_tile_switch():
    assert sp.session_for("2026-11-27") is None  # before Publish day: nothing
    assert sp.session_for("2026-12-15")["id"] == "2027-jan" and sp.session_for("2027-02-28")["id"] == "2027-jan"
    assert sp.session_for("2027-03-01")["id"] == "2027-apr" and sp.session_for("2027-03-01", "2027-jan")["id"] == "2027-jan"
    assert sp.session_for("2026-12-15", "2027-apr")["id"] == "2027-jan"  # April is not open yet
    assert sp.pills(sp.SESSIONS[0], "2026-12-15") == []
    assert sp.pills(sp.SESSIONS[1], "2027-03-02") == [{"id": "2027-apr", "name": "April", "on": True}, {"id": "2027-jan", "name": "January", "on": False}]
    assert sp.tile_on("auto", None) and sp.tile_on("auto", "on") and not sp.tile_on("auto", "off")
    assert sp.tile_on("on", "off") and not sp.tile_on("off", "on")


class _Cursor:
    """What find() gives: read with `async for`, with or without .limit()."""
    def __init__(self, rows):
        self.rows = rows

    def limit(self, _):
        return self

    def __aiter__(self):
        return self.rows.__aiter__()


class FakeCollection:
    """Just enough of a Motor collection for sync_site, in memory (no real collection is ever written by these tests)."""
    def __init__(self):
        self.docs = {}

    @staticmethod
    def _hit(d, query):
        return all(d.get(k) is not True if v == {"$ne": True} else d.get(k) == v for k, v in query.items())

    def find(self, query, projection=None):
        async def rows():
            for d in list(self.docs.values()):
                if self._hit(d, query):
                    yield dict(d)
        return _Cursor(rows())

    async def find_one(self, query, projection=None):
        return next((dict(d) for d in self.docs.values() if self._hit(d, query)), None)

    async def update_one(self, query, change, upsert=False):
        d = self.docs.setdefault(query["_id"], {"_id": query["_id"]})
        d.update(change.get("$set", {}))
        for k in change.get("$unset", {}):
            d.pop(k, None)

    async def update_many(self, query, change):
        for sid in query["_id"]["$in"]:
            if self.docs.get(sid, {}).get("from") == query.get("from"):
                self.docs[sid].update(change["$set"])


class FakeDb:
    def __init__(self):
        self.shift_papers, self.rf_meta, self.shift_sets = FakeCollection(), FakeCollection(), FakeCollection()


def test_rank_card_words_of_a_shift_paper():
    whole = sp.shape_paper(row(count=75, of=75, maximum=300))[1]
    d = sp.describe(whole["set_id"], "2027-01-21-s1", whole)
    assert d["day"] == "21 Jan 2027" and d["n"] == 1 and d["time"] == "9 AM – 12 noon" and d["label"] == "Memory based"
    assert d["complete"] is True and d["expected_rank"] is sp.EXPECTED_RANK
    part = sp.shape_paper(row(count=62, of=75, maximum=248))[1]
    assert sp.describe(part["set_id"], "2027-01-21-s2", part)["complete"] is False
    assert sp.describe(part["set_id"], "2027-01-21-s2", part)["expected_rank"] is False
    official = sp.shape_paper(row(source="official", count=75, of=None, maximum=None))[1]  # marks not sent: 4 a question
    d = sp.describe(official["set_id"], "2027-01-28-s2", official)
    assert d["label"] == "NTA official" and d["maximum"] == 300 and d["complete"] is True and d["time"] == "3 – 6 PM"
    assert sp.describe(whole["set_id"], "2027-01-21-s3", whole)["time"] == ""  # a slot this server does not know


def test_paper_of_reads_every_paper_a_shift_had(monkeypatch):
    import asyncio
    db = FakeDb()
    old = {**row(count=62, of=75), "set_id": "memory-paper-0001"}
    db.shift_sets.docs["memory-paper-0001"] = {"_id": "memory-paper-0001", **old, "shift": "2027-01-21-s1", "from": "website"}
    db.shift_papers.docs["2027-01-21-s1"] = {"_id": "2027-01-21-s1", **row(source="official", count=75), "set_id": "official-paper-01", "listed": True}
    db.shift_sets.docs["sample-paper-0001"] = {"_id": "sample-paper-0001", **row(), "set_id": "sample-paper-0001", "shift": "2027-01-22-s1", "sample": True}
    db.shift_sets.docs["gone-sample-0001"] = {"_id": "gone-sample-0001", **row(), "set_id": "gone-sample-0001", "shift": "", "sample": True}
    run = asyncio.new_event_loop().run_until_complete
    monkeypatch.setattr(sp.workspace, "own", lambda url=None: False)
    assert run(sp.paper_of(db, "memory-paper-0001"))["shift"] == "2027-01-21-s1"  # left the list, still known
    assert run(sp.paper_of(db, "official-paper-01"))["label"] == "NTA official"  # only in the list so far
    assert run(sp.paper_of(db, "sample-paper-0001")) is None  # production never shows a sample
    assert run(sp.paper_of(db, "unknown-paper-01")) is None
    monkeypatch.setattr(sp.workspace, "own", lambda url=None: True)
    assert run(sp.paper_of(db, "sample-paper-0001"))["shift"] == "2027-01-22-s1"
    assert run(sp.paper_of(db, "gone-sample-0001")) is None  # a hidden sample points at no shift


def test_paper_route_answers_only_for_shift_papers():
    r = requests.get(f"{BASE}/shift/paper/not-a-shift-paper-x", timeout=40)
    assert r.status_code == 404
    assert requests.get(f"{BASE}/shift/paper/a", timeout=40).status_code == 404  # too short: never read


def test_the_public_list_is_copied_never_deleted(monkeypatch):
    import asyncio
    db, answers = FakeDb(), []

    async def fake_site(client, path, cookie=""):
        assert path == "shift-papers" and cookie == ""  # the public copy is read without anyone's session
        return answers.pop(0)
    monkeypatch.setattr(sp, "read_site", fake_site)
    db.shift_papers.docs["2027-01-21-s1"] = {"_id": "2027-01-21-s1", "sample": True, "mine": {"x": 1}, "listed": True}
    answers += [(200, {"tile": "off", "papers": [row(), row(shift="2027-01-21-s2", set_id="set-000002")]}),
                (200, {"papers": [row()]}), (404, None), (200, {"papers": []})]
    loop = asyncio.new_event_loop()  # its own loop: another test's asyncio.run() leaves this thread without one
    run = lambda: loop.run_until_complete(sp.sync_site(db, None))  # noqa: E731
    assert run() is True
    s1, s2 = db.shift_papers.docs["2027-01-21-s1"], db.shift_papers.docs["2027-01-21-s2"]
    assert s1["listed"] and s1["from"] == "website" and s1["set_id"] == "set-000001" and "sample" not in s1 and "mine" not in s1  # the sample became the website's
    assert s2["listed"] and db.rf_meta.docs["shift:tile"]["value"] == "off" and db.rf_meta.docs["shift:tile"]["by"] == "website"
    assert run() is True and db.shift_papers.docs["2027-01-21-s2"]["listed"] is False and db.shift_papers.docs["2027-01-21-s1"]["listed"]  # no longer listed: kept, hidden
    assert run() is False and db.shift_papers.docs["2027-01-21-s1"]["listed"]  # no door / no answer: nothing changes
    assert run() is True and db.shift_papers.docs["2027-01-21-s1"]["listed"] is False and len(db.shift_papers.docs) == 2  # never deleted
    # Every paper seen is also kept by its own id, for its result's Rank Card.
    assert db.shift_sets.docs["set-000001"]["shift"] == "2027-01-21-s1" and db.shift_sets.docs["set-000002"]["shift"] == "2027-01-21-s2"
    assert db.shift_sets.docs["set-000001"]["from"] == "website" and len(db.shift_sets.docs) == 2


def test_the_websites_two_lines_and_the_owners_win(monkeypatch):
    """A short line under a shift's card (`note` on its row) and a notice on top of the screen (`notice`)."""
    import asyncio
    paper = sp.shape_paper(row(note="  Paper raat 9 baje tak  " + "x" * 90))[1]
    assert paper["note"] == ("Paper raat 9 baje tak  " + "x" * 90)[:80] and sp.shape_paper(row(note=7))[1]["note"] == "" and sp.shape_paper(row(note=None))[1]["note"] == ""
    card = lambda b: next(s for d in b["days"] for s in d["shifts"] if s["id"] == "2027-01-21-s1")  # noqa: E731
    b = sp.build(JAN, {"2027-01-21-s1": paper}, None, {}, when("2027-01-22 10:00"), "Result 12 Feb ko")
    assert card(b)["note"] == paper["note"] and b["notice"] == "Result 12 Feb ko"
    assert sp.build(JAN, {}, None, {}, when("2027-01-22 10:00"))["notice"] == ""
    monkeypatch.setattr(sp, "NOTES", {"2027-01-21-s1": "Owner ki line"})
    monkeypatch.setattr(sp, "NOTICE", "Owner ka notice")
    b = sp.build(JAN, {"2027-01-21-s1": paper}, None, {}, when("2027-01-22 10:00"), "Result 12 Feb ko")
    assert card(b)["note"] == "Owner ki line" and b["notice"] == "Owner ka notice"  # a line written on the app's server wins
    assert sp.notice_word({"notice": "  A   B "}) == "A B" and sp.notice_word({"notice": 5}) == "" and sp.notice_word([]) == "" and sp.notice_word({}) == ""
    # The copy: the notice is kept as the website's, and taken back when the website no longer sends it.
    db, answers = FakeDb(), [(200, {"notice": "Result 12 Feb ko", "papers": [row(note="Aaj raat tak")]}), (200, {"papers": [row()]}), (404, None)]

    async def fake_site(client, path, cookie=""):
        return answers.pop(0)
    monkeypatch.setattr(sp, "read_site", fake_site)
    run = asyncio.new_event_loop().run_until_complete
    assert run(sp.sync_site(db, None)) is True
    assert db.rf_meta.docs["shift:notice"]["value"] == "Result 12 Feb ko" and db.rf_meta.docs["shift:notice"]["by"] == "website"
    assert db.shift_papers.docs["2027-01-21-s1"]["note"] == "Aaj raat tak"
    monkeypatch.setattr(sp.workspace, "own", lambda url=None: False)
    kept = run(sp.load_store(db))
    assert kept["notice"] == "Result 12 Feb ko" and kept["papers"]["2027-01-21-s1"]["note"] == "Aaj raat tak"
    db.rf_meta.docs["shift:notice"]["by"] = "sample"
    assert run(sp.load_store(db))["notice"] == ""  # outside the workspace only the website's or the owner's word counts
    db.rf_meta.docs["shift:notice"]["by"] = "website"
    assert run(sp.sync_site(db, None)) is True and db.rf_meta.docs["shift:notice"]["value"] == ""  # no longer sent: taken back
    assert run(sp.sync_site(db, None)) is False and db.rf_meta.docs["shift:notice"]["value"] == ""  # no answer: nothing changes


def test_home_tile_route_is_public():
    r = requests.get(f"{BASE}/shift/home", timeout=40)
    assert r.status_code == 200
    # The preview's ingress writes its own Cache-Control on the way out; the server's own answer says public.
    assert "public" in requests.get("http://localhost:8001/api/shift/home", timeout=20).headers.get("cache-control", "")
    tile = r.json()
    assert tile.get("on") in (True, False)
    if tile["on"]:
        assert set(tile) == {"on", "id", "name", "chip", "line", "ribbon", "ready"} and tile["name"].endswith("ATTEMPT") and tile["chip"] == "JEE MAIN"


def test_the_session_is_for_signed_in_students_only():
    assert requests.get(f"{BASE}/shift/session", timeout=40).status_code == 401
    assert requests.get(f"{BASE}/shift/session", headers={"Authorization": "Bearer nobody"}, timeout=40).status_code == 401
    me = {"X-RF-User": "TEST-shift"}  # conftest.py swaps it for a real throw-away grant (no website session behind it)
    r = requests.get(f"{BASE}/shift/session", headers=me, timeout=60)
    assert r.status_code == 200 and "no-store" in r.headers.get("cache-control", "")
    b = r.json()
    assert b["id"] in ("2027-jan", "2027-apr") and b["mine_ok"] is False and b["days"] and b["server_now"] > 0
    assert all(s["mine"] is None or s["paper"] for d in b["days"] for s in d["shifts"])
    assert requests.get(f"{BASE}/shift/session?id=Bad!", headers=me, timeout=40).status_code == 422


def test_tile_words_fit_half_a_phone():
    """The Home tile shows a name up to 18 letters, a line up to 18 and a ribbon up to 12 (src/shift/api.ts)."""
    for s in sp.SESSIONS:
        assert len(s["name"]) <= 18 and len(s["chip"]) <= 14
    assert len(sp.WORDS["ribbon"]) <= 12
    assert len(sp.WORDS["line_many"].format(n=99)) <= 18 and len(sp.WORDS["line_one"]) <= 18
    assert len(sp.WORDS["line_before"].format(first="28 Jan")) <= 18
