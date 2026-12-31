"""Phase 74 (F-51): Supabase Storage, backend only, plain httpx to the Storage REST API.

Keys: os.environ SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY only (REQ-7433). They are never printed, logged, returned or written
anywhere (REQ-7435): every log line here names the bucket / path / HTTP status, never a header or URL with a key.
Missing key -> one log line "Supabase not configured" and every call returns None / False (REQ-7434); nothing raises into a lane
or a request. Buckets (owner, 20 Dec 2026): public `witcards-media` (images only, <= 5 MB; empty but a test object in Phase 74),
private `research-cache`, private `backups`."""
import hashlib
import time
import logging
import os
import threading
from typing import Optional

import httpx

log = logging.getLogger("witcards.supa")
BUCKETS = {
    "witcards-media": {"public": True, "file_size_limit": 5 * 1024 * 1024,
                       "allowed_mime_types": ["image/webp", "image/png", "image/jpeg", "image/svg+xml"]},
    "research-cache": {"public": False, "file_size_limit": None, "allowed_mime_types": None},
    "backups": {"public": False, "file_size_limit": None, "allowed_mime_types": None},
}
_warned = set()
_lock = threading.Lock()
_client: Optional[httpx.Client] = None


def _warn_once(tag: str, msg: str) -> None:
    with _lock:
        if tag in _warned:
            return
        _warned.add(tag)
    log.warning(msg)
    print("SUPA", msg, flush=True)


def configured() -> bool:
    if os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_SERVICE_ROLE_KEY"):
        return True
    _warn_once("cfg", "Supabase not configured")
    return False


def _c() -> Optional[httpx.Client]:
    global _client
    if not configured():
        return None
    with _lock:
        if _client is None:
            key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
            _client = httpx.Client(base_url=os.environ["SUPABASE_URL"].rstrip("/") + "/storage/v1",
                                   headers={"Authorization": f"Bearer {key}", "apikey": key},
                                   timeout=httpx.Timeout(30.0, connect=10.0),
                                   limits=httpx.Limits(max_connections=16, max_keepalive_connections=8))
        return _client


def public_url(bucket: str, path: str) -> str:
    return os.environ.get("SUPABASE_URL", "").rstrip("/") + f"/storage/v1/object/public/{bucket}/{path}"


def _say(what: str, r: Optional[httpx.Response] = None, e: Optional[Exception] = None) -> None:
    why = f"HTTP {r.status_code}" if r is not None else type(e).__name__ if e else "?"
    _warn_once(f"{what}:{why}", f"Supabase {what} failed ({why})")


# ---------- buckets ----------
def ensure_buckets() -> dict:
    """Create the three buckets if missing and (re)apply their settings. Returns {bucket: settings as Supabase reports them}."""
    c, out = _c(), {}
    if not c:
        return out
    for name, cfg in BUCKETS.items():
        body = {"id": name, "name": name, "public": cfg["public"], "file_size_limit": cfg["file_size_limit"],
                "allowed_mime_types": cfg["allowed_mime_types"]}
        r = c.get(f"/bucket/{name}")
        if r.status_code == 200:
            c.put(f"/bucket/{name}", json=body)
        else:
            r2 = c.post("/bucket", json=body)
            if r2.status_code not in (200, 201):
                _say(f"create bucket {name}", r2)
        r = c.get(f"/bucket/{name}")
        if r.status_code == 200:
            b = r.json()
            out[name] = {k: b.get(k) for k in ("public", "file_size_limit", "allowed_mime_types")}
    return out


# ---------- objects ----------
def put(bucket: str, path: str, data: bytes, ctype: str = "application/octet-stream", cache: str = "max-age=3600") -> bool:
    c = _c()
    if not c:
        return False
    try:
        r = c.post(f"/object/{bucket}/{path}", content=data, headers={"Content-Type": ctype, "x-upsert": "true", "cache-control": cache})
    except httpx.HTTPError as e:
        _say(f"upload to {bucket}", e=e)
        return False
    if r.status_code not in (200, 201):
        _say(f"upload to {bucket}", r)
        return False
    return True


def get(bucket: str, path: str, timeout: float = 30.0, fresh: bool = False) -> Optional[bytes]:
    """fresh: a one-off query string skips the storage edge cache (P151: after an overwrite the edge served the older copy
    with cf-cache-status HIT even for no-cache objects; a unique query is a cache MISS and reads the stored bytes)"""
    c = _c()
    if not c:
        return None
    try:
        r = c.get(f"/object/{bucket}/{path}", params={"v": f"{time.time_ns()}"} if fresh else None, timeout=timeout)
    except httpx.HTTPError as e:
        _say(f"read from {bucket}", e=e)
        return None
    if r.status_code != 200:
        if r.status_code not in (400, 404):  # a missing object is a normal miss, not a warning
            _say(f"read from {bucket}", r)
        return None
    return r.content


def put_verified(bucket: str, path: str, data: bytes, ctype: str = "application/octet-stream", tries: int = 3, cache: str = "max-age=3600") -> Optional[str]:
    """Upload, read back, compare SHA-256; re-upload on a mismatch (REQ-7411/7412). Returns the SHA-256, or None."""
    want = hashlib.sha256(data).hexdigest()
    for _ in range(tries):
        if put(bucket, path, data, ctype, cache=cache):  # iteration_151: a cached older copy made the read-back of an overwrite fail
            for wait in (0, 3, 10):  # an overwrite can read back the edge's older copy for a moment: re-read before re-uploading
                time.sleep(wait)
                back = get(bucket, path, fresh=True)
                if back is not None and hashlib.sha256(back).hexdigest() == want:
                    return want
            # the edge may keep serving an older cached copy for up to its max-age; the store's own record (MD5 eTag +
            # size) proves what was written
            d, _, name = path.rpartition("/")
            meta = next((x.get("metadata") or {} for x in listing(bucket, d + "/") if x.get("name") == name), {})
            if meta.get("size") == len(data) and meta.get("eTag", "").strip('"') == hashlib.md5(data).hexdigest():
                return want
    return None


def listing(bucket: str, prefix: str, limit: int = 1000, max_items: int | None = None) -> list:
    """Objects directly under prefix (folders come back as entries without an id). max_items: stop after that many (P116)."""
    c, out, off = _c(), [], 0
    if not c:
        return out
    while True:
        r = c.post(f"/object/list/{bucket}", json={"prefix": prefix, "limit": limit, "offset": off, "sortBy": {"column": "name", "order": "asc"}})
        if r.status_code != 200:
            _say(f"list {bucket}", r)
            return out
        page = r.json()
        out += page
        if len(page) < limit or (max_items and len(out) >= max_items):
            return out
        off += limit


def delete(bucket: str, paths: list) -> bool:
    c = _c()
    if not c or not paths:
        return False
    ok = True
    for i in range(0, len(paths), 500):
        r = c.request("DELETE", f"/object/{bucket}", json={"prefixes": paths[i:i + 500]})
        ok &= r.status_code == 200
        if r.status_code != 200:
            _say(f"delete in {bucket}", r)
    return ok
