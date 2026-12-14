import httpx
from p39a_helpers import API

def test_live_index_and_samples():
    j = httpx.get(f"{API}/colleges/index", timeout=30).json()
    ids = [c["id"] for c in j["colleges"]]
    assert len([i for i in ids if "tscheck" not in i]) == 379
    for cid in ("iit-bombay", "nit-trichy"):
        d = httpx.get(f"{API}/colleges/{cid}", timeout=30).json()
        assert d["sections"] and len(d["stories"]) == 12, cid
        assert {s["key"]: s for s in d["stories"]}["about"]["status"] == "published"

def test_dream_and_cutoffs_still_200():
    h = {"X-Guest-Id": "tscheck-p39a-guest"}
    r = httpx.get(f"{API}/colleges/dream/me", headers=h, timeout=30); assert r.status_code == 200, r.text
    r = httpx.get(f"{API}/rank/dream", headers=h, timeout=30); assert r.status_code == 200, r.text
    r = httpx.get(f"{API}/rank/cutoff/options", timeout=30); assert r.status_code == 200, r.text
    r = httpx.get(f"{API}/rank/colleges", timeout=30); assert r.status_code == 200, r.text
