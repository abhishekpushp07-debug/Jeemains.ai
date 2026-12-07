# T1 iter194: Stories 2.0 public endpoints through the PUBLIC preview URL (read-only, nothing written)
import os
import sys
from datetime import date

import pytest
import requests
from dotenv import dotenv_values

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import stories  # noqa: E402

FE = dotenv_values("/app/frontend/.env")
BASE = (os.environ.get("EXPO_BACKEND_URL") or FE.get("EXPO_PUBLIC_BACKEND_URL") or FE.get("EXPO_BACKEND_URL")).rstrip("/") + "/api"


@pytest.fixture(scope="module")
def row():
    r = requests.get(f"{BASE}/app/stories", timeout=30)
    assert r.status_code == 200
    return r.json()


# Row: nine stories in owner order, clock fields consistent
def test_row_order_and_states(row):
    assert [s["id"] for s in row["items"]] == ["friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "comedk", "wb", "advanced"]
    assert [s["state"] for s in row["items"]][-3:] == ["soon", "soon", "soon"]


def test_clock_fields(row):
    now, ed, nxt = row["now"], row["edition"], row["next_at"]
    assert isinstance(now, int) and isinstance(ed, int) and isinstance(nxt, int)
    assert ed == stories.edition_of(now / 1000)
    assert 0 < nxt - now <= 12 * 3600 * 1000
    # next_at is 00:00 or 12:00 IST
    assert ((nxt // 1000) + 19800) % (12 * 3600) == 0


def test_clock_not_cached(row):
    r2 = requests.get(f"{BASE}/app/stories", timeout=30).json()
    assert r2["now"] >= row["now"] and r2["edition"] >= row["edition"]


def test_dates_and_art(row):
    assert set(row["dates"]) == {"comedk", "wb", "advanced"}
    assert row["dates"]["advanced"] == "2027-05-23"
    for sid in ("comedk", "wb", "advanced"):
        assert len(row["art"][sid]) == 16 and all(c in "0123456789abcdef" for c in row["art"][sid])
        d = row["dates"][sid]
        if d is not None:
            date.fromisoformat(d)


# Pictures
@pytest.mark.parametrize("sid", ["comedk", "wb", "advanced"])
def test_art_webp(row, sid):
    r = requests.get(f"{BASE}/app/stories/art/{sid}", params={"v": row["art"][sid]}, timeout=40)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("image/webp")
    assert r.content[:4] == b"RIFF" and r.content[8:12] == b"WEBP"
    assert len(r.content) <= 64 * 1024
    assert r.headers.get("etag") == f'"{row["art"][sid]}"'
    # VP8/VP8L/VP8X header -> width/height 800x600
    c = r.content
    if c[12:16] == b"VP8X":
        w = 1 + int.from_bytes(c[24:27], "little"); h = 1 + int.from_bytes(c[27:30], "little")
    elif c[12:16] == b"VP8 ":
        w = int.from_bytes(c[26:28], "little") & 0x3FFF; h = int.from_bytes(c[28:30], "little") & 0x3FFF
    else:
        b = int.from_bytes(c[21:25], "little"); w = (b & 0x3FFF) + 1; h = ((b >> 14) & 0x3FFF) + 1
    assert (w, h) == (800, 600)


@pytest.mark.parametrize("sid", ["friends", "pyq", "nope", "COMEDK", "comedk.webp"])
def test_art_unknown_404(sid):
    assert requests.get(f"{BASE}/app/stories/art/{sid}", timeout=20).status_code == 404


# Owner door closed / validation before session
def test_dates_put_no_session_401():
    r = requests.put(f"{BASE}/owner/stories/dates", json={"id": "advanced", "date": "2027-05-24"}, headers={"X-Owner-Panel": "1"}, timeout=20)
    assert r.status_code == 401


def test_dates_put_bad_id_422():
    r = requests.put(f"{BASE}/owner/stories/dates", json={"id": "friends", "date": "2027-05-24"}, headers={"X-Owner-Panel": "1"}, timeout=20)
    assert r.status_code == 422


def test_dates_put_extra_field_422():
    r = requests.put(f"{BASE}/owner/stories/dates", json={"id": "wb", "date": None, "x": 1}, headers={"X-Owner-Panel": "1"}, timeout=20)
    assert r.status_code == 422


def test_owner_data_no_session_401():
    assert requests.get(f"{BASE}/owner/stories/data", timeout=20).status_code == 401


@pytest.mark.parametrize("d,src", [("2027-02-30", None), ("27-05-23", None), ("2025-12-31", None), ("2031-01-01", None),
                                    ("2027-5-3", None), ("2027-05-23", "http://x.in"), ("2027-05-23", "javascript:alert(1)"),
                                    ("2027-05-23", "https://a b")])
def test_date_checked_rejects(d, src):
    with pytest.raises(Exception) as e:
        stories.date_checked(stories.ExamDate(id="wb", date=d, source=src))
    assert getattr(e.value, "status_code", None) == 422


def test_date_checked_edges_ok():
    assert stories.date_checked(stories.ExamDate(id="wb", date="2026-01-01"))["date"] == "2026-01-01"
    assert stories.date_checked(stories.ExamDate(id="wb", date="2030-12-31", source="  "))["source"] is None
    assert stories.date_checked(stories.ExamDate(id="wb", date="2028-02-29"))["date"] == "2028-02-29"
