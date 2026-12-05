"""Pocket 5 (plan.md, Phase 1): the screenshots page answers only on the owner's preview; the server students use says 404.
Nothing is read from or written to the database."""
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import preview_shots  # noqa: E402
import workspace  # noqa: E402


def client(own: bool, monkeypatch):
    monkeypatch.setattr(workspace, "own", lambda url=None: own)
    app = FastAPI()
    app.include_router(preview_shots.make_router(), prefix="/api")
    return TestClient(app)


def test_the_students_server_says_404(monkeypatch):
    c = client(False, monkeypatch)
    name = preview_shots._shots()[0][0]
    assert c.get("/api/preview/shots").status_code == 404
    assert c.get(f"/api/preview/shots/{name}").status_code == 404


def test_the_preview_shows_every_picture(monkeypatch):
    c = client(True, monkeypatch)
    r = c.get("/api/preview/shots")
    names = [n for n, _ in preview_shots._shots()]
    assert r.status_code == 200 and r.headers["cache-control"] == "no-store" and len(names) >= 20
    assert all(f'/api/preview/shots/{n}"' in r.text for n in names)
    one = c.get(f"/api/preview/shots/{names[0]}")
    assert one.status_code == 200 and one.content == (preview_shots.DIR / names[0]).read_bytes()


def test_only_a_listed_picture_is_read(monkeypatch):
    c = client(True, monkeypatch)
    for bad in ("server.py", "..%2Fbackend%2Fserver.py", "x.svg", "nope.jpeg", "%2E%2E%2Fmemory%2Ftest_credentials.md"):
        assert c.get(f"/api/preview/shots/{bad}").status_code == 404


def test_the_words_are_escaped():
    assert "&lt;b&gt;" in preview_shots._page([("a.png", "<b>")]) and "<b>" not in preview_shots._page([("a.png", "<b>")]).split("<body>")[1]
