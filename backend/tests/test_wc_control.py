# Witcircle part 8, the owner's control room page (wc_control.py): one page, served with its own script nonce, never
# cached, never framed, never indexed; it names every switch the server keeps (witcircle.DEFAULTS). No database is used.
import os
import re
import sys

from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # run from /app too (tests/regress_all.sh)
import wc_control  # noqa: E402
import witcircle as wc  # noqa: E402

app = FastAPI()
app.include_router(wc_control.make_router(), prefix="/api")
c = TestClient(app, base_url="https://testserver")


def test_page_and_its_guards():
    r = c.get("/api/owner/witcircle")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    csp = r.headers["content-security-policy"]
    nonce = re.search(r"'nonce-([^']+)'", csp).group(1)
    assert f'<script nonce="{nonce}">' in r.text and "__NONCE__" not in r.text
    assert "default-src 'none'" in csp and "frame-ancestors 'none'" in csp and "connect-src 'self'" in csp
    assert r.headers["cache-control"] == "no-store" and r.headers["x-frame-options"] == "DENY" and r.headers["x-robots-tag"] == "noindex"
    assert c.get("/api/owner/witcircle").headers["content-security-policy"] != csp  # a new nonce each time


def test_every_switch_named_and_writes_marked():
    page = c.get("/api/owner/witcircle").text
    words = re.search(r"const WORDS=\{(.*?)\};", page, re.S).group(1)
    assert set(re.findall(r"(\w+):\[", words)) == set(wc.DEFAULTS)
    assert '"X-Owner-Panel":"1"' in page  # every write carries the panel's mark (the owner routes refuse writes without it)
    assert "nothing is deleted" in page.lower()


def test_page_signs_in_by_itself():
    page = c.get("/api/owner/witcircle").text
    assert 'id="signin-form"' in page and 'type="password"' in page and 'autocomplete="current-password"' in page
    assert 'fetch("/api/owner/session"' in page  # the owner panel's own sign-in, the same 8-hour owner session
    assert "/api/owner/deletions" not in page  # no detour through another page
    assert "Everything starts on" in page


def test_owner_check_without_a_session_says_no(monkeypatch):
    calls = []

    async def no_jar(sid):
        calls.append(sid)
        return {}
    monkeypatch.setattr(wc_control.jl_proxy, "load_jeelive_jar", no_jar)
    assert c.get("/api/owner/witcircle/me").json() == {"owner": False}  # no handle: nothing is read
    assert c.get("/api/owner/witcircle/me", headers={"X-JL-Sid": "s-none"}).json() == {"owner": False}
    assert calls == ["s-none"]


def test_owner_check_asks_the_website_once_an_hour(monkeypatch):
    asked = []

    async def jar(sid):
        return {"jl_access": "a"}

    class Answer:
        def __init__(self, code):
            self.status_code, self.headers = code, Headers()

    class Headers(dict):
        def getall(self, name, default):
            return default

    async def website(client, method, url, **kw):
        asked.append((method, kw["path"], kw["headers"]["Cookie"]))
        return Answer(200 if "owner" in kw["headers"]["Cookie"] else 403)
    monkeypatch.setattr(wc_control.jl_proxy, "load_jeelive_jar", jar)
    monkeypatch.setattr(wc_control, "canonical_request", website)
    wc_control.OWNER_SEEN.clear()
    assert c.get("/api/owner/witcircle/me", headers={"X-JL-Sid": "s-student"}).json() == {"owner": False}
    assert c.get("/api/owner/witcircle/me", headers={"X-JL-Sid": "s-student"}).json() == {"owner": False}
    assert asked == [("GET", "admin/students", "jl_access=a")]  # the second answer came from memory

    async def owner_jar(sid):
        return {"jl_owner": "b"}
    monkeypatch.setattr(wc_control.jl_proxy, "load_jeelive_jar", owner_jar)
    assert c.get("/api/owner/witcircle/me", headers={"X-JL-Sid": "s-owner"}).json() == {"owner": True}
    wc_control.OWNER_SEEN.clear()
