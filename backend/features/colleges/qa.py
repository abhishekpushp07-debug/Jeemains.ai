"""Phase 42c pocket 19 (REQ-1028): the college QA sheet, NUMBERS ONLY (owner decision 14 Dec 2026: no images for agents
or the owner). Every tab of one college at 340×720 and 390×844, light and navy, through the Phase 41 fit check with
real-pixel contrast; the result is counts (CLI only, a dev tool).

    /root/.qa/bin/python -m features.colleges.qa <college-id> [--exam jee|neet] [--web DIR | --base URL] [--out DIR] [--mode story|inplace]

- The walk is fit41 itself (/app/memory/product/phase41/fit41.py, unchanged rules): ArrowRight through every tab; a tab
  fails on any scrolling box, a panel / end button off screen or under the header, cut or too-wide text, or text under
  WCAG contrast (4.5, or 3 for large text) measured on the real pixels.
- --web DIR serves a production web export (`npx expo export -p web --output-dir DIR`, the fast way) on a free local
  port; --base URL uses a running app (default: the local Expo dev server, http://localhost:3000).
- Out: <out>/<id>/ (default /app/memory/product/phase42/proof/qa): qa_<id>.json (per size + look: tabs, failing tabs,
  failures by rule (fit / contrast), tab kinds, the first few failure lines) and fit.json (every tab's result). No
  screenshots are written (fit41 runs with shots off; its contrast check reads pixels in memory only).
- Needs Playwright + Pillow (for the in-memory contrast) in their own venv (never the app's): python3 -m venv /root/.qa &&
  /root/.qa/bin/pip install playwright pillow; the system Chromium (/usr/bin/chromium) is used, no browser download.
Exit 0 when every tab passes everywhere, 1 when any fails."""
import ast
import asyncio
import functools
import http.server
import json
import os
import socket
import sys
import threading
import time
from pathlib import Path

FIT41 = Path("/app/memory/product/phase41/fit41.py")
FIT50 = Path("/app/memory/product/phase50/fit50_inplace.py")  # Phase 50: --mode inplace (a medical page's sections read in place)
CHROME = "/usr/bin/chromium"
OUT = Path("/app/memory/product/phase42/proof/qa")
SIZES = [(340, 720), (390, 844)]
LOOKS = ["light", "navy"]


def serve(root: str) -> str:
    """A tiny SPA server for a web export (unknown paths get index.html), on a free port; -> its base URL."""
    class H(http.server.SimpleHTTPRequestHandler):
        def send_head(self):
            p = self.translate_path(self.path.split("?")[0])
            if not os.path.exists(p):
                self.path = "/index.html"
            return super().send_head()

        def log_message(self, *a):
            pass
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{port}"


async def walk(cid: str, exam: str, base: str, out: Path, mode: str = "story") -> dict:
    from playwright.async_api import async_playwright
    fit = {"base": base, "out": str(out), "name": "fit", "colleges": [(cid, exam)], "looks": LOOKS, "sizes": SIZES,
           "contrast": True, "shots": False, "rows": True}
    src = FIT50 if mode == "inplace" else FIT41
    code = compile(src.read_text(), str(src), "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = await browser.new_page()
        scope = {"FIT": fit, "page": page, "__builtins__": __builtins__}
        co = eval(code, scope)
        if asyncio.iscoroutine(co):
            await co
        await browser.close()
    return json.loads((out / "fit.json").read_text())


def numbers(fit: dict) -> dict:
    """The owner decision (14 Dec 2026): numbers only, no images. Per size + look: tabs, failing tabs, and the failures
    counted by rule (fit: scrolling / off screen / cut / too wide / header; contrast), plus the tab kinds."""
    out = {}
    for tag, v in fit.items():
        rows = v.get("rows", [])
        fails = [f for r in rows for f in r.get("fails", [])]
        rule = lambda f: "contrast" if f.startswith("contrast") else "cut text" if f.startswith("cut") else "too wide" if f.startswith("wide") else \
            "scrolling" if "scrollable" in f else "header" if "header" in f else "off screen"
        by: dict = {}
        for f in fails:
            by[rule(f)] = by.get(rule(f), 0) + 1
        kinds: dict = {}
        for r in rows:
            kinds[r.get("kind", "?")] = kinds.get(r.get("kind", "?"), 0) + 1
        out[tag] = {"tabs": v["tabs"], "failing": v["failing"], "ended": v["ended"], "fails_by_rule": by,
                    "errors": sum(1 for r in rows if r.get("error")), "kinds": kinds, "first_fails": [f"{r.get('step')}: {r['fails'][0]}" for r in rows if r.get("fails")][:5]}
    return out


def main(argv: list) -> int:
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 0 if argv[:1] in (["-h"], ["--help"]) else 2
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    cid = argv[0]
    exam = opt("--exam") or ("neet" if "medical" in cid or cid.startswith(("aiims", "jipmer")) else "jee")
    base = serve(opt("--web")) if opt("--web") else (opt("--base") or "http://localhost:3000")
    out = Path(opt("--out") or OUT) / cid
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    mode = opt("--mode") or "story"
    fit = asyncio.run(walk(cid, exam, base, out, mode))
    summary = {"college": cid, "exam": exam, "mode": mode, "base": base, "seconds": round(time.time() - t0), "variants": numbers(fit)}
    if mode == "inplace":
        for k, v in fit.items():
            summary["variants"][k]["opens_ms"] = v.get("opens_ms", [])
    summary["ok"] = all(v["failing"] == 0 and v["ended"] and v["tabs"] > 1 for v in summary["variants"].values())
    path = out / (f"qa_{cid}.json" if mode == "story" else f"qa_{cid}_{mode}.json")
    path.write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    for k, v in summary["variants"].items():
        print(f"{k}: {v['tabs']} tabs, failing {v['failing']} {v['fails_by_rule'] or ''}" + ("" if v["ended"] else ", NO END TAB"))
    print(f"QA numbers: {path} ({summary['seconds']} s) -> {'OK' if summary['ok'] else 'FAILING'}")
    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
