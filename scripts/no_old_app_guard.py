"""Pocket y: the no-old-app guard. Fails (exit 1) if the live Wit Cards code, config or web build mentions the
old app's name or any of its hosts. The read-only reference folder is skipped on purpose.

Usage: python scripts/no_old_app_guard.py [web_export_dir]
"""
import re
import sys
from pathlib import Path

ROOT = Path("/app")
NAME = re.compile("jee" + "live", re.IGNORECASE)  # split so this file never holds the word whole
LIVE = [
    ROOT / "frontend/app", ROOT / "frontend/src", ROOT / "frontend/app.json", ROOT / "frontend/package.json",
    ROOT / "frontend/.env", ROOT / "frontend/metro.config.js", ROOT / "frontend/tsconfig.json",
    ROOT / "backend", ROOT / "scripts",
]
SKIP_PARTS = {"__pycache__", "node_modules", ".metro-cache", "e1_tests"}  # e1_tests: the CTO audit suite, which reads the reference to compare
TEXT = {".ts", ".tsx", ".js", ".json", ".py", ".env", ".txt", ".md", ".ini", ""}


def files(path: Path):
    if path.is_file():
        yield path
        return
    for p in path.rglob("*"):
        if p.is_file() and not SKIP_PARTS.intersection(p.parts) and (p.suffix in TEXT or p.name.startswith(".env")):
            yield p


def scan(paths):
    hits = []
    for base in paths:
        if not base.exists():
            continue
        for f in files(base):
            try:
                for n, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
                    if NAME.search(line):
                        hits.append(f"{f}:{n}: {line.strip()[:120]}")
            except OSError:
                pass
    return hits


if __name__ == "__main__":
    targets = list(LIVE)
    if len(sys.argv) > 1:
        targets.append(Path(sys.argv[1]))
    found = scan(targets)
    for h in found:
        print("HIT", h)
    print(f"no-old-app guard: {len(found)} hit(s) in {len(targets)} live paths")
    sys.exit(1 if found else 0)
