# Iteration 181 (updated 1 Dec for the website pack): shape_track reads the website's names, weightage_on gate, owner check auth-first.
import os
import sys

import pytest
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from score200 import shape_track  # noqa: E402

BASE_URL = (os.environ.get("EXPO_BACKEND_URL") or os.environ.get("EXPO_PUBLIC_BACKEND_URL") or "").rstrip("/")  # export one of them
A1 = "11111111-1111-4111-8111-111111111111"
A2 = "22222222-2222-4222-8222-222222222222"


# shape_track: the website's real names (05_SCORE200_CONNECTION.md, section 2a)
def test_website_series_page():
    now = 1_800_000_000.0
    out = shape_track({"live": True, "weightage_on": True, "server_now": now, "rules": {"questions": 75, "correct": 4}, "phases": [
        {"label": "01-04 · Accuracy baseline", "mocks": [
            {"mock": 2, "open": True, "paper_id": "paper-two", "mine": None},
            {"mock": 3, "open": True, "paper_id": "paper-three", "mine": {"attempt_id": A1, "status": "active", "deadline": now + 100}}]},
        {"label": "05-08 · Fluency", "mocks": [{"mock": 7, "open": True, "paper_id": "paper-seven", "mine": {"attempt_id": A2, "status": "completed", "best": 180.0}}]}]})
    m = {x["n"]: x for x in out["mocks"]}
    assert len(out["mocks"]) == 24 and [x["n"] for x in out["mocks"]] == list(range(1, 25))
    assert m[2] == {"n": 2, "paper": "paper-two", "state": "start"}
    assert m[3]["state"] == "resume" and m[3]["attempt"] == A1 and m[3]["left"] == 100
    assert m[7]["state"] == "done" and m[7]["score"] == 180 and m[7]["max"] == 300
    assert m[1]["state"] == "soon" and out["ready"] is True and out["fresh_open"] is True


# weightage_on only on the website's word; a series that is not Live => all soon, no card
def test_closed_series_and_weightage_off():
    row = {"mock": 1, "open": True, "paper_id": "p1"}
    out = shape_track({"live": False, "weightage_on": True, "phases": [{"mocks": [row]}]})
    assert out["ready"] is False and out["fresh_open"] is False and all(x["state"] == "soon" for x in out["mocks"])
    assert shape_track({"live": True, "phases": [{"mocks": [row]}]})["fresh_open"] is False
    assert shape_track(None)["fresh_open"] is False


# weightage rows read paper_id, mock and number
def test_weightage_rows():
    out = shape_track({"live": True, "weightage_on": True, "phases": [],
                       "weightage": [{"paper_id": "fr-1", "mock": 7, "number": 3}, {"paper_id": "bad id!"}, "x"]})
    assert out["fresh"] == [{"paper": "fr-1", "reference": 7, "number": 3, "state": "start"}]


# owner check: auth before body validation
@pytest.mark.skipif(not BASE_URL, reason="EXPO_BACKEND_URL not set")
@pytest.mark.parametrize("body", ["not json", '{"track":"nope"}', '{"track":"wingfire","ids":["WF-01-01"],"reference":99}'])
def test_owner_check_401_before_body(body):
    r = requests.post(f"{BASE_URL}/api/owner/score200/check", data=body, headers={"Content-Type": "application/json"}, timeout=20)
    assert r.status_code == 401, r.text


@pytest.mark.skipif(not BASE_URL, reason="EXPO_BACKEND_URL not set")
def test_track_door_needs_auth_and_unknown_track_422():
    assert requests.get(f"{BASE_URL}/api/score200/wingfire", timeout=20).status_code == 401
    assert requests.get(f"{BASE_URL}/api/score200/xyz", headers={"Authorization": "Bearer x"}, timeout=20).status_code == 422
