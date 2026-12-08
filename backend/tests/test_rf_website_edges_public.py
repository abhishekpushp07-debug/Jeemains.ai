# Website silent login (rf_website.py) edge cases, through the PUBLIC preview URL. Writes nothing but the app's own
# 10-minute bounce handoffs (TTL); deletes nothing. The website (jeelive.ai) is never called by these tests.
import os
import re
import secrets
import subprocess
from urllib.parse import parse_qs, urlsplit

import pytest
import requests
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
BASE = os.environ.get("EXPO_PUBLIC_BACKEND_URL").rstrip("/")
HOST = urlsplit(BASE).netloc
LIVE_HOST = "jeelive-mobile.emergent.host"


def _server_key():
    """APP_SERVER_KEY from the running backend's environment (never printed)."""
    try:
        pid = subprocess.check_output(["pgrep", "-f", "uvicorn server:app"]).split()[0].decode()
        env = open(f"/proc/{pid}/environ", "rb").read().split(b"\0")
        for item in env:
            if item.startswith(b"APP_SERVER_KEY="):
                return item.split(b"=", 1)[1].decode()
    except Exception:
        return None
    return None


def s(test_cookie=False):
    sess = requests.Session()
    if test_cookie:
        sess.cookies.set("jl_rf_bounce_test", "1", domain=HOST, path="/")
    return sess


def set_cookies(resp):
    return [v for k, v in resp.raw.headers.items() if k.lower() == "set-cookie"]


def cookie_line(resp, name):
    return next((c for c in set_cookies(resp) if c.startswith(name + "=")), "")


