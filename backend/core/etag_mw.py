"""Phase 113b (REQ-11352): strong ETag + revalidation for the large static indexes that had none (rank meta, NEET meta, state
quota meta/data, the Match catalog's Cache-Control). Pure ASGI, inside the gzip middleware: the tag is the SHA-1 of the
uncompressed JSON, so a repeat load with If-None-Match is a 304 with 0 body bytes. Routes that set their own ETag keep it."""
import hashlib

PATHS = ("/api/rank/meta", "/api/rank/neet/meta", "/api/rank/neet/state", "/api/rank/x/", "/api/match/v1/catalog")



def _weak(t: bytes) -> bytes:
    t = t.strip()
    return t[2:] if t.startswith(b"W/") else t

class ETagMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "GET" or not scope["path"].startswith(PATHS):
            return await self.app(scope, receive, send)
        start, chunks = None, []

        async def keep(msg):
            nonlocal start
            if msg["type"] == "http.response.start":
                start = msg
            elif msg["type"] == "http.response.body":
                chunks.append(msg.get("body", b""))
                if not msg.get("more_body"):
                    await flush()

        async def flush():
            body = b"".join(chunks)
            hdrs = [(k, v) for k, v in start["headers"]]
            names = {k.lower() for k, _ in hdrs}
            status = start["status"]
            if status == 200:
                tag = next((v for k, v in hdrs if k.lower() == b"etag"), None)
                if tag is None:
                    tag = b'"' + hashlib.sha1(body).hexdigest()[:24].encode() + b'"'
                    hdrs.append((b"etag", tag))
                if b"cache-control" not in names:
                    hdrs.append((b"cache-control", b"no-cache"))  # always revalidate: a 304 costs a round trip, never stale data
                inm = dict((k.lower(), v) for k, v in scope["headers"]).get(b"if-none-match")
                if inm and _weak(tag) in [_weak(t) for t in inm.split(b",")]:  # an edge may hand back W/"tag" (weak comparison, RFC 9110)
                    hdrs = [(k, v) for k, v in hdrs if k.lower() not in (b"content-length", b"content-type")] + [(b"content-length", b"0")]
                    await send({"type": "http.response.start", "status": 304, "headers": hdrs})
                    await send({"type": "http.response.body", "body": b""})
                    return
            hdrs = [(k, v) for k, v in hdrs if k.lower() != b"content-length"] + [(b"content-length", str(len(body)).encode())]
            await send({"type": "http.response.start", "status": status, "headers": hdrs})
            await send({"type": "http.response.body", "body": body})

        await self.app(scope, receive, keep)
