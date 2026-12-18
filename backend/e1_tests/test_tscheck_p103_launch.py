import json, httpx, pytest
from launch_state import launched, flag_on  # Phase 111

API = "http://localhost:8001/api"
PREVIEW = "https://neet-live-ai--0nm0jzod.preview.emergentagent.com"
SNAP = "/app/memory/neetlive/openapi_snapshot.json"


def admin_paths():
    d = json.load(open(SNAP))
    return [p for p, v in d["paths"].items() if p.startswith("/api/admin") and "{" not in p and "get" in v][:20]


def login_student(c):
    r = c.post(f"{API}/auth/phone", json={"phone": "6000000933", "pin": "4821"})
    assert r.status_code == 200, r.text[:200]
    c.headers["Cookie"] = "access_token=" + r.cookies["access_token"]


def test_owner_doors():
    paths = admin_paths()
    with httpx.Client(timeout=30) as anon:
        for p in paths:
            assert anon.get(API[:-4] + p).status_code == 401, p
    with httpx.Client(timeout=30) as s:
        login_student(s)
        for p in paths:
            assert s.get(API[:-4] + p).status_code == 403, p
    with httpx.Client(timeout=30) as o:
        r = o.post(f"{API}/auth/login", json={"email": "preview-owner@neetlive.ai", "password": "Nl-Z39OpybLpMPfGHFyyN33jAm2"})
        assert r.status_code == 200
        o.headers["Cookie"] = "access_token=" + r.cookies["access_token"]
        assert o.get(f"{API}/admin/overview").status_code == 200


def test_same_origin_write_rule():
    body = {"phone": "6000000933", "pin": "4821"}
    with httpx.Client(timeout=30) as c:
        r = c.post(f"{PREVIEW}/api/auth/phone", json=body, headers={"Origin": PREVIEW})
        assert r.status_code == 200, r.text[:200]
    with httpx.Client(timeout=30) as c:
        r = c.post(f"{PREVIEW}/api/auth/phone", json=body, headers={"Origin": "https://evil.example"})
        assert r.status_code in (400, 401, 403), (r.status_code, r.text[:200])


def test_switch_defaults_api():
    r = httpx.get(f"{API}/feed/v1")
    assert r.status_code == 503 and r.json().get("off") is True
    d = httpx.get(f"{API}/witcircle/status").json()["data"]
    assert (d["rank"] is False or bool(__import__("os").environ.get("WITCIRCLE_APP_API"))) and d["rapid_fire"] is flag_on("witcircle_rapid_fire")   # Phase 109 / 111: Rank may be On with the real Rank API