# --- connect: no bounce on the preview for a real person -------------------------------------------------------
def test_connect_without_test_cookie_goes_straight_back_with_back_cookie():
    r = s().get(f"{BASE}/api/arena/website-connect", allow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"] == "/api/arena"
    assert r.headers.get("cache-control", "").startswith("no-store") and r.headers.get("referrer-policy") == "no-referrer"
    back = cookie_line(r, "jl_rf_back").lower()
    assert back.startswith("jl_rf_back=1") and "max-age=60" in back and "path=/api/arena" in back and "secure" in back
    assert "httponly" not in back
    assert not cookie_line(r, "jl_rf_state")


BAD_NEXT = ["//evil.com", "https://evil.com", "/\\evil.com", "/api/arena//evil.com", "/api/arena/../x", "/api/arenax",
            "javascript:alert(1)", "/api/arena/%0d%0aSet-Cookie:x=1", "/api/arena@evil.com", "%2F%2Fevil.com", "/api/arena/\\\\evil.com"]


@pytest.mark.parametrize("nxt", BAD_NEXT)
def test_connect_next_is_never_an_open_redirect(nxt):
    r = s().get(f"{BASE}/api/arena/website-connect", params={"next": nxt}, allow_redirects=False)
    assert r.status_code == 303
    loc = r.headers["location"]
    assert loc.startswith("/api/arena") and not loc.startswith("//") and "evil" not in loc.split("?")[0].replace("/api/arena", "", 1) or loc == "/api/arena", loc
    assert "\r" not in loc and "\n" not in loc


def test_connect_percent_encoded_dot_segments_stay_inside_arena():
    """Browsers treat %2e%2e as '..' (WHATWG URL): the Location must not climb out of /api/arena."""
    r = s().get(f"{BASE}/api/arena/website-connect", params={"next": "/api/arena/%2e%2e/%2e%2e/rf/web/status"}, allow_redirects=False)
    loc = r.headers["location"]
    assert "%2e" not in loc.lower(), f"Location {loc} resolves outside /api/arena in a browser"


def test_spoofed_forwarded_host_does_not_bounce():
    r = s().get(f"{BASE}/api/arena/website-connect", headers={"X-Forwarded-Host": LIVE_HOST}, allow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/api/arena", (r.status_code, r.headers.get("location", "")[:60])


# --- connect with the test pass: the bounce itself ------------------------------------------------------------
def test_bounce_with_test_cookie_carries_state_pkce_and_httponly_state_cookie():
    r = s(True).get(f"{BASE}/api/arena/website-connect", params={"prompt": "evil", "next": "//evil.com"}, allow_redirects=False)
    assert r.status_code == 302
    u = urlsplit(r.headers["location"])
    assert (u.scheme, u.netloc, u.path) == ("https", "jeelive.ai", "/api/rapid-fire/connect")
    q = parse_qs(u.query)
    assert q["return_to"] == [f"https://{LIVE_HOST}/api/arena/website-signin"] and q["prompt"] == ["none"]
    assert re.fullmatch(r"[A-Za-z0-9_-]{43}", q["state"][0]) and re.fullmatch(r"[A-Za-z0-9_-]{43}", q["challenge"][0])
    st = cookie_line(r, "jl_rf_state").lower()
    assert "httponly" in st and "secure" in st and "path=/api/arena" in st and "max-age=600" in st and ("samesite=lax" in st or "samesite=none" in st)  # the preview ingress rewrites SameSite


def _handoff(next_path="/api/arena"):
    sess = s(True)
    r = sess.get(f"{BASE}/api/arena/website-connect", params={"next": next_path}, allow_redirects=False)
    assert r.status_code == 302
    return sess, parse_qs(urlsplit(r.headers["location"]).query)["state"][0]


# --- signin: state must match, used once ---------------------------------------------------------------------------
def test_signin_without_state_cookie_changes_nothing():
    _, state = _handoff()
    r = s().get(f"{BASE}/api/arena/website-signin", params={"state": state, "guest": "1"}, allow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/api/arena"
    assert not cookie_line(r, "jl_rf_web").startswith("jl_rf_web=") or "max-age=0" in cookie_line(r, "jl_rf_web").lower() or not cookie_line(r, "jl_rf_web")


def test_signin_forged_state_is_ignored():
    sess, state = _handoff("/api/arena/rapid")
    forged = secrets.token_urlsafe(32)
    r = sess.get(f"{BASE}/api/arena/website-signin", params={"state": forged, "code": secrets.token_urlsafe(32)}, allow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/api/arena"  # not the handoff's next
    assert not cookie_line(r, "jl_rf_web")


def test_signin_state_is_used_once_and_next_is_kept():
    sess, state = _handoff("/api/arena/rapid")
    r1 = sess.get(f"{BASE}/api/arena/website-signin", params={"state": state, "guest": "1"}, allow_redirects=False)
    assert r1.status_code == 303 and r1.headers["location"] == "/api/arena/rapid"
    assert "max-age=0" in cookie_line(r1, "jl_rf_state").lower() or 'expires=' in cookie_line(r1, "jl_rf_state").lower()
    # replay: put the state cookie back, the handoff is used already
    sess.cookies.set("jl_rf_state", state, domain=HOST, path="/api/arena")
    r2 = sess.get(f"{BASE}/api/arena/website-signin", params={"state": state, "code": secrets.token_urlsafe(32)}, allow_redirects=False)
    assert r2.status_code == 303 and r2.headers["location"] == "/api/arena" and not cookie_line(r2, "jl_rf_web")


def test_signin_forged_code_on_a_real_handoff_gives_no_session():
    sess, state = _handoff()
    r = sess.get(f"{BASE}/api/arena/website-signin", params={"state": state, "code": secrets.token_urlsafe(32)}, allow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/api/arena"
    assert not cookie_line(r, "jl_rf_web")
    assert sess.get(f"{BASE}/api/rf/web/session").status_code == 401


def test_next_pointing_at_connect_makes_a_second_bounce():
    """No-loop guarantee: a handoff whose next is website-connect would bounce again after coming back."""
    sess, state = _handoff("/api/arena/website-connect")
    r = sess.get(f"{BASE}/api/arena/website-signin", params={"state": state, "guest": "1"}, allow_redirects=False)
    assert "website-connect" not in r.headers["location"], f"signin returns to {r.headers['location']} -> a second bounce"


# --- session / status / signout --------------------------------------------------------------------------------------
@pytest.mark.parametrize("cookie", [None, "x", "A" * 43])
def test_session_without_a_real_cookie_is_no_link(cookie):
    sess = s()
    if cookie:
        sess.cookies.set("jl_rf_web", cookie, domain=HOST, path="/api")
    r = sess.get(f"{BASE}/api/rf/web/session")
    assert r.status_code == 401 and r.json()["code"] == "no_link" and r.headers.get("cache-control", "").startswith("no-store")
    st = sess.get(f"{BASE}/api/rf/web/status")
    assert st.status_code == 200 and st.json() == {"state": "no_link", "user_id": None}


def test_signout_without_session_is_ok_and_drops_cookie():
    r = s().post(f"{BASE}/api/rf/web/signout")
    assert r.status_code == 200 and r.json() == {"ok": True}
    assert "max-age=0" in cookie_line(r, "jl_rf_web").lower() or "expires=" in cookie_line(r, "jl_rf_web").lower()


# --- the website's sign-out notice --------------------------------------------------------------------------------
@pytest.mark.parametrize("hdr", [{}, {"X-JL-Relay": ""}, {"X-JL-Relay": "wrong-key-" + "x" * 30}])
def test_website_signout_refused_without_the_key(hdr):
    r = requests.post(f"{BASE}/api/rf/website-signout", json={"links_sha256": ["0" * 64], "reason": "logout"}, headers=hdr)
    assert r.status_code == 401 and "website" in r.json()["detail"]


def test_website_signout_get_not_allowed():
    assert requests.get(f"{BASE}/api/rf/website-signout").status_code in (404, 405)


def test_website_signout_with_key_validates_body():
    key = _server_key()
    if not key:
        pytest.skip("APP_SERVER_KEY not readable here")
    h = {"X-JL-Relay": key}
    assert requests.post(f"{BASE}/api/rf/website-signout", data="not json", headers={**h, "Content-Type": "application/json"}).status_code == 400
    assert requests.post(f"{BASE}/api/rf/website-signout", json={"links_sha256": "abc"}, headers=h).status_code == 400
    # an unknown random hash matches nothing (no document changes)
    r = requests.post(f"{BASE}/api/rf/website-signout", json={"links_sha256": [secrets.token_hex(32), "zz", 5], "reason": "TEST_$x"}, headers=h)
    assert r.status_code == 200 and r.json() == {"ok": True}
