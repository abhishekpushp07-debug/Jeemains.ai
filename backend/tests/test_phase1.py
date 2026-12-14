"""Phase 1 server tests. Read-only against Mongo: nothing is ever deleted or dropped (Diamond rule 3)."""
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from server import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["app"] == "Wit Cards"


def test_openapi(client):
    r = client.get("/api/openapi.json")
    assert r.status_code == 200
    paths = r.json()["paths"]
    assert "/api/health" in paths and "/api/app/home" in paths


def test_home_has_four_soon_stories(client):
    # Phase 2 superseded the four Phase 1 rings with one ring per subject and class (REQ-136/137); all still "soon"
    r = client.get("/api/app/home")
    assert r.status_code == 200
    by_exam = r.json()["stories"]["by_exam"]
    assert len(by_exam["JEE"]) == 6 and len(by_exam["NEET"]) == 8
    assert all(i["state"] == "soon" for v in by_exam.values() for i in v)
    assert "_id" not in r.text


def test_every_route_is_under_api(client):
    paths = list(client.get("/api/openapi.json").json()["paths"]) + [getattr(r, "path", "/api") for r in app.routes]
    for path in paths:
        assert (path or "/api").startswith("/api"), path


def test_server_has_no_outbound_old_app_config():
    env = (Path(__file__).resolve().parent.parent / ".env").read_text().lower()
    assert ("jee" + "live") not in env
    assert all(("jee" + "live") not in v.lower() for v in os.environ.values())
