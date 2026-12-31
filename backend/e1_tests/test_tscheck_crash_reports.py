# JRN-13706/13707: crash reports masked, no user id, rate-limited per device, owner-only list.
import time
import uuid

import httpx

API = "http://localhost:8001/api"
OWNER = "tAlqg3rcGudbPWMJsQgwCaHb"


def test_masked_and_owner_only():
    sfx = uuid.uuid4().hex[:8]
    sess = f"tscheck-crash-{sfx}"
    msg = f"tscheck-crash-{sfx} TypeError 9876543210 pin=4321 Bearer abcdefghijklmnop12345"
    r = httpx.post(f"{API}/telemetry/client-error", headers={"X-Guest-Id": "g:tscheck", "X-Forwarded-For": f"10.77.{int(sfx[:2],16)}.1"},
                   json={"message": msg, "stack": "at x (token=zzzzyyyyxxxx1111)", "kind": "error", "fatal": True,
                         "session": sess, "route": "/match/play"}, timeout=20)
    assert r.status_code == 200 and r.json()["ok"] is True, r.text
    time.sleep(1.5)
    assert httpx.get(f"{API}/perf/v1/owner/client-errors", timeout=20).status_code in (401, 403, 404)
    assert httpx.get(f"{API}/perf/v1/owner/client-errors", headers={"X-Owner-Token": "wrong"}, timeout=20).status_code in (401, 403, 404)
    ok = httpx.get(f"{API}/perf/v1/owner/client-errors", headers={"X-Owner-Token": OWNER}, timeout=20)
    assert ok.status_code == 200, ok.text
    rows = [c for c in ok.json()["crashes"] if f"tscheck-crash-{sfx}" in c["message"]]
    assert rows, "own report missing in owner list"
    c = rows[0]
    s = str(c)
    for bad in ("9876543210", "4321", "abcdefghijklmnop12345", "zzzzyyyyxxxx1111", "g:tscheck"):
        assert bad not in s, (bad, s)
    assert "uid" not in c and c["count"] >= 1
    lasts = [x["last"] for x in ok.json()["crashes"]]
    assert lasts == sorted(lasts, reverse=True)


def test_rate_limit_refused_without_500():
    sess = f"tscheck-crashrl-{uuid.uuid4().hex[:8]}"
    codes, oks = [], []
    for i in range(14):
        r = httpx.post(f"{API}/telemetry/client-error", headers={"X-Forwarded-For": "10.66.6.6"},
                       json={"message": f"tscheck-rl {i}", "session": sess}, timeout=20)
        codes.append(r.status_code)
        oks.append(r.status_code == 200 and r.json().get("ok") is True)
    assert 500 not in codes, codes
    assert oks.count(True) <= 10, (codes, oks)
    # record how refusal is signalled
    print("codes", codes, "oks", oks)
