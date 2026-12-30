"""Phase 133b (REQ-13325): one HTTP cache policy for every GET under /api, so an edge/CDN near the student can serve the public
data and a phone revalidates with a 0-byte 304 instead of downloading it again.

- Public (the route reads no Authorization / X-Guest-Id header and is not an owner/dev/health route): a route's own
  Cache-Control is kept (its s-maxage / stale-while-revalidate are added when missing); routes without one get
  PUBLIC_DEFAULT. A strong ETag (SHA-1 of the body) is added when the route has none, and If-None-Match answers 304.
- Personal (the route reads the student's token or guest id): `private, no-store` unless the route chose its own private policy.
- Errors, streaming bodies and websockets pass through untouched (a streamed body only gets the header).
- Non-GET (POST / PUT / PATCH / DELETE, P135 iteration_142): `private, no-store` unless the route set its own Cache-Control;
  a write's answer (a dealt sprint, a session token, a result) is one student's and is never stored.
Pure ASGI, inside the gzip middleware (the tag is over the uncompressed body, like core/etag_mw.py)."""
import hashlib
import re

PUBLIC_DEFAULT = b"public, max-age=60, s-maxage=300, stale-while-revalidate=86400"
PRIVATE = b"private, no-store"
SKIP = ("/api/health", "/api/perf/", "/api/telemetry/", "/api/llm/", "/api/fast", "/api/docs", "/api/openapi.json", "/api/redoc")
PERSONAL_HEADERS = {"authorization", "x-guest-id"}


def _personal_routes(app) -> list:
    """the GET path templates whose handler reads the student's token or guest id (from the app's own OpenAPI schema, which
    sees through included routers and dependencies)"""
    out = []
    for path, ops in (app.openapi().get("paths") or {}).items():
        get = ops.get("get")
        if not get:
            continue
        heads = {str(p.get("name", "")).lower() for p in get.get("parameters") or [] if p.get("in") == "header"}
        if heads & PERSONAL_HEADERS or path.startswith(("/api/me", "/api/profile")) or path.endswith("/me"):
            out.append(re.compile("^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(path)) + "$"))
    return out


def _with_edge(cc: bytes) -> bytes:
    """a route's own public policy, plus the edge directives it lacks (immutable / no-cache policies are left alone)"""
    low = cc.lower()
    if not low.startswith(b"public") or b"immutable" in low or b"no-cache" in low:
        return cc
    m = re.search(rb"max-age=(\d+)", low)
    age = int(m.group(1)) if m else 60
    if b"s-maxage" not in low:
        cc += b", s-maxage=" + str(max(age, 60)).encode()
    if b"stale-while-revalidate" not in low:
        cc += b", stale-while-revalidate=" + str(max(age * 10, 600)).encode()
    return cc



def _weak(t: bytes) -> bytes:
    t = t.strip()
    return t[2:] if t.startswith(b"W/") else t

class CachePolicy:
    def __init__(self, app, root=None):
        self.app, self.root, self._personal, self._memo = app, root, None, {}

    def personal(self, path: str) -> bool:
        if self._personal is None:
            self._personal = _personal_routes(self.root) if self.root is not None else []
        hit = self._memo.get(path)
        if hit is None:
            hit = any(rx.match(path) for rx in self._personal)
            if len(self._memo) > 4096:
                self._memo.clear()
            self._memo[path] = hit
        return hit

    async def __call__(self, scope, receive, send):
        path = scope.get("path", "")
        if scope["type"] == "http" and scope.get("method") not in ("GET", "HEAD", "OPTIONS") and path.startswith("/api/"):
            async def write(msg):
                if msg["type"] == "http.response.start" and not any(k.lower() == b"cache-control" for k, _ in msg.get("headers", [])):
                    msg = {**msg, "headers": [*msg.get("headers", []), (b"cache-control", PRIVATE)]}
                await send(msg)
            return await self.app(scope, receive, write)
        if scope["type"] != "http" or scope.get("method") != "GET" or not path.startswith("/api/") or path.startswith(SKIP):
            return await self.app(scope, receive, send)
        personal = self.personal(path)
        start = None
        streaming = False

        async def wrapped(msg):
            nonlocal start, streaming
            if msg["type"] == "http.response.start":
                start = msg
                return
            if msg["type"] != "http.response.body" or start is None:
                return await send(msg)
            if streaming:
                return await send(msg)
            hdrs = list(start.get("headers", []))
            names = {k.lower(): v for k, v in hdrs}
            ok = start["status"] == 200
            if ok and b"cache-control" not in names:
                hdrs.append((b"cache-control", PRIVATE if personal else PUBLIC_DEFAULT))
            elif ok and not personal:
                hdrs = [(k, _with_edge(v) if k.lower() == b"cache-control" else v) for k, v in hdrs]
            body = msg.get("body", b"")
            if msg.get("more_body"):  # a streamed body: headers only, no tag
                streaming = True
                await send({**start, "headers": hdrs})
                return await send(msg)
            if ok and not personal:
                tag = names.get(b"etag")
                if tag is None:
                    tag = b'"' + hashlib.sha1(body).hexdigest()[:24].encode() + b'"'
                    hdrs.append((b"etag", tag))
                inm = dict((k.lower(), v) for k, v in scope["headers"]).get(b"if-none-match")
                if inm and _weak(tag) in [_weak(t) for t in inm.split(b",")]:  # an edge may hand back W/"tag" (weak comparison, RFC 9110)
                    hdrs = [(k, v) for k, v in hdrs if k.lower() not in (b"content-length", b"content-type")] + [(b"content-length", b"0")]
                    await send({"type": "http.response.start", "status": 304, "headers": hdrs})
                    return await send({"type": "http.response.body", "body": b""})
            await send({**start, "headers": hdrs})
            await send(msg)

        await self.app(scope, receive, wrapped)
