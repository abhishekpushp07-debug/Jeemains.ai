# Iteration 181: Score 200 v2 — shape_track reads mock_no / paper_id / attempt.state, generated.open gate, owner check auth-first.
import os
import sys

import pytest
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from score200 import shape_track  # noqa: E402

BASE_URL = (os.environ.get("EXPO_BACKEND_URL") or os.environ.get("EXPO_PUBLIC_BACKEND_URL") or "").rstrip("/")  # export one of them
A1 = "11111111-1111-4111-8111-111111111111"
A2 = "22222222-2222-4222-8222-222222222222"


# shape_track: alternative keys from the website plan
def test_mock_no_and_paper_id_and_attempt_state():
    out = shape_track({"open": True, "mocks": [
        {"mock_no": 2, "paper_id": "paper-two"},
        {"mock_no": 5, "paper_id": "paper-five", "attempt": {"id": A1, "state": "in_progress", "remaining_seconds": 100}},
        {"mock_no": 7, "set_id": "paper-seven", "attempt": {"id": A2, "state": "graded", "result_available": True, "score": 180.0, "maximum": 300}},
    ], "generated": {"open": True}})
    m = {x["n"]: x for x in out["mocks"]}
    assert len(out["mocks"]) == 24 and [x["n"] for x in out["mocks"]] == list(range(1, 25))
    assert m[2] == {"n": 2, "paper": "paper-two", "state": "start"}
    assert m[5]["state"] == "resume" and m[5]["attempt"] == A1 and m[5]["left"] == 100
    assert m[7]["state"] == "done" and m[7]["score"] == 180 and m[7]["max"] == 300
    assert m[1]["state"] == "soon" and out["ready"] is True and out["fresh_open"] is True


# generated.open only on the website's word; closed track => all soon, no fresh card
def test_closed_track_and_no_generated():
    out = shape_track({"open": False, "mocks": [{"mock_no": 1, "paper_id": "p1"}], "generated": {"open": True}})
    assert out["ready"] is False and out["fresh_open"] is False and all(x["state"] == "soon" for x in out["mocks"])
    out2 = shape_track({"open": True, "mocks": [{"mock_no": 1, "paper_id": "p1"}]})
    assert out2["fresh_open"] is False
    assert shape_track(None)["fresh_open"] is False


# fresh rows read reference_mock and paper_id
def test_fresh_rows():
    out = shape_track({"open": True, "mocks": [], "generated": {"open": True},
                       "fresh": [{"paper_id": "fr-1", "reference_mock": 7}, {"paper_id": "bad id!"}, "x"]})
    assert out["fresh"] == [{"paper": "fr-1", "reference": 7, "state": "start"}]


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
