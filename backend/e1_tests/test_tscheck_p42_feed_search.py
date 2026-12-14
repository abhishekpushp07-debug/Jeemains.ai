import httpx
from urllib.parse import urlparse

B = "http://localhost:8001/api"
OFFICIAL = ("nic.in", "ac.in", "gov.in", "nta.ac.in")


def _urls(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and v.startswith("http"):
                yield v
            else:
                yield from _urls(v)
    elif isinstance(o, list):
        for v in o:
            yield from _urls(v)


def test_feed_official_only():
    for s in ("engineering", "medical"):
        r = httpx.get(f"{B}/colleges/updates", params={"stream": s}, timeout=30)
        assert r.status_code == 200
        urls = list(_urls(r.json()))
        assert urls, s
        bad = [u for u in urls if not urlparse(u).hostname.endswith(OFFICIAL)]
        assert not bad, bad


def test_section_shared_and_plain_unchanged():
    r = httpx.get(f"{B}/colleges/test-engineering/section/updates", timeout=30)
    assert r.status_code == 200 and "shared" in r.text
    p = httpx.get(f"{B}/colleges/test-engineering", timeout=30)
    assert p.status_code == 200 and '"shared"' not in p.text


def test_no_public_write_routes():
    spec = httpx.get(f"{B}/openapi.json", timeout=30).json()
    w = [p for p, m in spec["paths"].items() if p.startswith("/api/colleges") and p != "/api/colleges/dream/me" and set(m) & {"post", "put", "patch", "delete"}]
    assert not w, w
