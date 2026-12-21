import httpx
from p91_helpers import B, CH_P, CH_C, gid, H, start_session, pack, play, _db, cleanup

def test_start_finish_replay_and_tamper():
    g = gid("sess")
    try:
        r = start_session(g, CH_C, 50); assert r.status_code == 201
        d = r.json(); assert d["session_id"] and d["seed"] == d["config"]["seed"] and d["dealt_set_ids"] and d["config"]["rules_version"] == "1.0.1"
        pk = pack(CH_C); assert pk["version"] == d["config"]["content_hash"]
        s, log = play(d["config"], pk["sets"])
        f = httpx.post(f"{B}/sessions/{d['session_id']}/finish", json={"log": log, "summary": {"score": s["score"]}}, headers=H(g))
        assert f.status_code == 200, f.text[:300]
        assert f.json()["verified"]["score"] == s["score"] and "client_mismatch" not in f.json().get("flags", [])
        assert _db["match_sessions"].find_one({"session_id": d["session_id"]})["verified"]["score"] == s["score"]
        d2 = start_session(g, CH_P, 30).json(); s2, log2 = play(d2["config"], pack(CH_P)["sets"], seed=3)
        f2 = httpx.post(f"{B}/sessions/{d2['session_id']}/finish", json={"log": log2, "summary": {"score": s2["score"] + 5000}}, headers=H(g)).json()
        assert f2["verified"]["score"] == s2["score"] and "client_mismatch" in f2["flags"]
        doc = _db["match_sessions"].find_one({"session_id": d2["session_id"]})
        assert doc["verified"]["score"] == s2["score"]
        assert httpx.post(f"{B}/sessions", json={"chapter_id": CH_P, "level": 40}).status_code == 401
    finally:
        cleanup()
