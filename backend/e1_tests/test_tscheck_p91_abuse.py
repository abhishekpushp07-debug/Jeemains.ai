import httpx
from datetime import datetime, timedelta, timezone
from p91_helpers import B, CH_P, gid, H, start_session, pack, play, _db, cleanup

def snap(g):
    return {p: httpx.get(f"http://localhost:8001/api{p}", headers=H(g)).text for p in ("/rf/profile", "/profile/rank-details", "/stories/seen/me")}

def test_abuse_codes_and_no_side_effects():
    g, g2 = gid("abuse"), gid("abuse2"); sets = pack(CH_P)["sets"]; before = snap(g)
    try:
        d = start_session(g).json(); _, log = play(d["config"], sets)
        u = f"{B}/sessions/{d['session_id']}/finish"
        assert httpx.post(u, json={"log": log}, headers=H(g2)).json()["error"]["code"] == "forbidden"
        assert httpx.post(u, json={"log": dict(log, moves="UXZ?!", n=5)}, headers=H(g)).status_code == 422
        r = httpx.post(u, json={"log": dict(log, moves="UXZ?!", n=5)}, headers=H(g)); assert r.json()["error"]["code"] == "bad_moves", r.text
        assert httpx.post(u, json={"log": log}, headers=H(g)).status_code == 200
        r = httpx.post(u, json={"log": log}, headers=H(g)); assert r.status_code == 409 and r.json()["error"]["code"] == "already_finished"
        d2 = start_session(g).json()
        r = httpx.post(f"{B}/sessions/{d2['session_id']}/finish", json={"log": log}, headers=H(g))
        assert r.status_code == 422 and r.json()["error"]["code"] == "config_mismatch"
        _db["match_sessions"].update_one({"session_id": d2["session_id"]}, {"$set": {"expires_at": datetime.now(timezone.utc) - timedelta(hours=25)}})
        _, l2 = play(d2["config"], sets)
        r = httpx.post(f"{B}/sessions/{d2['session_id']}/finish", json={"log": l2}, headers=H(g)); assert r.status_code == 410, r.text
        assert snap(g) == before
    finally:
        cleanup()
