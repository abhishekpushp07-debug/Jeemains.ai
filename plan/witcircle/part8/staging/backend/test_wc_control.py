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
