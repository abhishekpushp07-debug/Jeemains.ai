# Phase 25 retest: Cup Night join/leave after the draw must answer 409 with a message (QA clock, always switched off)
import os
import subprocess
import time
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api/rf/cups'


def clock(*args):
    subprocess.run(["python", "-m", "features.cups.qa_clock", *args], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.5)


def g(gid):
    return {"X-Guest-Id": gid, "Content-Type": "application/json"}


@pytest.fixture(scope="module")
def drawn_night():
    a, b = f"t18qa{uuid.uuid4().hex[:8]}", f"t18qb{uuid.uuid4().hex[:8]}"
    try:
        clock("19:59", "--fresh")
        r = requests.post(f"{BASE}/night/join", json={"exam": "JEE"}, headers=g(a), timeout=20)
        assert r.status_code == 200, r.text
        assert r.json()["joined"] is True
        time.sleep(65)  # 8 pm passes on the QA clock
        v = requests.get(f"{BASE}/night?exam=JEE", headers=g(a), timeout=20).json()
        assert v["status"] in ("seating", "seated"), v["status"]
        clock("19:10")  # same night, before 8 pm again: only the drawn guard can stop join/leave
        yield a, b
    finally:
        clock("off")


class TestNightGuard:
    def test_join_after_draw_409(self, drawn_night):
        _, b = drawn_night
        r = requests.post(f"{BASE}/night/join", json={"exam": "JEE"}, headers=g(b), timeout=20)
        assert r.status_code == 409, r.text
        assert "started" in r.json().get("detail", "")

    def test_leave_after_draw_409(self, drawn_night):
        a, _ = drawn_night
        r = requests.post(f"{BASE}/night/leave", json={"exam": "JEE"}, headers=g(a), timeout=20)
        assert r.status_code == 409, r.text
        assert "started" in r.json().get("detail", "")

    def test_seat_kept_after_refused_leave(self, drawn_night):
        a, _ = drawn_night
        v = requests.get(f"{BASE}/night?exam=JEE", headers=g(a), timeout=20).json()
        assert v["joined"] is True
