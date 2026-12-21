// Phase 94c proof driver (dev preview): UI v5 shots. Usage: node shots.mjs <mode>
//   board (EXAM=JEE|NEET WS=390,340 LV=1 AUTO=n) | timeout | cleared | failed | setup | timer
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.BASE || 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const OUT = '/app/memory/product/phase94c/shots';
fs.mkdirSync(OUT, { recursive: true });
const MODE = process.argv[2] || 'board';
const SUF = process.env.SUF || '';
const LOM = 'jee-phy-11-laws-of-motion';
const names = encodeURIComponent(JSON.stringify({ [LOM]: 'Laws of Motion' }));
const b = await chromium.launch();
async function open({ exam = 'JEE', W = 390, H = 844, level = 1, path } = {}) {
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  await ctx.addInitScript(([exam]) => { localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.coach.decor.v1', 'true'); }, [exam]);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.goto(path ? `${B}${path}` : `${B}/match/play?chapter_ids=${LOM}&level=${level}&names=${names}`);
  if (!path) await p.getByTestId('match-board').waitFor({ timeout: 60000 });
  await p.waitForTimeout(1200);
  return { ctx, p, errs };
}
async function swipe(p, dir) {
  const box = await p.getByTestId('match-board').boundingBox();
  const cx = box.x + box.width / 2, cy = box.y + box.height / 2, d = 90;
  const [dx, dy] = { up: [0, -d], down: [0, d], left: [-d, 0], right: [d, 0] }[dir];
  await p.mouse.move(cx, cy); await p.mouse.down();
  for (let i = 1; i <= 5; i++) await p.mouse.move(cx + (dx * i) / 5, cy + (dy * i) / 5);
  await p.mouse.up();
}
const facts = (p) => p.evaluate(() => {
  const q = (id) => document.querySelector(`[data-testid="${id}"]`);
  const a = (id) => q(id)?.getAttribute('aria-label') ?? q(id)?.textContent;
  const out = Object.fromEntries(['match-hud-level', 'match-hud-score', 'match-hud-best', 'match-hud-time', 'match-hud-moves', 'match-hud-lives', 'match-tiles-left', 'match-stars', 'match-status-title', 'match-status-tip', 'match-hint', 'match-undo', 'match-help'].map((k) => [k, a(k) ?? null]));
  out.world = document.querySelector('[data-testid^="match-world-"]')?.dataset.testid;
  out.tiles = document.querySelectorAll('[data-testid^="match-tile-"][aria-label]').length;
  out.circles = document.querySelectorAll('[data-testid$="-shape-circle"]').length;
  out.pills = [...document.querySelectorAll('[data-testid$="-count"]')].map((e) => e.textContent);
  const bd = q('match-board')?.getBoundingClientRect(); out.board = bd && `${bd.width}x${bd.height}`;
  out.overflowX = document.documentElement.scrollWidth > innerWidth + 1;
  return out;
});
const res = {};
const EXAMS = (process.env.EXAMS || 'JEE,NEET').split(',');
if (MODE === 'board') {
  for (const exam of EXAMS) for (const W of (process.env.WS || '390').split(',').map(Number)) {
    const { ctx, p, errs } = await open({ exam, W, level: Number(process.env.LV || 9) });
    for (const d of ['left', 'down', 'right', 'up', 'left', 'down'].slice(0, Number(process.env.SW ?? 6))) { await swipe(p, d); await p.waitForTimeout(260); }
    await p.waitForTimeout(600);
    await p.screenshot({ path: `${OUT}/board_${exam}_${W}${process.env.TAG || ""}${SUF}.png` });
    res[`${exam}-${W}`] = { ...(await facts(p)), errs }; await ctx.close();
  }
}
if (MODE === 'timeout') {
  const { ctx, p, errs } = await open({ exam: process.env.EXAM || 'NEET', level: 17 });
  const before = await facts(p);
  await p.evaluate(() => globalThis.__matchTimeout?.());
  await p.waitForTimeout(520);
  await p.screenshot({ path: `${OUT}/timeout_plus15_${process.env.EXAM || 'NEET'}${SUF}.png` });
  await p.waitForTimeout(900);
  res.timeout = { before, after: await facts(p), errs }; await ctx.close();
}
if (MODE === 'timer') { // L17: 46 s; counts down while playing, stops on help / pause, resumes where it stopped
  const { ctx, p, errs } = await open({ exam: 'JEE', level: 17 });
  const t = async () => (await facts(p))['match-hud-time'];
  const r = { start: await t() }; await p.waitForTimeout(3000); r.after3s = await t();
  await p.getByTestId('match-help').click(); await p.waitForTimeout(300); r.helpOpen = await t(); await p.waitForTimeout(3000); r.help3s = await t();
  await p.getByTestId('match-coach-skip').click().catch(() => {}); await p.waitForTimeout(2000); r.resumed2s = await t();
  await p.getByTestId('match-pause').click(); await p.waitForTimeout(300); r.pause = await t(); await p.waitForTimeout(2500); r.pause2_5s = await t();
  await p.getByTestId('match-resume').click(); await p.waitForTimeout(1000); r.resumed1s = await t();
  const vis = (v) => p.evaluate((v) => { Object.defineProperty(document, 'visibilityState', { value: v, configurable: true }); Object.defineProperty(document, 'hidden', { value: v === 'hidden', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }, v);
  await vis('hidden'); await p.waitForTimeout(300); r.background = await t(); await p.waitForTimeout(3000); r.background3s = await t();
  await vis('visible'); await p.waitForTimeout(1200); r.foreground1s = await t();
  res.timer = { ...r, errs }; await ctx.close();
}
if (MODE === 'tamper') { // dev seam: the clock is pushed past the wall clock -> the server answers bad_timer
  const { ctx, p, errs } = await open({ exam: process.env.EXAM || 'NEET', level: 9 });
  for (let i = 0; i < 3; i++) { await swipe(p, ['left', 'down', 'right'][i]); await p.waitForTimeout(250); }
  for (let i = 0; i < 5; i++) { await p.evaluate(() => globalThis.__matchTimeout?.()); await p.waitForTimeout(450); }
  await p.getByTestId('match-results').waitFor({ timeout: 20000 }); await p.waitForTimeout(1500);
  await p.screenshot({ path: `${OUT}/round_tampered_${process.env.EXAM || 'NEET'}${SUF}.png` });
  res.tamper = { results: await p.evaluate(() => document.querySelector('[data-testid="match-results"]')?.innerText.slice(0, 400)), errs }; await ctx.close();
}
if (MODE === 'failed') { // REAL time-outs at L1: 30 s, then +15 s each, 5 lives -> about 90 s
  const { ctx, p, errs } = await open({ exam: process.env.EXAM || 'NEET', level: 1 });
  await swipe(p, 'left'); await p.waitForTimeout(300);
  await p.getByTestId('match-results').waitFor({ timeout: 130000 }); await p.waitForTimeout(1500);
  await p.screenshot({ path: `${OUT}/round_failed_${process.env.EXAM || 'NEET'}${SUF}.png` });
  res.failed = { results: await p.evaluate(() => document.querySelector('[data-testid="match-results"]')?.innerText.slice(0, 300)), errs }; await ctx.close();
}
if (MODE === 'cleared') {
  let got = null;
  for (let run = 0; run < Number(process.env.RUNS || 6) && !got; run++) {
    const { ctx, p, errs } = await open({ exam: process.env.EXAM || 'NEET', level: 1 });
    for (let k = 0; k < 70; k++) {
      await p.evaluate(() => globalThis.__matchAuto?.(6)); await p.waitForTimeout(560);
      if (await p.getByTestId('match-results').count()) break;
    }
    if (await p.getByTestId('match-results').count()) {
      await p.waitForTimeout(450); await p.screenshot({ path: `${OUT}/round_cleared_burst_${process.env.EXAM || 'NEET'}${SUF}.png` });
      await p.waitForTimeout(1800); await p.screenshot({ path: `${OUT}/round_cleared_stars_${process.env.EXAM || 'NEET'}${SUF}.png` });
      got = { run, text: await p.evaluate(() => document.querySelector('[data-testid="match-results"]')?.innerText.slice(0, 500)), stars: await p.evaluate(() => document.querySelector('[data-testid="match-results-stars"]')?.getAttribute('aria-label')), errs };
    }
    await ctx.close();
  }
  res.cleared = got;
}
if (MODE === 'setup') {
  for (const exam of EXAMS) {
    const { ctx, p, errs } = await open({ exam, path: '/match' });
    await p.waitForTimeout(2500);
    await p.screenshot({ path: `${OUT}/setup_${exam}${SUF}.png` });
    res[`setup-${exam}`] = { world: await p.evaluate(() => document.querySelector('[data-testid^="match-world-"]')?.dataset.testid), errs }; await ctx.close();
  }
}
if (MODE === 'undohint') { // JRN-94c07 / 08 / 12
  const { ctx, p, errs } = await open({ exam: 'JEE', level: Number(process.env.LV || 9) });
  const f = async () => { const x = await facts(p); return { moves: x['match-hud-moves'], score: x['match-hud-score'], undo: x['match-undo'], hint: x['match-hint'], status: x['match-status-title'], tip: x['match-status-tip'] }; };
  const r = { start: await f() };
  for (const d of ['left', 'down']) { await swipe(p, d); await p.waitForTimeout(300); }
  r.after2 = await f();
  await p.getByTestId('match-undo').click(); await p.waitForTimeout(400); r.undone = await f();
  r.undoDisabled = await p.getByTestId('match-undo').getAttribute('aria-disabled');
  await p.getByTestId('match-hint').click(); await p.waitForTimeout(500); r.hinted = await f();
  r.glowing = await p.evaluate(() => [...document.querySelectorAll('[data-testid$="-hint"]')].map((e) => e.dataset.testid));
  r.hintDisabled = await p.getByTestId('match-hint').getAttribute('aria-disabled');
  await p.screenshot({ path: `${OUT}/hint_glow_JEE${SUF}.png` });
  res.undohint = { ...r, errs }; await ctx.close();
}
if (MODE === 'traprefuse') { // an undo straight after a trap is refused (dev: force a trap, L60)
  const { ctx, p, errs } = await open({ exam: 'JEE', path: `/match/play?chapter_ids=${process.env.CH || "jee-chem-11-chemical-bonding-and-molecular-structure"}&level=60&forceTrap=1` });
  await p.getByTestId('match-toast-trap').waitFor({ timeout: 60000 }).catch(() => {});
  await p.waitForTimeout(500);
  res.traprefuse = { level: (await facts(p))['match-hud-level'], practice: await p.getByTestId('match-practice-badge').count(), btn: await p.getByTestId('match-dev-force-trap').textContent().catch(() => null), moves: (await facts(p))['match-hud-moves'], frost: await p.locator('[data-testid$="-frost"]').count(), toast: await p.getByTestId('match-toast-trap').count(), undo: await p.getByTestId('match-undo').getAttribute('aria-label'), disabled: await p.getByTestId('match-undo').getAttribute('aria-disabled'), status: (await facts(p))['match-status-title'], errs };
  await ctx.close();
}
if (MODE === 'contrast') { // v5.1: per-tile text line boxes + hue on live boards, for tools/contrast51.py
  const out = [];
  for (const exam of EXAMS) for (const lv of (process.env.LVS || '17,45').split(',').map(Number)) for (let k = 0; k < Number(process.env.K || 2); k++) {
    const { ctx, p } = await open({ exam, level: lv });
    const tag = `${exam}_L${lv}_${k}`;
    await p.screenshot({ path: `/tmp/c51_${tag}.png` });
    const tiles = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].filter((e) => /^match-tile-\d-\d$/.test(e.getAttribute('data-testid'))).map((e) => {
      const hue = e.querySelector('[data-testid*="-hue-"]')?.getAttribute('data-testid')?.split('-hue-')[1] ?? null;
      const boxes = [...e.querySelectorAll('div[dir="auto"]')].filter((t) => getComputedStyle(t).color === 'rgb(255, 255, 255)' && t.textContent.trim()).map((t) => { t.setAttribute('data-c51', '1'); const r = t.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; });
      return { id: e.getAttribute('data-testid'), hue, boxes };
    }).filter((t) => t.hue && t.boxes.length));
    fs.writeFileSync(`/tmp/c51_${tag}.json`, JSON.stringify(tiles));
    // B: the ink hidden, its outline kept; C: both hidden - the diffs give the exact glyph and outline masks
    await p.evaluate(() => document.querySelectorAll('[data-c51]').forEach((t) => { t.style.color = 'transparent'; }));
    await p.waitForTimeout(150); await p.screenshot({ path: `/tmp/c51_${tag}.B.png` });
    await p.evaluate(() => document.querySelectorAll('[data-c51]').forEach((t) => { t.style.textShadow = 'none'; }));
    await p.waitForTimeout(150); await p.screenshot({ path: `/tmp/c51_${tag}.C.png` });
    await ctx.close();
  }
  res.contrast = 'ok';
}
if (MODE === 'tabs') { // v5.1: subject tabs on a two-subject game; tap Physics -> the NEXT round deals Physics only
  const two = `${LOM},jee-chem-11-structure-of-atom`;
  const { ctx, p, errs } = await open({ exam: 'JEE', path: `/match/play?chapter_ids=${two}&level=5` });
  await p.getByTestId('match-board').waitFor({ timeout: 60000 }); await p.waitForTimeout(1500);
  const bodies = []; p.on('request', (q) => { if (q.method() === 'POST' && /\/sessions$/.test(q.url())) bodies.push(q.postData()); });
  const st = () => p.evaluate(() => ['physics', 'chemistry', 'maths'].map((id) => { const e = document.querySelector(`[data-testid="match-subject-tab-${id}"]`); return [id, e?.getAttribute('aria-selected'), e?.getAttribute('aria-disabled')]; }));
  const r = { before: await st() };
  await p.getByTestId('match-subject-tab-physics').click(); await p.waitForTimeout(300);
  r.afterTap = await st(); r.note = await p.getByTestId('match-subject-next').textContent().catch(() => null);
  r.boardStill = await p.getByTestId('match-board').count(); // the current round keeps playing
  await p.screenshot({ path: `${OUT}/tabs_JEE_two_subjects${SUF}.png` });
  for (let k = 0; k < 5; k++) { await p.evaluate(() => globalThis.__matchTimeout?.()); await p.waitForTimeout(500); }
  await p.getByTestId('match-results').waitFor({ timeout: 20000 });
  await p.getByText(/^(Try again|Replay)$/).first().click(); await p.getByTestId('match-board').waitFor({ timeout: 30000 }); await p.waitForTimeout(800);
  r.nextRoundStart = bodies.map((b) => JSON.parse(b)); r.tabsNext = await st();
  await p.getByTestId('match-subject-tab-physics').click(); await p.waitForTimeout(300); r.afterUntap = await st();
  res.tabs = { ...r, errs }; await ctx.close();
}
if (MODE === 'hues') { // v5.3 tester check (replaces 94b's L<=20 hint check): facts NEVER share an anchor colour, at any level
  for (const exam of EXAMS) for (const lv of (process.env.LVS || '5,45').split(',').map(Number)) {
    const { ctx, p, errs } = await open({ exam, level: lv });
    const r = { exam, level: lv, boards: 0, factSharesAnchor: 0, factLooksLikeAnchor: 0, anchorClash: 0, anchorOnFactOnlyHue: 0, factSymbols: 0, touchingSameFact: 0, retints: 0, retintsWithoutAnchorClash: 0, distinctFactHues: [], factHuesUsed: new Set() };
    let last = new Map();
    for (let i = 0; i < +(process.env.N || 40); i++) {
      if (await p.getByTestId('match-results').count()) break;
      const h = await p.evaluate(() => globalThis.__matchHues?.()); if (!h) break; r.boards++;
      const cells = h.tiles, tiles = cells.filter(Boolean), anchors = tiles.filter((t) => t.kind === 'anchor'), facts = tiles.filter((t) => t.kind === 'fact');
      const ah = anchors.map((a) => a.hue);
      if (new Set(ah).size !== ah.length) r.anchorClash++;
      r.anchorOnFactOnlyHue += ah.filter((x) => x >= 9).length;
      for (const f of facts) {
        r.factHuesUsed.add(f.hue);
        if (ah.includes(f.hue)) r.factSharesAnchor++;
        if (({ 11: [2] }[f.hue] ?? []).some((j) => ah.includes(j))) r.factLooksLikeAnchor++; // coral~red
        if (last.has(f.id) && last.get(f.id) !== f.hue) { r.retints++; { const o = last.get(f.id); if (!ah.includes(o) && !(({ 11: [2] }[o] ?? []).some((j) => ah.includes(j)))) r.retintsWithoutAnchorClash++; } }
      }
      cells.forEach((t, at) => { if (!t || t.kind !== 'fact') return; for (const n of [at + 1, at + 5]) { if (n === at + 1 && (at + 1) % 5 === 0) continue; const o = cells[n]; if (o && o.kind === 'fact' && o.hue === t.hue) r.touchingSameFact++; } });
      r.distinctFactHues.push(new Set(facts.map((f) => f.hue)).size + '/' + facts.length);
      r.factSymbols += await p.evaluate((kinds) => [...document.querySelectorAll('[data-testid*="-sym-"]')].filter((e) => { const m = /^match-tile-(\d)-(\d)-sym-/.exec(e.dataset.testid); return m && kinds[+m[1] * 5 + +m[2]] === 'fact'; }).length, cells.map((t) => t?.kind ?? null));
      last = new Map(facts.map((f) => [f.id, f.hue]));
      await p.evaluate((n) => globalThis.__matchAuto?.(n), +(process.env.STEP || 3)); await p.waitForTimeout(420);
    }
    r.factHuesUsed = [...r.factHuesUsed].sort((a, b) => a - b); r.distinctFactHues = r.distinctFactHues.slice(0, 12).join(' ');
    res[`${exam}_L${lv}`] = { ...r, errs }; await ctx.close();
  }
}
if (MODE === 'probe') { // v5.1 dev: evaluate $JS on a live board (exam $EXAM, level $LV) and print it
  const { ctx, p, errs } = await open({ exam: process.env.EXAM || 'NEET', level: Number(process.env.LV || 9) });
  console.log(JSON.stringify({ probe: await p.evaluate(process.env.JS || '1'), errs }));
  await ctx.close();
}
fs.writeFileSync(`/app/memory/product/phase94c/check_${MODE}${SUF}.json`, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
await b.close();
