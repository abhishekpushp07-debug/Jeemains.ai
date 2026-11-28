"""T1 extra checks for backend/shift_papers.py (2027 Jan Attempt, Pocket 1: the server's side).
Plain dicts + an in-memory fake db for sync_site (no real collection is written); routes are only read."""
import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import shift_papers as sp  # noqa: E402
from matched import IST  # noqa: E402
from test_shift_papers import FakeDb, row, when  # noqa: E402

BASE = os.environ["EXPO_BACKEND_URL"].rstrip("/") + "/api"
LOCAL = "http://localhost:8001/api"
JAN, APR = sp.SESSIONS


# ---- shape_paper edges ----
def test_shape_paper_number_edges():
    assert sp.shape_paper(row(count=62.0))[1]["count"] == 62 and isinstance(sp.shape_paper(row(count=62.0))[1]["count"], int)
    for bad in (62.5, 301, -1, None, False, [62]):
        assert sp.shape_paper(row(count=bad)) is None, bad
    assert sp.shape_paper(row(count=300, of=300))[1]["of"] == 300
    assert sp.shape_paper(row(count=1, of=None))[1]["of"] is None
    assert sp.shape_paper(row(of=75.0))[1]["of"] == 75
    assert sp.shape_paper(row(of="75"))[1]["of"] is None
    p = sp.shape_paper(row(minutes=True, maximum="248", title="  JEE Main 21 Jan  ", updated_at=-5))[1]
    assert p["minutes"] is None and p["maximum"] is None and p["title"] == "JEE Main 21 Jan" and p["updated_at"] == 0
    assert sp.shape_paper(row(source=" Memory "))[1]["source"] == "memory"
    assert sp.shape_paper(row(source=None)) is None


def test_shape_paper_shift_ids():
    for good in ("2027-01-21-s1", "2027-01-21-s9", "2028-02-29-s2"):
        assert sp.shape_paper(row(shift=good))[0] == good
    for bad in ("2027-01-21-s10", "2027-13-01-s1", "2027-02-29-s1", "2027-01-21-S1", "2027-01-21-s1 ", 20270121, ""):
        assert sp.shape_paper(row(shift=bad)) is None, bad
    assert sp.shape_paper(row(set_id="a" * 81)) is None and sp.shape_paper(row(set_id="ab/cdef")) is None


@pytest.mark.parametrize("value", [float("nan"), float("inf")])
def test_shape_paper_nan_or_inf_from_json_does_not_raise(value):
    """Python's json (r.json()) accepts NaN/Infinity: one bad row must be left out, not break the whole list."""
    try:
        out = sp.site_rows({"papers": [row(count=value), row(shift="2027-01-22-s1")]})
    except (ValueError, OverflowError) as e:
        pytest.fail(f"site_rows raised {type(e).__name__} on count={value}")
    assert list(out) == ["2027-01-22-s1"]


@pytest.mark.parametrize("field", ["of", "minutes", "maximum", "updated_at"])
def test_other_numbers_nan_inf_do_not_raise(field):
    for value in (float("nan"), float("inf")):
        try:
            sp.shape_paper(row(**{field: value}))
        except (ValueError, OverflowError) as e:
            pytest.fail(f"shape_paper raised {type(e).__name__} on {field}={value}")


# ---- shape_mine edges ----
def test_shape_mine_actions():
    m = sp.shape_mine
    # active without resumable -> resume; active resumable False -> start (no latest)
    assert m(row(attempt={"id": "att-000001", "status": "active"}))["action"] == "resume"
    assert m(row(attempt={"id": "att-000001", "status": "active", "resumable": False}))["action"] == "start"
    for st in ("completed", "grading", "submitted", "expired"):
        r = m(row(attempt={"id": "att-000004", "status": st, "resumable": False}))
        assert r["action"] == "result" and r["result_id"] == "att-000004" and r["attempt_id"] == ""
    assert m(row(latest_result_id="att-000005"))["action"] == "result"
    assert m(row(attempt={"id": "att-000006", "status": "weird"}))["action"] == "start"
    assert m(row(attempt={"id": "bad", "status": "active", "resumable": True}))["action"] == "start"  # bad id
    assert m(row(attempt="junk"))["action"] == "start"
    r = m(row(attempt={"id": "att-000007", "status": "active", "resumable": True}, latest_result_id="att-000001", attempt_count=3))
    assert r == {"action": "resume", "attempt_id": "att-000007", "result_id": "att-000001", "attempts": 3, "first": None}
    assert m(row(attempt={"id": "att-000008", "status": "completed"}, attempt_count=0))["attempts"] == 1
    assert m(None) is None and m("x") is None


def test_shape_first_edges():
    f = sp.shape_first
    assert f({"score": 120, "maximum": 300, "rank": 10, "n": 10}) == {"score": 120.0, "maximum": 300, "rank": 10, "n": 10}
    assert f({"score": 1.237})["score"] == 1.24
    assert f({"score": 50, "rank": 0, "n": 10})["rank"] is None
    assert f({"score": 50, "rank": 5.0, "n": 10.0})["rank"] == 5
    assert f({"score": 50, "rank": "5", "n": 10})["n"] is None
    assert f({"score": True}) is None and f({"score": None}) is None and f({}) is None and f([]) is None
    assert f({"score": 200000}) is None


