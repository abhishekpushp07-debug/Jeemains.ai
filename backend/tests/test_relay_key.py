"""The app server's key for the website (jl_transport.relay_headers, Work List 1.4, 30 Nov 2026).

What must hold: with APP_SERVER_KEY set (24 characters or more) every call to the website carries X-JL-Relay and the
student's own verified address as X-JeeLive-Student-IP; without it (or too short) the headers are exactly as before.
The key never appears anywhere but that header. In-process only; nothing is sent anywhere."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import jl_transport  # noqa: E402

KEY = "k" * 40


def test_no_key_changes_nothing(monkeypatch):
    monkeypatch.delenv("APP_SERVER_KEY", raising=False)
    h = {"Accept": "application/json", "X-Forwarded-For": "203.0.113.9"}
    assert jl_transport.relay_headers(h) is h and jl_transport.relay_headers(None) is None
    monkeypatch.setenv("APP_SERVER_KEY", "short-key")
    assert jl_transport.relay_headers(h) is h, "shorter than 24 characters: the website would refuse it, so nothing is sent"


def test_the_key_and_the_students_address(monkeypatch):
    monkeypatch.setenv("APP_SERVER_KEY", f"  {KEY} ")
    h = {"Accept": "application/json", "X-Forwarded-For": "203.0.113.9"}
    out = jl_transport.relay_headers(h)
    assert out == {**h, "X-JL-Relay": KEY, "X-JeeLive-Student-IP": "203.0.113.9"} and "X-JL-Relay" not in h, "the caller's headers are not changed"
    assert jl_transport.relay_headers({"Accept": "application/json"}) == {"Accept": "application/json", "X-JL-Relay": KEY}, "a call with no student (a list read): the key only"
    assert jl_transport.relay_headers(None) == {"X-JL-Relay": KEY}


def test_every_website_call_goes_through_it(monkeypatch):
    import asyncio
    monkeypatch.setenv("APP_SERVER_KEY", KEY)
    seen = {}

    async def send(client, method, url, *, path, params, body, headers):
        seen.update(headers)
        return jl_transport.Upstream(200, {}, b"{}")
    monkeypatch.setattr(jl_transport, "_send", send)
    asyncio.run(jl_transport.canonical_request(None, "GET", "https://site/api/auth/me", path="auth/me", params=None, body=None,
                                               headers={"X-Forwarded-For": "198.51.100.4"}))
    assert seen["X-JL-Relay"] == KEY and seen["X-JeeLive-Student-IP"] == "198.51.100.4"
