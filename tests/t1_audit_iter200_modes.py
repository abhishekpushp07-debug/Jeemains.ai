# Modes for t1_audit_iter200.py
import asyncio

async def tabs(page, h):
    await h.discover(page, "home")
    for t in ["rank", "rapid", "tests", "mission", "index"]:
        await page.click(h.tid("tab-" + t), force=True); await asyncio.sleep(3)
        await h.discover(page, "tab_" + t)
        print(f"--- url {page.url}")

async def scoped(page, root):
    return await page.evaluate("""(root) => { const r = document.querySelector('[data-testid="'+root+'"]'); if (!r) return [];
      return Array.from(r.querySelectorAll('[data-testid]')).filter(e => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; }).map(e => e.dataset.testid); }""", root)

async def rtext(page, root):
    return await page.evaluate("(root) => (document.querySelector('[data-testid=\"'+root+'\"]')||document.body).innerText", root)

async def rank(page, h):
    await page.click(h.tid("tab-rank"), force=True); await page.wait_for_selector(h.tid("rank-screen"), timeout=20000); await asyncio.sleep(2)
    t = await rtext(page, "rank-screen")
    h.check("rank title", "Rank & college world" in t, t[:80])
    h.check("rank landing no predictor", "predictor" not in t.lower())
    for tool in ["rank", "cutoff", "target", "college", "compare", "dream"]:
        await page.click(h.tid(f"rank-tool-{tool}"), force=True); await asyncio.sleep(2.5)
        # fill sample inputs if present
        for inp, val in [("rp-marks-input", "180"), ("rank-marks-input", "180"), ("cut-score-input", "180")]:
            loc = page.locator(h.tid("rank-screen") + " " + h.tid(inp))
            if await loc.count() and await loc.first.is_visible():
                await loc.first.fill(val); await asyncio.sleep(0.5)
        for go in ["rp-show", "rank-show"]:
            loc = page.locator(h.tid(go))
            if await loc.count() and await loc.first.is_visible():
                await loc.first.click(force=True); await asyncio.sleep(4); break
        t = await rtext(page, "rank-screen")
        ids = await scoped(page, "rank-screen")
        pdfs = [i for i in ids if i.endswith("-pdf")]
        print(f"--- tool {tool}: pdf={pdfs} ids={[i for i in ids if not i.startswith('rank-tool')][:60]}")
        print(f"--- tool {tool} overflow:", await h.overflow(page))
        h.check(f"tool {tool} no predictor", "predictor" not in t.lower(), [l for l in t.split(chr(10)) if 'redictor' in l][:3])
        h.check(f"tool {tool} no error", not any(i.endswith("-error") for i in ids), [i for i in ids if i.endswith('-error')])
        if tool == "cutoff":
            h.check("cutoff note College world wala hi rule", "College world wala hi rule" in t, t[-400:])
        await h.shot(page, f"rank_{tool}")
        if pdfs:
            n0 = len(h.writes)
            async with page.expect_response(lambda r: "/api/rank/pdf" in r.url, timeout=30000) as ri:
                await page.locator(h.tid(pdfs[0])).first.click(force=True)
            r = await ri.value
            h.check(f"tool {tool} pdf responds", r.status == 200, f"{r.status} {r.url.split('/api/')[1]}")
            await asyncio.sleep(1.5)
        await page.mouse.wheel(0, -5000); await asyncio.sleep(0.5)

async def cutoff(page, h):
    await page.click(h.tid("tab-rank"), force=True); await page.wait_for_selector(h.tid("rank-screen"), timeout=20000); await asyncio.sleep(2)
    await page.click(h.tid("rank-tool-cutoff"), force=True); await asyncio.sleep(2)
    await page.click(h.tid("cut-pick"), force=True); await asyncio.sleep(2.5)
    ids = await h.ids(page, "cut-")
    print("--- after pick:", [i for i in ids if not i.startswith("cut-cat")][:50])
    await h.shot(page, "cut_sheet")
    rows = [i for i in ids if any(c.isdigit() for c in i) and i.startswith("cut-") and not i.endswith(("-name", "-sub", "-meta"))]
    if rows:
        await page.locator(h.tid(rows[0])).first.click(force=True); await asyncio.sleep(4)
    loc = page.locator(h.tid("cut-score-input"))
    if await loc.count():
        await loc.first.fill("200"); await asyncio.sleep(1)
        await page.click(h.tid("cut-apply"), force=True); await asyncio.sleep(4)
    t = await rtext(page, "rank-screen")
    ids = await scoped(page, "rank-screen")
    print("--- cutoff result ids:", [i for i in ids if i.startswith("cut-")][:60])
    print("--- overflow:", await h.overflow(page))
    h.check("cutoff note College world wala hi rule", "College world wala hi rule" in t, [l for l in t.split(chr(10)) if "Eligible" in l][:3])
    h.check("cutoff no predictor", "predictor" not in t.lower())
    await h.shot(page, "cut_result")
    if await page.locator(h.tid("cut-pdf")).count():
        async with page.expect_response(lambda r: "/api/rank/pdf" in r.url, timeout=30000) as ri:
            await page.locator(h.tid("cut-pdf")).first.click(force=True)
        r = await ri.value; h.check("cut pdf responds", r.status == 200, r.status)
    else:
        h.check("cut-pdf present", False)
    # percentile chart
    await page.mouse.wheel(0, -5000); await page.click(h.tid("rank-tool-college"), force=True); await asyncio.sleep(2)
    if await page.locator(h.tid("rank-mode-chart")).count():
        await page.click(h.tid("rank-mode-chart"), force=True); await asyncio.sleep(3)
        t = await rtext(page, "rank-screen"); h.check("percentile chart opens, no predictor", "predictor" not in t.lower())
        print("--- chart ids:", [i for i in await scoped(page, "rank-screen") if "chart" in i or "pct" in i][:20])
        await h.shot(page, "rank_chart")

