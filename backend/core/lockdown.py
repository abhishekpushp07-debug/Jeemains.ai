"""P117 (REQ-11703 / REQ-11704): production lockdown and the web security headers, as one plain ASGI middleware.

- Production only (features.colleges.mode: the deployed app's MONGO_URL is not localhost): the dev, lab and diagnostics routes
  answer 404 (DEV_PATHS); the owner token routes (/api/perf/v1/owner/*, P107) stay, guarded by their token.
- Production only: a browser Origin that is not the app's own host (or listed in the optional plain setting CORS_ORIGINS,
  comma separated) gets no CORS headers, and its preflight is refused (403). Phones send no Origin, so the app is unaffected.
- Always: nosniff, Referrer-Policy, frame-ancestors 'none' (plus X-Frame-Options), a CSP for API answers, and HSTS on https."""
import os

from features.colleges import mode

DEV_PATHS = ("/api/docs", "/api/openapi.json", "/api/redoc", "/api/fast", "/api/telemetry/loop", "/api/telemetry/stalls",
             "/api/perf/v1/sessions", "/api/llm/provider-check", "/api/dev/perf135/log", "/api/dev/perf135/reset")
FLAG_GATED = ("/api/dev/perf135/log", "/api/dev/perf135/reset")  # P135: routes only while PERF135_METER=1 (a measurement process)
CSP_API = "default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
BASE = [(b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"strict-origin-when-cross-origin"),
        (b"x-frame-options", b"DENY"), (b"content-security-policy", CSP_API.encode())]
HSTS = (b"strict-transport-security", b"max-age=31536000; includeSubDomains")


def _hdr(scope, name: bytes) -> str:
    for k, v in scope.get("headers") or []:
        if k == name:
            return v.decode("latin-1")
    return ""


def _own_origins(scope) -> set:
    host = (_hdr(scope, b"x-forwarded-host") or _hdr(scope, b"host")).split(",")[0].strip()
    extra = {o.strip().rstrip("/") for o in (os.environ.get("CORS_ORIGINS") or "").split(",") if o.strip()}
    return {f"https://{host}", f"http://{host}"} | extra


class Lockdown:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        prod, path = mode.production(), scope.get("path", "")
        if prod and any(path == p or path.startswith(p + "/") for p in DEV_PATHS):
            return await _plain(send, 404, b'{"detail":"Not Found"}')
        origin = _hdr(scope, b"origin").rstrip("/")
        foreign = prod and origin and origin not in _own_origins(scope)
        if foreign and scope.get("method") == "OPTIONS":
            return await _plain(send, 403, b'{"detail":"Origin not allowed"}')
        docs = path.startswith("/api/docs")  # preview only: Swagger loads its own scripts
        https = (_hdr(scope, b"x-forwarded-proto") or scope.get("scheme", "")).startswith("https")

        async def wrapped(msg):
            if msg["type"] == "http.response.start":
                hs = [(k, v) for k, v in msg.get("headers", []) if not (foreign and k.lower().startswith(b"access-control-"))]
                have = {k.lower() for k, _ in hs}
                hs += [(k, v) for k, v in BASE if k not in have and not (docs and k == b"content-security-policy")] + ([HSTS] if https and HSTS[0] not in have else [])
                msg = {**msg, "headers": hs}
            await send(msg)
        return await self.app(scope, receive, wrapped)


async def _plain(send, status: int, body: bytes):
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())] + BASE})
    await send({"type": "http.response.body", "body": body})
