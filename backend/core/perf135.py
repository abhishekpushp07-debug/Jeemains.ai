"""Phase 135 (REQ-13502): DEV-only per-request meter -- Mongo commands per request (pymongo CommandListener) and server time.
Active only with its own flag PERF135_METER=1 AND features.colleges.mode.dev_routes() (DEV_ROUTES=1 and not production):
off by default, also on the preview (iteration_142); only the measurement backends of memory/product/phase135/ab135.sh set it.
The log keeps method, path, status, timings and "command:collection" names only: never query strings, bodies, phones, PINs
or tokens. Otherwise (and always in production) nothing is registered:
no listener, no middleware, no headers, no route (and both /api/dev/perf135 routes are in Lockdown DEV_PATHS, so they 404 there anyway).
Headers on each /api response while active: server-timing (app, db), x-perf135-q (command count). The last requests are
also kept in memory for GET /api/dev/perf135/log (cmd:collection lists, for the N+1 and repeated-read audits)."""
import collections
import contextvars
import os
import time

from pymongo import monitoring

from features.colleges import mode

_cur: contextvars.ContextVar = contextvars.ContextVar("perf135", default=None)
LOG: collections.deque = collections.deque(maxlen=4000)
SKIP = {"hello", "isMaster", "ismaster", "ping", "endSessions", "buildInfo", "saslStart", "saslContinue"}


def enabled() -> bool:
    return os.environ.get("PERF135_METER") == "1" and mode.dev_routes()


class _Listener(monitoring.CommandListener):
    def started(self, e):
        r = _cur.get()
        if r is None or e.command_name in SKIP:
            return
        coll = e.command.get(e.command_name)
        r["q"] += 1
        r["cmds"].append(f"{e.command_name}:{coll if isinstance(coll, str) else ''}")

    def succeeded(self, e):
        r = _cur.get()
        if r is not None and e.command_name not in SKIP:
            r["db_ms"] += e.duration_micros / 1000

    def failed(self, e):
        self.succeeded(e)


def listeners() -> list:
    return [_Listener()] if enabled() else []


class Meter:
    """Pure ASGI, outermost-but-one: counts every command the request awaits (motor copies the context into its threads)."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope["path"].startswith("/api/") or scope["path"].startswith("/api/dev/perf135"):
            return await self.app(scope, receive, send)
        r = {"q": 0, "db_ms": 0.0, "cmds": []}
        tok, t0 = _cur.set(r), time.perf_counter()
        rec = {"path": scope["path"], "method": scope["method"], "at": time.time()}

        async def wrapped(msg):
            if msg["type"] == "http.response.start":
                ms = (time.perf_counter() - t0) * 1000
                rec.update(status=msg["status"], ms=round(ms, 2), q=r["q"], db_ms=round(r["db_ms"], 2), cmds=list(r["cmds"]))
                LOG.append(rec)
                msg["headers"] = list(msg.get("headers", [])) + [
                    (b"server-timing", f'app;dur={ms:.1f}, db;dur={r["db_ms"]:.1f};desc="q={r["q"]}"'.encode()),
                    (b"x-perf135-q", str(r["q"]).encode())]
            await send(msg)
        try:
            await self.app(scope, receive, wrapped)
        finally:
            _cur.reset(tok)


def install(app) -> None:
    if not enabled():
        return
    from fastapi import APIRouter
    rt = APIRouter()

    @rt.get("/dev/perf135/log")
    async def log(since: float = 0, path: str = ""):
        return [x for x in LOG if x["at"] > since and (not path or x["path"].startswith(path))]

    @rt.post("/dev/perf135/reset")
    async def reset():
        LOG.clear()
        return {"ok": True}
    app.include_router(rt, prefix="/api")
    app.add_middleware(Meter)
