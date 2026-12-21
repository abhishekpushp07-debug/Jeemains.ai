import { createRequire } from 'module';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const b = await chromium.launch();
const out = {};
for (const [name, q, sel] of [['gist-panel', '', 'keyfact-face'], ['chip-formula-strip', '?card=wc-bio12-srifp-v3-084', 'keyfact-strip']]) {
  for (const rm of ['no-preference', 'reduce']) {
    const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, colorScheme: 'dark', reducedMotion: rm });
    await ctx.addInitScript(() => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify('dark')); });
    const p = await ctx.newPage();
    await p.goto('http://127.0.0.1:8092/chapter-stories/neet-bio-12-sexual-reproduction-in-flowering-plants' + q);
    await p.getByTestId('chapter-story-tap').first().waitFor({ timeout: 60000 });
    // sheen frames during the first second
    const sheen = await p.evaluate(() => new Promise((res) => { let n = 0; const t0 = performance.now(); const f = () => { if (document.querySelector('[data-testid="keyfact-sheen"]')) n++; if (performance.now() - t0 < 1000) requestAnimationFrame(f); else res(n); }; requestAnimationFrame(f); }));
    await p.waitForTimeout(2000);
    const el = await p.evaluate((sel) => { const e = [...document.querySelectorAll(`[data-testid="${sel}"]`)].find((x) => { const r = x.getBoundingClientRect(); return r.width && r.left >= 0 && r.right <= innerWidth + 1; }); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left + r.width * 0.7, y: r.top + r.height / 2, pe: getComputedStyle(e).pointerEvents, label: e.getAttribute('aria-label') }; }, sel);
    const place = () => p.getByTestId('chapter-story-place').first().textContent();
    const p0 = await place();
    await p.mouse.click(el.x, el.y); await p.waitForTimeout(Number(process.env.WAIT || 700));
    const p1 = await place();
    const st = await p.evaluate(() => { const e = [...document.querySelectorAll('[data-testid="witcard-star"]')].find((x) => { const r = x.getBoundingClientRect(); return r.width && r.left > innerWidth / 2 && r.right <= innerWidth + 1 && r.top > 0; }); const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, card: e.closest('[data-testid^="witcard-wc-"]')?.dataset.testid, n: document.querySelectorAll('[data-testid="witcard-star"]').length }; });
    console.error(name, rm, JSON.stringify(st));
    await p.mouse.click(st.x, st.y); await p.waitForTimeout(600);
    const p2 = await place();
    const marks = await p.evaluate(() => localStorage.getItem('witcards.marks') || '');
    out[`${name}/${rm}`] = { pointerEvents: el.pe, a11y: el.label?.slice(0, 70), sheenFramesFirstSecond: sheen, before: p0, afterTapOnFace: p1, afterStar: p2, starSaved: /wc-bio12/.test(marks) };
    await ctx.close();
  }
}
await b.close();
console.log(JSON.stringify(out, null, 1));
