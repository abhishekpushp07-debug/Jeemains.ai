"""TEST-ONLY (speed plan, Phase 1): serve a production build (/app/frontend/build by default) the way the live host does, so a
before/after can be measured on the same rules: hashed static files cached for a year, HTML no-cache, gzip, /x -> x.html or
x/index.html, else index.html; /api/* is forwarded to $PERF_API (default http://127.0.0.1:8001). Read-only helper, no DB access.
Run: python tests/perf/serve_build.py 8790 [/path/to/build]
"""
import gzip
import mimetypes
import os
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8790
ROOT = os.path.realpath(sys.argv[2] if len(sys.argv) > 2 else '/app/frontend/build')
API = os.environ.get('PERF_API', 'http://127.0.0.1:8001').rstrip('/')
ORIGIN = os.environ.get('PERF_ORIGIN', '').rstrip('/')
ZIP = ('text/', 'application/javascript', 'application/json', 'image/svg+xml', 'application/xml')
_gz = {}


def find(path):
    p = path.split('?', 1)[0].split('#', 1)[0]
    p = urllib.parse.unquote(p).rstrip('/') or '/'
    cands = [p] if '.' in os.path.basename(p) else ([] if p == '/' else [p + '.html', p + '/index.html'])
    for c in cands:
        f = os.path.realpath(os.path.join(ROOT, c.lstrip('/')))
        if f.startswith(ROOT) and os.path.isfile(f):
            return f
    return os.path.join(ROOT, 'index.html')


class H(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def proxy(self):
        n = int(self.headers.get('Content-Length') or 0)
        body = self.rfile.read(n) if n else None
        hdr = {k: v for k, v in self.headers.items() if k.lower() not in ('host', 'content-length', 'accept-encoding', 'connection')}
        if ORIGIN:   # signed-in walks against a test bridge: the bridge only trusts the preview origin for writes
            hdr = {k: (ORIGIN if k.lower() == 'origin' else ORIGIN + '/' if k.lower() == 'referer' else v) for k, v in hdr.items()}
        req = urllib.request.Request(API + self.path, data=body, headers=hdr, method=self.command)
        try:
            r = urllib.request.urlopen(req, timeout=60)
            code, rh, data = r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            code, rh, data = e.code, e.headers, e.read()
        self.send_response(code)
        for k, v in rh.items():
            if k.lower() not in ('content-length', 'transfer-encoding', 'connection', 'content-encoding'):
                self.send_header(k, v)
        self.send(data, rh.get('Content-Type', ''))

    def send(self, data, ctype):
        if 'gzip' in self.headers.get('Accept-Encoding', '') and ctype.startswith(ZIP) and len(data) > 512:
            data = gzip.compress(data, 6)
            self.send_header('Content-Encoding', 'gzip')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith('/api/') or self.path == '/api':
            return self.proxy()
        f = find(self.path)
        ctype = mimetypes.guess_type(f)[0] or 'application/octet-stream'
        if ctype.startswith('text/') or ctype == 'application/javascript':
            ctype += '; charset=utf-8'
        with open(f, 'rb') as fh:
            data = fh.read()
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        hashed = '/static/' in self.path
        self.send_header('Cache-Control', 'public, max-age=31536000, immutable' if hashed else 'no-cache, no-store, must-revalidate')
        self.send(data, ctype)

    do_HEAD = do_GET

    def do_POST(self):
        return self.proxy()

    do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_POST


if __name__ == '__main__':
    import urllib.parse  # noqa: F401
    mimetypes.add_type('application/javascript', '.js')
    print('serving', ROOT, 'on', PORT, 'api ->', API, flush=True)
    ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
