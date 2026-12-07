# Stories 2.0, pocket 1 (plan/plan.md §1): the public row carries the 12-hour edition (00:00 and 12:00 India time),
# our server's clock and the next change. Read-only.
import os
import sys
import time

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from stories import EDITION_S, IST_S, clock, edition_of  # noqa: E402


def _base():
    v = os.environ.get("EXPO_PUBLIC_BACKEND_URL") or os.environ.get("EXPO_BACKEND_URL")
    if not v:
        for line in open("/app/frontend/.env"):
            if line.startswith("EXPO_PUBLIC_BACKEND_URL="):
                v = line.split("=", 1)[1].strip().strip('"')
    return v.rstrip("/")


BASE = _base()


def test_editions_turn_at_midnight_and_noon_india_time():
    # 6 Dec 2026 11:59:59 IST -> 12:00:00 IST is one step; 23:59:59 -> 00:00:00 IST another; nothing in between.
    noon = 1796538600  # 2026-12-06 12:00:00 IST = 06:30:00 UTC
    assert edition_of(noon) == edition_of(noon - 1) + 1
    assert edition_of(noon + EDITION_S - 1) == edition_of(noon)
    assert edition_of(noon + EDITION_S) == edition_of(noon) + 1
    assert (noon + IST_S) % EDITION_S == 0


def test_clock_shape():
    c = clock(1796538600.5)
    assert c["now"] == 1796538600500
    assert c["next_at"] == (1796538600 + EDITION_S) * 1000
    assert c["next_at"] > c["now"]


def test_public_answer_carries_the_clock():
    sent = time.time()
    r = requests.get(f"{BASE}/api/app/stories", timeout=20)
    got = time.time()
    assert r.status_code == 200
    b = r.json()
    assert isinstance(b["edition"], int) and isinstance(b["now"], int) and isinstance(b["next_at"], int)
    assert sent * 1000 - 5000 <= b["now"] <= got * 1000 + 5000
    assert b["edition"] == edition_of(b["now"] / 1000)
    assert b["next_at"] == ((b["edition"] + 1) * EDITION_S - IST_S) * 1000
    assert 0 < b["next_at"] - b["now"] <= EDITION_S * 1000
    # The row itself is unchanged.
    assert isinstance(b["version"], str) and len(b["items"]) == 9
