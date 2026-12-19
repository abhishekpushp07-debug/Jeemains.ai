"""Phase 113 preview (0 Rapid Fire keys): state, no-key connect/exchange/check, bad links, admin key gating. Creates no key."""
import base64, hashlib, secrets
import httpx
B = "http://localhost:8001"
RET = "https://jeelive-mobile.emergent.host/api/arena/neetlive-signin"
STATE = "state-tscheck-" + secrets.token_hex(6)
CH = base64.urlsafe_b64encode(hashlib.sha256(b"tscheck-verifier-" + secrets.token_bytes(16)).digest()).rstrip(b"=").decode()


def _connect(c, **over):
    p = {"return_to": RET, "state": STATE, "challenge": CH}; p.update(over)
    return c.get("/api/rapid-fire/connect", params=p, follow_redirects=False)


def test_state():
    r = httpx.get(B + "/api/rapid-fire/state")
    assert r.status_code == 200 and r.json()["data"]["ok"] is True


def test_no_key_connect_guest(student):
    r = _connect(student)
    assert r.status_code == 302, r.text[:200]
    loc = r.headers["location"]
    assert loc.startswith(RET + "?") and "guest=1" in loc and f"state={STATE}" in loc and "code=" not in loc


def test_no_key_exchange_check_503():
    for path, body in (("/api/rapid-fire/exchange", {"code": "x" * 43, "verifier": "y" * 43, "return_to": RET}),
                       ("/api/rapid-fire/check", {"links": ["z" * 43]})):
        r = httpx.post(B + path, json=body)
        assert r.status_code == 503, (path, r.status_code, r.text[:200])
        assert "Rapid Fire is not available right now." in r.text and '"error"' in r.text


def test_bad_links_400():
    c = httpx.Client(base_url=B)
    assert _connect(c, return_to="https://evil.example/api/arena/neetlive-signin").status_code == 400
    assert _connect(c, state="!").status_code == 400
    assert _connect(c, challenge="short").status_code == 400


def test_signed_out_guest():
    r = _connect(httpx.Client(base_url=B))
    assert r.status_code == 302 and "guest=1" in r.headers["location"]


def test_admin_keys_gating(student, owner):
    assert httpx.get(B + "/api/admin/rapid-fire-keys").status_code == 401
    assert student.get("/api/admin/rapid-fire-keys").status_code == 403
    r = owner.get("/api/admin/rapid-fire-keys")
    assert r.status_code == 200, r.text[:200]
