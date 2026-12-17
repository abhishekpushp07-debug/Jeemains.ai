import httpx

B = "http://localhost:8001/api"


def test_feed_unsigned_off():
    r = httpx.get(f"{B}/feed/v1")
    assert r.status_code == 503 and r.json().get("off") is True


def test_witcard_admin_gate():
    assert httpx.get(f"{B}/admin/witcard-feed").status_code == 401
    with httpx.Client() as c:
        r = c.post(f"{B}/auth/phone", json={"phone": "6000000933", "pin": "4821"})
        assert r.status_code == 200
        assert httpx.get(f"{B}/admin/witcard-feed", cookies={"access_token": r.cookies["access_token"]}).status_code == 403
    with httpx.Client() as c:
        r = c.post(f"{B}/auth/login", json={"email": "preview-owner@neetlive.ai", "password": "Nl-Z39OpybLpMPfGHFyyN33jAm2"})
        assert r.status_code == 200
        r = httpx.get(f"{B}/admin/witcard-feed", cookies={"access_token": r.cookies["access_token"]})
        assert r.status_code == 200
