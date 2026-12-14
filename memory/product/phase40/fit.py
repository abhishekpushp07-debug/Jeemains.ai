# Phase 40 fit check (REQ-961, Q-396): every tab of a college, walked with ArrowRight, at the given sizes and looks.
# A tab fails when the viewer has any scrollable box, when its glass panel / end buttons leave the screen or run under the
# header, or when any text is cut (clamped text whose content is taller than its box).
import json, os
base = FIT.get("base", "https://rapid-rank--8vhe42xh.expo.preview.emergentagent.com")
OUT = "/app/memory/product/phase40/fit"
os.makedirs(OUT, exist_ok=True)
CHECK = """() => {
  const vh = window.innerHeight, vw = window.innerWidth, fails = [];
  const root = document.querySelector('[data-testid=college-story-viewer]');
  if (!root) return { fails: ['no viewer'] };
  root.querySelectorAll('*').forEach((e) => {
    const cs = getComputedStyle(e);
    if ((cs.overflowY === 'auto' || cs.overflowY === 'scroll') && e.scrollHeight > e.clientHeight + 1) fails.push('scrollable box');
  });
  const tab = document.querySelector('[data-testid^=college-tab-]');
  const kind = tab ? tab.getAttribute('data-testid').replace('college-tab-', '') : '?';
  const place = document.querySelector('[data-testid=college-story-place]');
  const headBottom = place ? place.getBoundingClientRect().bottom : 0;
  const box = (sel) => { const e = document.querySelector(sel); return e ? e.getBoundingClientRect() : null; };
  const panel = box('[data-testid=college-story-info]') || box('[data-testid=college-story-end]');
  if (panel && kind !== 'end' && (panel.top < headBottom - 1 || panel.bottom > vh + 1)) fails.push(`panel ${Math.round(panel.top)}-${Math.round(panel.bottom)} / ${vh}`);
  if (kind === 'end') ['college-story-dream', 'college-story-compare', 'college-story-cutoff', 'college-story-next'].forEach((id) => {
    const b = box(`[data-testid=${id}]`); if (b && (b.bottom > vh + 1 || b.top < headBottom - 1)) fails.push(`${id} off screen`); });
  if (kind === 'photo') { const cap = box('[data-testid=college-story-photo-text]'); if (cap && cap.bottom > vh + 1) fails.push('caption off screen'); }
  if (tab) tab.querySelectorAll('div[dir], div').forEach((e) => {
    const cs = getComputedStyle(e);
    if (e.childElementCount === 0 && e.textContent && (cs.webkitLineClamp !== 'none' || cs.textOverflow === 'ellipsis') && e.scrollHeight > e.clientHeight + 2) fails.push(`cut: ${e.textContent.slice(0, 40)}`);
    if (e.childElementCount === 0 && e.textContent) { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > vw + 1 || r.left < -1)) fails.push(`wide: ${e.textContent.slice(0, 30)}`); }
  });
  return { kind, place: place ? place.textContent : '', fails, panel: panel ? [Math.round(panel.top), Math.round(panel.bottom)] : null };
}"""
summary = {}
for look in FIT.get("looks", ["light"]):
    for (w, h) in FIT.get("sizes", [(340, 720), (390, 844)]):
        for cid, exam in FIT["colleges"]:
            tag = f"{cid}_{w}_{look}"
            ctx = await page.context.browser.new_context(viewport={"width": w, "height": h})
            p = await ctx.new_page()
            rows = []
            try:
                await p.goto(base + "/choose")
                await p.wait_for_function("document.querySelector('#root') && document.querySelector('#root').innerText.trim().length > 20", timeout=90000)
                await p.evaluate(f"() => {{ localStorage.setItem('witcards.exam', JSON.stringify('{exam}')); localStorage.setItem('witcards.look', JSON.stringify('{look}')); }}")
                await p.goto(base + f"/colleges/story/{cid}")
                await p.get_by_test_id("college-story-place").wait_for(timeout=60000)
                await p.wait_for_timeout(1200)
                seen = set()
                for step in range(90):
                    await p.wait_for_timeout(250)
                    r = await p.evaluate(CHECK)
                    if r.get("place") in seen and r.get("kind") != "end": break
                    seen.add(r.get("place"))
                    rows.append(r)
                    if FIT.get("shots") and (r["fails"] or step % FIT.get("shot_every", 7) == 0):
                        await p.screenshot(path=f"{OUT}/{tag}_{step:02d}.jpg", type="jpeg", quality=45)
                    if r.get("kind") == "end": break
                    before = r.get("place")
                    await p.keyboard.press("ArrowRight")
                    for _ in range(20):
                        await p.wait_for_timeout(120)
                        now = await p.evaluate("() => document.querySelector('[data-testid=college-story-place]')?.textContent")
                        if now != before: break
            except Exception as e:
                rows.append({"error": str(e)[:200]})
            await ctx.close()
            bad = [r for r in rows if r.get("fails") or r.get("error")]
            summary[tag] = {"tabs": len(rows), "failing": len(bad), "bad": bad[:6], "ended": bool(rows and rows[-1].get("kind") == "end")}
json.dump(summary, open(f"{OUT}/{FIT.get('name', 'fit')}.json", "w"), indent=1)
for k, v in summary.items(): print(k, v["tabs"], "tabs, failing", v["failing"], "end" if v["ended"] else "NO END", json.dumps(v["bad"])[:300])
