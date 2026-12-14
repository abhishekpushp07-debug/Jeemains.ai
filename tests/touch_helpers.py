BASE = "https://rapid-rank--8vhe42xh.expo.preview.emergentagent.com"
cdp = await page.context.new_cdp_session(page)
await cdp.send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 1})

async def tap(x, y, hold_ms=60):
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    await page.wait_for_timeout(hold_ms)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    await page.wait_for_timeout(450)

async def swipe(x0, y0, x1, y1, steps=8):
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y0}]})
    for i in range(1, steps + 1):
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * i / steps, "y": y0 + (y1 - y0) * i / steps}]})
        await page.wait_for_timeout(16)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    await page.wait_for_timeout(700)

async def place():
    el = await page.query_selector('[data-testid="college-story-place"]')
    return (await el.text_content()) if el else None

async def center(tid):
    el = page.locator(f'[data-testid="{tid}"]').first
    b = await el.bounding_box()
    return (b["x"] + b["width"] / 2, b["y"] + b["height"] / 2) if b else None

async def stub_open():
    await page.evaluate("""() => { window.__opened = []; window.open = (u) => { window.__opened.push(String(u)); return null; }; }""")

async def opened():
    return await page.evaluate("() => (window.__opened||[]).splice(0)")

async def go(path):
    await page.goto(BASE + path)
    await page.wait_for_selector('[data-testid="college-story-place"]', timeout=30000)
    await page.wait_for_timeout(1200)
    await stub_open()
