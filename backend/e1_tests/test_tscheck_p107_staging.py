"""Phase 107: staging TEST accounts, App connection API auth, batch save reachability (read-only on seeded rows except the
partway attempt's own answer save on a fresh disposable student)."""
import httpx, uuid
from conftest import B
from test_tscheck_p93_pack import fresh, SET


def login(phone, pin):
    c = httpx.Client(base_url=B, timeout=20)
    r = c.post("/api/auth/phone", json={"phone": phone, "pin": pin})
    assert r.status_code == 200, r.text[:200]
    c.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
    return c


def items(c):
    r = c.get("/api/attempts?limit=50"); assert r.status_code == 200
    return r.json()["data"]["items"]


def me(c):
    d = c.get("/api/auth/me").json(); return d.get("data", d)


def test_staging_accounts():
    a = login("9000107001", "1071"); assert items(a) == []
    m = me(a); assert m["exam"] == "NEET UG" and "class_level" in m
    b = login("9000107002", "1072"); assert any(i.get("status") in ("in_progress", "active") for i in items(b)), [i.get("status") for i in items(b)]
    c = login("9000054055", "5455"); assert any(i.get("status") == "completed" for i in items(c))


def test_app_keys_auth(owner):
    assert httpx.get(B + "/api/admin/app-keys").status_code == 401
    s = login("9000107001", "1071")
    assert s.get("/api/admin/app-keys").status_code == 403
    r = owner.get("/api/admin/app-keys"); assert r.status_code == 200, r.text[:200]


def test_batch_save_reachable(owner):
    c = fresh(owner)
    r = c.post(f"/api/sets/{SET}/start", json={"start_key": "tscheck-p107-" + uuid.uuid4().hex[:8], "device_checked": True})
    assert r.status_code == 200, r.text[:200]
    d = r.json()["data"]; aid = d.get("attempt_id") or d.get("id") or d["attempt"]["id"]; q = d["questions"][0]["id"]
    body = {"batch_id": "tscheck-" + uuid.uuid4().hex[:10], "answers": [{"question_id": q, "value": "A", "revision": 1, "request_id": "tscheck-" + uuid.uuid4().hex[:8]}]}
    rb = c.post(f"/api/attempts/{aid}/answers/batch", json=body, headers={"X-NL-Batch": "1"})
    assert rb.status_code == 200, rb.text[:200]
    rn = c.post(f"/api/attempts/{aid}/answers/batch", json=body)   # without the header (as the openapi/app would call)
    print("batch without X-NL-Batch:", rn.status_code)
