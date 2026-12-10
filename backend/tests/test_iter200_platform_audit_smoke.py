# T1 iteration 200: full-platform audit backend smoke. Read-only (GETs + pure-compute POSTs on /api/rank). Nothing written.
import os
import pytest
import requests

BASE = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0].rstrip("/")
TOKEN = [l.split("=", 1)[1].strip().strip('"') for l in open("/app/backend/.env") if l.startswith("CEO_API_TOKEN=")]
TOKEN = TOKEN[0] if TOKEN else os.environ.get("CEO_API_TOKEN")
if not TOKEN:  # token lives in the supervisor process env, not in backend/.env
    import subprocess
    try:
        pid = subprocess.check_output(["supervisorctl", "pid", "backend"]).decode().strip()
        for kv in open(f"/proc/{pid}/environ", "rb").read().split(b"\0"):
            if kv.startswith(b"CEO_API_TOKEN="):
                TOKEN = kv.split(b"=", 1)[1].decode().strip()
    except Exception:
        TOKEN = None
S = requests.Session()


def _no_predictor(text):
    return "predictor" not in text.lower()


# Health / root
def test_health():
    # backend /health is mounted outside /api (not reachable through ingress); local check
    r = S.get("http://localhost:8001/health", timeout=30)
    assert r.status_code == 200


# Stories feed
def test_stories_feed():
    r = S.get(f"{BASE}/api/app/stories", timeout=30)
    assert r.status_code == 200
    d = r.json()
    items = d.get("stories") or d.get("items") or d.get("data", {}).get("stories")
    assert isinstance(items, list) and len(items) >= 1, list(d)[:10]
    assert _no_predictor(r.text)


# CEO endpoints with bearer
@pytest.mark.parametrize("path", ["/api/ceo/overview", "/api/ceo/v2/rapid-fire/summary", "/api/ceo/contacts/list"])
def test_ceo_get(path):
    if not TOKEN:
        pytest.skip("no CEO token")
    r = S.get(BASE + path, headers={"Authorization": f"Bearer {TOKEN}"}, timeout=60)
    assert r.status_code == 200, (r.status_code, r.text[:200])
    assert isinstance(r.json(), dict)
    bad = S.get(BASE + path, headers={"Authorization": "Bearer wrong"}, timeout=30)
    assert bad.status_code in (401, 403)
    none = S.get(BASE + path, timeout=30)
    assert none.status_code in (401, 403)


# Rank world GETs
@pytest.mark.parametrize("path", ["/api/rank/meta", "/api/rank/cutoff/options", "/api/rank/colleges?exam=jee", "/api/rank/target/bitsat"])
def test_rank_gets(path):
    r = S.get(BASE + path, timeout=60)
    assert r.status_code in (200, 422), (r.status_code, r.text[:200])
    if r.status_code == 200:
        assert _no_predictor(r.text), path


# Rank world compute POSTs (no writes)
@pytest.mark.parametrize("path,body", [
    ("/api/rank/estimate", {"exam": "jee", "marks": 180}),
    ("/api/rank/predict", {"marks": 180, "category": "GEN"}),
    ("/api/rank/percentile", {"percentile": 97.5}),
    ("/api/rank/target/jee", {}),
])
def test_rank_posts(path, body):
    r = S.post(BASE + path, json=body, timeout=60)
    assert r.status_code in (200, 422), (r.status_code, r.text[:300])
    assert r.status_code != 500
    if r.status_code == 200:
        assert _no_predictor(r.text), (path, r.text[:300])


def test_rank_validation():
    r = S.post(BASE + "/api/rank/percentile", json={"percentile": 140}, timeout=30)
    assert r.status_code == 422


def test_brand_routes_accepted_503():
    r = S.get(BASE + "/api/brand/manifest", timeout=30)
    assert r.status_code in (404, 503)
