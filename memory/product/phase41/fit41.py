# Phase 40 fit check (REQ-961, Q-396): every tab of a college, walked with ArrowRight, at the given sizes and looks.
# A tab fails when the viewer has any scrollable box, when its glass panel / end buttons leave the screen or run under the
# header, or when any text is cut (clamped text whose content is taller than its box).
import json, os
base = FIT.get("base", "https://rapid-rank--8vhe42xh.expo.preview.emergentagent.com")
OUT = FIT.get("out", "/app/memory/product/phase41/fit")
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
  // the header must be drawn above the tab: its layer (zIndex 2) and the tab layer (zIndex 1) share a parent
  let hz = null; for (let e = place; e; e = e.parentElement) { const z = getComputedStyle(e).zIndex; if (z !== 'auto' && z !== '0') { hz = +z; break; } }
  if (!place || hz === null || hz < 2) fails.push('header under the tab');
  const texts = [];
  const scope = [tab, document.querySelector('[data-testid=college-story-place]')?.parentElement].filter(Boolean);
  scope.forEach((root) => root.querySelectorAll('div').forEach((e) => {
    if (e.childElementCount || !e.textContent.trim()) return;
    const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4 || r.bottom < 0 || r.top > vh) return;
    let hidden = false; for (let a = e; a && a !== root.parentElement; a = a.parentElement) if (getComputedStyle(a).opacity === '0') hidden = true;
    if (hidden) return;
    const cs = getComputedStyle(e); texts.push({ t: e.textContent.slice(0, 30), box: [r.left, r.top, r.width, r.height], color: cs.color, size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight) || 400 });
  }));
  return { kind, place: place ? place.textContent : '', fails, texts, panel: panel ? [Math.round(panel.top), Math.round(panel.bottom)] : null };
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
                    if FIT.get("contrast"):
                        import io, re as _re
                        from PIL import Image
                        shot = Image.open(io.BytesIO(await p.screenshot(type="png"))).convert("RGB")
                        L = lambda c: sum(w * ((v / 255) / 12.92 if v / 255 <= 0.03928 else (((v / 255) + 0.055) / 1.055) ** 2.4) for w, v in zip((0.2126, 0.7152, 0.0722), c))
                        for tx in r.get("texts", []):
                            m_ = _re.findall(r"[\d.]+", tx["color"]); col = tuple(int(float(x)) for x in m_[:3]); alpha = float(m_[3]) if len(m_) > 3 else 1
                            x0, y0, w0, h0 = [int(v) for v in tx["box"]]
                            crop = shot.crop((max(0, x0), max(0, y0), min(shot.width, x0 + w0), min(shot.height, y0 + h0)))
                            px = list(crop.getdata())[::3] or [(0, 0, 0)]
                            lt = L(col)
                            far = sorted(px, key=lambda c: -abs(L(c) - lt))[: max(1, int(len(px) * 0.5))]
                            bg = sorted(L(c) for c in far)[len(far) // 2]
                            if alpha < 1:  # the text's own colour over that background
                                lt = L(tuple(alpha * a + (1 - alpha) * b for a, b in zip(col, sorted(far, key=L)[len(far) // 2])))
                            ratio = (max(lt, bg) + 0.05) / (min(lt, bg) + 0.05)
                            large = tx["size"] >= 18 or (tx["size"] >= 14 and tx["weight"] >= 700)
                            if ratio < (3 if large else 4.5): r["fails"].append(f"contrast {ratio:.2f}: {tx['t']}")
                    r.pop("texts", None)
                    r["step"] = step  # Phase 42c: the QA sheet labels each shot with its tab's result
                    rows.append(r)
                    if FIT.get("shots") and (r["fails"] or step % FIT.get("shot_every", 7) == 0):
                        await p.screenshot(path=f"{OUT}/{tag}_{step:02d}_{r.get('kind')}.jpg", type="jpeg", quality=55)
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
            summary[tag] = {"tabs": len(rows), "failing": len(bad), "bad": bad[:6], "ended": bool(rows and rows[-1].get("kind") == "end"),
                            **({"rows": rows} if FIT.get("rows") else {})}
json.dump(summary, open(f"{OUT}/{FIT.get('name', 'fit')}.json", "w"), indent=1)
for k, v in summary.items(): print(k, v["tabs"], "tabs, failing", v["failing"], "end" if v["ended"] else "NO END", json.dumps(v["bad"])[:300])
