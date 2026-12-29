# Phase 133b T1: live (public URL) checks of bootstrap, cache policy and perf beacon
import os, json, time, uuid, requests, pytest
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/')
H = {"Accept-Encoding": "identity"}


# bootstrap = home + config + catalog
def test_bootstrap_equal_parts():
    b = requests.get(f"{BASE}/api/app/bootstrap", headers=H, timeout=30)
    assert b.status_code == 200
    d = b.json()
    assert set(d) >= {"home", "config", "catalog"}
    for k, p in (("home", "/api/app/home"), ("config", "/api/app/config"), ("catalog", "/api/match/v1/catalog")):
        assert d[k] == requests.get(BASE + p, headers=H, timeout=30).json(), k
    # NOTE: the preview ingress rewrites Cache-Control to no-store; origin value is checked in test_phase133b.py
    et = b.headers.get("etag")
    assert et
    r = requests.get(f"{BASE}/api/app/bootstrap", headers={**H, "If-None-Match": et}, timeout=30)  # et is W/"..." via edge
    assert r.status_code == 304 and r.content == b""


# public GETs
@pytest.mark.parametrize("p", ["/api/stories/rings?exam=JEE", "/api/rf/catalog?exam=JEE"])
def test_public_policy(p):
    r = requests.get(BASE + p, headers=H, timeout=30)
    assert r.status_code == 200
    et = r.headers["etag"]
    r2 = requests.get(BASE + p, headers={**H, "If-None-Match": et}, timeout=30)
    assert r2.status_code == 304 and r2.content == b""


# personal GET
def test_personal_policy():
    r = requests.get(f"{BASE}/api/rf/profile", headers={**H, "X-Guest-Id": "TEST_" + uuid.uuid4().hex[:12]}, timeout=30)
    print(r.status_code, r.headers.get("cache-control"))
    if r.status_code == 200:
        assert "etag" not in {k.lower() for k in r.headers}


def test_error_untouched():
    r = requests.get(f"{BASE}/api/rf/definitely-not-a-route-xyz", headers=H, timeout=30)
    assert r.status_code == 404
    assert "s-maxage" not in r.headers.get("cache-control", "")


def test_owner_sessions():
    assert requests.get(f"{BASE}/api/perf/v1/owner/sessions", timeout=30).status_code == 404
    tok = os.environ.get("OWNER_ADMIN_TOKEN")
    if not tok:
        pytest.skip("no token")
    r = requests.get(f"{BASE}/api/perf/v1/owner/sessions", headers={"X-Owner-Token": tok}, timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert "screens" in d, list(d)
    print("screens sample", json.dumps(d["screens"])[:400])
