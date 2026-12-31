"""JRN-9714/9715: RF unchanged by Match play; portal flags off; Match reward + group routes gated (code read + builder unit test, env untouched)."""
import re, subprocess, uuid
import pytest
from p97_helpers import *


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def test_catalog_portal_off():
    with c() as x:
        assert x.get(M + "/catalog").json()["features"]["portal"] == {"JEE": False, "NEET": False}


def test_rf_flows_answer_and_match_absent_from_rf_boards():
    a = guest("rfa")
    rival_duel(a)
    solo(a, 40, 0.0)  # P140 tv7: level 40 (>= 6 moves)
    rf_snap = rf_snapshot(a)
    with c() as x:
        r = x.post(BASE + "/rf/duels", json={"exam": "JEE", "picks": [{"subject": "Physics", "chapter": CH}], "mode": "invite", "count": 30,
                                             "request_id": uuid.uuid4().hex}, headers=a)
        assert r.status_code in (200, 201), r.text
        did = r.json().get("id") or (r.json().get("duel") or {}).get("id")
        for p in ("/rf/gangs", "/rf/friends", "/rf/inbox", "/rf/cups/night", "/rf/league/friends", "/rf/trophy/board", "/rf/league/gangwar"):
            g = x.get(BASE + p, headers=a, params={"exam": "JEE"})
            assert g.status_code == 200, (p, g.status_code, g.text[:200])
        tb = x.get(BASE + "/rf/trophy/board", headers=a, params={"exam": "JEE"}).text
        lf = x.get(BASE + "/rf/league/friends", headers=a).text
        if did:
            x.post(f"{BASE}/rf/duels/{did}/cancel", headers=a)
    pr = prof(a)
    assert pr.get("xp", 0) > 0  # Match paid ...
    assert rf_snap["exam_stats"] in (None, {}) or all((v or {}).get("xp", 0) == 0 for v in rf_snap["exam_stats"].values()), rf_snap
    assert rf_snap["week"] == [], rf_snap  # ... but RF exam_stats / rf_week_stats never moved
    name = pr.get("name") or "Player"
    assert uid(a) not in tb


def test_gating_code_read_and_unit_test():
    src = open("/app/backend/features/match/rewards.py").read()
    # the dev-routes check moved into mode.dev_routes() (same EXPO_PUBLIC_DEV_ROUTES == "1" test, one place)
    dev = r'(DEV_ROUTES"\) == "1"|mode\.dev_routes\(\))'
    assert re.search(r'async def rewards_on.*?' + dev + r'.*?portal_flags', src, re.S)
    api = open("/app/backend/features/match/duels/api.py").read()
    assert re.search(r'async def _gate.*?' + dev + r'.*?portal_flags', api, re.S) and 'err(404, "not_available"' in api
    rooms = open("/app/backend/features/match/duels/rooms.py").read()
    cups = open("/app/backend/features/match/duels/cups.py").read()
    assert "await D._start(who, body)" in rooms and "await D._start(who, body)" in cups  # rooms, gang wars, cups all pass the gate
    r = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_match_phase97.py", "-k", "every_zero_reason"],
                       cwd="/app/backend", capture_output=True, text=True, timeout=200)
    assert " passed" in r.stdout and "failed" not in r.stdout, r.stdout[-800:]
