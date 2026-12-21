// Phase 94a proof shots: setup in JEE (dark + light at 340 / 390 / 430), NEET subjects, a multi-chapter selection
// with the lowest-level line (JRN-9403), the slider at 65 "Advanced" (JRN-9404), the play placeholder (JRN-9405) and
// the JRN-9401/9402 checks. Levels are seeded in local storage. Usage: node setup_shots.mjs [only]
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.BASE || 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const OUT = '/app/memory/product/phase94/shots';
fs.mkdirSync(OUT, { recursive: true });
const ONLY = process.argv[2] || '';
const SEED = { 'jee-phy-11-laws-of-motion': { level: 37, at: 1 }, 'jee-phy-11-units-and-measurement': { level: 12, at: 1 }, 'jee-phy-11-motion-in-a-plane': { level: 58, at: 1 } };
const b = await chromium.launch();
const res = {};
async function open(look, W, H, exam, path, seed = SEED) {
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2, colorScheme: look });
  await ctx.addInitScript(([l, ex, seed]) => {
    localStorage.setItem('witcards.exam', JSON.stringify(ex)); localStorage.setItem('witcards.look', JSON.stringify(l));
    localStorage.setItem('match.levels.v1', JSON.stringify(JSON.stringify(seed)));
  }, [look, exam, seed]);
  const p = await ctx.newPage();
  await p.goto(B + path);
  await p.getByTestId('match-setup').waitFor({ timeout: 60000 });
  await p.waitForTimeout(3000);
  return { ctx, p };
}
const txt = (p, id) => p.getByTestId(id).first().textContent();
const checked = (p, id) => p.getByTestId(id).first().getAttribute('aria-checked');
if (!ONLY || ONLY === 'sizes') for (const look of ['dark', 'light']) for (const [W, H] of [[340, 720], [390, 844], [430, 932]]) {
  const { ctx, p } = await open(look, W, H, 'JEE', '/match?subject=physics');
  await p.screenshot({ path: `${OUT}/setup_jee_${look}_${W}.png` });
  // overflow check: nothing wider than the screen
  res[`overflow-${look}-${W}`] = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-"]')].filter((e) => { const r = e.getBoundingClientRect(); return r.width && (r.right > innerWidth + 1 || r.left < -1); }).map((e) => e.dataset.testid).slice(0, 5));
  await ctx.close();
}
if (!ONLY || ONLY === 'journeys') {
  const { ctx, p } = await open('dark', 390, 844, 'JEE', '/match?subject=physics');
  const j = {};
  j.physicsPreselected = await checked(p, 'match-subject-physics');
  j.chemistryPreselected = await checked(p, 'match-subject-chemistry');
  j.firstBadges = await p.evaluate(() => [...document.querySelectorAll('[data-testid$="-badge"]')].slice(0, 4).map((e) => e.textContent));
  j.class11 = await p.getByTestId('match-class-physics-11').count(); j.class12 = await p.getByTestId('match-class-physics-12').count();
  j.playDisabledAtStart = await p.getByTestId('match-play').getAttribute('aria-disabled');
  // JRN-9402
  await p.getByTestId('match-subject-chemistry').click(); await p.waitForTimeout(400);
  await p.getByTestId('match-select-all-physics').click(); await p.waitForTimeout(300);
  await p.getByTestId('match-chapter-jee-chem-11-some-basic-concepts-of-chemistry').first().click().catch(() => {});
  await p.getByTestId('match-clear-chemistry').click(); await p.waitForTimeout(300);
  j.physicsCount = await txt(p, 'match-section-physics-count'); j.chemistryCount = await txt(p, 'match-section-chemistry-count');
  j.playEnabledAfter = await p.getByTestId('match-play').getAttribute('aria-disabled');
  await p.getByTestId('match-clear-all').click(); await p.waitForTimeout(300);
  // JRN-9403
  await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').click(); await p.waitForTimeout(500);
  j.singleLevel = await txt(p, 'match-level-value'); j.singleNote = await txt(p, 'match-level-note');
  await p.getByTestId('match-chapter-jee-phy-11-units-and-measurement').click(); await p.waitForTimeout(500);
  j.multiLevel = await txt(p, 'match-level-value'); j.multiNote = await txt(p, 'match-level-note');
  await p.getByTestId('match-chapter-jee-phy-11-motion-in-a-plane').click(); await p.waitForTimeout(500);
  await p.screenshot({ path: `${OUT}/multi_lowest_level_dark.png` });
  // JRN-9404: drag to 63, then + twice
  const box = await p.getByTestId('match-level').boundingBox();
  const xOf = (v) => box.x + 15 + ((v - 1) / 99) * (box.width - 30);
  await p.mouse.move(xOf(j.multiLevel * 1), box.y + box.height / 2); await p.mouse.down();
  for (let i = 1; i <= 12; i++) await p.mouse.move(xOf(12 + ((63 - 12) * i) / 12), box.y + box.height / 2);
  await p.mouse.up(); await p.waitForTimeout(400);
  j.afterDrag = await txt(p, 'match-level-value');
  if (j.afterDrag !== '63') { // fine-tune with the steps to 63 (a pixel can be a level)
    const d = 63 - Number(j.afterDrag); for (let i = 0; i < Math.abs(d); i++) await p.getByTestId(d > 0 ? 'match-level-plus' : 'match-level-minus').click();
  }
  await p.getByTestId('match-level-plus').click(); await p.getByTestId('match-level-plus').click(); await p.waitForTimeout(400);
  j.afterPlus = await txt(p, 'match-level-value'); j.tier = await txt(p, 'match-level-tier');
  j.sliderAria = await p.getByTestId('match-level').evaluate((e) => ({ role: e.getAttribute('role'), now: e.getAttribute('aria-valuenow'), text: e.getAttribute('aria-valuetext'), label: e.getAttribute('aria-label') }));
  await p.screenshot({ path: `${OUT}/slider_65_advanced_dark.png` });
  // JRN-9405
  await p.getByTestId('match-play').click();
  await p.getByTestId('match-play-screen').waitFor({ timeout: 20000 }); await p.waitForTimeout(1500);
  j.playUrl = p.url().replace(B, '');
  for (const k of ['exam', 'subjects', 'level', 'chapters']) j[`play-${k}`] = await txt(p, `match-play-${k}`);
  j.board = await p.getByTestId('match-board').count();
  await p.screenshot({ path: `${OUT}/play_placeholder_dark.png` });
  res.journeys = j;
  await ctx.close();
  // light: the same multi selection + play
  const l = await open('light', 390, 844, 'JEE', '/match?subject=physics');
  for (const id of ['jee-phy-11-laws-of-motion', 'jee-phy-11-units-and-measurement']) { await l.p.getByTestId(`match-chapter-${id}`).click(); await l.p.waitForTimeout(300); }
  await l.p.screenshot({ path: `${OUT}/multi_lowest_level_light.png` });
  await l.p.getByTestId('match-play').click(); await l.p.getByTestId('match-play-screen').waitFor({ timeout: 20000 }); await l.p.waitForTimeout(1500);
  await l.p.screenshot({ path: `${OUT}/play_placeholder_light.png` });
  await l.ctx.close();
}
if (!ONLY || ONLY === 'neet') for (const look of ['dark', 'light']) {
  const { ctx, p } = await open(look, 390, 844, 'NEET', '/match?subject=botany,zoology', {});
  res[`neet-${look}`] = {
    subjects: await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-subject-"]')].filter((e) => !e.dataset.testid.endsWith('-check')).map((e) => `${e.dataset.testid.slice(14)}:${e.getAttribute('aria-checked')}`)),
    botany: await txt(p, 'match-section-botany-count'), zoology: await txt(p, 'match-section-zoology-count'),
    firstBotany: await p.evaluate(() => [...document.querySelectorAll('[data-testid="match-section-botany"] [data-testid^="match-chapter-"]')].filter((e) => !e.dataset.testid.endsWith('-badge')).slice(0, 3).map((e) => e.dataset.testid.slice(14))),
    firstZoology: await p.evaluate(() => [...document.querySelectorAll('[data-testid="match-section-zoology"] [data-testid^="match-chapter-"]')].filter((e) => !e.dataset.testid.endsWith('-badge')).slice(0, 3).map((e) => e.dataset.testid.slice(14))),
  };
  await p.screenshot({ path: `${OUT}/setup_neet_${look}_390.png` });
  await ctx.close();
}
await b.close();
fs.writeFileSync(`/app/memory/product/phase94/setup_checks${ONLY ? '_' + ONLY : ''}.json`, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
