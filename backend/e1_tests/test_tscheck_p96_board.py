"""Phase 96 live board on the preview: owner checker 0 differences, student 403, student board has own place and no private fields."""
import json, re

SET = "TEST_NEET_FIXTURE_MOCK_1"


def test_owner_checker_zero_differences(owner):
    r = owner.get(f"/api/admin/boards/{SET}/check")
    assert r.status_code == 200, r.text[:200]
    d = r.json()["data"]
    assert d["differences"] == 0 and d["read_only"] is True
    assert all(c["differences"] == [] for c in d["classes"])


def test_student_checker_403(student):
    assert student.get(f"/api/admin/boards/{SET}/check").status_code == 403


def test_student_board_own_place_private(student):
    items = student.get("/api/attempts?limit=50").json()["data"]["items"]
    done = [a for a in items if a["set_id"] == SET and a.get("status") == "completed"]
    assert done
    r = student.get(f"/api/attempts/{done[0]['id']}/leaderboard")
    assert r.status_code == 200
    d = r.json()["data"]
    assert d["state"] == "ready" and d["you"] and d["you"]["is_you"]
    assert any(x["is_you"] for x in d["rows"])
    txt = r.text
    for k in ("phone", "pin", "pin_hash", "session", "token", "access_token"):
        assert f'"{k}"' not in txt
    assert not re.search(r"\+91\d{10}|60000009\d\d", txt)
