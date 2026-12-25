// Phase 104 journeys (JRN-10401…10416, web build on the preview URL, 412×915). Read-only apart from fresh guest ids.
//   node /app/memory/product/phase104/p104_journeys.mjs [base]
import { createRequire } from 'module';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const BASE = process.argv[2] || 'https://jee-match-preview--6m5g9ita.preview.emergentagent.com';
const API = BASE + '/api';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const results = [];
const ok = (id, pass, note = '') => { results.push({ id, pass, note }); console.log(pass ? 'PASS' : 'FAIL', id, note); };
async function open(exam, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: opts.reduce ? 'reduce' : 'no-preference' });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/manifest.json`);
  await page.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p104jrn-' + Date.now() + Math.random())); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.look', JSON.stringify('light')); }, exam);
  return { ctx, page };
}
const vis = (page, id) => page.getByTestId(id).first().waitFor({ state: 'visible', timeout: 90000 }).then(() => true, () => false);
const box = async (page, id) => (await page.getByTestId(id).first().boundingBox()) ?? null;
const rings = (await (await fetch(`${API}/stories/rings`)).json()).rings;
const ids = (e) => rings.filter((r) => r.exam === e && r.count > 0).map((r) => r.id);

// JRN-10401/10403/10407 (structure): each subject screen's Formula row above Important, its own two rings
const SUBJ = { JEE: [['physics', 'Physics'], ['chemistry', 'Chemistry'], ['mathematics', 'Maths']], NEET: [['physics', 'Physics'], ['chemistry', 'Chemistry'], ['biology?group=botany', 'Botany'], ['biology?group=zoology', 'Zoology']] };
for (const exam of ['JEE', 'NEET']) {
  const { ctx, page } = await open(exam);
  for (const [path, s] of SUBJ[exam]) {
    await page.goto(`${BASE}/subject/${path}`);
    const want = rings.filter((r) => r.exam === exam && r.subject === s).sort((a, b) => a.class - b.class).map((r) => r.id);
    const shown = (await vis(page, `formula-ring-${want[0]}`)) && (await vis(page, `formula-ring-${want[1]}`)) && (await vis(page, 'subject-totals'));
    const f = await box(page, 'subject-formula'), imp = await box(page, 'subject-important-open');
    await page.waitForTimeout(1500); const n = await page.locator('[data-testid^="formula-ring-"][data-testid$="-bubble"]').count();
    const l11 = await box(page, `formula-ring-${want[0]}`), l12 = await box(page, `formula-ring-${want[1]}`);
    ok(`JRN-10401/10403 ${exam} ${s}`, shown && f && imp && f.y < imp.y && n === 2 && l11.x < l12.x, `${want.join(',')} shown ${shown} bubbles ${n} above Important: ${f && imp ? f.y < imp.y : '?'}`);
  }
  // JRN-10402: Class 11 ring opens the story viewer; close returns
  const first = rings.find((r) => r.exam === exam && r.subject === 'Physics' && r.class === 11).id;
  await page.goto(`${BASE}/subject/physics`); await vis(page, `formula-ring-${first}`);
  await page.getByTestId(`formula-ring-${first}`).click();
  const viewer = await vis(page, `story-page-${first}`);
  const slide = await vis(page, 'story-slide');
  await page.getByTestId('story-close').first().click().catch(() => null);
  const back = await vis(page, 'subject-totals');
  ok(`JRN-10402 ${exam}`, viewer && slide && back, first);
  await ctx.close();
}

// JRN-10404: Home row order, JEE and NEET
for (const exam of ['JEE', 'NEET']) {
  const { ctx, page } = await open(exam);
  await page.goto(`${BASE}/home`); await vis(page, 'story-ring-formula'); await page.waitForTimeout(4000);
  const f = await box(page, 'story-ring-formula'), d = await box(page, 'story-ring-dream');
  const portals = await page.locator('[data-testid^="match-portal-"]').count();
  if (exam === 'JEE') {
    const m = await box(page, 'match-bubble'), en = await box(page, 'story-ring-english'), lr = await box(page, 'story-ring-lr');
    ok('JRN-10404 JEE row', f && d && m && en && lr && f.x < d.x && d.x < m.x && m.x < en.x && en.x < lr.x && portals === 0, `portals on Home: ${portals}`);
    ok('JRN-10415 JEE dream art', await vis(page, 'story-ring-dream-bubble-image'), (await page.getByTestId('story-label-dream').innerText()).replace('\n', ' '));
  } else {
    const m = await page.getByTestId('match-bubble').count();
    const xs = []; for (const id of ids('NEET')) xs.push((await box(page, `story-ring-${id}`))?.x ?? -1);
    ok('JRN-10404 NEET row', f && d && f.x < d.x && m === 0 && xs.every((x) => x > d.x), `8 rings after Dream: ${xs.filter((x) => x > d.x).length}`);
    ok('JRN-10415 NEET dream art', await vis(page, 'story-ring-dream-bubble-image'));
  }
  // JRN-10405: Formula screen, all rings, each opens, Back to Home
  await page.getByTestId('story-ring-formula').click(); await vis(page, 'formula-list');
  const want = ids(exam); let all = true; for (const id of want) all = all && (await vis(page, `formula-ring-${id}`));
  const groups = await page.locator('[data-testid^="formula-group-"][data-testid$="-seen"]').count();
  await page.getByTestId(`formula-ring-${want[0]}`).click(); const v1 = await vis(page, `story-page-${want[0]}`); await page.getByTestId('story-close').first().click().catch(() => null);
  await vis(page, 'formula-list');
  await page.getByTestId(`formula-ring-${want[want.length - 1]}`).click(); const v2 = await vis(page, `story-page-${want[want.length - 1]}`); await page.getByTestId('story-close').first().click().catch(() => null);
  await vis(page, 'formula-list'); await page.getByTestId('formula-screen-back').click(); const home = await vis(page, 'story-ring-formula');
  ok(`JRN-10405 ${exam} formula screen`, all && v1 && v2 && home && groups === (exam === 'JEE' ? 3 : 4), `${want.length} rings, ${groups} groups all ${all} v1 ${v1} v2 ${v2} home ${home}`);
  await ctx.close();
}

// JRN-10406: rings request fails: subject row hidden, chapters work; Formula screen error card + Retry
{
  const { ctx, page } = await open('JEE');
  let block = true;
  await page.route('**/api/stories/rings**', (r) => (block ? r.abort() : r.continue()));
  await page.goto(`${BASE}/subject/physics`); await vis(page, 'subject-totals'); await page.waitForTimeout(3000);
  const row = await page.getByTestId('subject-formula').count(), chapters = await page.locator('[data-testid^="chapter-row-"]').count();
  ok('JRN-10406 subject row hidden on error', row === 0 && chapters > 3, `row ${row}, chapters ${chapters}`);
  await page.goto(`${BASE}/formula`); const err = await vis(page, 'formula-retry');
  block = false; await page.getByTestId('formula-retry').click(); const list = await vis(page, 'formula-list');
  ok('JRN-10406 formula error + Retry', err && list);
  await ctx.close();
}

// JRN-10408 / 10409: spin on Home, paused off Home, still under reduced motion; badge clear of the pill
{
  const { ctx, page } = await open('JEE');
  await page.goto(`${BASE}/home`); const spin = await vis(page, 'match-bubble-spinning');
  const b = await box(page, 'match-bubble-badge'), m = await box(page, 'match-bubble-art');
  await page.getByTestId('home-tile-physics').click(); await vis(page, 'subject-totals'); await page.waitForTimeout(1500);
  const paused = (await page.getByTestId('match-bubble-paused').count()) === 1;
  await page.goBack(); const again = await vis(page, 'match-bubble-spinning');
  ok('JRN-10408 spin / pause / resume', spin && paused && again);
  // the MATCH pill is the art's lower ~third; the badge must sit in the top half
  ok('JRN-10408 badge off the pill', b && m && b.y + b.height < m.y + m.height * 0.5, b && m ? `badge bottom ${Math.round(b.y + b.height - m.y)} of ${Math.round(m.height)}` : '');
  await ctx.close();
  const r = await open('JEE', { reduce: true });
  await r.page.goto(`${BASE}/home`); const still = await vis(r.page, 'match-bubble-still'); await r.page.waitForTimeout(3000);
  ok('JRN-10409 reduced motion = still', still && (await r.page.getByTestId('match-bubble-spin').count()) === 0);
  await r.ctx.close();
}

// JRN-10410 / 10411 / 10412: tabs
{
  const { ctx, page } = await open('JEE');
  await page.goto(`${BASE}/home`); await vis(page, 'match-bubble'); await page.getByTestId('match-bubble').click();
  const setup = await vis(page, 'match-subjects');
  const phy = await page.getByTestId('match-subject-physics').getAttribute('aria-selected');
  const sec = await vis(page, 'match-section-physics');
  ok('JRN-10410 ∞ opens setup on Physics', setup && phy === 'true' && sec);
  const pick = async (s, k) => { const rows = page.locator(`[data-testid="match-section-${s}"] [data-testid^="match-chapter-"][aria-disabled="false"], [data-testid="match-section-${s}"] [data-testid^="match-chapter-"]:not([aria-disabled="true"])`); const ids2 = []; const n = await rows.count(); for (let i = 0; i < n && ids2.length < k; i++) { const t = await rows.nth(i).getAttribute('data-testid'); if (t.endsWith('-badge') || ids2.includes(t)) continue; ids2.push(t); } for (const t of ids2) await page.getByTestId(t).click(); return ids2; };
  const p2 = await pick('physics', 2);
  await page.getByTestId('match-subject-chemistry').click(); await vis(page, 'match-section-chemistry');
  const visPhy = await page.getByTestId('match-section-physics').isVisible();
  await pick('chemistry', 1);
  await page.getByTestId('match-select-all').click(); const allC = await page.getByTestId('match-subject-chemistry-count').innerText();
  await page.getByTestId('match-clear-all').click(); const clearedC = await page.getByTestId('match-subject-chemistry-count').count();
  const c1 = await pick('chemistry', 1);
  await page.getByTestId('match-subject-physics').click(); await vis(page, 'match-section-physics');
  const pc = await page.getByTestId('match-subject-physics-count').innerText(), cc = await page.getByTestId('match-subject-chemistry-count').innerText();
  const line = await page.getByTestId('match-count').innerText();
  const checked = await Promise.all(p2.map((t) => page.getByTestId(t).getAttribute('aria-checked')));
  ok('JRN-10411 tabs keep choices', !visPhy && Number(allC) > 1 && clearedC === 0 && pc === '2' && cc === '1' && /^3 of \d+ chapters$/.test(line) && checked.every((c) => c === 'true'), `${line}; phy ${pc}, chem ${cc}`);
  // play carries all three chapters
  await page.getByTestId('match-play').click().catch(() => null);
  await page.waitForTimeout(2500);
  const url = page.url();
  ok('JRN-10411 play carries all chosen', /match\/play/.test(url) && decodeURIComponent(url).includes(c1[0].replace('match-chapter-', '')) && p2.every((t) => decodeURIComponent(url).includes(t.replace('match-chapter-', ''))) && /subjects=physics(%2C|,)chemistry/.test(url), url.slice(0, 160));
  await page.goto(`${BASE}/match?subject=chemistry&chapter=jee-chem-11-redox-reactions`); await vis(page, 'match-section-chemistry'); await page.waitForTimeout(1500);
  const chemSel = await page.getByTestId('match-subject-chemistry').getAttribute('aria-selected');
  const redox = await page.getByTestId('match-chapter-jee-chem-11-redox-reactions').getAttribute('aria-checked').catch(() => null);
  await page.goto(`${BASE}/match?subject=maths`); await vis(page, 'match-section-maths'); await page.waitForTimeout(1000);
  const mSel = await page.getByTestId('match-subject-maths').getAttribute('aria-selected');
  ok('JRN-10412 deep links', chemSel === 'true' && redox === 'true' && mSel === 'true', `redox ${redox}`);
  await ctx.close();
}

// JRN-10414: Match API blocked, portal cached on -> resting look and the note
{
  const { ctx, page } = await open('JEE');
  await page.goto(`${BASE}/home`); await vis(page, 'match-bubble-spinning'); // the switch is now cached on this phone
  await page.route('**/api/match/**', (r) => r.abort());
  await page.reload(); const rest = await vis(page, 'match-bubble-resting');
  await page.getByTestId('match-bubble').click(); const note = await page.getByTestId('note-toast-text').first().innerText().catch(() => '');
  ok('JRN-10414 resting', rest && /Match is resting/.test(note), note);
  await ctx.close();
}

// JRN-10416
{
  const p = (await (await fetch(`${API}/match/v1/catalog`)).json()).features.portal;
  ok('JRN-10416 catalog', p.JEE === true && p.NEET === false, JSON.stringify(p));
}
await browser.close();
const fail = results.filter((r) => !r.pass);
console.log(`SUMMARY ${results.length - fail.length}/${results.length} passed`);
process.exit(fail.length ? 1 : 0);
