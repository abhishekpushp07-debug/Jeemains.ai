"""Phase 31b (REQ-812): Emergent Object Storage for college pictures (the integration playbook's pattern).
All paths start with `witcards/colleges/`. Nothing is hot-linked: the app gets pictures only through GET /api/colleges/img/."""
import os
from collections import OrderedDict

import requests

PREFIX = "witcards/colleges/"
_key = None
_cache: "OrderedDict[str, bytes]" = OrderedDict()  # a small in-memory cache of served pictures
CACHE_MAX = 96


def _url() -> str:
    base = (os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com"
    return base.rstrip("/") + "/objstore/api/v1/storage"


def init(force: bool = False) -> str:
    global _key
    if _key and not force:
        return _key
    import time
    for attempt in range(3):  # the init endpoint intermittently answers 400 / times out; a moment later it answers 200
        try:
            r = requests.post(f"{_url()}/init", json={"emergent_key": os.environ.get("EMERGENT_LLM_KEY")}, timeout=30)
            r.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    _key = r.json()["storage_key"]
    return _key


def put(path: str, data: bytes, content_type: str = "image/webp") -> str:
    assert path.startswith((PREFIX, "witcards/rf/pictures/"))
    for attempt in (0, 1):
        r = requests.put(f"{_url()}/objects/{path}", headers={"X-Storage-Key": init(force=bool(attempt)), "Content-Type": content_type}, data=data, timeout=120)
        if r.status_code != 404:
            break
    r.raise_for_status()
    return r.json()["path"]


def get(path: str) -> bytes:
    if path in _cache:
        _cache.move_to_end(path)
        return _cache[path]
    for attempt in (0, 1):
        r = requests.get(f"{_url()}/objects/{path}", headers={"X-Storage-Key": init(force=bool(attempt))}, timeout=60)
        if r.status_code != 404 or attempt:
            break
    r.raise_for_status()
    _cache[path] = r.content
    while len(_cache) > CACHE_MAX:
        _cache.popitem(last=False)
    return r.content
