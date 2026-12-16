"""Phase 51 (pocket c, CTO decision 15 Dec 2026): Openverse as a second photo source for MEDICAL colleges.

Only through the REGISTERED API client (OAuth client_credentials; OPENVERSE_CLIENT_ID / OPENVERSE_CLIENT_SECRET in
backend/.env). The API's robots.txt keeps search-engine crawlers off API responses; Openverse's API terms govern
registered clients (CTO). Rules:
- commercial-use CC only (license_type=commercial), mature=false. A Wikimedia result is turned into its Commons file
  (by page id) and checked exactly like every Commons file (licence + author from the file page's own metadata);
- at most 1 request a second, every response cached (data/colleges/openverse_cache.json), a daily cap of 200;
- every photo's licence AND author re-checked on its SOURCE page (e.g. flickr.com/photos/...) through net.py, which
  respects that site's robots.txt; a page that can't be read or doesn't confirm both -> the photo is skipped;
- outage-safe: any API failure returns no candidates (the run carries on with Commons only).
"""
import json
import os
import re
import time
from pathlib import Path

import requests

from features.colleges.research import net

API = "https://api.openverse.org/v1"
CACHE = Path(__file__).resolve().parents[3] / "data" / "colleges" / "openverse_cache.json"
DAILY_CAP = 200
_token: dict = {}
_last = [0.0]
LIC = {"by": "CC BY", "by-sa": "CC BY-SA", "cc0": "CC0", "pdm": "Public domain"}


def _cache() -> dict:
    return json.loads(CACHE.read_text()) if CACHE.exists() else {"queries": {}, "pages": {}, "days": {}}


def _save(c: dict) -> None:
    CACHE.write_text(json.dumps(c, ensure_ascii=False))


def _auth() -> str:
    if _token.get("exp", 0) > time.time() + 60:
        return _token["access"]
    r = requests.post(f"{API}/auth_tokens/token/", timeout=30, data={"grant_type": "client_credentials", "client_id": os.environ["OPENVERSE_CLIENT_ID"],
                                                                     "client_secret": os.environ["OPENVERSE_CLIENT_SECRET"]})
    r.raise_for_status()
    d = r.json()
    _token.update(access=d["access_token"], exp=time.time() + int(d.get("expires_in", 3600)))
    return _token["access"]


def search(q: str) -> list:
    from features.colleges import photos
    if photos.OFF:  # Phase 55 (owner order): the Openverse client is out of use
        return []
    """Commercial-use CC images for one query (cached; [] on any failure or past the daily cap)."""
    c = _cache()
    if q in c["queries"]:
        return c["queries"][q]
    day = net.today()
    if c["days"].get(day, 0) >= DAILY_CAP:
        return []
    try:
        wait = 1.0 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        r = requests.get(f"{API}/images/", timeout=40, headers={"Authorization": f"Bearer {_auth()}"},
                         params={"q": q, "license_type": "commercial", "page_size": 20, "mature": "false"})
        c["days"][day] = c["days"].get(day, 0) + 1
        r.raise_for_status()
        rows = [{k: x.get(k) for k in ("id", "title", "url", "thumbnail", "foreign_landing_url", "creator", "license", "license_version",
                                       "license_url", "provider", "source", "width", "height")} | {"tags": [t.get("name") for t in (x.get("tags") or [])][:20]}
                for x in r.json().get("results", [])]
    except Exception:
        _save(c)
        return []
    c["queries"][q] = rows
    _save(c)
    return rows


def confirmed(row: dict) -> tuple[bool, str]:
    """Re-check licence + author on the photo's own page (robots respected). -> (ok, why)."""
    c = _cache()
    url = row["foreign_landing_url"]
    if url in c["pages"]:
        return tuple(c["pages"][url])
    try:
        body, _ = net.fetch(url)
        t = body.decode("utf-8", "ignore")
    except Exception as x:
        res = (False, f"source page unreadable: {str(x)[:80]}")
    else:
        lic, ver = (row.get("license") or "").lower(), row.get("license_version") or ""
        if lic in ("cc0", "pdm"):
            lic_ok = bool(re.search(r"creativecommons\.org/(publicdomain/zero|publicdomain/mark)", t))
        else:
            lic_ok = bool(re.search(rf"creativecommons\.org/licenses/{re.escape(lic)}/{re.escape(ver)}", t))
        who = (row.get("creator") or "").strip()
        author_ok = bool(who) and who.lower() in t.lower()
        res = (lic_ok and author_ok, "ok" if lic_ok and author_ok else f"licence {'ok' if lic_ok else 'not confirmed'}, author {'ok' if author_ok else 'not confirmed'}")
    c["pages"][url] = list(res)
    _save(c)
    return res


def licence_name(row: dict) -> str:
    base = LIC.get((row.get("license") or "").lower(), "")
    return f"{base} {row.get('license_version') or ''}".strip() if base and base not in ("CC0", "Public domain") else base
