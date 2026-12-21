// Phase 76 v2 proof: the same chip card and the same gist card on Chapter Stories and the Important deck, dark + light,
// before (MODE=before: the Phase 76 v1 layout, captured with the v1 behaviour temporarily restored) and after (v2).
// Also the Important deck at 390x640 (short phone). Records what shows (face / strip / testIDs), the counter after a
// swipe, and face-image (kit webp) requests. Usage: MODE=after node v2_shots.mjs
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const MODE = process.env.MODE || 'after';
const CH = 'neet-bio-12-sexual-reproduction-in-flowering-plants';
const CHIP = 'wc-bio11-tlw-v3-006', DUP = 'wc-bio12-srifp-v3-084', GIST = 'wc-bio12-srifp-v3-001';
const CHAPTER = { [CHIP]: 'neet-bio-11-the-living-world', [DUP]: CH, [GIST]: CH };
const TAG = { 'wc-bio11-tlw-v3-006': 'chip', 'wc-bio12-srifp-v3-084': 'chipformula', 'wc-bio12-srifp-v3-001': 'gist' };
const out = '/tmp/p76/v2'; fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch();
const res = {};
const ctxFor = async (look, h, fav = []) => {
  const ctx = await b.newContext({ viewport: { width: 390, height: h }, deviceScaleFactor: 2, colorScheme: look });
  await ctx.addInitScript(([l, fav]) => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify(l)); localStorage.setItem('witcards.marks', JSON.stringify(JSON.stringify({ fav_cards: fav, fav_chapters: [], seen: [] }))); }, [look, fav]);
  const p = await ctx.newPage();
  const kit = []; p.on('request', (r) => { if (r.url().includes('/fig/kit/')) kit.push(r.url().split('/').pop()); });
  return { ctx, p, kit };
};
const what = (p) => p.evaluate(() => {
  const vis = (id) => [...document.querySelectorAll(`[data-testid="${id}"]`)].filter((e) => { const r = e.getBoundingClientRect(); return r.width && r.left >= -1 && r.right <= innerWidth + 1 && r.bottom > 0 && r.top < innerHeight; });
  const txt = (id) => vis(id).map((e) => e.textContent.trim().slice(0, 80));
  return { face: vis('keyfact-face').length, strip: vis('keyfact-strip').length, term: txt('keyfact-term'), chip: txt('keyfact-chip'), gist: txt('keyfact-gist'), title: txt('witcard-title'), sup: vis('keyfact-sup').length, faceLabel: vis('keyfact-face').map((e) => e.getAttribute('aria-label')?.slice(0, 90)) };
});
for (const look of ['dark', 'light']) {
  for (const [kind, id] of [['chip', CHIP], ['chipformula', DUP], ['gist', GIST]]) {
    const { ctx, p, kit } = await ctxFor(look, 844);
    await p.goto(`${B}/chapter-stories/${CHAPTER[id]}?card=${id}`);
    await p.getByTestId('chapter-story-tap').first().waitFor({ timeout: 60000 });
    await p.waitForTimeout(2500);
    await p.screenshot({ path: `${out}/stories_${kind}_${look}_${MODE}.png` });
    res[`stories-${kind}-${look}`] = { ...(await what(p)), faceKitRequests: kit.length };
    await ctx.close();
  }
  for (const H of [844, 640]) {
    const { ctx, p, kit } = await ctxFor(look, H, [CHIP, DUP, GIST]);
    await p.goto(`${B}/cards/important?subject=biology`);
    await p.getByTestId('witcard-face').waitFor({ timeout: 60000 });
    await p.waitForTimeout(1800);
    const counter = async () => (await p.getByTestId('cards-page').textContent()).match(/(\d+) \/ (\d+)/)?.[0];
    const titleOf = { 'Pollen Grain Size and Spherical Geometry': 'chipformula', 'Multifaceted value of flowers in human society': 'gist' };
    const tag = H === 844 ? 'important' : 'important640';
    for (let i = 0; i < 3; i++) {
      if (i) { await p.mouse.move(195, H - 200); await p.mouse.down(); for (let k = 1; k <= 10; k++) await p.mouse.move(195 + 24 * k, H - 200 + k); await p.mouse.up(); await p.waitForTimeout(1200); }
      const top = (await p.getByTestId('witcard-title').first().textContent()).trim();
      const kind = titleOf[top] ?? 'chip';
      res[`${tag}-${kind}-${look}`] = { counter: await counter(), ...(await what(p)), faceKitRequests: kit.length };
      await p.screenshot({ path: `${out}/${tag}_${kind}_${look}_${MODE}.png` });
    }
    await ctx.close();
  }
}
await b.close();
fs.writeFileSync(`/tmp/p76/v2/shots_${MODE}.json`, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
