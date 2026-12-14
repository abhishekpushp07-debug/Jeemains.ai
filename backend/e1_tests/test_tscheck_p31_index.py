import gzip, httpx
from p31_helpers import API
def test_index():
    r = httpx.get(f"{API}/colleges/index", timeout=30)
    assert r.status_code == 200
    rows = r.json(); rows = rows if isinstance(rows, list) else rows.get("colleges", rows)
    assert len(rows) == 379 and len({c["id"] for c in rows}) == 379
    for c in rows: assert c["type"] and c["state"] and c["exams"]
    gk = [c for c in rows if "gkciet" in c["id"]]
    assert len(gk) == 1 and set(gk[0]["exams"]) == {"jee", "wb"}
    assert "max-age=300" in r.headers.get("cache-control", "")
    assert len(gzip.compress(r.content)) < 80_000
    r2 = httpx.get(f"{API}/colleges/index", headers={"If-None-Match": r.headers["etag"]}, timeout=30)
    assert r2.status_code == 304
