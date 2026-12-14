"""JRN-222..224: vault shape, Diamond Rush chests once each, quests once per day, reset via QA clock (always off at end)."""
import subprocess
import time

import pytest

from p20_helpers import B, C, M, grant, guest, shop


def clock(arg):
    subprocess.run(["python", "-m", "features.daily.qa_clock", arg], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.3)


@pytest.fixture(autouse=True, scope="module")
def _off():
    yield
    clock("off")


def test_vault():
    h, uid = guest()
    grant(uid, **{"diamonds.red": 2})
    v = C.get(f"{B}/rf/vault", headers=h).json()
    assert v["total"] == 2 and len(v["rows"]) == 5 and [r["streak"] for r in v["rows"]] == [3, 5, 10, 15, 20]


def test_rush_and_quests_once_and_reset():
    h, uid = guest()
    day = C.get(f"{B}/rf/rush", headers=h).json()["day"]
    M.rf_day_stats.update_one({"_id": f"{uid}:{day}"}, {"$set": {"gems": 15, "sprints": 1, "correct": 25, "wins": 1}}, upsert=True)
    s0 = shop(h)
    for n in ("1", "3", "6", "10", "15"):
        assert C.post(f"{B}/rf/rush/claim", headers=h, json={"id": n}).status_code == 200
    s1 = shop(h)
    assert s1["coins"] - s0["coins"] == 475 and s1["freezes"] == 1 and s1["diamonds"]["blue"] == 1 and s1["diamonds"]["gold"] == 1
    r = C.post(f"{B}/rf/rush/claim", headers=h, json={"id": "1"})
    assert r.status_code == 409 and shop(h)["coins"] == s1["coins"]
    for q in ("q_sprint", "q_correct", "q_duel"):
        assert C.post(f"{B}/rf/quests/claim", headers=h, json={"id": q}).status_code == 200
    assert shop(h)["coins"] - s1["coins"] == 120
    assert C.post(f"{B}/rf/quests/claim", headers=h, json={"id": "q_duel"}).status_code == 409
    clock("+1d")
    r = C.get(f"{B}/rf/rush", headers=h).json()
    assert r["day"] != day and r["won"] == 0 and not any(c["claimed"] for c in r["chests"])
    q = C.get(f"{B}/rf/quests", headers=h).json()
    assert not any(i["claimed"] or i["done"] for i in q["items"])
    clock("off")
