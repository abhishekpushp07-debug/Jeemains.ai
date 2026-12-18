import httpx
from conftest import B, start_and_submit

def _me(c):
    d = c.get("/api/auth/me").json()["data"]
    return d.get("user", d)

def test_class_level_persists():
    c = httpx.Client(base_url=B, timeout=10)
    r = c.post("/api/auth/phone", json={"phone": "9000107001", "pin": "1071"})
    assert r.status_code == 200
    c.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
    prev = _me(c).get("class_level")
    try:
        p = c.put("/api/profile/class-level", json={"class_level": 11})
        assert p.status_code == 200, p.text[:200]
        assert str(_me(c).get("class_level")) == "11"
    finally:
        c.put("/api/profile/class-level", json={"class_level": prev})
    assert _me(c).get("class_level") == prev

def test_results_carry_app_chapter(runner):
    aid, qs, res = start_and_submit(runner, "TEST_NEET_FIXTURE_MOCK_1", {1: "A", 2: "B"})
    found = []
    def walk(o):
        if isinstance(o, dict):
            if "app_chapter" in o: found.append(o)
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(res)
    assert found, str(res)[:300]
    bad=[{k:d.get(k) for k in ("number","chapter","app_chapter","app_chapters")} for d in found if not isinstance(d.get("app_chapters"), list)]; assert not bad, str(bad[:3])
    pass
