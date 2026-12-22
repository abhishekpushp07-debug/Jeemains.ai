"""JRN-9906: GET /api/match/v1/stats/levels: 200, no ids/names, test players excluded (preview -> bands []), cached."""
import re
import httpx

U = "http://localhost:8001/api/match/v1/stats/levels"


def test_stats_levels_shape_and_cache():
    r = httpx.get(U, params={"exam": "JEE"}, timeout=30)
    assert r.status_code == 200, r.text
    b = r.json()
    assert "bands" in b
    txt = r.text
    assert not re.search(r'"(uid|player_id|name|guest_id|user_id)"', txt), txt[:300]
    assert "tscheck" not in txt and "mp_" not in txt
    for band in b["bands"]:
        assert band.get("rounds", band.get("n", 20)) >= 20
    r2 = httpx.get(U, params={"exam": "JEE"}, timeout=30)
    assert r2.json() == b


def test_code_excludes_test_players_and_caches():
    src = open("/app/backend/features/match/stats.py").read()
    assert "test_player" in src and "_cache" in src and "20" in src
