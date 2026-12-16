"""Phase 49: serve a production web export (SPA fallback to index.html, gzip, long cache for hashed assets).
    nice python3 /app/memory/product/phase49/proof/serve49.py /tmp/web49 8090"""
import gzip, http.server, os, sys

ROOT, PORT = sys.argv[1], int(sys.argv[2])


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def send_head(self):
        p = self.translate_path(self.path.split("?")[0])
        if not os.path.isfile(p):
            p2 = p + ".html"
            p = p2 if os.path.isfile(p2) else os.path.join(ROOT, "index.html")
        body = open(p, "rb").read()
        ctype = self.guess_type(p)
        gz = "gzip" in (self.headers.get("Accept-Encoding") or "") and ctype.split(";")[0] in ("text/html", "application/javascript", "text/javascript", "text/css", "application/json")
        if gz:
            body = gzip.compress(body, 6)
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if gz:
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Cache-Control", "public, max-age=31536000, immutable" if "/_expo/" in self.path or "/assets/" in self.path else "no-cache")
        self.end_headers()
        import io
        return io.BytesIO(body)

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
