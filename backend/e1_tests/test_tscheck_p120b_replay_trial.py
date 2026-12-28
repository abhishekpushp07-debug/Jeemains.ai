"""Phase 120b retest (iteration 131): RF replay of a real finished round, seeded-row replay robustness, guest trial API."""
import time
import uuid

import httpx

API = "http://localhost:8001/api"


def _g(prefix):
    return f"tscheck{prefix}{uuid.uuid4().hex[:10]}"


def test_rf_replay_same_cards():
    gid = _g("rp")
    h = {"X-Guest-Id": gid}
    with httpx.Client(timeout=30) as c:
        c.post(f"{API}/guest", json={"guest_id": gid, "exam": "JEE"})
        r = c.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "picks": [{"subject": "Physics"}], "count": 30, "request_id": uuid.uuid4().hex})
        assert r.status_code in (200, 201), r.text[:300]
        s = r.json()
        ids = [x["id"] for x in s["cards"]]
        res = [{"card_id": i, "outcome": "skipped", "ms": 500} for i in ids]
        f = c.post(f"{API}/rf/sessions/{s['id']}/complete", headers=h, json={"results": res})
        assert f.status_code == 200, f.text[:300]
        rp = c.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": s["id"]})
        assert rp.status_code in (200, 201), rp.text[:300]
        assert [x["id"] for x in rp.json()["cards"]][0] == ids[0]


def test_rf_replay_seeded_battles_row_not_500():
    """qa120b-battles-100 seeded RF rows (seed_battles.py) have picks without 'chapter' and placeholder card ids."""
    with httpx.Client(timeout=30) as c:
        h = {"X-Guest-Id": "qa120b-battles-100"}
        hist = c.get(f"{API}/rf/history", headers=h).json()
        rows = hist.get("sessions") or hist.get("rounds") or hist.get("items") or (hist if isinstance(hist, list) else [])
        sid = next((x.get("id") for x in rows if x.get("id")), "4bda74ca-7cd3-4295-8303-95d3d378a142")
        rp = c.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "request_id": "tscheck" + uuid.uuid4().hex[:12], "replay_of": sid})
        assert rp.status_code < 500, f"POST /rf/sessions replay_of={sid} -> {rp.status_code} {rp.text[:120]}"


def test_guest_trial_new_guest_starts_zero_and_signed_in_unlimited():
    with httpx.Client(timeout=30) as c:
        t = c.get(f"{API}/guest/trial", headers={"X-Guest-Id": _g("tr")}).json()
        assert t["used_s"] == 0 and t["over"] is False and t["limit_s"] == 600
        cfg = c.get(f"{API}/app/config").json()
        assert cfg["guest_trial_minutes"] == 10
        r = c.post(f"{API}/account/signin", json={"phone": "6000000101", "pin": "1357"})
        tok = (r.json() or {}).get("token") if r.status_code == 200 else None
        if tok:
            s = c.get(f"{API}/guest/trial", headers={"Authorization": f"Bearer {tok}"}).json()
            assert s.get("signed_in") is True and not s.get("over")
