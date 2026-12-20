// Phase 73a smoke after a cold open: Home → Quiz (Rapid Fire arena) → Rank → Wit Cards subject → Important deck.
// Taps start while the hand-off is still playing, to prove the splash layer never blocks interaction.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const out = process.argv[2] || '/tmp/p73/smoke'; fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 390, height: 844 } });
await ctx.addInitScript(() => { try { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.look', JSON.stringify('dark')); } catch {} });
const p = await ctx.newPage();
const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
const res = {};
const step = async (name, fn) => { const t = Date.now(); try { await fn(); res[name] = `ok ${Date.now() - t}ms`; } catch (e) { res[name] = 'FAIL ' + String(e).split('\n')[0].slice(0, 160); } };
await p.goto(B + '/');
await step('home', async () => { await p.getByTestId('home-screen').waitFor({ timeout: 60000 }); });
await step('tap-during-handoff', async () => {
  const splashUp = await p.getByTestId('boot-splash').count();
  await p.getByTestId('tab-rank').click({ timeout: 5000 });
  await p.waitForURL(/\/rank/, { timeout: 5000 });
  res.splashWasUpAtTap = splashUp > 0;
});
await step('rank', async () => { await p.getByTestId('rank-screen').waitFor({ timeout: 15000 }); await p.waitForTimeout(1200); await p.screenshot({ path: `${out}/2_rank.jpg`, quality: 60 }); });
await step('quiz-arena', async () => { await p.getByTestId('tab-quiz').click(); await p.getByTestId('arena-screen').waitFor({ timeout: 15000 }); await p.waitForTimeout(1500); await p.screenshot({ path: `${out}/3_rapid_fire.jpg`, quality: 60 }); });
await step('home-again', async () => { await p.goto(B + '/home'); await p.getByTestId('home-screen').waitFor({ timeout: 30000 }); await p.waitForTimeout(1500); await p.screenshot({ path: `${out}/1_home.jpg`, quality: 60 }); res.splashOnSoftNav = await p.getByTestId('boot-splash').count(); });
await step('witcards-subject', async () => { await p.goto(B + '/subject/physics'); await p.getByTestId('subject-class-tabs').waitFor({ timeout: 30000 }); await p.getByTestId('subject-tab-12').click(); await p.waitForTimeout(1200); await p.screenshot({ path: `${out}/4_witcards_subject.jpg`, quality: 60 }); });
await step('important-deck', async () => { await p.getByTestId('subject-important-open').click(); await p.waitForURL(/important/, { timeout: 15000 }); await p.waitForTimeout(2500); await p.screenshot({ path: `${out}/5_important.jpg`, quality: 60 }); });
console.log(JSON.stringify({ res, errs }));
await b.close();
