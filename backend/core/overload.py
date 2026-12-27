"""P118 REQ-11803 / REQ-11804: backpressure and Mongo-outage answers.

- Overload: at most MAX_INFLIGHT requests are in progress per worker (env WC_MAX_INFLIGHT, default 32; measured P118 on the test box: at 10k students 16 kept p95 410 ms, 32 gave 815 ms, 64 gave 1.5 s, all shedding ~32%; at 5k, 16 already shed 0.12%). One more gets an
  immediate 503 + Retry-After: 2 instead of queueing until every caller times out. Health checks are never refused.
  A route that waits on the database longer than ROUTE_TIMEOUT_S (env WC_ROUTE_TIMEOUT_S, default 30) is cut off with 503:
  a hung database can't hold a worker forever. WebSockets and the long-running streams are not counted.
- Mongo down: an unreachable or reconnecting database (pymongo ServerSelectionTimeoutError / AutoReconnect / NetworkTimeout)
  becomes 503 {"detail": "Wit Cards is busy, try again in a moment", "retry": true} + Retry-After: 5, never a 500 or a crash.
  The app already shows its error card for a 503 and keeps its cached Home, Wit Cards and Colleges (offline cache, P1xx)."""
import asyncio
import os
import time

from pymongo.errors import AutoReconnect, NetworkTimeout, ServerSelectionTimeoutError, WaitQueueTimeoutError

MAX_INFLIGHT = int(os.environ.get("WC_MAX_INFLIGHT", "32"))
ROUTE_TIMEOUT_S = float(os.environ.get("WC_ROUTE_TIMEOUT_S", "30"))
FREE = ("/api/health", "/api/fast")
# P119 finding: one student opening a story fires ~60 formula SVG GETs at once, and the cap of 32 turned part of that burst
# into 503s (missing formulas). Cheap immutable or memory-cached GETs therefore never count against the cap.
FREE_GET = ("/api/stories/svg/", "/api/art/v1/", "/api/stories/rings", "/api/witcards/counts", "/api/colleges/index")
DB_DOWN = (ServerSelectionTimeoutError, AutoReconnect, NetworkTimeout, WaitQueueTimeoutError)
_inflight = 0
_minutes: dict = {}  # minute -> [requests, 5xx] (this worker), the last 15 kept: the error rate for the uptime alert (REQ-11805)


def _count(status: int) -> None:
    m = int(time.time() // 60)
    b = _minutes.setdefault(m, [0, 0])
    b[0] += 1
    b[1] += status >= 500
    for k in [k for k in _minutes if k < m - 15]:
        _minutes.pop(k, None)


def error_rate() -> dict:
    m = int(time.time() // 60)
    n = sum(v[0] for k, v in _minutes.items() if k >= m - 15)
    e = sum(v[1] for k, v in _minutes.items() if k >= m - 15)
    return {"window_min": 15, "requests": n, "errors_5xx": e, "rate_pct": round(100 * e / n, 2) if n else 0.0, "busy_now": _inflight}


async def _send(send, status: int, body: bytes, retry: int):
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()),
                            (b"retry-after", str(retry).encode()), (b"cache-control", b"no-store")]})
    await send({"type": "http.response.body", "body": body})


class Backpressure:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        global _inflight
        path = scope.get("path", "") if scope["type"] == "http" else ""
        if scope["type"] != "http" or path.startswith(FREE):
            return await self.app(scope, receive, send)
        capped = not (scope.get("method") in ("GET", "HEAD") and path.startswith(FREE_GET))  # still timed + Mongo-guarded below
        if capped and _inflight >= MAX_INFLIGHT:
            _count(503)
            return await _send(send, 503, b'{"detail":"Wit Cards is busy, try again in a moment","retry":true}', 2)
        _inflight += capped
        started = False

        async def track(msg):
            nonlocal started
            if msg["type"] == "http.response.start":
                started = True
                _count(msg["status"])
            await send(msg)
        try:
            await asyncio.wait_for(self.app(scope, receive, track), ROUTE_TIMEOUT_S)
        except asyncio.TimeoutError:
            if not started:
                _count(503)
                await _send(send, 503, b'{"detail":"Wit Cards is busy, try again in a moment","retry":true}', 5)
        except DB_DOWN:
            if not started:
                _count(503)
                await _send(send, 503, b'{"detail":"Wit Cards is busy, try again in a moment","retry":true}', 5)
        finally:
            _inflight -= capped
