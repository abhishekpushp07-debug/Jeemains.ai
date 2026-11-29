import asyncio, os, re, sys
from playwright.async_api import async_playwright

BASE = os.environ.get("EXPO_PUBLIC_BACKEND_URL", "https://revise-offline--6pwtbzuy.preview.emergentagent.com")
ATTEMPT = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"

sys.path.insert(0, "/app/tests")
import shine_helpers
shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"

RESULTS = {"D1": None, "D2": None, "D3": None, "D4": None, "E": [], "F": []}

async def guard(route):
    req = route.request
    if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
        await route.fallback(); return
    await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844})
        await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: print(f"PAGEERR: {e}"))

        await page.goto(BASE + "/")
        await shine_helpers.sign_in(page, board=False, width=390)
        print("signed in")

        # ============ D1: set lock by hand, open result ============
        try:
            await page.evaluate(f"localStorage.setItem('share_gate.{ATTEMPT}','true')")
            await page.goto(f"{BASE}/result/{ATTEMPT}")
            await page.wait_for_selector('[data-testid="result-marks"]', timeout=12000)
            await page.wait_for_selector('[data-testid="result-marks-score"]', timeout=3000)
            await page.wait_for_selector('[data-testid="result-marks-view"]', timeout=3000)
            # no share-gate for the first ~4 s
            await page.wait_for_timeout(3800)
            no_gate = await page.query_selector('[data-testid="share-gate"]')
            assert no_gate is None, "share-gate appeared before ~5s"
            # it must appear by itself at ~5s
            await page.wait_for_selector('[data-testid="share-gate"]', timeout=4000)
            await page.click('[data-testid="share-gate-later"]', force=True)
            await page.wait_for_selector('[data-testid="result-analysis-panel"]', timeout=6000)
            key_val = await page.evaluate(f"localStorage.getItem('share_gate.{ATTEMPT}')")
            assert key_val is None, f"key still {key_val!r} after later"
            RESULTS["D1"] = "PASS"
        except Exception as e:
            RESULTS["D1"] = f"FAIL: {e}"

        # ============ D2: reload, click view -> gate immediately; Escape -> Analysis ============
        try:
            await page.evaluate(f"localStorage.setItem('share_gate.{ATTEMPT}','true')")
            await page.goto(f"{BASE}/result/{ATTEMPT}")
            await page.wait_for_selector('[data-testid="result-marks-view"]', timeout=10000)
            await page.click('[data-testid="result-marks-view"]', force=True)
            await page.wait_for_selector('[data-testid="share-gate"]', timeout=2000)
            await page.keyboard.press("Escape")
            await page.wait_for_selector('[data-testid="result-analysis-panel"]', timeout=6000)
            key_val = await page.evaluate(f"localStorage.getItem('share_gate.{ATTEMPT}')")
            assert key_val is None, f"key still {key_val!r} after Escape"
            RESULTS["D2"] = "PASS"
        except Exception as e:
            RESULTS["D2"] = f"FAIL: {e}"

        # ============ D3: reload, back before pop-up -> key STILL 'true' ============
        try:
            await page.evaluate(f"localStorage.setItem('share_gate.{ATTEMPT}','true')")
            await page.goto(f"{BASE}/result/{ATTEMPT}")
            await page.wait_for_selector('[data-testid="result-back-button"]', timeout=10000)
            await page.wait_for_timeout(500)
            await page.click('[data-testid="result-back-button"]', force=True)
            await page.wait_for_timeout(1500)
            # key should still be true
            key_val = await page.evaluate(f"localStorage.getItem('share_gate.{ATTEMPT}')")
            assert key_val == "true", f"key became {key_val!r} on back before pop-up"
            RESULTS["D3"] = "PASS"
            # cleanup
            await page.evaluate(f"localStorage.removeItem('share_gate.{ATTEMPT}')")
        except Exception as e:
            RESULTS["D3"] = f"FAIL: {e}"

        # ============ D4: no key -> opens straight on Analysis, no marks, no gate even after 6s ============
        try:
            await page.evaluate(f"localStorage.removeItem('share_gate.{ATTEMPT}')")
            await page.goto(f"{BASE}/result/{ATTEMPT}")
            await page.wait_for_selector('[data-testid="result-analysis-panel"]', timeout=12000)
            no_marks = await page.query_selector('[data-testid="result-marks"]')
            assert no_marks is None, "result-marks showed when key was absent"
            await page.wait_for_timeout(6000)
            no_gate = await page.query_selector('[data-testid="share-gate"]')
            assert no_gate is None, "share-gate showed when key was absent"
            RESULTS["D4"] = "PASS"
        except Exception as e:
            RESULTS["D4"] = f"FAIL: {e}"

        # ============ E: /exam/jee-main at 390 and screenshot at 320 ============
        try:
            await page.goto(BASE + "/exam/jee-main")
            await page.wait_for_selector('[data-testid="jee-high-chance"]', timeout=12000)
            # look banner (owner's preview ON)
            look = await page.query_selector('[data-testid="jee-hc-look"]')
            RESULTS["E"].append(f"jee-hc-look present: {look is not None}")
            sw = await page.query_selector('[data-testid="jee-hc-preview"]')
            RESULTS["E"].append(f"jee-hc-preview switch present: {sw is not None}")
            label = await page.text_content('[data-testid="jee-high-chance"]') or ""
            RESULTS["E"].append(f"big button text contains 'High chance': {'High chance' in label}")
            for tid in ("exam-destination-pyq", "exam-destination-chapters", "exam-destination-physics",
                        "exam-destination-chemistry", "exam-destination-mathematics", "exam-destination-aits",
                        "exam-destination-history"):
                el = await page.query_selector(f'[data-testid="{tid}"]')
                RESULTS["E"].append(f"{tid}: {'ok' if el else 'MISSING'}")
            # horizontal overflow check (document scrollWidth vs viewport)
            overflow = await page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            RESULTS["E"].append(f"horizontal overflow @390: {overflow}px")

            # Click preview switch -> soon mode
            await page.click('[data-testid="jee-hc-preview"]', force=True)
            await page.wait_for_timeout(600)
            soon = await page.query_selector('[data-testid="jee-high-chance-soon"]')
            RESULTS["E"].append(f"after preview-off: jee-high-chance-soon present: {soon is not None}")
            await page.click('[data-testid="jee-high-chance"]', force=True)
            await page.wait_for_timeout(500)
            note = await page.query_selector('[data-testid="jee-hc-note"]')
            RESULTS["E"].append(f"jee-hc-note shown in soon mode: {note is not None}")
            sheet = await page.query_selector('[data-testid="jee-hc-makeup"]')
            RESULTS["E"].append(f"no sheet opened in soon mode: {sheet is None}")

            # switch back ON
            await page.click('[data-testid="jee-hc-preview"]', force=True)
            await page.wait_for_timeout(600)
            await page.click('[data-testid="jee-high-chance"]', force=True)
            await page.wait_for_selector('[data-testid="jee-hc-count-value"]', timeout=5000)
            count_val = await page.text_content('[data-testid="jee-hc-count-value"]') or ""
            RESULTS["E"].append(f"jee-hc-count-value='{count_val.strip()}'")
            makeup = await page.text_content('[data-testid="jee-hc-makeup"]') or ""
            RESULTS["E"].append(f"jee-hc-makeup text (compact): {' '.join(makeup.split())[:120]}")
            mtime = await page.query_selector('[data-testid="jee-hc-makeup-time"]')
            mtime_txt = (await mtime.text_content() if mtime else "") or ""
            RESULTS["E"].append(f"jee-hc-makeup-time='{mtime_txt.strip()}'")

            # width 320 screenshot + overflow check
            await page.set_viewport_size({"width": 320, "height": 568})
            await page.goto(BASE + "/exam/jee-main")
            await page.wait_for_selector('[data-testid="jee-high-chance"]', timeout=10000)
            overflow320 = await page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            RESULTS["E"].append(f"horizontal overflow @320: {overflow320}px")
            await page.screenshot(path="/tmp/jee_main_320.png", quality=40, full_page=False)
            await page.set_viewport_size({"width": 390, "height": 844})
        except Exception as e:
            RESULTS["E"].append(f"E EXC: {e}")

        # ============ F: /high-chance/physics ============
        try:
            await page.goto(BASE + "/high-chance/physics")
            await page.wait_for_selector('[data-testid="hc-hero-title"]', timeout=12000)
            hero = await page.text_content('[data-testid="hc-hero-title"]') or ""
            RESULTS["F"].append(f"hc-hero-title='{hero.strip()}'")
            for tid in ("hc-way-random", "hc-way-pick", "hc-count-value", "hc-random-time"):
                el = await page.query_selector(f'[data-testid="{tid}"]')
                RESULTS["F"].append(f"{tid}: {'ok' if el else 'MISSING'}")
            await page.click('[data-testid="hc-way-pick"]', force=True)
            await page.wait_for_timeout(600)
            # No options anywhere
            options = await page.query_selector_all('[data-testid*="option-"]')
            RESULTS["F"].append(f"options anywhere: {len(options)}")
            # Find chapter labels
            chapters = await page.query_selector_all('[data-testid*="-chapter"]')
            RESULTS["F"].append(f"chapter labels count: {len(chapters)}")
            # Tick two cards
            cards = await page.query_selector_all('[data-testid^="choice-q-"]')
            RESULTS["F"].append(f"choice-q-* cards found: {len(cards)}")
            if len(cards) >= 2:
                await cards[0].click(force=True)
                await page.wait_for_timeout(200)
                await cards[1].click(force=True)
                await page.wait_for_timeout(300)
                bar = await page.text_content('[data-testid="hc-bar-count"]') or ""
                RESULTS["F"].append(f"hc-bar-count='{bar.strip()}'")
                await page.click('[data-testid="hc-bar-go"]', force=True)
                await page.wait_for_selector('[data-testid="hc-makeup"]', timeout=4000)
                mk = await page.text_content('[data-testid="hc-makeup"]') or ""
                RESULTS["F"].append(f"hc-makeup after bar-go: {' '.join(mk.split())[:120]}")
                # Close WITHOUT pressing Haan, mock banao
                back = await page.query_selector('[data-testid="hc-sheet-back"]')
                if back:
                    await back.click(force=True)
                    RESULTS["F"].append("hc-sheet-back clicked (no mock-make)")
                else:
                    RESULTS["F"].append("hc-sheet-back MISSING")

            # BITSAT page keeps its own hub, no jee-high-chance
            await page.goto(BASE + "/exam/bitsat")
            await page.wait_for_selector('[data-testid="exam-hub-title"]', timeout=10000)
            jhc = await page.query_selector('[data-testid="jee-high-chance"]')
            RESULTS["F"].append(f"/exam/bitsat has exam-hub-title and NO jee-high-chance: {jhc is None}")
        except Exception as e:
            RESULTS["F"].append(f"F EXC: {e}")

        await browser.close()

    print("==== RESULTS ====")
    for k, v in RESULTS.items():
        if isinstance(v, list):
            print(f"[{k}]")
            for line in v:
                print(f"  - {line}")
        else:
            print(f"[{k}] {v}")

asyncio.run(main())
