"""Phase 102 (S1, stability): our own crash and slow-route reporting, at $0 and with no third-party SDK.

- POST /api/telemetry/client-error (REQ-10202): the app reports a JS error or an unhandled rejection: the screen, the
  error, the app version and the device class. No personal data is stored, only the uid the app already sends, if any.
  Limits: 10 per session (the app also caps itself), 60 a minute per IP, and short field lengths.
- The slow log (REQ-10206): a request slower than 1 s, or any 5xx, is recorded with its method, route template, status
  and milliseconds. Writes are fire-and-forget, so a request never waits on the log.
- Both collections are capped (Mongo capped collections, created on first write in the background, not at startup):
  client errors 4 MB, slow log 4 MB. Old entries roll off by themselves.
- Owner CLI (REQ-10207): `python -m features.telemetry summary [hours=24]` lists the top client errors and slow routes.
"""
import asyncio
import re
import time
from collections import defaultdict, deque
from datetime import datetime, timezone

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from core.db import get_db

router = APIRouter(prefix="/telemetry", tags=["telemetry"])
ERRORS, SLOW = "client_errors", "app_slow_log"
CAPS = {ERRORS: 4 * 1024 * 1024, SLOW: 4 * 1024 * 1024}
_ready: set[str] = set()
_hits: dict[str, deque] = defaultdict(deque)
_per_session: dict[str, int] = {}


async def _ensure(name: str):
    if name in _ready:
        return
    db = get_db()
    try:
        if name not in await db.list_collection_names(filter={"name": name}):
            await db.create_collection(name, capped=True, size=CAPS[name])
    except Exception:
        pass  # created by another worker meanwhile, or not allowed: plain inserts still work
    _ready.add(name)


async def _write(name: str, doc: dict):
    try:
        await _ensure(name)
        await get_db()[name].insert_one(doc)
    except Exception:
        pass  # telemetry never breaks a request


class ClientError(BaseModel):
    screen: str = Field("", max_length=120)
    message: str = Field("", max_length=500)
    stack: str = Field("", max_length=2000)
    kind: str = Field("error", max_length=20)  # error | rejection | boundary
    app_version: str = Field("", max_length=40)
    device: str = Field("", max_length=60)  # e.g. "android phone", "web desktop"
    session: str = Field("", max_length=64)
    fatal: bool = False  # Phase 137: the native global handler said the app is going down
    route: str = Field("", max_length=120)


# Phase 137 (REQ-137xx): crash reports never keep personal data: phone numbers, PINs, tokens and e-mails are masked in every text
# field, and no user id / guest id / name is stored (the uid column is gone).
_MASKS = [(re.compile(r"(?i)(bearer\s+|token[\"'=:\s]+|authorization[\"'=:\s]+)[A-Za-z0-9._\-]{8,}"), r"\1[token]"),
          (re.compile(r"(?i)(pin[\"'=:\s]+)\d{4,6}"), r"\1[pin]"),
          (re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)"), "[phone]"),
          (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[email]"),
          (re.compile(r"\b[A-Za-z0-9_\-]{32,}\b"), "[secret]")]


def mask(t: str) -> str:
    for rx, to in _MASKS:
        t = rx.sub(to, t)
    return t


@router.post("/client-error")
async def client_error(body: ClientError, request: Request):
    fwd = request.headers.get("x-forwarded-for", "")
    ip = fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "?")  # behind the ingress
    if len(_hits) > 50000:
        _hits.clear()
    now = time.monotonic()
    q = _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= 60:
        return {"ok": False, "limited": True}
    q.append(now)
    if body.session:
        n = _per_session.get(body.session, 0)
        if n >= 10:
            return {"ok": False, "limited": True}
        _per_session[body.session] = n + 1
        if len(_per_session) > 20000:
            _per_session.clear()
    doc = {k: (mask(v) if isinstance(v, str) else v) for k, v in body.model_dump().items()}
    doc["at"] = datetime.now(timezone.utc)
    asyncio.get_running_loop().create_task(_write(ERRORS, doc))
    return {"ok": True}


_SLOW_WIN = [0.0, 0]  # [window start, rows written in it]
SLOW_MAX_PER_S = 5


def _slow_budget() -> bool:
    """P118 REQ-11803: at most 5 slow-log rows per second per worker. Under overload every request is slow, and one extra
    insert per slow request fed the overload (measured: app_slow_log was the 3rd busiest write in the 10k stage)."""
    now = time.monotonic()
    if now - _SLOW_WIN[0] >= 1.0:
        _SLOW_WIN[0], _SLOW_WIN[1] = now, 0
    _SLOW_WIN[1] += 1
    return _SLOW_WIN[1] <= SLOW_MAX_PER_S


def install_slow_log(app, threshold_ms: int = 1000):
    """Record requests slower than threshold_ms, and every 5xx, to the capped slow log (fire-and-forget)."""

    @app.middleware("http")
    async def slow_log(request, call_next):
        _start_probe()
        t0 = time.perf_counter()
        status = 500
        try:
            resp = await call_next(request)
            status = resp.status_code
            return resp
        finally:
            ms = round((time.perf_counter() - t0) * 1000)
            if (ms >= threshold_ms or status >= 500) and _slow_budget():
                route = request.scope.get("route")
                path = getattr(route, "path", None) or request.url.path
                asyncio.get_running_loop().create_task(_write(SLOW, {"method": request.method, "route": path[:160], "status": status,
                                                                     "ms": ms, "at": datetime.now(timezone.utc)}))


