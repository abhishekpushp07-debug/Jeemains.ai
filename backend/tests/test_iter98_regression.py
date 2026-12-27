# Iteration 98 regression: All India Rapid daily (guest) + NEET state quota BR/MH defaults
import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
H = {"X-Guest-Id": "TEST_guest_t1_iter98"}


@pytest.mark.parametrize("exam", ["JEE", "NEET"])
def test_rf_daily_guest_200(exam):
    r = requests.get(f"{BASE_URL}/api/rf/daily", params={"exam": exam}, headers=H, timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert d["exam"] == exam and d["total"] == 45 and d["ready"] is True


def test_rf_daily_without_identity_is_401():
    assert requests.get(f"{BASE_URL}/api/rf/daily", params={"exam": "JEE"}, timeout=30).status_code == 401


def test_br_default_has_bihar_categories_and_air_label():
    d = requests.get(f"{BASE_URL}/api/rank/neet/state", params={"state": "BR", "course": "MBBS"}, timeout=30).json()
    assert d["status"] == "ok" and d["rank_label"] == "NEET AIR"
    assert "UR · GENERAL" in d["categories"] and "OPEN" not in d["categories"]
    r = requests.get(f"{BASE_URL}/api/rank/neet/state", params={"state": "BR", "course": "MBBS", "category": "UR · GENERAL"}, timeout=30).json()
    assert r["status"] == "ok" and len(r["rows"]) > 0


def test_br_with_mh_code_is_not_published():
    # the stale request the UI fires on MH -> BR switch (see iteration_98 rca)
    d = requests.get(f"{BASE_URL}/api/rank/neet/state", params={"state": "BR", "course": "MBBS", "category": "OPEN"}, timeout=30).json()
    assert d["status"] == "not_published"
