import uuid, httpx
B = "http://localhost:8001/api/match/v1"
CH = "jee-phy-11-laws-of-motion"

def _sess(h):
    r = httpx.post(f"{B}/sessions", json={"chapter_id": CH, "level": 1, "rules_version": "2.0.0"}, headers=h, timeout=30)
    assert r.status_code == 201, r.text
    return r.json()

def _log(s, n, d=90):
    return {"log": {"rules_version": s["config"]["rules_version"], "config": s["config"], "moves": "Z" * n, "ms": [d] * n, "tail_ms": 0, "timeouts": []}}

def test_l1_log_cap_1312_and_code():
    h = {"X-Guest-Id": f"tscheck-p95-cap-{uuid.uuid4().hex[:8]}"}
    s = _sess(h)
    print("config", s["config"])
    # P140 tv7: L1 is 300 s now, so the cap is computed from the round's own config (was 1312 at tv6's 46 s + 5 x 15 s)
    cap = (s["config"]["time_limit_s"] * 1000 + s["config"]["lives"] * 15_000) // 80
    r = httpx.post(f"{B}/sessions/{s['session_id']}/finish", json=_log(s, cap + 1), headers=h, timeout=30)
    print(r.status_code, r.text[:300])
    assert r.status_code == 422 and r.json()["error"]["code"] == "log_too_long"
    assert str(cap) in r.text.replace(",", "")
    r2 = httpx.post(f"{B}/sessions/{s['session_id']}/finish", json=_log(s, cap // 2), headers=h, timeout=30)
    print(r2.status_code, r2.text[:300])
    assert r2.status_code != 422 or r2.json()["error"]["code"] != "log_too_long"

def test_portal_flags_off():
    f = httpx.get(f"{B}/catalog", timeout=30).json()["features"]["portal"]
    assert f == {"JEE": False, "NEET": False}, f
