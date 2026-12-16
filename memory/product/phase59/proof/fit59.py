# Phase 59 fit check (Q-561): every Wit Card of the 4 chapters, walked with ArrowRight, at the given sizes and looks.
# A card fails when its figure is not 49-52 % of the card, when the figure is empty, when the title / core is cut,
# when anything scrolls, or when the card / its balloons / the <- -> row leave the screen.
import json, os
base = FIT["base"]
OUT = FIT.get("out", "/app/memory/product/phase59/proof/fit")
os.makedirs(OUT, exist_ok=True)
CHECK = """() => {
  const vh = window.innerHeight, vw = window.innerWidth, fails = [];
  const q = (id) => document.querySelector(`[data-testid="${id}"]`);
  const box = (id) => { const e = q(id); return e ? e.getBoundingClientRect() : null; };
  const top = q('witcard-top'); if (!top) return { fails: ['no card'] };
  const card = top.firstElementChild.getBoundingClientRect();
  const fig = box('witcard-figure') || box('witcard-figure-placeholder');
  if (!fig) fails.push('no figure');
  else { const share = fig.height / card.height; if (share < 0.49 || share > 0.52) fails.push(`figure ${(share * 100).toFixed(1)} %`);
    const f = q('witcard-figure') || q('witcard-figure-placeholder'); if (!f.querySelector('svg, img, div div')) fails.push('empty figure'); }
  const lines = (id, max) => { const e = q(id); if (!e) { fails.push(`no ${id}`); return 0; }
    const cs = getComputedStyle(e); const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.3;
    if (e.scrollHeight > e.clientHeight + 2) fails.push(`cut ${id}: ${e.textContent.slice(0, 40)}`);
    const n = Math.round(e.getBoundingClientRect().height / lh); if (n > max) fails.push(`${id} ${n} lines`); return n; };
  const tl = lines('witcard-title', 2), cl = lines('witcard-core', 4);
  const fe = q('witcard-figure') || q('witcard-figure-placeholder');
  if (fe && fig) fe.querySelectorAll('svg').forEach((g) => { const r = g.getBoundingClientRect();
    if (r.width && (r.top < fig.top - 1 || r.bottom > fig.bottom + 1 || r.left < fig.left - 1 || r.right > fig.right + 1)) fails.push('figure content outside the figure');
    g.querySelectorAll('text').forEach((tx) => { const b = tx.getBoundingClientRect();
      if (b.width && (b.left < r.left - 1 || b.right > r.right + 1 || b.top < r.top - 1 || b.bottom > r.bottom + 1)) fails.push(`figure label cut: ${tx.textContent.slice(0, 24)}`); }); });
  const bs = ['witcard-prev', 'witcard-important', 'witcard-power', 'witcard-next'].map(box).filter(Boolean);
  for (let i = 1; i < bs.length; i++) if (bs[i].left < bs[i - 1].right - 1) fails.push('nav buttons overlap');
  const core = q('witcard-core'); if (core && /…$/.test(core.textContent.trim()) && !q('witcard-power-more')) fails.push('core ends in … without More');
  if (card.bottom > vh + 1 || card.right > vw + 1 || card.left < -1) fails.push('card off screen');
  ['witcard-important', 'witcard-power', 'witcard-prev', 'witcard-next'].forEach((id) => { const b = box(id);
    if (!b) fails.push(`no ${id}`); else { if (b.bottom > vh + 1 || b.top < 0 || b.right > vw + 1 || b.left < -1) fails.push(`${id} off screen`); if (b.top < card.bottom - 1) fails.push(`${id} over the card`); if (b.height < 44 || b.width < 44) fails.push(`${id} ${Math.round(b.width)}x${Math.round(b.height)}`);
      if (!q(id).getAttribute('aria-label')) fails.push(`${id} no label`); } });
  top.querySelectorAll('*').forEach((e) => { const cs = getComputedStyle(e);
    if ((cs.overflowY === 'auto' || cs.overflowY === 'scroll') && e.scrollHeight > e.clientHeight + 1) fails.push('scrollable box'); });
  return { more: !!q('witcard-power-more'), n: q('witcard-count')?.textContent, title: q('witcard-title')?.textContent.slice(0, 40), tl, cl, fails };
}"""
summary = {}
for look in FIT.get("looks", ["light"]):
    for (w, h) in FIT.get("sizes", [(340, 720), (390, 844)]):
        for ch, exam in FIT["chapters"]:
            tag = f"{ch}_{w}_{look}"
            ctx = await page.context.browser.new_context(viewport={"width": w, "height": h})
            p = await ctx.new_page()
            rows = []
            try:
                await p.goto(base + "/choose")
                await p.wait_for_function("document.querySelector('#root') && document.querySelector('#root').innerText.trim().length > 20", timeout=90000)
                await p.evaluate(f"() => {{ localStorage.setItem('witcards.exam', JSON.stringify('{exam}')); localStorage.setItem('witcards.look', JSON.stringify('{look}')); }}")
                await p.goto(base + f"/cards/{ch}")
                await p.get_by_test_id("witcard-deck").wait_for(timeout=60000)
                await p.wait_for_timeout(1500)
                # start at the first card whatever was seen before
                for _ in range(12):
                    await p.keyboard.press("ArrowLeft"); await p.wait_for_timeout(320)
                for step in range(12):
                    r = await p.evaluate(CHECK)
                    rows.append(r)
                    if FIT.get("shots") and (r["fails"] or step == 0):
                        await p.screenshot(path=f"{OUT}/{tag}_{step:02d}.jpg", type="jpeg", quality=55)
                    before = r.get("n")
                    await p.keyboard.press("ArrowRight")
                    for _ in range(12):
                        await p.wait_for_timeout(100)
                        if await p.evaluate("() => document.querySelector('[data-testid=witcard-count]')?.textContent") != before: break
                    else:
                        break
            except Exception as e:
                rows.append({"error": str(e)[:200], "fails": ["error"]})
            await ctx.close()
            bad = [r for r in rows if r.get("fails")]
            summary[tag] = {"cards": len(rows), "failing": len(bad), "bad": bad[:6]}
json.dump(summary, open(f"{OUT}/{FIT.get('name', 'fit')}.json", "w"), indent=1)
for k, v in summary.items(): print(k, v["cards"], "cards, failing", v["failing"], json.dumps(v["bad"])[:400])
