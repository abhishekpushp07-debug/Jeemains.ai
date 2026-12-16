"""Phase 50 Q-491 browser check: on every live medical college with MCC rows, every closing-rank chip of its Admission
tabs (in place) is tapped; Rank -> NEET Cut off must open with that college, quota and category picked, and the picked
row must show the chip's number in the chip's round.
    /root/.qa/bin/python /app/memory/product/phase50/proof/deeplink50.py http://127.0.0.1:8092"""
import asyncio
import json
import re
import sys
import urllib.request

BASE = sys.argv[1]
API = "http://localhost:8001/api"
LABEL = {"R1": "Round 1", "R2": "Round 2", "R3": "Round 3", "STRAY": "Stray", "SPECIAL": "Special stray"}
OUT = "/app/memory/product/phase50/proof/deeplink50.json"


def get(p):
    return json.load(urllib.request.urlopen(API + p))


async def main():
    from playwright.async_api import async_playwright
    meds = [r["id"] for r in get("/colleges/index?stream=medical")["colleges"] if r.get("has_content") and not r["id"].startswith("test-")]
    res = {"checked": 0, "bad": [], "colleges": 0}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        await page.goto(BASE + "/choose")
        await page.wait_for_function("document.querySelector('#root') && document.querySelector('#root').innerText.trim().length > 20", timeout=90000)
        await page.evaluate("() => { localStorage.setItem('witcards.guest_id', JSON.stringify('t50d-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('NEET')); }")
        for cid in meds:
            doc = get(f"/colleges/{cid}")
            adm = next((s for s in doc["stories"] if s["key"] == "admission"), None)
            tabs = [t for t in ((adm or {}).get("data") or {}).get("lead", []) if t["kind"] == "lead"][:6]
            if not tabs:
                continue
            res["colleges"] += 1
            name = get(f"/rank/neet/cutoff?id={tabs[0]['see_all']['id']}")["institute"]["name"]
            for ti, t in enumerate(tabs):
                for c in t["visual"]["items"]:
                    ln = c["link"]
                    await page.goto(BASE + f"/colleges/{cid}")
                    await page.get_by_test_id("college-section-admission").click(timeout=60000)
                    await page.get_by_test_id("college-inplace-card").wait_for()
                    if ti:
                        await page.get_by_test_id(f"college-inplace-dot-{ti}").click()
                        await page.wait_for_timeout(500)
                    await page.locator(f"[data-testid=college-inplace-page] [data-testid='college-lead-chip-{ln['category']}']").first.click()
                    await page.get_by_test_id("neet-cut-picked").wait_for(timeout=30000)
                    picked = await page.get_by_test_id("neet-cut-picked").inner_text()
                    title = await page.get_by_test_id("neet-cut-list").inner_text()
                    cells = picked.split("\n")
                    lab = LABEL[ln["round"]]
                    shown = next((cells[i + 1] for i, x in enumerate(cells[:-1]) if x.strip() == lab), None)
                    ok = shown is not None and int(re.sub(r"\D", "", shown)) == ln["close"] and name.upper() in title.upper()
                    res["checked"] += 1
                    if not ok:
                        res["bad"].append({"college": cid, "tab": ti, "chip": c["label"], "want": ln, "shown": shown, "title": title[:80]})
        await b.close()
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in res.items()}))


asyncio.run(main())
