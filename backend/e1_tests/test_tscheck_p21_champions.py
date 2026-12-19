import asyncio, time, uuid
import pytest
from features.cups.clock import tonight
from p21_helpers import B, C, M, guest


def _tonight(now):
    """features.cups.clock.tonight in its own process: the suite's cached async DB client is bound to an earlier, closed event
    loop, so asyncio.run() here failed with 'Event loop is closed' only when other tests ran first (order-dependent)."""
    import json, subprocess, sys
    r = subprocess.run([sys.executable, "-c", "import asyncio, json, sys; from features.cups.clock import tonight; "
                        "print(json.dumps(asyncio.run(tonight(float(sys.argv[1])))))", str(now)],
                       cwd="/app/backend", capture_output=True, text=True, check=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


def test_wall_real_champion_shown_blocked_hidden():
    now = time.time()
    t = _tonight(now)
    if t["doors"] <= now < t["start"]:
        h, _ = guest()
        assert C.get(f"{B}/rf/cups/champions", headers=h).json()["items"] == []
        return
    night = t["base"] if now >= t["start"] else _tonight(now - 86400)["base"]
    (hc, uc), (hv, uv), (hb, ub), (hx, ux) = guest(name="TSC Champ"), guest(), guest(), guest()
    cid, bid = "tscheck-p21-" + uuid.uuid4().hex[:8], "tscheck-p21-" + uuid.uuid4().hex[:8]
    M.rf_cups.insert_many([
        {"id": cid, "night": night, "night_no": 1, "status": "finished", "size": 8, "champion": uc, "is_test": True, "tscheck": True,
         "players": [{"uid": uc, "bot": False}, {"uid": uv, "bot": False}]},
        {"id": bid, "night": night, "night_no": 2, "status": "finished", "size": 8, "champion": "bot:tsc", "is_test": True, "tscheck": True,
         "players": [{"uid": "bot:tsc", "bot": True}, {"uid": ux, "bot": False}]}])
    try:
        w = C.get(f"{B}/rf/cups/champions", headers=hv)
        assert w.status_code == 200
        body = w.json()
        ids = [x["cup_id"] for x in body["items"]]
        assert bid not in ids and len(body["items"]) <= 12 and "next_label" in body
        assert cid in ids and next(x for x in body['items'] if x['cup_id'] == cid)['name'] == 'TSC Champ'
        M.rf_blocks.update_one({"uid": ub, "bid": uc}, {"$set": {"ts": time.time()}}, upsert=True)
        assert cid not in [x["cup_id"] for x in C.get(f"{B}/rf/cups/champions", headers=hb).json()["items"]]
    finally:
        M.rf_cups.delete_many({"id": {"$in": [cid, bid]}, "tscheck": True})
