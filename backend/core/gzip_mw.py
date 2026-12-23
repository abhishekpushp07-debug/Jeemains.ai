"""Phase 102 part 2 (P3): gzip that never holds the event loop.

The stall sampler (features/telemetry, 0.25-CPU load test) found Starlette's GZipMiddleware compressing response
bodies on the event loop as the largest single stall. This middleware gives the same replies (gzip, level 5, bodies of
1 KB or more, only when the client accepts gzip, never on a body that already has a Content-Encoding) with two changes
a student cannot see:
- a body over 4 KB is compressed in a worker thread;
- only text-like bodies are compressed (JSON, text, JavaScript, XML, SVG). Images and audio are already compressed:
  gzipping them spent CPU for nothing. Streamed bodies (files) pass through untouched, as streaming bodies did.
"""
import gzip

import anyio
from starlette.datastructures import Headers, MutableHeaders

COMPRESSIBLE = ("json", "text/", "javascript", "xml", "svg")


def _gz(body: bytes, level: int) -> bytes:
    return gzip.compress(body, compresslevel=level)


class ThreadedGZipMiddleware:
    def __init__(self, app, minimum_size: int = 1024, compresslevel: int = 5, thread_over: int = 4096):
        self.app, self.min, self.level, self.thread_over = app, minimum_size, compresslevel, thread_over

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or "gzip" not in Headers(scope=scope).get("accept-encoding", ""):
            await self.app(scope, receive, send)
            return
        start: dict = {}
        chunks: list[bytes] = []
        passthrough = False

        async def wrapped(msg):
            nonlocal passthrough
            if msg["type"] == "http.response.start":
                start.update(msg)
                return
            if msg["type"] != "http.response.body" or passthrough:
                await send(msg)
                return
            body, more = msg.get("body", b""), msg.get("more_body", False)
            if more and not chunks:  # a streamed body (a file): as it is
                passthrough = True
                await send(start)
                await send(msg)
                return
            chunks.append(body)
            if more:
                return
            full = b"".join(chunks)
            headers = MutableHeaders(raw=start["headers"])
            ctype = headers.get("content-type", "")
            if "content-encoding" in headers or len(full) < self.min or not any(c in ctype for c in COMPRESSIBLE):
                await send(start)
                await send({"type": "http.response.body", "body": full})
                return
            gz = await anyio.to_thread.run_sync(_gz, full, self.level) if len(full) > self.thread_over else _gz(full, self.level)
            headers["Content-Encoding"] = "gzip"
            headers["Content-Length"] = str(len(gz))
            headers.add_vary_header("Accept-Encoding")
            await send(start)
            await send({"type": "http.response.body", "body": gz})

        await self.app(scope, receive, wrapped)
