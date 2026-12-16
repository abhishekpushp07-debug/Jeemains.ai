"""Phase 51 (CTO decision 2b): read a JavaScript-only OFFICIAL page as text with headless Chromium.

robots.txt is checked first through net.allowed (same honest User-Agent as every other read), at most 1 page a second,
nothing is clicked or submitted. The rendered text is cached by URL (data/colleges/drafts/rendered/) and then goes
through the same fee verifier as any other document.
    /root/.qa/bin/python -m features.colleges.research.render URL      # prints the rendered text
"""
import hashlib
import subprocess
import sys
import time
from pathlib import Path

DIR = Path(__file__).resolve().parents[3] / "data" / "colleges" / "drafts" / "rendered"
UA = "Mozilla/5.0 (compatible; WitCardsResearch/1.0; Wit Cards study app, low-rate college research; +mailto:support@witcards.app)"


def _path(url: str) -> Path:
    return DIR / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".txt")


def text(url: str) -> str:
    """Rendered page text (cached). Raises net.Unreachable when robots.txt does not allow it."""
    from features.colleges.research import net
    if not net.allowed(url):
        raise net.Unreachable(url, "robots.txt does not allow it")
    p = _path(url)
    if p.exists():
        return p.read_text()
    r = subprocess.run(["nice", "/root/.qa/bin/python", "-m", "features.colleges.research.render", url], capture_output=True, timeout=120,
                       cwd=str(Path(__file__).resolve().parents[3]))
    if r.returncode != 0:
        raise net.Unreachable(url, f"render failed: {r.stderr.decode('utf-8', 'ignore')[-160:]}")
    DIR.mkdir(parents=True, exist_ok=True)
    p.write_text(r.stdout.decode("utf-8", "ignore"))
    return p.read_text()


def _render(url: str) -> str:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        from features.colleges.qa import CHROME
        b = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-dev-shm-usage"])
        pg = b.new_page(user_agent=UA)
        pg.goto(url, wait_until="networkidle", timeout=60000)
        time.sleep(1.0)
        t = pg.inner_text("body")
        b.close()
    return t


if __name__ == "__main__":
    sys.stdout.write(_render(sys.argv[1]))
