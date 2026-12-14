# Phase 40 functional proof (JRN-537..543): pause, hold, links, swipe-down close, seen + resume + grey rings, offline,
# Reduce Motion. Touch-emulated, 390×844. Prints one line per check.
import json
base = "https://rapid-rank--8vhe42xh.expo.preview.emergentagent.com"
out = {}
ctx = await page.context.browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
p = await ctx.new_page()
cdp = await ctx.new_cdp_session(p)
go = "(u) => { window.history.pushState({}, '', u); window.dispatchEvent(new PopStateEvent('popstate', { state: {} })); }"
place = lambda: p.evaluate("() => document.querySelector('[data-testid=college-story-place]')?.textContent")
fill = lambda: p.evaluate("() => { const e = document.querySelector('[data-testid=college-story-seg-fill]'); return e ? getComputedStyle(e).animationPlayState : null; }")
async def drag(x0, y0, x1, y1, steps=10, ms=240):
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y0}]})
    for s in range(1, steps + 1):
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * s / steps, "y": y0 + (y1 - y0) * s / steps}]})
        await p.wait_for_timeout(ms / steps)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
try:
    await p.goto(base + "/colleges/test-engineering")
    await p.get_by_test_id("college-rings").wait_for(timeout=90000); await p.wait_for_timeout(1500)
    # 1. a link inside a tab runs and does not change the tab
    await p.evaluate(go, "/colleges/story/test-engineering?s=updates"); await p.get_by_test_id("college-story-place").wait_for(); await p.wait_for_timeout(1200)
    while not await p.get_by_test_id("college-story-update-0").count():
        await p.keyboard.press("ArrowRight"); await p.wait_for_timeout(400)
    b = await place()
    async with ctx.expect_page(timeout=8000) as pop:
        await p.get_by_test_id("college-story-update-0").tap()
    newp = await pop.value; out["link_opens"] = newp.url[:60]; await newp.close()
    await p.wait_for_timeout(600); out["link_keeps_tab"] = (b, await place())
    # 2. pause button freezes the bar, play resumes
    out["bar_running"] = await fill()
    await p.get_by_test_id("college-story-pause").tap(); await p.wait_for_timeout(500)
    out["bar_after_pause"] = await fill(); await p.get_by_test_id("college-story-pause").tap(); await p.wait_for_timeout(300)
    out["bar_after_play"] = await fill()
    # 3. hold pauses until release
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 300, "y": 600}]})
    await p.wait_for_timeout(900); out["bar_while_held"] = await fill(); out["place_held"] = await place()
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); await p.wait_for_timeout(400)
    out["bar_after_release"] = await fill(); out["place_after_release"] = await place()
    # 4. background pauses (page hidden)
    await cdp.send("Emulation.setFocusEmulationEnabled", {"enabled": False})
    await p.evaluate("() => { Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }")
    await p.wait_for_timeout(500); out["bar_in_background"] = await fill()
    await p.evaluate("() => { Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }")
    await p.wait_for_timeout(500); out["bar_back"] = await fill()
    # 5. swipe down closes to the cover
    await drag(195, 300, 200, 700); await p.wait_for_timeout(1200)
    out["swipe_down_closed"] = await p.get_by_test_id("college-story-viewer").count() == 0 and await p.get_by_test_id("college-rings").count() > 0
    # 6. watch the first 3 sections, close, reopen: resumes at section 4, rings 1-3 grey
    await p.get_by_test_id("college-ring-campus").tap(); await p.get_by_test_id("college-story-place").wait_for(); await p.wait_for_timeout(600)
    for _ in range(40):
        t = await place()
        if t and "Story 4 /" in t: break
        await p.wait_for_timeout(2100)  # each tab in front > 2 s: seen
        await p.keyboard.press("ArrowRight"); await p.wait_for_timeout(500)
    await p.get_by_test_id("college-story-close").tap(); await p.wait_for_timeout(1200)
    out["rings_seen"] = [await p.get_by_test_id(f"college-ring-{k}-seen").count() for k in ["campus", "campus_life", "hostel_life", "about"]]
    await p.get_by_test_id("college-hero-open").tap(); await p.get_by_test_id("college-story-place").wait_for(); await p.wait_for_timeout(600)
    out["resume_place"] = await place()
    await p.keyboard.press("Escape"); await p.wait_for_timeout(800)
    # 7. offline: test-medical viewed before opens from the phone; a new college shows the glass error + Retry
    await p.evaluate(go, "/colleges/story/test-medical"); await p.get_by_test_id("college-story-place").wait_for(); await p.wait_for_timeout(2500)
    await p.keyboard.press("Escape"); await p.wait_for_timeout(600)
    await p.goto(base + "/colleges/test-engineering"); await p.get_by_test_id("college-rings").wait_for(timeout=60000); await p.wait_for_timeout(800)
    await ctx.set_offline(True)
    await p.evaluate(go, "/colleges/story/test-medical"); await p.wait_for_timeout(2500)
    out["offline_viewed"] = await place()
    out["offline_photo"] = await p.evaluate("() => { const i = document.querySelector('[data-testid=college-story-photo] img'); return i ? [i.complete, i.naturalWidth] : null; }")
    await p.keyboard.press("Escape"); await p.wait_for_timeout(600)
    await p.evaluate(go, "/colleges/story/nit-trichy"); await p.wait_for_timeout(3000)
    out["offline_new"] = [await p.get_by_test_id("college-story-error").count(), await p.get_by_test_id("college-story-retry").count()]
    await ctx.set_offline(False)
    # 8. Reduce Motion: a section turn is a cross-fade (no rotateY on any face)
    await p.emulate_media(reduced_motion="reduce")
    await p.goto(base + "/colleges/story/test-engineering?s=rankings"); await p.get_by_test_id("college-story-place").wait_for(timeout=60000); await p.wait_for_timeout(1200)
    await drag(340, 420, 40, 430, steps=6, ms=160)
    rot = await p.evaluate("() => [...document.querySelectorAll('[data-testid^=college-story-face-]')].map((e) => e.style.transform || '').join('|')")
    await p.wait_for_timeout(900)
    out["reduce_motion_no_cube"] = "rotateY" not in rot; out["reduce_motion_turned_to"] = await place()
except Exception as e:
    out["error"] = str(e)[:300]
    await p.screenshot(path="/app/memory/product/phase40/func_error.jpg", type="jpeg", quality=40)
json.dump(out, open("/app/memory/product/phase40/func.json", "w"), indent=1)
for k, v in out.items(): print(k, v)
await ctx.close()
