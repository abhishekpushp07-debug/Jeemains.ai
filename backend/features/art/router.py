"""Phase 102 (S1, Home speed): smaller copies of the owner art, derived on the server and cached.

GET /api/art/v1/{host}/{w}/{file}
- {host} names one of the two public art hosts (ca = the owner's uploads, pi = the generated images).
- {file} is the original file name there. Those names are unique uploads, so each one is immutable.
- {w} is one of WIDTHS. 0 keeps the original size and only re-encodes the image.

The reply is a webp of the WHOLE original image, resized evenly (no crop, no recolour), so the app keeps its crop
fractions. It is cached in memory and in Mongo (`art_derivs`, a few hundred KB in total) and served with a one-year
immutable cache header. The original public URL stays the source of truth: the app falls back to it if this fails.

Nothing runs at startup. The work runs on the first request for each (file, width): the fetch is async, and the
decode / resize / encode runs in a worker thread, at most 2 at a time (1 GiB pod), so the event loop never blocks.
"""
import asyncio
import io
import re
import time
from collections import OrderedDict
from datetime import datetime, timezone

import httpx
from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import RedirectResponse
from PIL import Image

from core.db import get_db

router = APIRouter(prefix="/art/v1", tags=["art"])

HOSTS = {
    "ca": "https://customer-assets-lqy194kg.emergentagent.net/job_witcards-jee--7dwx0gi8/artifacts/",
    "pi": "https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/",
    # Phase 104: the generated Formula star and Match bubble art (one more exact job path, nothing wider)
    "pf": "https://static.prod-images.emergentagent.com/jobs/e040b72a-f0e4-4d3b-bdb9-c67176298512/images/",
}
WIDTHS = {0: 80, 384: 86, 1024: 86}  # width -> webp quality (bubbles 384, tiles 1024, backgrounds 0 = native)
FILE = re.compile(r"^[A-Za-z0-9_.-]{8,120}\.(webp|jpe?g|png)$")
CACHE: "OrderedDict[str, bytes]" = OrderedDict()
CACHE_MAX = 48
_locks: dict[str, asyncio.Lock] = {}
_missing: dict[str, float] = {}  # file -> when the host said 404 (asked again after 10 min)
_work = asyncio.Semaphore(2)
HEADERS = {"Cache-Control": "public, max-age=31536000, immutable"}
FAST_S = 3.0  # longest a request waits for a cold build before it is sent to the original
_tasks: dict[str, asyncio.Task] = {}


def _derive(raw: bytes, w: int, q: int) -> bytes:
    im = Image.open(io.BytesIO(raw))
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    if w and im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, "WEBP", quality=q, method=5)
    return out.getvalue()


async def _get(host: str, w: int, file: str) -> bytes:
    key = f"{host}/{w}/{file}"
    if key in CACHE:
        CACHE.move_to_end(key)
        return CACHE[key]
    if time.monotonic() - _missing.get(key, -1e9) < 600:
        raise HTTPException(404, "art not found")
    lock = _locks.setdefault(key, asyncio.Lock())
    try:
        return await _build(key, host, w, file, lock)
    finally:
        if not lock.locked():
            _locks.pop(key, None)


async def _build(key: str, host: str, w: int, file: str, lock: asyncio.Lock) -> bytes:
    async with lock:
        if key in CACHE:
            return CACHE[key]
        doc = await get_db()["art_derivs"].find_one({"_id": key}, {"data": 1})
        if doc:
            data = bytes(doc["data"])
        else:
            async with httpx.AsyncClient(timeout=httpx.Timeout(10, connect=4)) as cx:
                r = await cx.get(HOSTS[host] + file)
            if r.status_code != 200:
                if 400 <= r.status_code < 500:  # the host answers 403 or 404 for a missing file
                    _missing[key] = time.monotonic()
                    if len(_missing) > 1000:
                        _missing.clear()
                raise HTTPException(404, "art not found")
            async with _work:
                data = await asyncio.to_thread(_derive, r.content, w, WIDTHS[w])
            await get_db()["art_derivs"].update_one({"_id": key}, {"$set": {"data": data, "bytes": len(data), "src_bytes": len(r.content),
                                                                     "at": datetime.now(timezone.utc).isoformat()}}, upsert=True)
        CACHE[key] = data
        while len(CACHE) > CACHE_MAX:
            CACHE.popitem(last=False)
        return data


@router.get("/{host}/{w}/{file}")
async def art(host: str, w: int, file: str):
    if host not in HOSTS or w not in WIDTHS or not FILE.match(file):
        raise HTTPException(404, "art not found")
    # Phase 102 part 2 (P4): a cold build (fetch + resize) that is not done in FAST_S, or any failure other than "no such
    # file" (source host slow, Mongo down), answers at once with a temporary redirect to the original public URL - the
    # student gets the original image, never a wait or a broken one. The build carries on in the background (shielded),
    # so the next request is served the small copy. The redirect itself is never cached.
    key = f"{host}/{w}/{file}"
    if key in CACHE:
        CACHE.move_to_end(key)
        return Response(content=CACHE[key], media_type="image/webp", headers=HEADERS)
    task = _tasks.get(key)
    if task is None or task.done():
        task = _tasks[key] = asyncio.get_running_loop().create_task(_get(host, w, file))
        task.add_done_callback(lambda t, k=key: (_tasks.get(k) is t and _tasks.pop(k, None), t.cancelled() or t.exception()))  # only the current task
    try:
        data = await asyncio.wait_for(asyncio.shield(task), FAST_S)
    except HTTPException:
        raise
    except Exception:  # TimeoutError, or the build failed
        return RedirectResponse(HOSTS[host] + file, status_code=307, headers={"Cache-Control": "no-store"})
    return Response(content=data, media_type="image/webp", headers=HEADERS)
