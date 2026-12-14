import os, random, httpx

B = "http://localhost:8001/api"


def _owner_env():
    env = {}
    for l in open("/app/backend/.env"):
        if "=" in l:
            k, v = l.strip().split("=", 1)
            env[k] = v.strip('"').strip("'")
    return env["ADMIN_EMAIL"], env["ADMIN_PASSWORD"]


def test_health():
    assert httpx.get(f"{B}/health").status_code == 200


def test_brand_owner_ok():
    e, p = _owner_env()
    c = httpx.Client(base_url=B, timeout=60)
    r = c.post("/auth/login", json={"email": e, "password": p})
    assert r.status_code == 200, r.text[:200]
    ck = {k: v for k, v in r.cookies.items()}
    c = httpx.Client(base_url=B, timeout=60, cookies=ck)
    r = c.get("/admin/brand")
    assert r.status_code == 200, r.text[:200]
    r = c.get("/admin/brand/sheet.pdf")
    assert r.status_code == 200 and r.content[:4] == b"%PDF"


def test_brand_signed_out_refused():
    assert httpx.get(f"{B}/admin/brand").status_code in (401, 403)


def test_brand_student_refused():
    c = httpx.Client(base_url=B, timeout=30)
    ph = "60000%05d" % random.randint(10000, 99999)
    r = c.post("/auth/phone/signup", json={"phone": ph, "pin": "4821", "confirm_pin": "4821"})
    assert r.status_code in (200, 201), r.text[:200]
    c = httpx.Client(base_url=B, timeout=30, cookies=dict(r.cookies.items()))
    assert c.get("/admin/brand").status_code in (401, 403)
    assert c.get("/admin/brand/sheet.pdf").status_code in (401, 403)
