// v3 (Geist Bold swap): before/after shots of Home and a Wit Card whose bold face shows a formula with ω, plus a
// glyph check in the bold face. Usage: node font_shots.mjs <before|after>
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.BASE || 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const OUT = '/app/memory/product/phase94b/shots';
const TAG = process.argv[2] || 'before';
const CH = process.env.CH || 'jee-phy-11-motion-in-a-plane';
const b = await chromium.launch();
const res = {};
for (const look of ['light', 'dark']) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, colorScheme: look });
  await ctx.addInitScript((l) => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.look', JSON.stringify(l)); }, look);
  const p = await ctx.newPage();
  await p.goto(`${B}/home`, { waitUntil: 'networkidle' }).catch(() => {});
  await p.waitForTimeout(3500);
  await p.screenshot({ path: `${OUT}/font_${TAG}_home_${look}_v3.png` });
  await p.goto(`${B}/cards/${CH}${process.env.SUB ? `?sub=${process.env.SUB}` : ''}`, { waitUntil: 'networkidle' }).catch(() => {});
  await p.waitForTimeout(3500);
  // find the first card page whose Geist-700 text has an ω; page through the horizontal deck
  // the first card whose Geist-700 text (the title) has an ω: scroll the deck pager to it
  const found = await p.evaluate(async () => {
    const el = [...document.querySelectorAll('div[dir="auto"]')].find((e) => getComputedStyle(e).fontFamily.includes('Geist-700') && e.textContent.includes('ω') && e.textContent.length < 80);
    if (!el) return null;
    const sc = [...document.querySelectorAll('div')].filter((d) => d.scrollWidth > d.clientWidth + 200 && d.clientHeight > 400).sort((a, b) => b.clientHeight - a.clientHeight)[0];
    const dx = el.getBoundingClientRect().left - 30; if (sc) sc.scrollLeft += Math.round(dx / sc.clientWidth) * sc.clientWidth;
    await new Promise((r) => setTimeout(r, 900));
    return { text: el.textContent, left: Math.round(el.getBoundingClientRect().left) };
  });
  for (let k = 0; k < 4 && found && found.left > 100; k++) { // wheel the pager until that card is on screen
    await p.mouse.move(200, 650); await p.mouse.wheel(found.left - 24, 0); await p.waitForTimeout(900);
    found.left = await p.evaluate((t) => Math.round([...document.querySelectorAll('div[dir="auto"]')].find((e) => e.textContent === t)?.getBoundingClientRect().left ?? -1), found.text);
  }
  res[look] = { boldOmegaText: found };
  await p.waitForTimeout(600);
  await p.screenshot({ path: `${OUT}/font_${TAG}_card_${look}_v3.png` });
  if (look === 'light') res.glyphs = await p.evaluate(async () => {
    await document.fonts.ready;
    const chars = [...'αβγδεθλμνπρστφχψωΩΔΣ', 'v⃗', ...'→⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉°±×÷√∝≈≤≥∞'];
    const draw = (ch, fam) => { const c = document.createElement('canvas'); c.width = 70; c.height = 70; const x = c.getContext('2d'); x.font = `44px ${fam}`; x.fillText(ch, 8, 52); return c.toDataURL(); };
    // a glyph is right when the bold face draws it like the system's own font would (same letter), never as another letter
    const out = {};
    out.omegaEqualsCapitalOmega = draw('ω', '"Geist-700"') === draw('Ω', '"Geist-700"');
    out.omegaEqualsMu = draw('ω', '"Geist-700"') === draw('μ', '"Geist-700"');
    const seen = new Map(); const dup = [];
    for (const ch of chars) { const d = draw(ch, '"Geist-700"'); if (seen.has(d)) dup.push(`${seen.get(d)}=${ch}`); seen.set(d, ch); }
    out.identicalPairs = dup; // two different characters drawn the same = a wrong glyph mapping
    return out;
  });
  await ctx.close();
}
fs.writeFileSync(`/app/memory/product/phase94b/font_${TAG}_v3.json`, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
await b.close();
