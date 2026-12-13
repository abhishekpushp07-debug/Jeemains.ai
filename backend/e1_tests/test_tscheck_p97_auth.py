"""Phase 97 independent checks: auth unchanged, PIN lock, owner limit + audit, health, CORS, cookies, public caching.
Uses only fresh TEST phones / a made-up staff email; never locks real or fixture accounts."""
import hashlib, random, re, httpx, pytest
from pymongo import MongoClient
B = "http://localhost:8001"
EMAILS = {"preview-owner@neetlive.ai"}


def fresh_phone():
    return "60097" + str(random.randint(10000, 99999))


def signup(c, phone, pin="4821"):
    return c.post("/api/auth/phone/signup", json={"phone": phone, "pin": pin, "confirm_pin": pin})


def test_signup_and_signin_cookie_flags():
    c = httpx.Client(base_url=B, timeout=15)
    p = fresh_phone()
    r = signup(c, p)
    assert r.status_code == 200, r.text[:200]
    r = httpx.post(B + "/api/auth/phone", json={"phone": p, "pin": "4821"})
    assert r.status_code == 200, r.text[:200]
    sc = [v for k, v in r.headers.multi_items() if k.lower() == "set-cookie"]
    acc = [v for v in sc if v.startswith("access_token=")]
    assert acc, sc
    low = acc[0].lower()
    assert "httponly" in low and "secure" in low and "samesite" in low, acc[0]
    me = httpx.get(B + "/api/auth/me", headers={"Cookie": "; ".join(f"{k}={v}" for k, v in r.cookies.items())})
    assert me.status_code == 200
    assert "no-store" in me.headers.get("cache-control", ""), me.headers.get("cache-control")


def test_pin_lock_after_10_wrong_then_correct_waits():
    c = httpx.Client(base_url=B, timeout=15)
    p = fresh_phone()
    assert signup(c, p).status_code == 200
    codes = []
    last = None
    for _ in range(10):
        last = httpx.post(B + "/api/auth/phone", json={"phone": p, "pin": "0000"})
        codes.append(last.status_code)
    assert all(x in (401, 429) for x in codes), codes
    r = httpx.post(B + "/api/auth/phone", json={"phone": p, "pin": "0000"})
    assert r.status_code == 429, (codes, r.text[:200])
    assert "15" in r.text, r.text[:200]
    ok = httpx.post(B + "/api/auth/phone", json={"phone": p, "pin": "4821"})
    assert ok.status_code == 429, ok.text[:200]


def test_owner_wrong_password_limit_and_audit_has_no_plaintext():
    email = f"tscheck-p97-{random.randint(10**6, 10**7)}@example.com"
    pw = "tscheck-Secret-" + str(random.randint(10**6, 10**7))
    codes, last = [], None
    for _ in range(11):
        last = httpx.post(B + "/api/auth/login", json={"email": email, "password": pw})
        codes.append(last.status_code)
    assert codes[0] == 401 and "koshish baaki" in httpx.post(B + "/api/auth/login", json={"email": email + "x", "password": pw}).text
    assert codes[-1] == 429 and "minute" in last.text, (codes, last.text[:200])
    db = MongoClient("mongodb://localhost:27017")["test_database"]
    who = "email:" + hashlib.sha256(email.encode()).hexdigest()[:16]
    rows = list(db.tejas_audits.find({"actor": who}, {"_id": 0}))
    assert len(rows) >= 10, len(rows)
    blob = str(rows)
    assert pw not in blob and email not in blob, blob[:300]


def test_health_both_paths():
    for path in ("/api/health", "/health"):
        r = httpx.get(B + path)
        assert r.status_code == 200, (path, r.status_code)


def test_cors_evil_origin_refused():
    r = httpx.options(B + "/api/auth/phone", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"})
    assert r.headers.get("access-control-allow-origin") not in ("https://evil.example", "*"), dict(r.headers)
    g = httpx.get(B + "/api/health", headers={"Origin": "https://evil.example"})
    assert g.headers.get("access-control-allow-origin") not in ("https://evil.example", "*")


PUBLIC = ["/api/public/pyq", "/api/series/all-india-jee/days", "/api/guides", "/api/pages/guides"]
CLOCK = re.compile(r'"(request_id|now|server_now|server_time|generated_at|as_of|today|ts)"\s*:\s*("[^"]*"|[0-9.]+)')


@pytest.mark.parametrize("path", PUBLIC)
def test_public_identical_signed_in_out(path):
    c = httpx.Client(base_url=B, timeout=15)
    p = fresh_phone()
    assert signup(c, p).status_code == 200
    out = httpx.get(B + path)
    inn = c.get(path)
    assert out.status_code == inn.status_code, (out.status_code, inn.status_code)
    if out.status_code != 200:
        pytest.skip(f"{path} -> {out.status_code}")
    assert CLOCK.sub("", out.text) == CLOCK.sub("", inn.text), path
    for r in (out, inn):
        assert "set-cookie" not in {k.lower() for k in r.headers.keys()}, path
        cc = r.headers.get("cache-control", "")
        assert "private" not in cc or "no-store" in cc, cc
    assert p not in inn.text and "phone" not in inn.text.lower(), path
