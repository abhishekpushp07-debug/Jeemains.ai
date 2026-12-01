# Iteration 182: owner Score 200 page (Wing Fire note renderer) + test-pass proxy door (GET only, read-only).
import os
import requests

BASE_URL = None
for line in open("/app/frontend/.env"):
    if line.startswith("EXPO_PUBLIC_BACKEND_URL="):
        BASE_URL = line.split("=", 1)[1].strip().strip('"').rstrip("/")


def test_owner_score200_page_renders_notes():
    r = requests.get(f"{BASE_URL}/api/owner/score200", timeout=20)
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    assert '"s200-note-"+t.track+"-"+i' in r.text and "Note: " in r.text


def test_owner_score200_data_needs_owner():
    r = requests.get(f"{BASE_URL}/api/owner/score200/data", timeout=20)
    assert r.status_code == 401


def test_testpass_proxy_needs_session():
    r = requests.get(f"{BASE_URL}/api/jl/test-pass/aits", timeout=20)
    assert r.status_code in (401, 404, 422)
