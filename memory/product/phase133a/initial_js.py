"""Q-13301 meter: KB brotli of the JS a production web export loads before the first screen.
Initial = the <script> tags in index.html (runtime + common + entry) plus the async chunk(s) of the first route,
which are listed by argument (the route chunks fetched before Home paints, recorded by firstpaint_js.mjs).
Usage: python initial_js.py <export dir> [extra chunk basenames...]"""
import gzip
import json
import re
import sys
from pathlib import Path

import brotli

d = Path(sys.argv[1])
html = (d / "index.html").read_text()
tags = re.findall(r'<script src="([^"]+\.js)"', html)
extra = sys.argv[2:]
rows = []
for src in tags + [f"/_expo/static/js/web/{x}" for x in extra]:
    b = (d / src.lstrip("/")).read_bytes()
    rows.append({"file": src.rsplit("/", 1)[-1], "raw": len(b), "gz": len(gzip.compress(b, 9)), "br": len(brotli.compress(b, quality=11))})
tot = {k: round(sum(r[k] for r in rows) / 1024) for k in ("raw", "gz", "br")}
print(json.dumps({"files": [{**r, **{k: round(r[k] / 1024) for k in ("raw", "gz", "br")}} for r in rows], "total_kb": tot}, indent=1))
