import httpx, uuid, time, statistics
from conftest import B
from test_tscheck_p93_pack import fresh, SET

def begin(c):
    r = c.post(f"/api/sets/{SET}/start", json={"start_key": "tscheck-p94-" + uuid.uuid4().hex[:10], "device_checked": True})
    assert r.status_code == 200, r.text[:200]
    d = r.json()["data"]
    aid = d.get("attempt_id") or d.get("id") or d["attempt"]["id"]
    return aid, [q["id"] for q in d["questions"]]

def batch(c, aid, items, bid=None, hdr=True):
    body = {"batch_id": bid or "tscheck-" + uuid.uuid4().hex[:12],
            "answers": [{"question_id": q, "value": v, "revision": r, "request_id": "tscheck-" + uuid.uuid4().hex[:10]} for q, v, r in items]}
    return c.post(f"/api/attempts/{aid}/answers/batch", json=body, headers={"X-NL-Batch": "1"} if hdr else {}), body

def test_compat_no_header_404_and_put_keys(owner):
    c = fresh(owner); aid, qs = begin(c)
    r, _ = batch(c, aid, [(qs[0], "A", 1)], hdr=False)
    assert r.status_code == 404, r.text[:200]
    p = c.put(f"/api/attempts/{aid}/answers/{qs[0]}", json={"value": "A", "revision": 1, "request_id": "tscheck-" + uuid.uuid4().hex})
    assert p.status_code == 200, p.text[:200]
    j = p.json(); j = j.get("data", j)
    assert set(j) <= {"accepted", "server_now", "current_revision", "duplicate", "command_state", "deadline"}, list(j)
    assert {"accepted", "server_now", "current_revision"} <= set(j)

def test_batch_idempotent_ordering_and_audit(owner):
    c = fresh(owner); aid, qs = begin(c)
    r, body = batch(c, aid, [(qs[0], "A", 2), (qs[1], "B", 1), (qs[0], "C", 1)])
    assert r.status_code == 200, r.text[:300]
    r2 = c.post(f"/api/attempts/{aid}/answers/batch", json=body, headers={"X-NL-Batch": "1"})
    assert r2.status_code == 200 and (r2.json().get("data", r2.json())).get("duplicate") is True, r2.text[:300]
    r3, _ = batch(c, aid, [(qs[0], "D", 1)])  # older revision after newer
    assert r3.status_code == 200, r3.text[:300]
    dev = {qs[0]: {"value": "A", "revision": 2}, qs[1]: {"value": "B", "revision": 1}}
    a = owner.post(f"/api/owner/answer-audit/{aid}", json={"answers": dev})
    assert a.status_code == 200, a.text[:300]
    aj = a.json(); aj = aj.get("data", aj)
    assert aj["differences"] == 0, aj["rows"]
    assert c.post(f"/api/owner/answer-audit/{aid}", json={"answers": dev}).status_code in (401, 403)

def test_put_timing(owner):
    c = fresh(owner); aid, qs = begin(c)
    lat = []
    for i in range(220):
        q = qs[i % 180]
        t = time.perf_counter()
        p = c.put(f"/api/attempts/{aid}/answers/{q}", json={"value": "ABCD"[i % 4], "revision": i // 180 + 1, "request_id": "tscheck-" + uuid.uuid4().hex})
        lat.append((time.perf_counter() - t) * 1000)
        assert p.status_code == 200, (i, p.text[:200])
    lat.sort()
    print(f"PUT n={len(lat)} p50={statistics.median(lat):.1f}ms p95={lat[int(.95*len(lat))]:.1f}ms")