# ---- site_rows / tile_word ----
def test_site_rows_shapes():
    assert list(sp.site_rows({"shifts": [row()]})) == ["2027-01-21-s1"]
    assert sp.site_rows({"papers": "x", "items": [row()]})  # first list key wins
    tie = sp.site_rows([row(set_id="set-00000A"), row(set_id="set-00000B")])
    assert tie["2027-01-21-s1"][0]["set_id"] == "set-00000B"  # same updated_at: the later row
    assert sp.site_rows({"papers": [row(), row(shift="2027-01-22-s2")]})["2027-01-21-s1"][1]["action"] == "start"
    assert sp.tile_word({"tile": "on"}) == "on" and sp.tile_word({"tile": "ON"}) is None and sp.tile_word(None) is None


# ---- build ----
def test_build_ist_times_and_labels():
    b = sp.build(JAN, {}, None, {}, when("2026-12-01 10:00"))
    labels = [(d["label"], d["weekday"]) for d in b["days"]]
    assert labels == [("20 Jan", "Wed"), ("21 Jan", "Thu"), ("22 Jan", "Fri"), ("23 Jan", "Sat"), ("24 Jan", "Sun"), ("28 Jan", "Thu")]
    s2 = b["days"][0]["shifts"][1]
    assert s2["starts_at"] == int(datetime(2027, 1, 20, 9, 30, tzinfo=__import__("datetime").timezone.utc).timestamp())
    assert s2["ends_at"] - s2["starts_at"] == 3 * 3600
    assert sum(len(d["shifts"]) for d in b["days"]) == 12 and b["notice"] == "" and b["title"] == "JEE Main · 2027 Jan Attempt"
    # exactly at the end of shift 1: waiting; one second before: before
    end = b["days"][0]["shifts"][0]["ends_at"]
    nb = sp.build(JAN, {}, None, {}, datetime.fromtimestamp(end - 1, IST))
    na = sp.build(JAN, {}, None, {}, datetime.fromtimestamp(end, IST))
    assert nb["days"][0]["shifts"][0]["state"] == "before" and na["days"][0]["shifts"][0]["state"] == "waiting"


def test_build_window_and_counts_and_mine():
    p = sp.shape_paper(row(shift="2027-01-13-s1"))[1]
    q = sp.shape_paper(row(shift="2027-01-12-s1"))[1]
    r2 = sp.shape_paper(row(shift="2027-02-04-s2"))[1]
    b = sp.build(JAN, {"2027-01-13-s1": p, "2027-01-12-s1": q, "2027-02-04-s2": r2}, {"2027-01-13-s1": sp.shape_mine(row())}, {"2027-01-20-s1": 4, "2027-01-13-s1": 2}, when("2027-01-25 10:00"))
    days = [d["day"] for d in b["days"]]
    assert "2027-01-13" in days and "2027-01-12" not in days and "2027-02-04" in days and days == sorted(days)
    first = b["days"][0]["shifts"][0]
    assert first["id"] == "2027-01-13-s1" and first["mine"]["action"] == "start" and first["matched"] == 2
    assert {s["id"]: s["matched"] for d in b["days"] for s in d["shifts"]}["2027-01-20-s1"] == 4
    assert b["ready"] == 2 and b["line"] == "2 papers ready" and b["ribbon"] == ""
    # an April paper never shows in January
    assert "2027-04-02" not in [d["day"] for d in sp.build(JAN, {"2027-04-02-s1": p}, None, {}, when("2027-01-25 10:00"))["days"]]


def test_hidden_slot_comes_back_with_a_paper():
    old = sp.HIDDEN
    try:
        sp.HIDDEN = ("2027-01-28-s2",)
        p = sp.shape_paper(row(shift="2027-01-28-s2"))[1]
        b = sp.build(JAN, {"2027-01-28-s2": p}, None, {}, when("2027-01-29 10:00"))
        assert [s["id"] for s in b["days"][-1]["shifts"]] == ["2027-01-28-s1", "2027-01-28-s2"]
    finally:
        sp.HIDDEN = old


def test_april_session_and_pills():
    assert sp.session_for("2026-11-28")["id"] == "2027-jan" and sp.session_for("2027-02-28", "2027-apr")["id"] == "2027-jan"
    assert sp.session_for("2027-03-01", "nope")["id"] == "2027-apr" and sp.session_for("2026-11-01", "2027-jan") is None
    assert sp.pills(JAN, "2027-03-05") == [{"id": "2027-apr", "name": "April", "on": False}, {"id": "2027-jan", "name": "January", "on": True}]
    b = sp.build(APR, {}, None, {}, when("2027-03-05 10:00"))
    assert b["line"] == "2 Apr se" and b["ribbon"] == "COMING SOON" and len(b["days"]) == 6


# ---- sync_site with a fake website ----
def _run(db, answers, monkeypatch):
    async def fake_site(client, path, cookie=""):
        return answers.pop(0)
    monkeypatch.setattr(sp, "read_site", fake_site)
    return asyncio.new_event_loop().run_until_complete(sp.sync_site(db, None))