# Phase 102 (Q-10204): an in-process event-loop lag probe. A 100 ms sleep loop records how late each wake-up was. It starts
# with the first request (never at startup) and costs nothing measurable. GET /api/telemetry/loop?reset=1 returns the max
# and the p99 lag since the last reset.
_lag: dict = {"task": None, "since": 0.0, "samples": deque(maxlen=20000)}


async def _probe():
    while True:
        t = time.perf_counter()
        await asyncio.sleep(0.1)
        lag = (time.perf_counter() - t - 0.1) * 1000
        _lag["samples"].append(lag)
        if lag > 150:
            _lag.setdefault("spikes", deque(maxlen=50)).append((round(time.monotonic()), round(lag)))


def _start_probe():
    if _lag["task"] is None:
        _lag["task"] = asyncio.get_running_loop().create_task(_probe())
        _lag["since"] = time.time()


@router.get("/loop")
async def loop_lag(reset: int = 0):
    _start_probe()
    v = sorted(_lag["samples"])
    out = {"n": len(v), "max_ms": round(v[-1]) if v else None, "p99_ms": round(v[int(len(v) * 0.99)]) if v else None,
           "p50_ms": round(v[len(v) // 2]) if v else None, "since_s": round(time.time() - _lag["since"]),
           "spikes": list(_lag.get("spikes") or [])[-20:], "now": round(time.monotonic())}
    if reset:
        _lag["samples"].clear()
        _lag.pop("spikes", None)
        _lag["since"] = time.time()
    return out


# Phase 102 part 2 (P3): a stall sampler, for rehearsals only (env WITCARDS_STALL_SAMPLER=1, never set in production).
# A daemon thread watches a 10 ms heartbeat on the loop; while the heartbeat is late by > 50 ms it samples the loop
# thread's Python stack every 10 ms. GET /api/telemetry/stalls returns the stacks that held the loop, by sample count.
_stall: dict = {"on": False, "beat": 0.0, "tid": None, "hits": None}


def _stall_frames(frame) -> str:
    import traceback
    out = []
    for fs in traceback.extract_stack(frame)[::-1]:
        f = fs.filename
        if "/app/backend/" in f and "/site-packages/" not in f and "telemetry" not in f:
            out.append(f"{f.split('/app/backend/')[-1]}:{fs.lineno} {fs.name}")
        elif not out and ("site-packages" in f or "/lib/python" in f):
            out.append(f"{f.split('/')[-1]}:{fs.lineno} {fs.name}")  # the innermost library frame, for context
        if len(out) >= 6:
            break
    return " < ".join(out)


def _start_stall_sampler():
    import os
    import sys
    import threading
    from collections import Counter
    if _stall["on"] or os.environ.get("WITCARDS_STALL_SAMPLER") != "1":
        return
    loop = asyncio.get_running_loop()
    _stall.update(on=True, beat=time.perf_counter(), tid=threading.get_ident(), hits=Counter())

    def beat():
        _stall["beat"] = time.perf_counter()
        loop.call_later(0.01, beat)

    loop.call_soon(beat)
    import gc
    gcs = {"t": 0.0}
    _stall["gc"] = []

    def on_gc(phase, info):
        if phase == "start":
            gcs["t"] = time.perf_counter()
        elif info.get("generation") == 2 or time.perf_counter() - gcs["t"] > 0.02:
            _stall["gc"].append((info.get("generation"), round((time.perf_counter() - gcs["t"]) * 1000, 1), round(time.monotonic())))

    gc.callbacks.append(on_gc)

    def watch():
        while True:
            time.sleep(0.01)
            if time.perf_counter() - _stall["beat"] > 0.05:
                fr = sys._current_frames().get(_stall["tid"])
                if fr is not None:
                    key = _stall_frames(fr)
                    if "select" not in key.split(" < ")[0]:  # the loop idle in select() is a SIGSTOP gap, not a stall
                        _stall["hits"][key] += 1

    threading.Thread(target=watch, daemon=True, name="stall-sampler").start()


@router.get("/stalls")
async def stalls(reset: int = 0):
    _start_stall_sampler()
    if not _stall["on"]:
        return {"on": False}  # production: the sampler is never on, and this route tells nothing
    hits = _stall["hits"] or {}
    g = _stall.get("gc") or []
    out = {"on": _stall["on"], "top": [[n, k] for k, n in sorted(hits.items(), key=lambda kv: -kv[1])[:25]],
           "gc": {"n": len(g), "max_ms": max((x[1] for x in g), default=0), "gen2": sum(1 for x in g if x[0] == 2),
                  "frozen": __import__("gc").get_freeze_count(), "list": g[-30:], "tracked": len(__import__("gc").get_objects())}}
    if reset and _stall["hits"] is not None:
        _stall["hits"].clear()
        _stall["gc"].clear()
    return out
