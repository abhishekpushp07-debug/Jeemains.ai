"""T1 probe: does the Rank Card's web share make a photo (react-native-view-shot captureRef on web)? TEST account A only."""
import asyncio, sys
sys.path.insert(0, "/app/tests")
from playwright.async_api import async_playwright  # noqa: E402
import t1_shift_rankcard_pocket5 as m  # noqa: E402  (main() guarded below)


async def run():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await m.new_ctx(b)
        await m.setup(ctx, m.WHOLE, 75, 300, m.BOARD)
        page, _ = await m.open_result(ctx)
        logs = []
        page.on("console", lambda c: logs.append(c.type + ": " + c.text[:200]))
        await page.evaluate("""() => { window.__log = []; const f = window.fetch;
          window.fetch = (u, ...a) => { if (String(u).startsWith('data:')) window.__log.push('data-uri ' + String(u).length); return f(u, ...a); };
          navigator.canShare = (d) => { window.__log.push('canShare ' + JSON.stringify(Object.keys(d || {}))); return true; };
          navigator.share = d => { window.__log.push('share files=' + (d.files || []).length + ' size=' + ((d.files || [])[0] || {}).size); return Promise.resolve(); };
          window.open = u => { window.__log.push('open ' + String(u).slice(0, 40)); return null; }; }""")
        await page.click('[data-testid="shift-rank-share"]', force=True)
        await page.wait_for_timeout(8000)
        print("LOG", await page.evaluate("() => window.__log"))
        print("CONSOLE", [l for l in logs if "error" in l.lower() or "warn" in l.lower()][:6])
        await ctx.close(); await b.close()

asyncio.run(run())
