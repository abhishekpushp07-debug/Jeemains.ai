// Phase 51 retest: no-photo medical hero overlap/clip sweep + engineering hero + Updates gating (usage: node p51_hero_sweep.mjs <origin>)
import { createRequire } from 'module';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('/usr/lib/node_modules/@playwright/test');
const origin = process.argv[2];
const MED = ['post-graduate-institute-of-medical-education-and-research-ch', 'institute-of-post-graduate-medical-education-and-research-ko',
  'vardhman-mahavir-medical-college-and-safdarjung-hospital-new', 'saveetha-institute-of-medical-and-technical-sciences',
  'sri-ramachandra-institute-of-higher-education-and-research-c', 'king-george-s-medical-university-lucknow', 'dr-d-y-patil-vidyapeeth-pune',
  'christian-medical-college-vellore', 'kalinga-institute-of-industrial-technology', 'kasturba-medical-college-manipal',
  'aiims-delhi-new-delhi', 'madras-medical-college-and-government-general-hospital-chenn'];
const ENG = ['iit-delhi', 'iit-dharwad', 'iit-goa'];
const browser = await chromium.launch({ args: ['--no-sandbox'] });
for (const vp of [{ width: 340, height: 720 }, { width: 390, height: 844 }]) {
  const ctx = await browser.newContext({ viewport: vp });
  const page = await ctx.newPage();
  for (const id of [...MED, ...ENG]) {
    try {
      await page.goto(`${origin}/colleges/${id}`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('[data-testid=college-type]', { timeout: 30000 });
      await page.waitForTimeout(1200);
      const r = await page.evaluate(() => {
        const q = (s) => document.querySelector(`[data-testid=${s}]`);
        const hero = q('college-hero'), type = q('college-type'), short = q('college-short'), txt = q('college-hero-text');
        const box = hero.parentElement.getBoundingClientRect();
        // leaf text nodes inside the cover (monogram + caption)
        const leaves = [...hero.querySelectorAll('div')].filter((d) => !d.children.length && d.textContent.trim());
        const monoBottom = Math.max(0, ...leaves.map((l) => l.getBoundingClientRect().bottom));
        const monoTexts = leaves.map((l) => l.textContent.trim());
        const t = type.getBoundingClientRect(), s = short.getBoundingClientRect(), tx = txt.getBoundingClientRect();
        const lastChild = [...txt.querySelectorAll('div')].filter((d) => d.textContent.trim()).map((d) => d.getBoundingClientRect().bottom);
        return { heroH: Math.round(box.height), monoBottom: Math.round(monoBottom), typeTop: Math.round(t.top), shortBottom: Math.round(s.bottom), heroBottom: Math.round(box.bottom),
          textBottom: Math.round(Math.max(...lastChild)), monoTexts, short: short.textContent, type: type.textContent,
          tids: ['college-inplace', 'college-facts', 'college-rings', 'college-stories-open', 'college-chance'].filter((x) => document.querySelector(`[data-testid^=${x}]`)),
          tabs: [...document.querySelectorAll('[data-testid]')].map((e) => e.getAttribute('data-testid')).filter((x) => /inplace|section/.test(x)).slice(0, 40),
          bodyTxt: document.body.innerText.includes('Updates'), stateQuota: document.body.innerText.includes('State quota') };
      });
      const overlap = r.monoBottom > r.typeTop;
      const clip = r.textBottom > r.heroBottom + 1;
      console.log(`${vp.width} ${id.slice(0, 40)} heroH=${r.heroH} monoBot=${r.monoBottom} typeTop=${r.typeTop} textBot=${r.textBottom} heroBot=${r.heroBottom} ${overlap ? 'OVERLAP' : 'ok'} ${clip ? 'CLIPPED' : 'ok'} mono=${JSON.stringify(r.monoTexts)} parts=${r.tids.join(',')} updates=${r.bodyTxt} stateQuota=${r.stateQuota}`);
      if (vp.width === 340 || id.startsWith('iit-')) await page.screenshot({ path: `/tmp/p51-${vp.width}-${id.slice(0, 20)}.jpeg`, quality: 40 });
      if (vp.width === 390 && MED.slice(8).includes(id)) console.log('   tids:', r.tabs.join(' '));
    } catch (e) { console.log(`${vp.width} ${id} ERROR ${String(e).slice(0, 200)}`); }
  }
  await ctx.close();
}
await browser.close();
