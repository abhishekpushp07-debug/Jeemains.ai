import httpx, uuid, time
from conftest import B
from test_tscheck_p93_pack import fresh, SET


def submitted(owner, n=20):
    c = fresh(owner)
    r = c.post(f"/api/sets/{SET}/start", json={"start_key": "tscheck-p95-" + uuid.uuid4().hex[:10], "device_checked": True})
    assert r.status_code == 200, r.text[:200]
    d = r.json()["data"]; aid = d["id"]
    if d.get("status") != "active":
        c.post(f"/api/attempts/{aid}/begin", json={})
    for i, q in enumerate(d["questions"][:n]):
        p = c.put(f"/api/attempts/{aid}/answers/{q['id']}", json={"value": "ABCD"[i % 4], "revision": 1, "request_id": "tscheck-" + uuid.uuid4().hex})
        assert p.status_code == 200, p.text[:200]
    return c, aid


def full(c, aid, **kw):
    for _ in range(40):
        r = c.get(f"/api/attempts/{aid}/results", **kw)
        if r.status_code == 200:
            return r
        time.sleep(1)
    assert False, r.text[:200]


def test_submit_twice_same_receipt_one_grade(owner):
    c, aid = submitted(owner)
    s1 = c.post(f"/api/attempts/{aid}/submit", json={"manual": True})
    s2 = c.post(f"/api/attempts/{aid}/submit", json={"manual": True})
    assert s1.status_code in (200, 202) and s2.status_code in (200, 202), (s1.text[:200], s2.text[:200])
    j1, j2 = s1.json().get("data", s1.json()), s2.json().get("data", s2.json())
    assert j1["receipt"] == j2["receipt"] and j1["id"] == j2["id"] == aid
    res = full(c, aid).json()["data"]
    assert res["status"] == "completed"
    vers = [v for v in res.get("grade_versions") or []]
    assert len([v for v in vers if v.get("id") == "original" or v.get("key_version") in (None, 0)]) <= 1, vers


def test_summary_first_small_and_equal(owner):
    c, aid = submitted(owner, 30)
    c.post(f"/api/attempts/{aid}/submit", json={"manual": True})
    f = full(c, aid)
    s = c.get(f"/api/attempts/{aid}/results", params={"view": "summary"}, headers={"X-NL-Result": "1"})
    assert s.status_code == 200, s.text[:200]
    print(f"summary={len(s.content)}B full={len(f.content)}B")
    assert len(s.content) <= 60_000
    sj, fj = s.json()["data"], f.json()["data"]
    assert sj.get("view") == "summary" and sj["receipt"] == fj["receipt"]
    assert sj["summary"] == fj["summary"], (sj["summary"], fj["summary"])
    # no opt-in header: view=summary ignored -> full shape
    n = c.get(f"/api/attempts/{aid}/results", params={"view": "summary"})
    assert n.status_code == 200 and "view" not in n.json()["data"] and set(n.json()["data"]) == set(fj)


def test_pdf_limit_calm_copy(owner):
    c, aid = submitted(owner, 5)
    c.post(f"/api/attempts/{aid}/submit", json={"manual": True})
    full(c, aid)
    codes = []
    for _ in range(6):
        r = c.get(f"/api/attempts/{aid}/analysis/report.pdf", timeout=60)
        codes.append(r.status_code)
        if r.status_code == 202:
            time.sleep(2)
    print(codes)
    assert codes[-1] == 429, codes
    assert "PDF ban raha hai" in r.text and r.headers.get("retry-after"), r.text[:200]
    assert all(x in (200, 202) for x in codes[:5]), codes
