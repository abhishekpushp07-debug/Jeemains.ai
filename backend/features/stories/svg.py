"""Phase 34a: formulas pre-rendered on our server. LaTeX → standalone SVG (MathJax in tools/latex_svg, a build tool
that never ships in the app), one variant per look (light: royal blue text, navy: white text), stored in Emergent Object
Storage under witcards/stories/svg/ by content hash (the same formula is stored once). The app gets them only through
GET /api/stories/svg/<name>."""
import hashlib
import json
import subprocess
from pathlib import Path

import requests

from features.colleges.storage import _url, init

TOOL = Path(__file__).resolve().parents[2] / "tools" / "latex_svg"
PREFIX = "witcards/stories/svg/"
LOOKS = {"light": "#2341B0", "navy": "#FFFFFF"}  # theme.ts text colours: light pearl / Royal Navy


def _node(items: list) -> list:
    if not (TOOL / "node_modules" / "mathjax-full").exists():
        subprocess.run(["npm", "install", "--no-audit", "--no-fund", "--silent"], cwd=TOOL, check=True, timeout=300)
    p = subprocess.run(["node", "render.mjs"], cwd=TOOL, input=json.dumps(items), capture_output=True, text=True, timeout=300)
    if p.returncode:
        raise RuntimeError(f"latex renderer failed: {p.stderr[-400:]}")
    return json.loads(p.stdout)


def errors(latex: list) -> list:
    """None per formula that renders, else the TeX error (the checker's render test)."""
    return [r.get("error") for r in _node([{"latex": lx, "color": LOOKS["light"]} for lx in latex])]


def name_of(latex: str, look: str) -> str:
    return hashlib.sha256(f"{look}\n{latex}".encode()).hexdigest()[:24] + ".svg"


def ex(v) -> float:
    """MathJax sizes are "13.539ex": the number of ex (the app draws 1 ex at a fixed size)."""
    return round(float(str(v).removesuffix("ex")), 3)


def render_and_store(latex: list, stored: set, put=None) -> dict:
    """{latex: {look: {name, width, height}}}; uploads only names not in `stored`."""
    put = put or _put
    items = [{"latex": lx, "color": c, "look": look} for lx in dict.fromkeys(latex) for look, c in LOOKS.items()]
    out = {}
    for it, r in zip(items, _node(items)):
        if r.get("error"):
            raise RuntimeError(f"{it['latex']!r}: {r['error']}")
        name = name_of(it["latex"], it["look"])
        if name not in stored:
            put(PREFIX + name, r["svg"].encode())
            stored.add(name)
        out.setdefault(it["latex"], {})[it["look"]] = {"name": name, "width": ex(r["width"]), "height": ex(r["height"])}
    return out


def _put(path: str, data: bytes) -> None:
    for attempt in (0, 1):
        r = requests.put(f"{_url()}/objects/{path}", headers={"X-Storage-Key": init(force=bool(attempt)), "Content-Type": "image/svg+xml"}, data=data, timeout=60)
        if r.status_code != 404:
            break
    r.raise_for_status()


def get(name: str) -> bytes:
    for attempt in (0, 1):
        r = requests.get(f"{_url()}/objects/{PREFIX}{name}", headers={"X-Storage-Key": init(force=bool(attempt))}, timeout=(4, 8))  # bounded (phase 102 p2: was 15 s): a storage outage must not hold the thread pool
        if r.status_code != 404 or attempt:
            break
    r.raise_for_status()
    return r.content
