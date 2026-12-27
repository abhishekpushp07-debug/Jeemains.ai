"""P117 REQ-11705: rate and body-size limits on every public write (POST/PUT/PATCH/DELETE under /api), one ASGI middleware.

- Body size: the beacon 64 KB, client errors 16 KB, everything else 1 MB (as before). Checked on Content-Length and, for a
  chunked body without one, while it streams in; too big -> 413 before any route runs.
- Rate: per student address (accounts.client_ip: read from the right of X-Forwarded-For, so it can't be spoofed), a 60 s
  sliding window (other writes: 600 in production, x10 in the preview): 60 for the beacon, 120 for client errors (its own soft limit answers first), 600 for every other write. Generous on purpose: many students share one
  mobile-carrier address (CGNAT), and an honest phone sends a few writes a minute. Over it -> 429 with Retry-After.
  Local calls without a forwarded address (the server's own jobs, the test suite) are not counted.
  Per process and in memory: the backend runs one worker; a restart only forgets the last minute."""
import time
from collections import defaultdict, deque

from starlette.requests import Request

from features.accounts.router import client_ip
from features.colleges import mode

WRITE = {"POST", "PUT", "PATCH", "DELETE"}
BODY = {"/api/perf/v1/beacon": 64 * 1024, "/api/telemetry/client-error": 16 * 1024}
BODY_DEFAULT = 1024 * 1024
RATE = {"/api/perf/v1/beacon": 60, "/api/telemetry/client-error": 120}  # client errors: above telemetry's own soft limit (60)
RATE_DEFAULT = 600
PREVIEW_X = 10  # preview only: the test suite reaches the server through the public URL from ONE address, in parallel
WINDOW_S = 60.0
LOCAL = {"127.0.0.1", "::1", "localhost", "testclient", "unknown"}
_hits: dict = defaultdict(deque)
MAX_KEYS = 100_000
_pruned = 0.0


def _hdr(scope, name: bytes) -> str:
    for k, v in scope.get("headers") or []:
        if k == name:
            return v.decode("latin-1")
    return ""


def _allow(key: str, limit: int, now: float) -> float:
    """0 when allowed, else seconds until a slot frees."""
    q = _hits[key]
    while q and q[0] <= now - WINDOW_S:
        q.popleft()
    if len(q) >= limit:
        return max(1.0, q[0] + WINDOW_S - now)
    q.append(now)
    global _pruned
    if len(_hits) > MAX_KEYS and now - _pruned > 5:  # a flood of distinct addresses can't grow memory or burn time without bound
        _pruned = now
        for k in [k for k, v in list(_hits.items()) if not v or v[-1] <= now - WINDOW_S]:
            _hits.pop(k, None)
        for k in list(_hits)[: max(0, len(_hits) - MAX_KEYS // 2)]:  # still too many live ones: forget the oldest half
            _hits.pop(k, None)
    return 0.0


class AbuseLimits:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("method") not in WRITE or not scope.get("path", "").startswith("/api/"):
            return await self.app(scope, receive, send)
        path = scope["path"]
        cap = BODY.get(path, BODY_DEFAULT)
        n = _hdr(scope, b"content-length")
        if n.isdigit() and int(n) > cap:
            return await _send(send, 413, b'{"detail":"Request too large"}')
        forwarded = bool(_hdr(scope, b"x-forwarded-for") or _hdr(scope, b"x-real-ip"))
        ip = client_ip(Request(scope))
        if forwarded or ip not in LOCAL:
            limit = RATE[path] if path in RATE else RATE_DEFAULT * (1 if mode.production() else PREVIEW_X)
            wait = _allow(f"{path if path in RATE else '*'}|{ip}", limit, time.monotonic())
            if wait:
                return await _send(send, 429, b'{"detail":"Too many requests. Please wait a moment."}', [(b"retry-after", str(int(wait)).encode())])
        if n.isdigit():
            return await self.app(scope, receive, send)
        msgs, total = [], 0  # no Content-Length: read the (chunked) body up to the cap, then replay it to the route
        while True:
            m = await receive()
            msgs.append(m)
            total += len(m.get("body", b""))
            if total > cap:
                return await _send(send, 413, b'{"detail":"Request too large"}')
            if m["type"] != "http.request" or not m.get("more_body"):
                break

        async def replay():
            return msgs.pop(0) if msgs else await receive()
        return await self.app(scope, replay, send)


async def _send(send, status: int, body: bytes, extra=()):
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()), *extra]})
    await send({"type": "http.response.body", "body": body})
