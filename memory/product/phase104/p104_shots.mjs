// Phase 104 shots (412×915, light + dark): Home JEE + NEET row, Formula screen, JEE Physics + NEET Botany subject
// screens, Match setup tabs, plus a 3× zoom of the ∞ Match bubble (still vs turning).
//   node /app/memory/product/phase104/p104_shots.mjs [base=https://jee-match-preview--6m5g9ita.preview.emergentagent.com]
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const BASE = process.argv[2] || 'https://jee-match-preview--6m5g9ita.preview.emergentagent.com';
const OUT = '/app/memory/product/phase104/shots';
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
async function open(exam, look, dpr = 1) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: dpr });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/manifest.json`);
  await page.evaluate(([e, l]) => {
    localStorage.setItem('witcards.guest_id', JSON.stringify('p104shot-' + Date.now()));
    localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.look', JSON.stringify(l));
  }, [exam, look]);
  return { ctx, page };
}
const shot = (page, name) => page.screenshot({ path: `${OUT}/${name}.jpg`, type: 'jpeg', quality: 70 });
const wait = (page, id) => page.getByTestId(id).first().waitFor({ timeout: 120000 });
for (const look of ['light', 'dark']) {
  { // JEE: Home, Formula, Physics, Match setup
    const { ctx, page } = await open('JEE', look);
    await page.goto(`${BASE}/home`); await wait(page, 'story-ring-formula'); await page.waitForTimeout(7000);
    await shot(page, `p104_home_jee_${look}`);
    await page.getByTestId('home-stories-row').screenshot({ path: `${OUT}/p104_row_jee_${look}.png` });
    await page.getByTestId('story-ring-formula').click(); await wait(page, 'formula-list'); await page.waitForTimeout(3500);
    await shot(page, `p104_formula_jee_${look}`);
    await page.goto(`${BASE}/subject/physics`); await wait(page, 'subject-totals'); await wait(page, 'formula-ring-jee-physics-11'); await page.waitForTimeout(3000);
    await shot(page, `p104_subject_physics_${look}`);
    await page.goto(`${BASE}/match`); await wait(page, 'match-subjects'); await page.waitForTimeout(2500);
    await shot(page, `p104_match_tabs_jee_${look}`);
    await ctx.close();
  }
  { // NEET: Home, Formula, Botany
    const { ctx, page } = await open('NEET', look);
    await page.goto(`${BASE}/home`); await wait(page, 'story-ring-formula'); await page.waitForTimeout(7000);
    await shot(page, `p104_home_neet_${look}`);
    await page.getByTestId('home-stories-row').screenshot({ path: `${OUT}/p104_row_neet_${look}.png` });
    await page.goto(`${BASE}/formula`); await wait(page, 'formula-list'); await page.waitForTimeout(3500);
    await shot(page, `p104_formula_neet_${look}`);
    await page.goto(`${BASE}/subject/biology?group=botany`); await wait(page, 'subject-totals'); await wait(page, 'formula-ring-neet-botany-11'); await page.waitForTimeout(3000);
    await shot(page, `p104_subject_botany_${look}`);
    await ctx.close();
  }
  { // the ∞ bubble at 3×: still (reduced motion) and turning (two moments)
    const { ctx, page } = await open('JEE', look, 3);
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await page.goto(`${BASE}/home`); await wait(page, 'match-bubble-art-image'); await page.waitForTimeout(5000);
    await page.getByTestId('match-bubble').screenshot({ path: `${OUT}/p104_match_bubble_still_${look}.png` });
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    await page.reload(); await wait(page, 'match-bubble-spin'); await page.waitForTimeout(5000);
    for (const [i, t] of [[1, 0], [2, 1500]]) { await page.waitForTimeout(t); await page.getByTestId('match-bubble').screenshot({ path: `${OUT}/p104_match_bubble_turn${i}_${look}.png` }); }
    await ctx.close();
  }
}
await browser.close();
console.log('shots ok', fs.readdirSync(OUT).length);
