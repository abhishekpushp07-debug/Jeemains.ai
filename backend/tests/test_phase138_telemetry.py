# Phase 137/138: client crash telemetry accepts fatal + route; owner endpoint hidden without token
import os
import uuid

import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')


def test_client_error_fatal_with_route_accepted():
    r = requests.post(f"{BASE_URL}/api/telemetry/client-error", json={
        "message": "TEST_ fatal worklet crash", "fatal": True, "route": "/match",
        "platform": "android", "session": f"TEST_{uuid.uuid4().hex[:8]}"}, timeout=15)
    assert 200 <= r.status_code < 300, r.text


def test_owner_client_errors_hidden_without_token():
    r = requests.get(f"{BASE_URL}/api/perf/v1/owner/client-errors", timeout=15)
    assert r.status_code == 404