def test_sync_relist_replace_and_skip(monkeypatch):
    db = FakeDb()
    assert _run(db, [(200, {"papers": [row()]})], monkeypatch) is True
    first_sync = db.shift_papers.docs["2027-01-21-s1"]["synced_at"]
    assert _run(db, [(200, [row()])], monkeypatch) is True  # same paper: left as it is
    assert db.shift_papers.docs["2027-01-21-s1"]["synced_at"] == first_sync
    assert _run(db, [(200, {"papers": [row(set_id="set-OFFICIAL", source="official", count=75, updated_at=1800000900)]})], monkeypatch)
    d = db.shift_papers.docs["2027-01-21-s1"]
    assert d["set_id"] == "set-OFFICIAL" and d["source"] == "official" and d["listed"] is True
    assert _run(db, [(200, {"papers": []})], monkeypatch) and db.shift_papers.docs["2027-01-21-s1"]["listed"] is False
    assert _run(db, [(200, {"papers": [row(set_id="set-OFFICIAL", source="official", count=75, updated_at=1800000900)]})], monkeypatch)
    assert db.shift_papers.docs["2027-01-21-s1"]["listed"] is True  # listed again
    assert "shift:tile" not in db.rf_meta.docs  # no tile word sent: none stored
    for bad in [(0, None), (500, None), (200, None), (200, "text")]:
        assert _run(db, [bad], monkeypatch) is False
    assert db.shift_papers.docs["2027-01-21-s1"]["listed"] is True and len(db.shift_papers.docs) == 1


def test_sync_200_with_unknown_shape_hides_everything(monkeypatch):
    """Observation: a 200 dict without papers|items|shifts (e.g. a renamed key) marks every kept paper listed:false."""
    db = FakeDb()
    _run(db, [(200, {"papers": [row()]})], monkeypatch)
    _run(db, [(200, {"rows": [row()]})], monkeypatch)
    print("listed after unknown shape:", db.shift_papers.docs["2027-01-21-s1"]["listed"])


# ---- routes (read only) ----
def test_home_route_shape_and_header():
    r = requests.get(f"{BASE}/shift/home", timeout=40)
    assert r.status_code == 200
    t = r.json()
    # Preview samples (backend/tests/shift_sample.py show) make ready > 0: then no ribbon and "<n> papers ready".
    want = {"line": "20 Jan se", "ribbon": "COMING SOON"} if t.get("ready") == 0 else {"line": f"{t.get('ready')} papers ready", "ribbon": ""}
    assert t == {"on": True, "id": "2027-jan", "name": "2027 JAN ATTEMPT", "chip": "JEE MAIN", **want, "ready": t.get("ready")}, t
    assert isinstance(t["ready"], int) and 0 <= t["ready"] <= 12
    loc = requests.get(f"{LOCAL}/shift/home", timeout=20)
    assert loc.headers.get("cache-control") == "public, max-age=60"


def test_session_auth_and_validation():
    assert requests.get(f"{LOCAL}/shift/session", timeout=20).status_code == 401
    assert requests.get(f"{LOCAL}/shift/session", headers={"Authorization": "Bearer "}, timeout=20).status_code == 401
    assert requests.get(f"{LOCAL}/shift/session", headers={"Authorization": "Bearer abc.def.ghi"}, timeout=20).status_code == 401
    me = {"X-RF-User": "TEST-shift-t1"}
    for q in ("?id=Bad!", "?id=" + "a" * 21, "?id=2027_jan", "?id=2027-JAN"):
        assert requests.get(f"{BASE}/shift/session{q}", headers=me, timeout=40).status_code == 422, q
    r = requests.get(f"{BASE}/shift/session?id=2027-apr", headers=me, timeout=60)  # April not open: January
    assert r.status_code == 200 and r.json()["id"] == "2027-jan" and r.json()["pills"] == []


def test_session_body_today():
    r = requests.get(f"{BASE}/shift/session", headers={"X-RF-User": "TEST-shift-t1"}, timeout=60)
    b = r.json()
    assert set(b) >= {"id", "name", "chip", "title", "line", "ribbon", "notice", "starts_at", "ready", "days", "pills", "mine_ok", "rank_chip", "expected_rank", "server_now"}
    assert b["mine_ok"] is False and len(b["days"]) == 6
    papers = [s for d in b["days"] for s in d["shifts"] if s["state"] == "paper"]
    assert b["ready"] == len(papers)
    if b["ready"] == 0:
        assert b["ribbon"] == "COMING SOON" and b["line"] == "20 Jan se"
    else:  # preview samples shown
        assert b["ribbon"] == "" and b["line"] == f"{b['ready']} papers ready"
    assert all(s["label"] == "Paper shift ke baad aayega" for d in b["days"] for s in d["shifts"] if s["state"] == "before")
    assert b["rank_chip"] is True and b["expected_rank"] is True


def test_app_switches_unchanged():
    r = requests.get(f"{BASE}/app/switches", timeout=40)
    assert r.status_code == 200
    print("switches:", r.json())
