"""Phase 1 checker + owner screenshots (pocket z, x, y).

Serves a production web export (default /tmp/wc_dist) on localhost with an SPA fallback, then drives it in Chrome:
- screenshots: Home (dark/light × 390/340 × JEE/NEET), chooser (dark/light), Me (dark/light) → memory/product/phase1/shots/
- fit check (Q-6): any visible text/control cut or off-screen on chooser, Home, Quiz, Rank, Me at 390×844 and 340×720
- isolation check (Q-8): every request host and the visible page text, looking for the old app's name/hosts

Usage: /tmp/tools/bin/python scripts/phase1_shots.py [dist_dir]
Needs: pip install playwright (in a throwaway venv) and a Chrome binary.
"""
import asyncio
import functools
import http.server
import json
import os
import sys
import threading
from pathlib import Path

from playwright.async_api import async_playwright

DIST = sys.argv[1] if len(sys.argv) > 1 else "/tmp/wc_dist"
OUT = Path("/app/memory/product/phase1/shots")
PORT = 4173
BASE = f"http://localhost:{PORT}"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
OLD = "jee" + "live"  # the old app's name, split so this file never contains it whole


class SPA(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_head(self):
        path = self.translate_path(self.path)
        if not os.path.exists(path):
            self.path = "/index.html"
        return super().send_head()


def serve():
    handler = functools.partial(SPA, directory=DIST)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


FIT_JS = """
() => {
  const vw = window.innerWidth, vh = window.innerHeight, bad = [];
  const scrollers = [...document.querySelectorAll('div')].filter(d => { const s = getComputedStyle(d); return /(auto|scroll)/.test(s.overflowY) && d.scrollHeight > d.clientHeight; });
  for (const el of document.querySelectorAll('#root *')) {
    const s = getComputedStyle(el);
    if (s.visibility === 'hidden' || s.display === 'none' || parseFloat(s.opacity) === 0) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const text = (el.childElementCount === 0 ? el.textContent : '').trim();
    const control = el.getAttribute('role') === 'button' || el.getAttribute('role') === 'tab';
    if (!text && !control) continue;
    const inScroller = scrollers.some(sc => sc.contains(el));
    if (r.left < -0.5 || r.right > vw + 0.5) bad.push({ why: 'off-screen-x', text: text || el.getAttribute('aria-label'), l: r.left, r: r.right });
    if (!inScroller && (r.top < -0.5 || r.bottom > vh + 0.5)) bad.push({ why: 'off-screen-y', text: text || el.getAttribute('aria-label'), t: r.top, b: r.bottom });
    if (text && el.scrollWidth > el.clientWidth + 1 && s.overflow !== 'visible') bad.push({ why: 'cut-x', text, sw: el.scrollWidth, cw: el.clientWidth });
    if (text && s.webkitLineClamp && s.webkitLineClamp !== 'none' && el.scrollHeight > el.clientHeight + 1) bad.push({ why: 'clamped', text });
  }
  return bad;
}
"""


async def open_page(browser, scheme, w, h, exam=None, look="system", requests=None):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, color_scheme=scheme, device_scale_factor=2)
    init = "localStorage.clear();"
    if exam:
        init += f"localStorage.setItem('witcards.exam', JSON.stringify('{exam}'));"
    init += f"localStorage.setItem('witcards.look', JSON.stringify('{look}'));"
    await ctx.add_init_script(f"if (!sessionStorage.getItem('wc-init')) {{ {init} sessionStorage.setItem('wc-init','1'); }}")
    page = await ctx.new_page()
    if requests is not None:
        page.on("request", lambda r: requests.append(r.url))
    return ctx, page


async def settle(page, test_id):
    await page.get_by_test_id(test_id).first.wait_for(timeout=30000)
    await page.wait_for_timeout(1600)


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    httpd = serve()
    report = {"fit": {}, "requests_old_host": [], "text_old_name": [], "shots": []}
    requests: list[str] = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for scheme in ("dark", "light"):
            for (w, h) in ((390, 844), (340, 720)):
                # chooser
                ctx, page = await open_page(browser, scheme, w, h, requests=requests)
                await page.goto(BASE + "/")
                await settle(page, "chooser-jee")
                report["fit"][f"chooser_{scheme}_{w}"] = await page.evaluate(FIT_JS)
                if w == 340:
                    (OUT / "fit").mkdir(exist_ok=True)
                    await page.screenshot(path=str(OUT / "fit" / f"chooser_{scheme}_340.png"))
                if w == 390:
                    f = OUT / f"chooser_{scheme}_390.png"
                    await page.screenshot(path=str(f)); report["shots"].append(str(f))
                await ctx.close()
                for exam in ("JEE", "NEET"):
                    ctx, page = await open_page(browser, scheme, w, h, exam=exam, requests=requests)
                    await page.goto(BASE + "/")
                    await settle(page, "home-rank-card-subtitle")
                    f = OUT / f"home_{scheme}_{w}_{exam.lower()}.png"
                    await page.screenshot(path=str(f)); report["shots"].append(str(f))
                    report["fit"][f"home_{scheme}_{w}_{exam}"] = await page.evaluate(FIT_JS)
                    text = await page.evaluate("document.body.innerText")
                    if OLD in text.lower():
                        report["text_old_name"].append(f"home_{scheme}_{w}_{exam}")
                    for tab, tid in (("quiz", "quiz-title"), ("rank", "rank-title"), ("me", "me-title")):
                        await page.get_by_test_id(f"tab-{tab}").click()
                        await settle(page, tid)
                        report["fit"][f"{tab}_{scheme}_{w}_{exam}"] = await page.evaluate(FIT_JS)
                        if OLD in (await page.evaluate("document.body.innerText")).lower():
                            report["text_old_name"].append(f"{tab}_{scheme}_{w}_{exam}")
                        if exam == "JEE" and tab != "me":
                            (OUT / "fit").mkdir(exist_ok=True)
                            await page.screenshot(path=str(OUT / "fit" / f"{tab}_{scheme}_{w}.png"))
                        if tab == "me" and w == 340 and exam == "NEET":
                            (OUT / "fit").mkdir(exist_ok=True)
                            await page.screenshot(path=str(OUT / "fit" / f"me_{scheme}_340.png"))
                        if tab == "me" and w == 390 and exam == "JEE":
                            f = OUT / f"me_{scheme}_390.png"
                            await page.screenshot(path=str(f)); report["shots"].append(str(f))
                    await ctx.close()
        await browser.close()
    httpd.shutdown()
    report["requests_old_host"] = [u for u in requests if OLD in u.lower()]
    report["request_hosts"] = sorted({u.split("/")[2] for u in requests if "://" in u})
    report["fit_issue_count"] = sum(len(v) for v in report["fit"].values())
    (OUT / "check_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k != "fit"}, indent=2))
    for k, v in report["fit"].items():
        if v:
            print("FIT", k, v[:5])


if __name__ == "__main__":
    asyncio.run(main())
