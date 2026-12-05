# Speed probe (read only): how long the key screens take on the preview, signed in as TEST A (9000004281).
#   python3 /app/lean/speed_probe.py [label]      -> /app/lean/speed_<label>.json + one short table
# Per screen, opened cold (new browser, empty storage) and warm (same browser, second open):
#   ready = page open -> the screen's own element visible; boot = page open -> first /api call (JS start-up);
#   data = ready - boot (what the server, the website and caching decide); n = /api calls before ready;
#   slow = the 3 slowest calls (ms, and the website's part from Server-Timing when sent).
# Every non-GET to the website outside sign-in is stopped (418): nothing is written.
import asyncio, json, sys, time
from playwright.async_api import async_playwright
sys.path.insert(0, "/app/lean")
from ctx import cap  # noqa: E402

LABEL = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else "now"
BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
RESULT = "9a9fae60-016a-43be-9f33-d9a76332c5a4"
SCREENS = [  # name, path, the element that says the screen is there
    ("home", "/", '[data-testid="home-tile-score200"]'),
    ("my_tests", "/tests", '[data-testid^="attempt-container-"]'),
    ("chapters", "/catalogue?slug=jee-main&kind=chapters", '[data-testid^="set-row-"]'),
    ("score200", "/score200", '[data-testid="s200-scroll"]'),
    ("matched", "/matched", '[data-testid="matched-screen"]'),
    ("rank", "/rank", '[data-testid="rank-screen"]'),
    ("result", f"/result/{RESULT}", '[data-testid="result-tab-solutions"]'),
]


def server_part(h):
    st = h.get("server-timing", "")
    parts = {p.split(";")[0].strip(): p for p in st.split(",") if p.strip()}
    out = {}
    for k, p in parts.items():
        if "dur=" in p:
            try:
                out[k] = round(float(p.split("dur=")[1].split(";")[0]))
            except ValueError:
                pass
    return out


async def sign_in(page):
    await page.goto(BASE)
    await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=90000)
    await page.fill('[data-testid="entry-phone-input"]', "9000004281")
    await page.fill('[data-testid="entry-pin-input"]', "4281")
    await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
    await page.click('[data-testid="entry-continue-button"]')
    await page.wait_for_selector('[data-testid="home-tile-score200"]', timeout=60000)


async def measure(ctx, name, path, ready):
    page = await ctx.new_page()
    calls, t0 = {}, [0.0]

    def on_req(r):
        if "/api/" in r.url:
            calls[r] = {"start": time.time() - t0[0], "path": r.url.split("/api/")[1].split("?")[0][:70]}

    async def on_resp(r):
        c = calls.get(r.request)
        if c is not None:
            c["end"] = time.time() - t0[0]
            c["server"] = server_part(await r.all_headers())
    page.on("request", on_req)
    page.on("response", lambda r: asyncio.ensure_future(on_resp(r)))
    t0[0] = time.time()
    await page.goto(BASE + path)
    ok = True
    try:
        await page.wait_for_selector(ready, state="attached", timeout=60000)
    except Exception:  # noqa: BLE001
        ok = False
    t_ready = time.time() - t0[0]
    await asyncio.sleep(0.3)
    before = [c for c in calls.values() if c["start"] <= t_ready]
    boot = min((c["start"] for c in before), default=t_ready)
    slow = sorted((c for c in before if "end" in c), key=lambda c: c["start"] - c["end"])[:3]
    await page.close()
    return {"screen": name, "ok": ok, "ready_ms": round(t_ready * 1000), "boot_ms": round(boot * 1000), "data_ms": round((t_ready - boot) * 1000),
            "api_calls": len(before), "slow": [{"path": c["path"], "ms": round((c["end"] - c["start"]) * 1000), "server": c.get("server", {})} for c in slow]}


async def main():
    out = {"label": LABEL, "at": time.strftime("%Y-%m-%d %H:%M:%S"), "cold": [], "warm": []}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for name, path, ready in SCREENS:
            ctx = await b.new_context(viewport={"width": 390, "height": 844})

            async def guard(route):
                r = route.request
                if r.method != "GET" and "/api/jl/auth" not in r.url:
                    await route.fulfill(status=418, body="{}")
                else:
                    await route.continue_()
            await ctx.route("**/api/jl/**", guard)
            sp = await ctx.new_page()
            await sign_in(sp)
            await sp.close()
            out["cold"].append(await measure(ctx, name, path, ready))
            out["warm"].append(await measure(ctx, name, path, ready))
            await ctx.close()
        await b.close()
    json.dump(out, open(f"/app/lean/speed_{LABEL}.json", "w"), indent=1)
    rows = ["screen     | cold ready boot data n | warm ready boot data n | slowest call (cold)"]
    for c, w in zip(out["cold"], out["warm"]):
        s = c["slow"][0] if c["slow"] else {}
        rows.append(f"{c['screen']:<10} | {c['ready_ms']:>5} {c['boot_ms']:>5} {c['data_ms']:>5} {c['api_calls']:>2} | {w['ready_ms']:>5} {w['boot_ms']:>5} {w['data_ms']:>5} {w['api_calls']:>2} | "
                    f"{s.get('path', '')} {s.get('ms', '')}ms {s.get('server', '')}" + ("" if c["ok"] and w["ok"] else "  (NOT READY)"))
    print(cap("\n".join(rows), 3000))

if __name__ == "__main__":
    asyncio.run(main())