async def box(page, sel):
    l = page.locator(sel).first
    return await l.bounding_box() if await l.count() else None

async def home(page, h):
    ids = await scoped(page, "home-screen")
    print("--- home ids (series/analysis):", [i for i in ids if "analysis" in i or "series" in i])
    print("--- home ids tail:", ids[100:170])
    an = [i for i in ids if "analysis" in i]
    if an:
        sel = h.tid(an[0]); b0 = await box(page, sel)
        await page.locator(sel).first.scroll_into_view_if_needed(); await asyncio.sleep(0.5); b1 = await box(page, sel)
        await page.mouse.wheel(0, 300); await asyncio.sleep(0.6); b2 = await box(page, sel)
        await page.mouse.wheel(0, -300); await asyncio.sleep(0.6); b3 = await box(page, sel)
        print("--- analysis boxes", b0, b1, b2, b3)
        ws = [round(b["width"]) for b in (b0, b1, b2, b3) if b]; hs = [round(b["height"]) for b in (b0, b1, b2, b3) if b]
        h.check("analysis button small + stable", ws and max(ws) - min(ws) <= 2 and max(hs) - min(hs) <= 2 and max(ws) < W * 0.6, (ws, hs))
    else:
        h.check("analysis button on home", False, "no analysis id on home (maybe today has no attempt)")
    tiles = ["home-tile-jee-main", "home-tile-score200", "home-tile-shift", "home-tile-choice"]
    bx = [await box(page, h.tid(t)) for t in tiles]
    print("--- tile boxes", [(round(b["x"]), round(b["y"]), round(b["width"]), round(b["height"])) for b in bx if b])
    targets = tiles + ["home-misfire-open", "home-my-tests-entry", "home-rapid-fire-entry", "home-series-cta", "home-series-view-all", "home-account-button", "home-explore-pyq", "home-explore-chapters"]
    for t in targets:
        loc = page.locator(h.tid("home-screen") + " " + h.tid(t))
        if not await loc.count():
            h.check(f"home {t} present", False); continue
        await loc.first.scroll_into_view_if_needed(); before = page.url
        await loc.first.click(force=True); await asyncio.sleep(3.5)
        after = page.url; body = await h.text(page)
        h.check(f"home {t} opens", after != before, after.replace(h.BASE, ""))
        h.check(f"home {t} no error text", "Something went wrong" not in body and "Unmatched" not in body)
        await h.shot(page, "home_to_" + t)
        print(f"--- {t} overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
        await page.go_back(); await asyncio.sleep(2.5)
        h.check(f"browser back to home from {t}", page.url.rstrip("/") == h.BASE.rstrip("/"), page.url)
        if page.url.rstrip("/") != h.BASE.rstrip("/"):
            await page.goto(h.BASE); await page.wait_for_selector(h.tid("home-screen"), timeout=60000); await asyncio.sleep(2)

async def chips(page, root):
    return await page.evaluate("""(root) => { const r = document.querySelector('[data-testid="'+root+'"]'); if (!r) return [];
      return Array.from(r.querySelectorAll('[role="tab"],[role="button"],[data-testid]')).filter(e=>e.getBoundingClientRect().width>0).map(e => (e.dataset.testid||'') + '|' + (e.innerText||'').replace(/\\n/g,' ').slice(0,30)); }""", root)

async def tests(page, h):
    await page.click(h.tid("tab-tests"), force=True); await page.wait_for_selector(h.tid("my-tests-screen"), timeout=20000); await asyncio.sleep(4)
    t = await rtext(page, "my-tests-screen"); print("--- top text:", t[:500].replace(chr(10), " | "))
    ids = await scoped(page, "my-tests-screen"); print("--- ids:", [i for i in ids if not i.startswith(("attempt-", "aits-", "mock-"))][:60])
    print("--- kinds:", (await chips(page, "my-tests-kinds"))[:20])
    print("--- exam filters:", (await chips(page, "my-tests-exam-filters"))[:12])
    print("--- overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
    await h.shot(page, "tests_top")
    kinds = await page.evaluate("() => Array.from(document.querySelectorAll('[data-testid=\"my-tests-kinds\"] [role]')).map(e=>(e.innerText||'').split('\\n')[0])")
    print("--- kind order:", kinds)
    h.check("kinds: Sab then AITS", len(kinds) > 1 and kinds[0].startswith("Sab") and "AITS" in kinds[1], kinds)
    # AITS chip
    aits = page.locator(h.tid("my-tests-kinds") + " [role]").filter(has_text="AITS")
    if await aits.count():
        await aits.first.click(force=True); await asyncio.sleep(4)
        ids = await scoped(page, "my-tests-screen"); cards = [i for i in ids if i.startswith("aits-action-")]
        print("--- aits ids:", [i for i in ids if i.startswith("aits-")][:20])
        h.check("AITS chip shows aits cards", bool(cards), len(cards))
        h.check("Aur tests dikhao hidden under AITS", "Aur tests dikhao" not in await rtext(page, "my-tests-screen"))
        await h.shot(page, "tests_aits")
        if cards:
            lab = await page.locator(h.tid(cards[0])).first.inner_text(); print("--- aits action label:", lab)
            await page.locator(h.tid(cards[0])).first.click(force=True); await asyncio.sleep(5)
            h.check("Analysis dekho -> /result/<id>", "/result/" in page.url, page.url.replace(h.BASE, ""))
            await h.shot(page, "tests_aits_result")
            await page.go_back(); await asyncio.sleep(3)
            h.check("back to My Tests", "/tests" in page.url, page.url)
    # In progress / saved tabs
    for name in ["In progress", "Saved", "Completed"]:
        tab = page.locator(h.tid("my-tests-screen") + " [role=tab]").filter(has_text=name)
        if await tab.count():
            await tab.first.click(force=True); await asyncio.sleep(3)
            body = await rtext(page, "my-tests-screen")
            h.check(f"tab {name} renders", "my-tests-error" not in await scoped(page, "my-tests-screen"), body[:120].replace(chr(10), ' '))
            await h.shot(page, "tests_tab_" + name.replace(" ", "_"))
        else:
            h.check(f"tab {name} found", False)
    # search
    await page.fill(h.tid("my-tests-search"), "Parabola"); await asyncio.sleep(2.5)
    n = len([i for i in await scoped(page, "my-tests-screen") if i.startswith(("attempt-card-", "aits-card-"))])
    print("--- search Parabola cards:", n, (await rtext(page, "my-tests-screen"))[:300].replace(chr(10), ' | '))
    if await page.locator(h.tid("my-tests-clear-search")).count(): await page.click(h.tid("my-tests-clear-search"), force=True); await asyncio.sleep(1.5)
    # compare
    if await page.locator(h.tid("compare-attempts-button")).count():
        await page.click(h.tid("compare-attempts-button"), force=True); await asyncio.sleep(2)
        sel = [i for i in await scoped(page, "my-tests-screen") if i.startswith("compare-select-")]
        print("--- compare selects:", sel[:10]); h.check("compare selection boxes appear", bool(sel), len(sel))
        await h.shot(page, "tests_compare_select")
    else:
        h.check("compare-attempts-button present", False)

async def tests2(page, h):
    await page.click(h.tid("tab-tests"), force=True); await page.wait_for_selector(h.tid("my-tests-screen"), timeout=20000); await asyncio.sleep(4)
    await page.click(h.tid("my-tests-kind-series"), force=True)
    for k in range(8):
        await asyncio.sleep(0.5); m = page.locator(h.tid("my-tests-more"))
        print("   t+%.1fs more visible:" % ((k + 1) * 0.5), bool(await m.count() and await m.first.is_visible()), "| aits cards:", len([i for i in await scoped(page, "my-tests-screen") if i.startswith("aits-card-")]))
    more = page.locator(h.tid("my-tests-more"))
    vis = await more.count() and await more.first.is_visible()
    print("--- AITS: my-tests-more visible:", vis, "label:", (await more.first.inner_text()) if vis else None)
    t = await rtext(page, "my-tests-screen"); i = t.find("Aur tests"); print("--- ctx:", t[max(0, i - 200):i + 80].replace(chr(10), " | "))
    await page.locator(h.tid("my-tests-screen")).evaluate("e => 0"); await page.mouse.wheel(0, 3000); await asyncio.sleep(1); await h.shot(page, "tests_aits_bottom")
    await page.click(h.tid("my-tests-kind-all"), force=True); await asyncio.sleep(3)
    await page.fill(h.tid("my-tests-search"), "Mock"); await asyncio.sleep(2.5)
    n = len([i for i in await scoped(page, "my-tests-screen") if i.startswith(("attempt-card-", "aits-card-", "mock-card-"))])
    h.check("search 'Mock' finds cards", n > 0, n)
    await page.click(h.tid("my-tests-clear-search"), force=True); await asyncio.sleep(2)
    sel = [i for i in await scoped(page, "my-tests-screen") if i.startswith("compare-select-") and i.count("-") == 6]
    print("--- compare selects:", sel)
    for s in sel[:2]:
        await page.locator(h.tid(s)).first.scroll_into_view_if_needed(); await page.locator(h.tid(s)).first.click(force=True); await asyncio.sleep(1.5)
    await asyncio.sleep(3)
    ids = await h.ids(page, "compare")
    print("--- compare ids:", ids[:30])
    btn = page.locator(h.tid("compare-attempts-button"))
    if await btn.count() and await btn.first.is_visible():
        await btn.first.click(force=True); await asyncio.sleep(5)
    sheet = page.locator(h.tid("compare-sheet"))
    ok = await sheet.count() and await sheet.first.is_visible()
    h.check("comparison sheet opens", ok)
    if ok:
        st = await sheet.first.inner_text(); print("--- sheet text:", st[:600].replace(chr(10), " | "))
        h.check("comparison sheet no error", "error" not in st.lower() and "went wrong" not in st.lower())
        print("--- overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
        await h.shot(page, "tests_compare_sheet")
        await page.click(h.tid("compare-close"), force=True); await asyncio.sleep(1.5)
        h.check("compare close", not await sheet.first.is_visible() if await sheet.count() else True)

async def bounded(page, root):
    return await page.evaluate("""([root, W]) => { const r = document.querySelector('[data-testid="'+root+'"]'); if (!r) return ['NO ROOT'];
      const out = []; for (const e of r.querySelectorAll('div')) { const b = e.getBoundingClientRect();
        if (b.width > 0 && b.height > 0 && b.height < 40 && (b.right > W + 1 || b.left < -1)) { let p = e, scr = false; while (p && p !== r) { const s = getComputedStyle(p); if (s.overflowX === 'auto' || s.overflowX === 'scroll') { scr = true; break; } p = p.parentElement; } if (!scr) out.push((e.dataset.testid||'div') + ' ' + Math.round(b.left) + '-' + Math.round(b.right) + ' ' + (e.innerText||'').slice(0,20)); } }
      return out.slice(0, 15); }""", [root, page.viewport_size["width"]])

async def result(page, h):
    rid = "c3aadab8-f41b-5488-a59f-0d0c938c5967"
    await page.click(h.tid("tab-tests"), force=True); await page.wait_for_selector(h.tid("my-tests-screen"), timeout=20000); await asyncio.sleep(3)
    await page.click(h.tid("my-tests-kind-series"), force=True); await asyncio.sleep(3)
    await page.click(h.tid("aits-action-" + rid), force=True)
    await page.wait_for_selector(h.tid("result-screen"), timeout=30000); await asyncio.sleep(6)
    ids = await scoped(page, "result-screen"); print("--- result ids:", [i for i in ids if not i.startswith(("a2-q", "result-subject"))][:70])
    h.check("result no error", "result-error" not in ids)
    print("--- out-of-bounds bars (analysis):", await bounded(page, "result-screen"))
    await h.shot(page, "result_top")
    for tab in ["progress", "confidence", "rank", "analysis"]:
        if await page.locator(h.tid("result-tab-" + tab)).count():
            await page.click(h.tid("result-tab-" + tab), force=True); await asyncio.sleep(3)
            b = await bounded(page, "result-screen"); txt = await rtext(page, "result-screen")
            h.check(f"result tab {tab} bounded", not b, b)
            h.check(f"result tab {tab} no error text", "went wrong" not in txt.lower() and "could not" not in txt.lower(), [l for l in txt.split(chr(10)) if "could not" in l.lower()][:2])
            await h.shot(page, "result_" + tab)
    dl = page.locator(h.tid("a2-download-report"))
    if await dl.count():
        await dl.first.scroll_into_view_if_needed()
        reqs = []
        page.on("request", lambda r: reqs.append(r.method + " " + r.url.split("/api/")[-1][:80]) if ("pdf" in r.url.lower() or "report" in r.url.lower()) else None)
        await dl.first.click(force=True); await asyncio.sleep(8)
        note = page.locator(h.tid("a2-actions-note")); nt = (await note.first.inner_text()) if await note.count() else ""
        print("--- pdf reqs:", reqs, "note:", nt)
        h.check("Analysis PDF button responds", bool(reqs) or bool(nt), (reqs, nt))
        await h.shot(page, "result_pdf")
    else:
        h.check("a2-download-report present", False)
    await page.click(h.tid("result-tab-solutions"), force=True); await asyncio.sleep(5)
    txt = await rtext(page, "result-screen"); ids = await scoped(page, "result-screen")
    print("--- solutions ids:", [i for i in ids if "sol" in i][:25])
    h.check("solutions view renders", len(txt) > 200 and "went wrong" not in txt.lower(), txt[:200].replace(chr(10), ' '))
    print("--- solutions bounded:", await bounded(page, "result-screen"))
    await h.shot(page, "result_solutions")

async def misfire(page, h):
    await page.click(h.tid("home-misfire-open"), force=True); await asyncio.sleep(5)
    print("--- url", page.url.replace(h.BASE, ""))
    ids = await h.ids(page, "misfire"); print("--- misfire ids:", [i for i in ids if not any(c.isdigit() for c in i[-6:])][:50])
    tabs = [i for i in ids if i.startswith("misfire-tab-") and i.count("-") == 2]
    print("--- tabs:", tabs, "overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
    await h.shot(page, "misfire_sab")
    cta = page.locator(h.tid("misfire-mock-cta"))
    if await cta.count():
        await cta.first.scroll_into_view_if_needed(); bb = await cta.first.bounding_box()
        lab = await cta.first.inner_text(); print("--- cta box", bb, "label:", lab.replace(chr(10), ' | '))
        h.check("mock bar min height >= 112", bb and bb["height"] >= 111.5, bb and bb["height"])
        h.check("mock bar copy", "Inhi galtiyon se mock banao" in lab, lab[:80])
        bg = await cta.first.evaluate("e => { let p = e; for (let i = 0; i < 4 && p; i++) { const c = getComputedStyle(p).backgroundColor; if (c && c !== 'rgba(0, 0, 0, 0)') return c; p = p.firstElementChild; } return getComputedStyle(e).backgroundImage.slice(0,80); }")
        print("--- cta bg:", bg)
        await h.shot(page, "misfire_cta")
        await cta.first.click(force=True); await asyncio.sleep(4)
        h.check("cta opens /misfire/mock/new", "/misfire/mock/new" in page.url, page.url.replace(h.BASE, ""))
        print("--- new ids:", (await h.ids(page, "mock-"))[:30]); await h.shot(page, "misfire_mock_new")
        print("--- new overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
        await page.go_back(); await asyncio.sleep(3)
        h.check("back from mock/new to misfire", "/misfire" in page.url and "/new" not in page.url, page.url)
    else:
        h.check("misfire-mock-cta present", False)
    for t in tabs:
        await page.click(h.tid(t), force=True); await asyncio.sleep(3)
        body = await h.text(page)
        h.check(f"misfire {t} renders", "went wrong" not in body.lower())
        await h.shot(page, "misfire_" + t)

async def _rapid(page, h, guest):
    if guest:
        await page.wait_for_selector(h.tid("entry-phone-input"), timeout=90000); await asyncio.sleep(2)
        await h.shot(page, "entry"); print("--- entry overflow:", await h.overflow(page))
        et = await h.text(page); h.check("entry QUIZ card", "QUIZ" in et.upper()); print("--- entry text:", et[:400].replace(chr(10), " | "))
        ids = await h.ids(page, "entry"); print("--- entry ids:", ids[:40])
        await page.locator(h.tid("entry-quiz-card")).first.click(force=True); await asyncio.sleep(6)
        print("--- after guest url:", page.url.replace(h.BASE, ""))
    else:
        await page.click(h.tid("tab-rapid"), force=True); await asyncio.sleep(5)
    if await page.locator(h.tid("rf-daily-popup-exit")).count() and await page.locator(h.tid("rf-daily-popup-exit")).first.is_visible():
        await page.click(h.tid("rf-daily-popup-exit"), force=True); await asyncio.sleep(1.5)
    ids = await h.ids(page); rf = [i for i in ids if i.startswith(("rf-", "arena-"))]
    print("--- rf ids:", [i for i in rf if not any(c.isdigit() for c in i)][:80])
    print("--- overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
    await h.shot(page, ("g_" if guest else "") + "rapid_lobby")
    txt = await h.text(page)
    for m in ["Solo Sprint", "Practice Rival", "All India Rapid"]:
        h.check(f"mode '{m}' listed", m.lower() in txt.lower())
    tabs = [i for i in rf if i.startswith("arena-tab-") and i.count("-") == 2 and i != "arena-tab-home"]
    print("--- arena tabs:", tabs); print("--- lobby text:", txt[:900].replace(chr(10), " | "))
    for t in tabs:
        await page.click(h.tid(t), force=True); await asyncio.sleep(3.5)
        body = await h.text(page); ids2 = await h.ids(page)
        errs = [i for i in ids2 if i.endswith("-error")]
        h.check(f"arena {t} renders w/o error", not errs and "went wrong" not in body.lower(), errs)
        if guest and t in ("arena-tab-gang", "arena-tab-friends"):
            print(f"--- guest {t} ids:", [i for i in ids2 if "guest" in i or "sign" in i][:10])
        await h.shot(page, ("g_" if guest else "") + "arena_" + t)
        print(f"--- {t} overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o][:6])
        print(f"--- {t} text:", body[:300].replace(chr(10), " | "))
    if await page.locator(h.tid("arena-tab-home")).count():
        await page.click(h.tid("arena-tab-home"), force=True); await asyncio.sleep(3)
        h.check("arena Home tab returns to app home", await page.locator(h.tid("home-screen")).is_visible() or "/entry" in page.url, page.url)
    return tabs

async def rapid(page, h):
    await _rapid(page, h, False)

async def guest(page, h):
    tabs = await _rapid(page, h, True)
    await page.locator(h.tid("entry-quiz-card")).first.click(force=True); await asyncio.sleep(5)
    if await page.locator(h.tid("rf-daily-popup-exit")).count() and await page.locator(h.tid("rf-daily-popup-exit")).first.is_visible():
        await page.click(h.tid("rf-daily-popup-exit"), force=True); await asyncio.sleep(1.5)
    await page.click(h.tid("rf-play-friends"), force=True); await asyncio.sleep(2.5)
    ids = await h.ids(page, "guest"); h.check("guest friends -> sign-in prompt", bool(ids), ids[:6]); await h.shot(page, "g_friends_prompt")
    await page.keyboard.press("Escape"); await asyncio.sleep(1)
    close = [i for i in await h.ids(page, "guest-friends") if "close" in i or "cancel" in i or "later" in i]
    if close: await page.click(h.tid(close[0]), force=True); await asyncio.sleep(1)
    print("--- prompt still open?", await h.ids(page, "rf-guest-friends-sheet"))
    await page.click(h.tid("rf-chapter-picker"), force=True); await asyncio.sleep(3)
    ids = await h.ids(page, "scope"); print("--- picker ids:", ids[:20]); print("--- picker url:", page.url.replace(h.BASE, ""))
    h.check("guest chapter picker opens", bool(ids) or "/rapid/" in page.url, page.url)
    print("--- picker overflow:", await h.overflow(page))
    await h.shot(page, "g_chapter_picker")

async def mission(page, h):
    await page.click(h.tid("tab-mission"), force=True); await page.wait_for_selector(h.tid("mission-screen"), timeout=20000); await asyncio.sleep(4)
    ids = await scoped(page, "mission-screen"); print("--- mission ids:", ids[:60])
    print("--- overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
    await h.shot(page, "mission")
    h.check("mission-card shown", "mission-card" in ids)
    h.check("contacts-card shown", "contacts-card" in ids)
    h.check("dream meter on mission", any("dream" in i for i in ids), [i for i in ids if "dream" in i][:3])
    if "contacts-card" in ids:
        await page.locator(h.tid("contacts-card")).scroll_into_view_if_needed()
        ct = await page.locator(h.tid("contacts-card")).inner_text(); print("--- contacts card text:", ct.replace(chr(10), " | "))
        await h.shot(page, "mission_contacts")
        for b in ["contacts-start", "contacts-access", "contacts-yes"]:
            loc = page.locator(h.tid(b))
            if await loc.count() and await loc.first.is_visible():
                await loc.first.click(force=True); await asyncio.sleep(2.5)
                ids2 = await h.ids(page, "contacts"); t2 = await page.locator(h.tid("contacts-card")).inner_text()
                print(f"--- after {b}:", ids2[:15], t2.replace(chr(10), " | ")[:300]); await h.shot(page, "mission_contacts_tap"); break
        h.check("contacts web says no address book / native only", any(k in (await h.text(page)).lower() for k in ["address book", "phone app", "app mein", "native", "browser"]))
    # account
    await page.click(h.tid("tab-index"), force=True); await asyncio.sleep(2)
    await page.click(h.tid("home-account-button"), force=True); await asyncio.sleep(4)
    ids = await h.ids(page, "account"); print("--- account ids:", ids[:40]); await h.shot(page, "account")
    print("--- account overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
    await page.click(h.tid("account-privacy"), force=True); await asyncio.sleep(4)
    secs = [i for i in await h.ids(page, "privacy-section-")]
    heads = await page.evaluate("() => Array.from(document.querySelectorAll('[data-testid^=\"privacy-heading-\"]')).map(e=>e.innerText)")
    print("--- privacy sections:", len(secs), heads)
    h.check("privacy has 9 sections incl Contacts", len(set(secs)) == 9 and any("ontact" in x for x in heads), (len(set(secs)), heads))
    await h.shot(page, "privacy")
    await page.go_back(); await asyncio.sleep(3)
    loc = page.locator(h.tid("account-deletion"))
    if await loc.count():
        await loc.first.scroll_into_view_if_needed(); await loc.first.click(force=True); await asyncio.sleep(4)
        ids = await h.ids(page, "delete-account"); print("--- delete ids:", ids, page.url.replace(h.BASE, ""))
        h.check("deletion screen opens", any(i.startswith("delete-account") for i in ids))
        print("--- delete overflow:", await h.overflow(page)); await h.shot(page, "delete_account")
        await page.go_back(); await asyncio.sleep(2)
    else:
        h.check("account-deletion present", False)

async def stories(page, h):
    W = page.viewport_size["width"]
    async def card():
        return await page.evaluate("""() => { const pg=[...document.querySelectorAll('[data-testid^="story-page-"]')].find(e=>{const r=e.getBoundingClientRect(); return Math.abs(r.left)<2 && r.width>100});
          if(!pg) return null; const j=pg.querySelector('[data-testid^="story-jewel"],[data-testid="story-soon"]'); if(!j) return [pg.dataset.testid.slice(11), 'none'];
          return [pg.dataset.testid.slice(11), Math.round(j.getBoundingClientRect().width)] }""")
    await page.click(h.tid("story-ring-friends"), force=True); await page.wait_for_selector(h.tid("story-viewer"), timeout=15000); await asyncio.sleep(1.5)
    seen = []
    for k in range(14):
        c = await card(); seen.append(c)
        if not await page.locator(h.tid("story-viewer")).count(): break
        await page.mouse.click(W - 30, 420); await asyncio.sleep(1.2)
    print("--- story cards:", seen)
    ws = [c[1] for c in seen if c and isinstance(c[1], int)]
    h.check("story cards never squeezed", ws and min(ws) > W * 0.6, ws)
    await h.shot(page, "stories_walk")
    if await page.locator(h.tid("story-viewer")).count():
        await page.keyboard.press("Escape"); await asyncio.sleep(1)
    # Rank button from a story
    await page.click(h.tid("story-ring-bitsat"), force=True); await page.wait_for_selector(h.tid("story-viewer"), timeout=15000); await asyncio.sleep(2)
    acts = await h.ids(page, "story-action"); print("--- story actions:", acts)
    labs = [await page.locator(h.tid(a)).first.inner_text() for a in acts]; print("--- action labels:", labs)
    pick = [a for a, l in zip(acts, labs) if any(k in l.lower() for k in ("rank", "target", "cut off", "college"))]
    rk = page.locator(h.tid(pick[0]) if pick else "[data-testid='none-xx']")
    if await rk.count():
        await rk.first.click(force=True); await asyncio.sleep(3); print("--- after Rank:", page.url.replace(h.BASE, ""))
        h.check("story Rank button opens rank", "/rank" in page.url, page.url)
        await page.go_back(); await asyncio.sleep(3)
        h.check("browser Back after story Rank -> Home", page.url.rstrip("/") == h.BASE.rstrip("/") and await page.locator(h.tid("home-screen")).is_visible(), page.url)
    else:
        h.check("story Rank action found", False, acts)

async def series(page, h):
    await page.click(h.tid("home-series-view-all"), force=True); await asyncio.sleep(5)
    print("--- hub url:", page.url.replace(h.BASE, ""))
    an = await h.ids(page, "-analysis-"); print("--- analysis ids:", an[:10])
    await h.shot(page, "series_hub")
    print("--- hub overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o][:8])
    for sel in an[:3]:
        loc = page.locator(h.tid(sel)).first
        await loc.scroll_into_view_if_needed(); await asyncio.sleep(0.5)
        bs = []
        for dy in (0, 250, -250, 600, -600):
            if dy: await page.mouse.wheel(0, dy); await asyncio.sleep(0.6)
            b = await loc.bounding_box(); bs.append((round(b["width"]), round(b["height"])) if b else None)
        print(f"--- {sel} sizes over scroll:", bs)
        ws = [b for b in bs if b]
        h.check(f"{sel} stable size", len(set(ws)) == 1, bs)
        h.check(f"{sel} small (< 75% width, <= 64 h)", ws and ws[0][0] < page.viewport_size["width"] * 0.75 and ws[0][1] <= 64, ws[:1])
    if an:
        await page.locator(h.tid(an[0])).first.scroll_into_view_if_needed(); await h.shot(page, "series_analysis_btn")
        await page.locator(h.tid(an[0])).first.click(force=True); await asyncio.sleep(5)
        h.check("analysis button opens", "/result/" in page.url or "series-analysis" in page.url, page.url.replace(h.BASE, ""))
        await page.go_back(); await asyncio.sleep(2)

async def look(page, h):
    await h.shot(page, "look_home"); print("--- home overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
    for t in ["rank", "tests", "mission"]:
        await page.click(h.tid("tab-" + t), force=True); await asyncio.sleep(4)
        await h.shot(page, "look_" + t); print(f"--- {t} overflow:", [o for o in await h.overflow(page) if "Bloodline" not in o])
    await page.click(h.tid("tab-rapid"), force=True); await asyncio.sleep(5)
    if await page.locator(h.tid("rf-daily-popup-exit")).count() and await page.locator(h.tid("rf-daily-popup-exit")).first.is_visible():
        await page.click(h.tid("rf-daily-popup-exit"), force=True); await asyncio.sleep(1.5)
    await h.shot(page, "look_rapid")
    await page.click(h.tid("arena-tab-gang"), force=True); await asyncio.sleep(4)
    code = page.locator(h.tid("rf-my-code-text"))
    if await code.count():
        m = await code.first.evaluate("e => [e.innerText, e.scrollWidth, e.clientWidth, getComputedStyle(e).fontSize]")
        print("--- friend code:", m[1:], "len", len(m[0]))
        h.check("friend code fully visible", m[1] <= m[2] + 1, m[1:])
    await h.shot(page, "look_gang")

async def trunc(page):
    return await page.evaluate("""() => { const out = [];
      for (const e of document.querySelectorAll('div[dir="auto"]')) { const r = e.getBoundingClientRect(); if (r.width <= 0 || r.bottom < 0 || r.top > innerHeight) continue;
        if (e.offsetParent === null) continue; const s = getComputedStyle(e);
        if ((e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 2) && (s.textOverflow === 'ellipsis' || s.webkitLineClamp !== 'none'))
          out.push((e.dataset.testid || '') + ': ' + (e.innerText || '').replace(/\\n/g, ' ').slice(0, 60)); }
      return Array.from(new Set(out)).slice(0, 20); }""")

async def ellipsis(page, h):
    async def scan(name):
        seen = []
        for _ in range(4):
            seen += await trunc(page); await page.mouse.wheel(0, 600); await asyncio.sleep(0.7)
        print(f"--- {name} truncated:", list(dict.fromkeys(seen))[:20])
    await scan("home")
    for t in ["rank", "tests", "mission"]:
        await page.click(h.tid("tab-" + t), force=True); await asyncio.sleep(4); await scan(t)
    await page.click(h.tid("tab-rapid"), force=True); await asyncio.sleep(5)
    if await page.locator(h.tid("rf-daily-popup-exit")).count() and await page.locator(h.tid("rf-daily-popup-exit")).first.is_visible():
        await page.click(h.tid("rf-daily-popup-exit"), force=True); await asyncio.sleep(1.5)
    await scan("rapid")
    for t in ["arena-tab-trophy", "arena-tab-gang", "arena-tab-store"]:
        await page.click(h.tid(t), force=True); await asyncio.sleep(3.5); await scan(t)

async def tiles(page, h):
    await page.locator(h.tid("home-exam-grid")).scroll_into_view_if_needed(); await asyncio.sleep(1)
    for t in ["score200", "choice", "jee-main", "shift"]:
        d = page.locator(h.tid(f"home-tile-{t}-description"))
        if await d.count():
            m = await d.first.evaluate("e => [e.innerText, e.scrollWidth, e.clientWidth, e.scrollHeight, e.clientHeight, getComputedStyle(e).fontSize]")
            print(f"--- tile {t} desc:", m)
    await page.locator(h.tid("home-exam-grid")).screenshot(path=f"{h.OUT}/tiles_{page.viewport_size['width']}.jpg", type="jpeg", quality=50)
