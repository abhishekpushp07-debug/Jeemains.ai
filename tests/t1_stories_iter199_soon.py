# T1 iter 199: coming-soon stories' date titles and pictures. The row's dates are rewritten IN THE BROWSER only
# (advanced = today IST, comedk = yesterday, wb = tomorrow); nothing is saved on the owner page.
import asyncio, sys, json, time, datetime
sys.argv = ["x", "probe", sys.argv[1] if len(sys.argv) > 1 else "375", sys.argv[2] if len(sys.argv) > 2 else "667"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
today = datetime.datetime.now(IST).date()
FAKE = {"advanced": str(today), "comedk": str(today - datetime.timedelta(days=1)), "wb": str(today + datetime.timedelta(days=1))}

async def soon_view(page, sid):
    await page.click(tid(f"story-ring-{sid}")); await page.wait_for_selector(tid("story-viewer")); await asyncio.sleep(2.5)
    lab = await label(page)
    img = await page.evaluate(f"""() => {{ const pg=document.querySelector('[data-testid="story-page-{sid}"]'); const im=[...pg.querySelectorAll('img')];
        const bg=[...pg.querySelectorAll('div')].map(d=>getComputedStyle(d).backgroundImage).filter(b=>b && b.includes('/art/'));
        return {{imgs: im.map(i=>[i.src.split('/api/')[1], i.naturalWidth, i.complete]), bg: bg.map(b=>b.slice(0,90))}} }}""")
    txt = await page.locator(tid(f"story-page-{sid}")).inner_text()
    over = await page.evaluate("""() => { const c=document.querySelector('[data-testid="story-close"]').getBoundingClientRect(); const a=document.querySelector('[data-testid="story-action"]').getBoundingClientRect();
        const pg=[...document.querySelectorAll('[data-testid^="story-page-"]')].find(e=>Math.abs(e.getBoundingClientRect().left)<2); const s=pg.querySelector('[data-testid="story-slide"]');
        const leaves=[...s.querySelectorAll('div,img')].filter(d=>(d.children.length===0 && d.textContent.trim()) || d.tagName==='IMG').map(d=>({t:(d.textContent||'img').slice(0,25), r:d.getBoundingClientRect()})).filter(x=>x.r.height>0);
        return {underClose: leaves.filter(x=>x.r.top < c.bottom && x.r.right > c.left).map(x=>x.t), underButtons: leaves.filter(x=>x.r.bottom > a.top+1).map(x=>x.t+':'+Math.round(x.r.bottom)+'>'+Math.round(a.top))} }""")
    print(f"  {sid}: label={lab}\n     img={img}\n     overlap={over}\n     text={' / '.join(txt.split(chr(10)))[:220]}", flush=True)
    await page.screenshot(path=f"{OUT}/soon_{sid}_{W}x{H}_{MODE2}.jpeg", quality=40)
    await page.click(tid("story-close")); await asyncio.sleep(1)
    return lab, img, over, txt

async def run():
    global MODE2
    async with async_playwright() as p:
        for MODE2 in ("real", "fake"):
            b, page = await setup(p)
            if MODE2 == "fake":
                async def st(route):
                    resp = await route.fetch(); d = await resp.json(); d["dates"] = FAKE
                    await route.fulfill(status=200, body=json.dumps(d), headers={"content-type": "application/json"})
                await page.context.route("**/api/app/stories", st)
                await page.reload(); await page.wait_for_selector(tid("home-screen"), timeout=60000); await asyncio.sleep(2)
            await page.mouse.move(W / 2, 200); await page.mouse.wheel(800, 0); await asyncio.sleep(0.5)
            for sid in ("comedk", "wb", "advanced"):
                lab, img, over, txt = await soon_view(page, sid)
                ok_img = bool(img["imgs"]) and all(i[1] > 0 for i in img["imgs"]) or bool(img["bg"])
                check(f"{MODE2} {sid}: picture loaded", ok_img, img)
                check(f"{MODE2} {sid}: nothing under close/buttons", not over["underClose"] and not over["underButtons"], over)
                check(f"{MODE2} {sid}: no 'predictor'", "predictor" not in txt.lower())
                if MODE2 == "fake":
                    want = {"advanced": "Aaj exam hai", "comedk": "Exam ho gaya", "wb": "1 din baaki"}[sid]
                    check(f"fake {sid}: title says '{want}'", want in lab, lab)
                elif sid == "advanced":
                    days = (datetime.date(2027, 5, 23) - today).days
                    check(f"real advanced: {days} din baaki", f"{days} din baaki" in lab, lab)
            await b.close()
    print("blocked:", blocked, "errs:", errs[:3], "RESULT", len(OK), "pass", BAD)
MODE2 = ""
asyncio.run(run())
