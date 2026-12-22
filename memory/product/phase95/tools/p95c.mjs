// Phase 95 fix (resume bad_moves): repro + verification on the DEV web build against the REAL backend.
// Each run: start a server round, drive it with the dev seam __matchAuto (85 ms swipes through the normal entry path),
// reload the page at a random moment (mid-animation / absorb / splash, or right after a time-out), Resume from setup,
// finish with __matchAuto, and record the server's verdict. On a rejection the finish body + saved log are kept.
// Variants: anim (reload at a random moment inside an 85 ms swipe stream), absorb (reload 0-100 ms after the score moves:
// a merge is animating), splash (reload 0-120 ms after a set completes: the splash is animating), timeout (reload 0-300 ms
// after a time-out fired). A round that ends before the reload is retried (it has nothing to resume).
// usage: node p95c.mjs <runs> [variant: mix|anim|absorb|splash|timeout]  ->  check_p2_resume20.json
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const N = Number(process.argv[2] || 20), VARIANT = process.argv[3] || 'mix';
const B = process.env.BASE || 'http://localhost:3000', OUT = process.env.OUT || '/app/memory/product/phase95/check_p2_resume20.json';
const CH = ['jee-phy-11-laws-of-motion', 'jee-phy-11-work-energy-and-power', 'jee-chem-11-redox-reactions', 'jee-phy-11-units-and-measurement'];
const b = await chromium.launch();
const c = await b.newContext({ viewport: { width: 390, height: 844 } });
await c.addInitScript(() => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.decor.v1', 'true'); localStorage.setItem('match.portal.dev', 'true'); });
const p = await c.newPage();
const devErr = []; p.on('console', (m) => { const t = m.text(); if (/MATCH INVARIANT|bad_moves|bad_timer/.test(t)) devErr.push(t.slice(0, 4000)); });
let fin = null; p.on('response', async (r) => { if (/\/sessions\/[^/]+\/finish$/.test(r.url())) { let body = null; try { body = JSON.parse(r.request().postData() || 'null'); } catch { /* */ } fin = { status: r.status(), body, answer: await r.text().catch(() => '') }; } });
const saved = () => p.evaluate(() => { const g = (k) => { const v = localStorage.getItem(k); try { const x = JSON.parse(v); return typeof x === 'string' ? JSON.parse(x) : x; } catch { return null; } }; return g('match.resume.log.v2'); });
const txt = async (id) => (await p.getByTestId(id).first().innerText().catch(() => '')).trim();
const rnd = (a, b2) => a + Math.floor(Math.random() * (b2 - a));
const runs = [];
await p.goto(`${B}/home`); await p.getByTestId('home-stories-row').waitFor({ timeout: 180000 });
for (let i = 0; i < N; i++) {
  const v = VARIANT === 'mix' ? ['anim', 'absorb', 'splash', 'anim', 'timeout'][i % 5] : VARIANT;
  const ch = CH[i % CH.length], level = v === 'timeout' || v === 'ended' ? 1 : rnd(1, 12);
  const run = { i, v, ch, level, attempts: 0 };
  for (;;) { run.attempts += 1; try {
    fin = null; devErr.length = 0;
    await p.evaluate(() => { localStorage.removeItem('match.resume.head.v1'); localStorage.removeItem('match.resume.log.v1'); });
    await p.goto(`${B}/match/play?chapter_ids=${ch}&level=${level}`); await p.getByTestId('match-board').waitFor({ timeout: 90000 });
    if (v === 'ended') { // the round ends, its finish is held (never reaches the server), the page reloads while it waits
      let seen = false;
      await c.route('**/api/match/v1/sessions/*/finish', async (rt) => { seen = true; await new Promise((r) => setTimeout(r, 6000)); await rt.abort().catch(() => null); });
      const t1 = Date.now();
      while (!seen && Date.now() - t1 < 150000) { await p.evaluate(() => globalThis.__matchAuto?.(40)); await p.waitForTimeout(1500); }
      await p.waitForTimeout(rnd(0, 300));
      run.invBefore = await p.evaluate(() => globalThis.__matchInvariant ?? null);
      await p.reload({ waitUntil: 'commit' }); await c.unroute('**/api/match/v1/sessions/*/finish');
      run.saved = await saved().then((l) => l && { entries: l.moves.length, final: l.final, elapsed: l.elapsed });
      await p.goto(`${B}/match`); await p.getByTestId('match-resume-prompt').waitFor({ timeout: 90000 });
      run.prompt = await txt('match-resume-line'); run.title = await txt('match-resume-title');
      fin = null;
      await p.getByTestId('match-resume-send').click(); await p.getByTestId('match-resume-sent-line').waitFor({ timeout: 30000 });
      run.verified = await txt('match-resume-sent-line');
      run.finish = fin && { status: fin.status, answer: fin.answer.slice(0, 200), entries: fin.body?.log?.moves?.length };
      run.after = await saved();
      break;
    }
    await p.waitForTimeout(rnd(200, 900));
    if (v === 'timeout') { // wait for the first time-out (-1 life), then reload inside its 250 ms tick window
      await p.evaluate(() => globalThis.__matchAuto?.(3));
      await p.waitForFunction(() => /4 of 5/.test(document.querySelector('[data-testid="match-hud-lives"]')?.getAttribute('aria-label') || ''), null, { timeout: 60000, polling: 50 });
      await p.waitForTimeout(rnd(0, 300));
    } else if (v === 'absorb' || v === 'splash') { // stream swipes; reload just after a merge (score moves) / a completion (learned strip grows)
      const sel = v === 'absorb' ? '[data-testid="match-hud-score"]' : '[data-testid^="match-learned-"]';
        await p.evaluate((sel) => { window.__v0 = sel.includes('score') ? document.querySelector(sel)?.innerText : document.querySelectorAll(sel).length; }, sel);
      let hit = false;
      for (let k = 0; k < 12 && !hit; k++) { // keep the stream going until it happens (or the round ends: retried below)
        await p.evaluate(() => globalThis.__matchAuto?.(60));
        hit = await p.waitForFunction((sel) => { const now = sel.includes('score') ? document.querySelector(sel)?.innerText : document.querySelectorAll(sel).length; return now !== window.__v0; }, sel, { timeout: 5200, polling: 'raf' }).then(() => true).catch(() => false);
      }
      run.trigger = hit;
      await p.waitForTimeout(rnd(0, v === 'absorb' ? 100 : 120));
    } else { // a stream of 85 ms swipes; reload somewhere inside it (a slide / absorb / splash is usually animating)
      await p.evaluate((n) => globalThis.__matchAuto?.(n), rnd(10, 40)); await p.waitForTimeout(rnd(250, 2600));
    }
    if (await p.getByTestId('match-results').count()) { run.retried = (run.retried ?? 0) + 1; if (run.attempts < 4) continue; throw new Error('the round kept ending before the reload'); }
    run.invBefore = await p.evaluate(() => globalThis.__matchInvariant ?? null);
    run.hudBefore = { moves: await p.getByTestId('match-hud-moves').getAttribute('aria-label').catch(() => ''), lives: await p.getByTestId('match-hud-lives').getAttribute('aria-label').catch(() => '') };
    await p.reload({ waitUntil: 'commit' });
    run.saved = await saved().then((l) => l && { entries: l.moves.length, ms: l.ms.length, elapsed: l.elapsed, timeouts: l.timeouts });
    await p.goto(`${B}/match`); await p.getByTestId('match-resume-prompt').waitFor({ timeout: 90000 });
    run.prompt = await txt('match-resume-line');
    if (await p.getByTestId('match-resume-send').count()) { // the round had just ended (its finish was in flight at the reload): send it
      run.kind = 'ended'; fin = null;
      await p.getByTestId('match-resume-send').click(); await p.getByTestId('match-resume-sent-line').waitFor({ timeout: 30000 });
      run.verified = await txt('match-resume-sent-line');
      run.finish = fin && { status: fin.status, answer: fin.answer.slice(0, 200), entries: fin.body?.log?.moves?.length };
      break;
    }
    run.kind = 'resumed';
    await p.getByTestId('match-resume-yes').click(); await p.getByTestId('match-board').waitFor({ timeout: 60000 }); await p.waitForTimeout(600);
    run.hudAfter = { moves: await p.getByTestId('match-hud-moves').getAttribute('aria-label').catch(() => ''), lives: await p.getByTestId('match-hud-lives').getAttribute('aria-label').catch(() => '') };
    const t0 = Date.now();
    while (Date.now() - t0 < 150000 && !(await p.getByTestId('match-results').count())) { await p.evaluate(() => globalThis.__matchAuto?.(40)); await p.waitForTimeout(4000); }
    await p.getByTestId('match-results').waitFor({ timeout: 30000 }); await p.waitForTimeout(2500);
    run.verified = await txt('match-results-verified');
    run.invAfter = await p.evaluate(() => globalThis.__matchInvariant ?? null);
    run.finish = fin && { status: fin.status, answer: fin.answer.slice(0, 200), entries: fin.body?.log?.moves?.length };
    if (fin && fin.status !== 200) run.failedBody = fin.body;
  } catch (e) { run.error = String(e).slice(0, 300); }
  break; }
  run.devErrors = [...devErr];
  runs.push(run);
  console.log(JSON.stringify({ i, v, kind: run.kind, att: run.attempts, inv: [run.invBefore?.checks, run.invAfter?.checks, (run.invBefore?.fails ?? 0) + (run.invAfter?.fails ?? 0)], verified: run.verified, status: run.finish?.status, prompt: run.prompt, hudBefore: run.hudBefore?.moves, hudAfter: run.hudAfter?.moves, err: run.error, dev: run.devErrors.length }));
  const inv = runs.reduce((a, r) => ({ checks: a.checks + (r.invBefore?.checks ?? 0) + (r.invAfter?.checks ?? 0), fails: a.fails + (r.invBefore?.fails ?? 0) + (r.invAfter?.fails ?? 0) }), { checks: 0, fails: 0 });
  fs.writeFileSync(OUT, JSON.stringify({ variant: VARIANT, n: N, ok: runs.filter((r) => /Verified by the server/.test(r.verified || '')).length, invariant: inv, runs }, null, 1));
}
await b.close();
