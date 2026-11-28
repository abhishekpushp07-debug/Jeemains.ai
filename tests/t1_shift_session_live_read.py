"""T1: one real signed-in read of GET /api/shift/session with TEST account A (state in /tmp/mf_live.json).
Gets an rf access grant through the app's server, reads, then revokes. Writes nothing on the website."""
import json
import requests

LOCAL = "http://localhost:8001/api"
sid = json.load(open("/tmp/mf_live.json"))["sid"]
r = requests.post(f"{LOCAL}/rf/access", headers={"X-JL-Sid": sid}, json={}, timeout=60)
print("access:", r.status_code, list(r.json()) if r.headers.get("content-type", "").startswith("application/json") else r.text[:200])
token = r.json().get("token") or r.json().get("access_token") or (r.json().get("data") or {}).get("token")
assert token, r.text[:300]
auth = {"Authorization": f"Bearer {token}"}
try:
    s = requests.get(f"{LOCAL}/shift/session", headers=auth, timeout=60)
    b = s.json()
    print("session:", s.status_code, "cache-control:", s.headers.get("cache-control"))
    print({k: b[k] for k in ("id", "name", "chip", "line", "ribbon", "ready", "pills", "mine_ok", "rank_chip", "expected_rank", "notice")})
    print("days:", [(d["day"], d["label"], d["weekday"], [(x["id"], x["state"], x["label"], x["paper"], x["mine"], x["matched"]) for x in d["shifts"]]) for d in b["days"]][:2])
    assert s.status_code == 200 and b["mine_ok"] is False and len(b["days"]) == 6
    assert "no-store" in s.headers.get("cache-control", "")
    s2 = requests.get(f"{LOCAL}/shift/session?id=2027-apr", headers=auth, timeout=60)
    print("?id=2027-apr:", s2.status_code, s2.json().get("id"))
    s3 = requests.get(f"{LOCAL}/shift/session?id=BAD", headers=auth, timeout=60)
    print("?id=BAD:", s3.status_code)
    print("LIVE READ OK")
finally:
    v = requests.post(f"{LOCAL}/rf/access/revoke", headers=auth, json={}, timeout=60)
    print("revoke:", v.status_code)
    after = requests.get(f"{LOCAL}/shift/session", headers=auth, timeout=60)
    print("after revoke:", after.status_code)
