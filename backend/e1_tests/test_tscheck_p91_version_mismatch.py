import httpx
from p91_helpers import B, CH_P, gid, H, start_session, pack, play, _db, cleanup

def test_unknown_and_other_rules_version_rejected():
    g = gid("ver"); d = start_session(g).json(); sid = d["session_id"]
    sets = pack(CH_P)["sets"]; _, log = play(d["config"], sets)
    try:
        for ver, tun in (("9.9.9", 5), ("1.0.0", 4)):
            bad = dict(log, rules_version=ver, config=dict(d["config"], rules_version=ver, tuning=tun))
            r = httpx.post(f"{B}/sessions/{sid}/finish", json={"log": bad}, headers=H(g))
            assert r.status_code == 409 and r.json()["error"]["code"] == "rules_version_mismatch", (ver, r.text[:200])
            doc = _db["match_sessions"].find_one({"session_id": sid})
            assert doc["status"] == "open" and "verified" not in doc
    finally:
        cleanup()
