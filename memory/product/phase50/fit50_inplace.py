# Phase 50 in-place fit check (Q-493, REQ-1163/1164), run by qa.py --mode inplace (same FIT dict as fit41.py).
# On a medical college page every section opens in place; each of its tabs (dot i) is checked inside the card: no
# vertical scrolling box, the glass panel inside its page, no cut or too-wide text; then ✕ closes the card and the
# page must be back at the same scroll position. Also records tap -> card shown time (Q-492).
import json, os, time
base = FIT["base"]
OUT = FIT["out"]
os.makedirs(OUT, exist_ok=True)
CHECK = """() => {
  const fails = [];
  const card = document.querySelector('[data-testid=college-inplace-card]');
  if (!card) return { fails: ['no card'] };
  const page = document.querySelector('[data-testid=college-inplace-page]');
  if (!page) return { fails: ['no page'] };
  const pb = page.getBoundingClientRect(), cb = card.getBoundingClientRect();
  page.querySelectorAll('*').forEach((e) => { const cs = getComputedStyle(e);
    if ((cs.overflowY === 'auto' || cs.overflowY === 'scroll') && e.scrollHeight > e.clientHeight + 1) fails.push('scrollable box'); });
  const tab = [...page.querySelectorAll('[data-testid^=college-tab-]')].find((e) => e.getAttribute('data-testid') !== 'college-tab-title');
  const kind = tab ? tab.getAttribute('data-testid').replace('college-tab-', '') : '?';
  const info = page.querySelector('[data-testid=college-story-info]');
  if (info) { const r = info.getBoundingClientRect(); if (r.top < pb.top - 1 || r.bottom > pb.bottom + 1) fails.push(`panel ${Math.round(r.top - pb.top)}-${Math.round(r.bottom - pb.top)} / ${Math.round(pb.height)}`); }
  if (kind === 'photo') { const cap = page.querySelector('[data-testid=college-story-photo-text]'); if (cap && cap.getBoundingClientRect().bottom > pb.bottom + 1) fails.push('caption off the card'); }
  page.querySelectorAll('div').forEach((e) => { const cs = getComputedStyle(e);
    if (e.childElementCount === 0 && e.textContent && (cs.webkitLineClamp !== 'none' || cs.textOverflow === 'ellipsis') && e.scrollHeight > e.clientHeight + 2) fails.push(`cut: ${e.textContent.slice(0, 40)}`);
    if (e.childElementCount === 0 && e.textContent) { const r = e.getBoundingClientRect(); if (r.width > 0 && r.height > 0 && r.top < pb.bottom && (r.right > cb.right + 1 || r.left < cb.left - 1)) fails.push(`wide: ${e.textContent.slice(0, 30)}`); } });
  return { kind, title: (document.querySelector('[data-testid=college-inplace-title]') || {}).textContent, fails };
}"""
summary = {}
for look in FIT.get("looks", ["light"]):
    for (w, h) in FIT.get("sizes", [(340, 720), (390, 844)]):
        for cid, exam in FIT["colleges"]:
            tag = f"{cid}_{w}_{look}"
            ctx = await page.context.browser.new_context(viewport={"width": w, "height": h})
            p = await ctx.new_page()
            rows, opens = [], []
            try:
                await p.goto(base + "/choose")
                await p.wait_for_function("document.querySelector('#root') && document.querySelector('#root').innerText.trim().length > 20", timeout=90000)
                await p.evaluate(f"() => {{ localStorage.setItem('witcards.exam', JSON.stringify('{exam}')); localStorage.setItem('witcards.look', JSON.stringify('{look}')); }}")
                await p.goto(base + f"/colleges/{cid}")
                await p.get_by_test_id("college-inplace").wait_for(timeout=60000)
                await p.wait_for_timeout(2500)  # the sections' words arrive (InPlace prefetch)
                keys = await p.evaluate("() => [...document.querySelectorAll('[data-testid^=college-section-]')].map(e => e.getAttribute('data-testid')).filter(t => !t.endsWith('-preview')).map(t => t.replace('college-section-', ''))")
                for key in keys:
                    sec = p.get_by_test_id(f"college-section-{key}")
                    await sec.scroll_into_view_if_needed()
                    await p.wait_for_timeout(300)  # the page's onScroll has run (a finger never taps within 16 ms of a scroll)
                    y0 = await p.evaluate("() => document.querySelector('[data-testid=college-scroll]').scrollTop")
                    ms = await p.evaluate("""(k) => new Promise((res) => { const t0 = performance.now();
                        document.querySelector(`[data-testid=college-section-${k}]`).click();
                        const tick = () => { const pg = document.querySelector('[data-testid=college-inplace-page] [data-testid=college-story-info], [data-testid=college-inplace-page] [data-testid^=college-story-photo]');
                          const card = document.querySelector('[data-testid=college-inplace-card]');
                          if (pg && card && getComputedStyle(card).opacity === '1') res(performance.now() - t0); else requestAnimationFrame(tick); };
                        requestAnimationFrame(tick); })""", key)
                    opens.append(round(ms, 1))
                    n = await p.evaluate("() => document.querySelectorAll('[data-testid^=college-inplace-dot-]').length")
                    for i in range(n):
                        if i:
                            await p.get_by_test_id(f"college-inplace-dot-{i}").click()
                            await p.wait_for_timeout(450)
                        else:
                            await p.wait_for_timeout(250)
                        r = await p.evaluate(CHECK)
                        r["step"] = f"{key}/{i}"
                        rows.append(r)
                        if FIT.get("shots") and r["fails"]:
                            await p.screenshot(path=f"{OUT}/{tag}_{key}_{i}.jpg", type="jpeg", quality=50)
                    await p.get_by_test_id("college-inplace-close").click()
                    await p.wait_for_timeout(300)
                    y1 = await p.evaluate("() => document.querySelector('[data-testid=college-scroll]').scrollTop")
                    if abs(y1 - y0) > 2:
                        rows.append({"step": f"{key}/close", "kind": "close", "fails": [f"scroll {y0} -> {y1}"]})
            except Exception as e:
                rows.append({"error": str(e)[:200]})
            await ctx.close()
            bad = [r for r in rows if r.get("fails") or r.get("error")]
            summary[tag] = {"tabs": len([r for r in rows if r.get("kind") not in (None, "close")]), "failing": len(bad), "bad": bad[:6], "ended": True,
                            "opens_ms": opens, **({"rows": rows} if FIT.get("rows") else {})}
json.dump(summary, open(f"{OUT}/{FIT.get('name', 'fit')}.json", "w"), indent=1)
for k, v in summary.items(): print(k, v["tabs"], "tabs, failing", v["failing"], "opens", v["opens_ms"], json.dumps(v["bad"])[:300])
