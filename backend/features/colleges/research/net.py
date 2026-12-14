"""Phase 42b: polite fetching for the research tools (CLI only, never at app runtime).
- One request a second per host and an honest User-Agent: the usual crawler form "Mozilla/5.0 (compatible; <bot>; ...)"
  (as search-engine bots use) that names Wit Cards and a contact; never a browser's string. robots.txt is read once per
  host and respected (a missing robots.txt allows).
- A host that turns us away (HTTP 401 / 403 / 429, e.g. mcc.nic.in behind Akamai) is "refused": we do not try to get
  round it. Use that body's own official mirror / CDN file instead (MCC's PDFs on cdnbbsr.s3waas.gov.in), or a file the
  researcher downloads by hand: `python -m features.colleges.research.net --add URL FILE` puts it in the cache as that
  URL (marked "manual": true), and every tool then reads it from there.
- Every page / PDF is cached raw under backend/data/colleges/research_cache/<host>/<sha1>.<ext> with a .json beside it:
  {url, fetched_on, status, content_type, bytes}. A cached copy is used unless --refresh is given.
- A page we cannot reach raises Unreachable(url, reason): the tools record that and never fill the gap."""
import datetime as dt
import hashlib
import json
import time
import urllib.robotparser
from pathlib import Path
from urllib.parse import urlparse

import requests

UA = "Mozilla/5.0 (compatible; WitCardsResearch/1.0; Wit Cards study app, low-rate college research; +mailto:support@witcards.app)"
CACHE = Path(__file__).resolve().parents[3] / "data" / "colleges" / "research_cache"
GAP = 1.0  # seconds between two requests to one host
S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept-Language": "en"})
_last: dict = {}
_robots: dict = {}


class Unreachable(Exception):
    def __init__(self, url: str, reason: str):
        super().__init__(f"{url}: {reason}")
        self.url, self.reason = url, reason


def today() -> str:
    return dt.date.today().isoformat()


def _wait(host: str):
    gap = GAP - (time.time() - _last.get(host, 0.0))
    if gap > 0:
        time.sleep(gap)
    _last[host] = time.time()


def allowed(url: str) -> bool:
    """robots.txt says we may fetch it (read once per host; missing / unreadable robots.txt: allowed)."""
    p = urlparse(url)
    host = p.netloc.lower()
    if host not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            _wait(host)
            r = S.get(f"{p.scheme}://{host}/robots.txt", timeout=20)
            rp.parse(r.text.splitlines() if r.status_code == 200 and "text/plain" in r.headers.get("content-type", "text/plain") else [])
        except requests.RequestException:
            rp.parse([])
        _robots[host] = rp
    return _robots[host].can_fetch(UA, url)


def _paths(url: str) -> tuple:
    p = urlparse(url)
    ext = (Path(p.path).suffix or ".html").lower()[:6]
    d = CACHE / p.netloc.lower()
    h = hashlib.sha1(url.encode()).hexdigest()[:20]
    return d / f"{h}{ext}", d / f"{h}.json"


def fetch(url: str, refresh: bool = False, cache: bool = True) -> tuple:
    """-> (bytes, meta). Raises Unreachable (robots, network, HTTP >= 400, an HTML error page instead of a PDF)."""
    body, meta = _paths(url)
    if cache and not refresh and body.exists() and meta.exists():
        return body.read_bytes(), json.loads(meta.read_text())
    if not allowed(url):
        raise Unreachable(url, "robots.txt does not allow it")
    _wait(urlparse(url).netloc.lower())
    try:
        r = S.get(url, timeout=60)
    except requests.RequestException as e:
        raise Unreachable(url, f"network: {type(e).__name__}")
    if r.status_code in (401, 403, 429):
        raise Unreachable(url, f"refused (HTTP {r.status_code}): use the body's official CDN file, or add a hand-downloaded copy with net --add")
    if r.status_code >= 400:
        raise Unreachable(url, f"HTTP {r.status_code}")
    ctype = r.headers.get("content-type", "")
    if url.lower().endswith(".pdf") and not r.content.startswith(b"%PDF"):
        raise Unreachable(url, f"not a PDF ({ctype or 'unknown type'})")
    m = {"url": url, "fetched_on": today(), "status": r.status_code, "content_type": ctype, "bytes": len(r.content)}
    if cache:
        body.parent.mkdir(parents=True, exist_ok=True)
        body.write_bytes(r.content)
        meta.write_text(json.dumps(m, indent=1))
    return r.content, m


def add(url: str, file: str) -> dict:
    """A file the researcher downloaded by hand, cached as `url` (marked manual) so the tools read it from there."""
    data = Path(file).read_bytes()
    if url.lower().endswith(".pdf") and not data.startswith(b"%PDF"):
        raise ValueError("that file is not a PDF")
    body, meta = _paths(url)
    body.parent.mkdir(parents=True, exist_ok=True)
    body.write_bytes(data)
    m = {"url": url, "fetched_on": today(), "status": None, "content_type": "manual", "bytes": len(data), "manual": True}
    meta.write_text(json.dumps(m, indent=1))
    return m


def status(url: str) -> dict:
    """Link checker: {url, status | error} (HEAD, then GET when HEAD answers 4xx / 5xx). Not cached."""
    if not url.startswith(("http://", "https://")):
        return {"url": url, "error": "not a web link"}
    if not allowed(url):
        return {"url": url, "error": "robots.txt does not allow checking it"}
    _wait(urlparse(url).netloc.lower())
    try:
        r = S.head(url, timeout=30, allow_redirects=True)
        if r.status_code >= 400:  # some servers (nirfindia.org) answer HEAD with 404 and GET with 200: ask again with GET
            _wait(urlparse(url).netloc.lower())
            r = S.get(url, timeout=30, allow_redirects=True, stream=True)
            r.close()
        return {"url": url, "status": r.status_code, **({"final": r.url} if r.url != url else {})}
    except requests.RequestException as e:
        return {"url": url, "error": f"network: {type(e).__name__}"}


def out(obj, path: str | None):
    """Print the JSON, or write it to --out PATH."""
    text = json.dumps(obj, indent=1, ensure_ascii=False)
    if path:
        Path(path).write_text(text + "\n")
        print(f"written: {path}")
    else:
        print(text)


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 4 and sys.argv[1] == "--add":
        print(json.dumps(add(sys.argv[2], sys.argv[3])))
    else:
        print("python -m features.colleges.research.net --add URL FILE   (a hand-downloaded official file, cached as URL)")
