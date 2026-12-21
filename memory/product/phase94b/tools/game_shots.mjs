// Phase 94b proof driver (dev preview or a production build with the flag): opens a Match game, swipes, and captures
// screenshots + facts. Usage: node game_shots.mjs <mode> where mode = board | journey | ice | trap | results | coach
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.BASE || 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const OUT = '/app/memory/product/phase94b/shots';
fs.mkdirSync(OUT, { recursive: true });
const MODE = process.argv[2] || 'board';
const SUF = process.env.SUF || ''; // e.g. _v2
const LOM = 'jee-phy-11-laws-of-motion', CB = 'jee-chem-11-chemical-bonding-and-molecular-structure';
const names = (id, n) => encodeURIComponent(JSON.stringify({ [id]: n }));
const b = await chromium.launch();
export async function open({ look = 'dark', W = 390, H = 844, coach = false, chapter = LOM, name = 'Laws of Motion', level = 20, flag = false } = {}) {
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2, colorScheme: look });
  await ctx.addInitScript(([l, coach, flag]) => {
    localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.look', JSON.stringify(l));
    if (!coach) localStorage.setItem('match.coach.v1', 'true');
    if (flag) localStorage.setItem('match.enabled', 'true');
  }, [look, coach, flag]);
  const p = await ctx.newPage();
  const posts = []; p.on('request', (r) => { if (r.method() === 'POST' && r.url().includes('/match/v1/')) posts.push(r.url().split('/match/v1')[1]); });
  const t0 = Date.now();
  await p.goto(`${B}/match/play?chapter_ids=${chapter}&level=${level}&names=${names(chapter, name)}`);
  await p.getByTestId('match-board').waitFor({ timeout: 60000 });
  const ready = Date.now() - t0;
  await p.waitForTimeout(900);
  return { ctx, p, posts, ready };
}
export const hud = (p) => p.evaluate(() => Object.fromEntries(['score', 'level', 'moves', 'lives'].map((k) => [k, document.querySelector(`[data-testid="match-hud-${k}"]`)?.getAttribute('aria-label')])));
export const tiles = (p) => p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].filter((e) => /^match-tile-\d-\d$/.test(e.dataset.testid)).map((e) => `${e.dataset.testid.slice(11)} ${e.getAttribute('aria-label') ?? ''}`.slice(0, 70)));
export async function swipe(p, dir) {
  const box = await p.getByTestId('match-board').boundingBox();
  const cx = box.x + box.width / 2, cy = box.y + box.height / 2, d = 90;
  const [dx, dy] = { up: [0, -d], down: [0, d], left: [-d, 0], right: [d, 0] }[dir];
  await p.mouse.move(cx, cy); await p.mouse.down();
  for (let i = 1; i <= 5; i++) await p.mouse.move(cx + (dx * i) / 5, cy + (dy * i) / 5);
  await p.mouse.up();
}
// v2 text audit: every tile line - its font size, whether it ends in a hyphen the content doesn't have there, and
// whether the browser had to clip it (ellipsis), plus any condensed line (scaleX < 1).
export const audit = (p) => p.evaluate(() => {
  const out = { lines: 0, minPx: 99, autoHyphen: [], clipped: [], condensed: [] };
  for (const t of document.querySelectorAll('[data-testid^="match-tile-"]')) {
    if (!/^match-tile-\d-\d$/.test(t.dataset.testid)) continue;
    const label = t.getAttribute('aria-label') ?? '';
    for (const ln of t.querySelectorAll(':scope div[dir="auto"]')) {
      if (ln.parentElement.closest('[dir="auto"]')) continue;
      if (/^(\d+\/\d+|frost \d+|→|)$/.test(ln.textContent) || /-(count|debug)$/.test(ln.dataset.testid ?? '') || ln.closest('[data-testid$="-frost-n"]')) continue; // the count / frost badge / a vector arrow, not tile text
      out.lines++; const cs = getComputedStyle(ln), px = parseFloat(cs.fontSize); out.minPx = Math.min(out.minPx, px);
      const txt = ln.textContent;
      if (/-$/.test(txt) && !label.includes(txt)) (label.includes('\u00AD') && label.replace(/\u00AD/g, '').includes(txt.slice(0, -1)) ? (out.softHyphen ??= []) : out.autoHyphen).push(txt); // a break at an authored soft hyphen is allowed
      if (ln.scrollWidth > ln.clientWidth + 1) out.clipped.push(txt);
      const box = ln.parentElement.closest('[data-testid$="-condensed"]'); if (box) out.condensed.push(`${txt} x${(box.getBoundingClientRect().width / box.offsetWidth).toFixed(2)}`);
      const tile = t.getBoundingClientRect(), r = ln.getBoundingClientRect(); if (r.left < tile.left - 0.5 || r.right > tile.right + 0.5 || r.width > tile.width - 2) out.clipped.push(`overflow:${txt}`);
      // v4.2: the line's ink must sit inside the tile's shape (circle: the inscribed circle; square: the rounded square)
      const R = parseFloat(getComputedStyle(t).borderTopLeftRadius) || 0, cx = tile.left + tile.width / 2, cy = tile.top + tile.height / 2, k = px * 0.12;
      const inside = (x, y) => { const dx = Math.max(0, Math.abs(x - cx) - (tile.width / 2 - R)), dy = Math.max(0, Math.abs(y - cy) - (tile.height / 2 - R)); return Math.hypot(dx, dy) <= R + 0.75; };
      if (![[r.left, r.top + k], [r.right, r.top + k], [r.left, r.bottom - k], [r.right, r.bottom - k]].every(([x, y]) => inside(x, y))) (out.outside ??= []).push(`${t.dataset.testid}:${txt}`);
    }
  }
  out.shapes = { circle: 0, square: 0, anchorSquare: 0, facts: 0, aspect: [] };
  for (const t of document.querySelectorAll('[data-testid^="match-tile-"]')) {
    if (!/^match-tile-\d-\d$/.test(t.dataset.testid) || (t.getAttribute('aria-label') ?? '').startsWith('ice')) continue;
    const r = t.getBoundingClientRect(); if (Math.abs(r.width - r.height) > 0.6) out.shapes.aspect.push(`${t.dataset.testid} ${r.width.toFixed(1)}x${r.height.toFixed(1)}`);
    const rad = parseFloat(getComputedStyle(t).borderTopLeftRadius) / r.width, a = (t.getAttribute('aria-label') ?? '').startsWith('Anchor');
    if (a && rad > 0.45) out.shapes.circle++; else if (a) { out.shapes.anchorSquare++; (out.shapes.anchorSquares ??= []).push(t.getAttribute('aria-label')); } else out.shapes.facts++;
    out.shapes.radius = [...new Set([...(out.shapes.radius ?? []), (a ? 'A' : 'F') + rad.toFixed(2)])];
  }
  out.shapes.tileW = document.querySelector('[data-testid="match-tile-0-0"]')?.getBoundingClientRect().width;
  const bd = document.querySelector('[data-testid="match-board"]')?.getBoundingClientRect(); out.board = bd && `${bd.width.toFixed(1)}x${bd.height.toFixed(1)}`;
  return out;
});
const res = {};
if (MODE === 'board') for (const look of (process.env.LOOKS || 'dark,light').split(',')) for (const W of (process.env.WS || '340,390,430,820').split(',').map(Number)) {
  const { ctx, p, ready } = await open({ look, W, H: W === 820 ? 1180 : W === 340 ? 720 : 900, chapter: process.env.CH || LOM, name: process.env.CHN || 'Laws of Motion', level: +(process.env.LV || 20) });
  if (+(process.env.AUTO ?? 0)) { await p.evaluate((n) => globalThis.__matchAuto?.(n), +process.env.AUTO); await p.waitForTimeout(700); }
  res[`${look}-${W}`] = { ready, hud: await hud(p), tiles: (await tiles(p)).length, text: await audit(p) };
  await p.screenshot({ path: `${OUT}/board_${look}_${W}${SUF}.png` });
  await ctx.close();
}
if (MODE === 'coach') for (const look of ['dark', 'light']) {
  const { ctx, p } = await open({ look, coach: true }); await p.getByTestId('match-coach').waitFor();
  await p.screenshot({ path: `${OUT}/coach_marks_${look}${SUF}.png` });
  const r = { next: await p.getByTestId('match-coach-next').textContent(), skip: await p.getByTestId('match-coach-skip').count() };
  for (let i = 0; i < 3; i++) { await p.getByTestId('match-coach-next').click(); await p.waitForTimeout(250); }
  r.lastNext = await p.getByTestId('match-coach-next').textContent(); r.lastSkip = await p.getByTestId('match-coach-skip').count();
  await p.screenshot({ path: `${OUT}/coach_marks_last_${look}${SUF}.png` });
  await p.getByTestId('match-coach-next').click(); await p.waitForTimeout(300); r.closed = (await p.getByTestId('match-coach').count()) === 0;
  const t0 = Date.now(); const { ctx: c2, p: p2 } = await open({ look, coach: true }); // auto-advance: gone by itself in <= 20 s
  await p2.getByTestId('match-coach').waitFor(); await p2.getByTestId('match-coach').waitFor({ state: 'detached', timeout: 25000 }); r.autoSec = (Date.now() - t0) / 1000;
  res[look] = r; await ctx.close(); await c2.close();
}
if (MODE === 'ice60') for (const look of ['dark', 'light']) { // a crowded L60 board with ice
  const { ctx, p } = await open({ look, level: 60 });
  for (let i = 0; i < 12; i++) { await p.evaluate(() => globalThis.__matchAuto?.(6)); await p.waitForTimeout(150); if (await p.evaluate(() => document.querySelectorAll('[data-testid$="-ring"][data-testid^="match-tile-"]').length) >= 0 && (await p.evaluate(() => [...document.querySelectorAll('[aria-label^="ice"]')].length)) >= 3) break; }
  await p.waitForTimeout(500);
  res[look] = { ice: await p.evaluate(() => document.querySelectorAll('[aria-label^="ice"]').length), tiles: (await tiles(p)).length, text: await audit(p) };
  await p.screenshot({ path: `${OUT}/ice_board_L60_${look}${SUF}.png` }); await ctx.close();
}
if (MODE === 'splash') for (const look of (process.env.LOOKS || 'dark,light').split(',')) { // the completion splash (ruby + white burst), caught mid-animation
  const { ctx, p } = await open({ look, level: 20 });
  const learnedN = () => p.evaluate(() => document.querySelectorAll('[data-testid^="match-learned-"]:not([data-testid="match-learned-empty"])').length);
  const cdp = await ctx.newCDPSession(p); let frames = [];
  cdp.on('Page.screencastFrame', (f) => { frames.push({ t: Date.now(), data: f.data }); if (frames.length > 80) frames.shift(); void cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  await cdp.send('Page.startScreencast', { format: 'png', everyNthFrame: 1 });
  let x = +(process.env.SEED || 5), before = await learnedN(), r = { look };
  for (let i = 0; i < +(process.env.MAXS || 260); i++) {
    x = (x * 1103515245 + 12345) % 2147483648; const t0 = Date.now(); await swipe(p, ['up', 'left', 'down', 'right'][(x >>> 16) % 4]);
    const n = await learnedN();
    const burst = await p.evaluate(() => [...document.querySelectorAll('[data-testid="match-splash"]')].some((e) => +getComputedStyle(e).opacity > 0.02 && e.offsetWidth > 90));
    if (n > before || burst) {
      await p.waitForTimeout(400);
      const mid = frames.filter((f) => f.t > t0).slice(0, 40); // the frames while the burst plays
      mid.forEach((f, k) => fs.writeFileSync(`/root/p94b/splash_${look}_${k}.png`, Buffer.from(f.data, 'base64')));
      r = { look, swipe: i, frames: mid.length, burst, learned: n };
      break;
    }
    before = n;
  }
  await cdp.send('Page.stopScreencast');
  r.hud = await hud(p); r.learnedEnd = await learnedN(); await p.screenshot({ path: '/root/p94b/splash_end.png' });
  res[look] = r; await ctx.close();
}
if (MODE === 'hues') for (const lv of (process.env.LVS || '15,45').split(',').map(Number)) { // v4 colour rules over a whole game's worth of boards (dev hook)
  const { ctx, p } = await open({ level: lv });
  const r = { level: lv, boards: 0, anchorClash: 0, hintMismatch: 0, decorPointsAtAnchor: 0, decorFactSymbols: 0, anchorsSeen: 0, retints: 0 };
  let last = new Map();
  for (let i = 0; i < +(process.env.N || 70); i++) {
    const h = await p.evaluate(() => globalThis.__matchHues?.()); if (!h) break; r.boards++;
    const tiles = h.tiles.filter(Boolean), anchors = tiles.filter((t) => t.kind === 'anchor'), facts = tiles.filter((t) => t.kind === 'fact');
    const ah = anchors.map((a) => a.hue); r.anchorsSeen = Math.max(r.anchorsSeen, ah.length);
    if (new Set(ah).size !== ah.length) r.anchorClash++;
    for (const f of facts) {
      const mine = anchors.find((a) => a.set === f.set);
      if (h.hint && mine && mine.hue !== f.hue) r.hintMismatch++;
      if (!h.hint && ah.includes(f.hue)) r.decorPointsAtAnchor++;
      if (!h.hint && last.has(f.id) && last.get(f.id) !== f.hue) r.retints++;
    }
    last = new Map(facts.map((f) => [f.id, f.hue]));
    if (!h.hint) r.decorFactSymbols += await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].filter((e) => /-sym-/.test(e.dataset.testid) && (e.closest('[aria-label^="Fact"]') || e.closest('[aria-label^="Frozen"]'))).length);
    await p.evaluate((n) => globalThis.__matchAuto?.(n), +(process.env.STEP || 4)); await p.waitForTimeout(120);
  }
  res[`L${lv}`] = r; await ctx.close();
}
if (MODE === 'fixes') { // v4 (b) peek source placeholder and (c) the dev seam respects pause
  const { ctx, p } = await open({ level: 15 });
  const r = {};
  const moves = async () => +((await p.getByTestId('match-hud-moves').getAttribute('aria-label')) ?? '').replace(/\D+/g, '');
  const m0 = await moves();
  await p.getByTestId('match-pause').click(); await p.getByTestId('match-pause-sheet').waitFor();
  await p.evaluate(() => globalThis.__matchAuto?.(10)); await p.waitForTimeout(300);
  r.pausedMovesBefore = m0; r.pausedMovesAfter = await moves();
  await p.getByTestId('match-resume').click(); await p.waitForTimeout(300);
  await p.evaluate(() => globalThis.__matchAuto?.(10)); await p.waitForTimeout(400);
  r.resumedMovesAfter = await moves();
  // (b): hold the Wit Cards title request for 2.5 s, open a learned peek, look at the source line before and after
  await p.route('**/api/witcards/chapter/**', async (route) => { await new Promise((res) => setTimeout(res, 2500)); await route.continue(); });
  for (let i = 0; i < 60 && !(await p.getByTestId('match-learned-0').count()); i++) { await p.evaluate(() => globalThis.__matchAuto?.(5)); await p.waitForTimeout(100); }
  await p.getByTestId('match-learned-0').click();
  await p.getByTestId('match-peek').waitFor(); await p.waitForTimeout(150);
  r.atOpen = { placeholder: await p.getByTestId('match-peek-source-pending').count(), sourceText: await p.getByTestId('match-peek-source').count() ? await p.getByTestId('match-peek-source').textContent() : null };
  await p.screenshot({ path: `${OUT}/peek_source_pending${SUF}.png` });
  await p.getByTestId('match-peek-source').waitFor({ timeout: 8000 }).catch(() => {});
  r.afterLoad = { placeholder: await p.getByTestId('match-peek-source-pending').count(), sourceText: await p.getByTestId('match-peek-source').textContent().catch(() => null) };
  res.fixes = r; await ctx.close();
}
if (MODE === 'force') { // v4.1: Force trap (dev) -> the trap toast; a real swipe right after still moves the board
  const r = {};
  for (const ch of [CB, LOM]) {
    const { ctx, p } = await open({ chapter: ch, name: ch === CB ? 'Chemical Bonding' : 'Laws of Motion', level: 15 });
    const moves = async () => +((await p.getByTestId('match-hud-moves').getAttribute('aria-label')) ?? '').replace(/\D+/g, '');
    await p.getByTestId('match-dev-force-trap').click();
    const t0 = Date.now();
    const ok = await p.getByTestId('match-toast-trap').waitFor({ timeout: 4000 }).then(() => true).catch(() => false);
    const x = { toast: ok, toastAfterMs: Date.now() - t0, label: await p.getByTestId('match-dev-force-trap').textContent() };
    if (ok) {
      x.frozenTiles = await p.evaluate(() => document.querySelectorAll('[aria-label^="Frozen"]').length);
      await p.screenshot({ path: `${OUT}/trap_toast_forced_${ch === CB ? 'cb' : 'lom'}${SUF}.png` });
      const m0 = await moves(), b0 = await tiles(p);
      for (const d of ['left', 'up', 'right', 'down']) { await swipe(p, d); if ((await moves()) > m0) break; }
      x.movesBefore = m0; x.movesAfter = await moves(); x.boardChanged = JSON.stringify(b0) !== JSON.stringify(await tiles(p));
      x.toastStillUpAfterSwipe = (await p.getByTestId('match-toast-trap').count()) > 0; x.sinceToastMs = Date.now() - t0;
      x.practice = (await p.getByTestId('match-practice-badge').count()) > 0;
    }
    r[ch === CB ? 'cb' : 'lom'] = x; await ctx.close();
  }
  { const ctx = await b.newContext({ viewport: { width: 390, height: 844 } }); await ctx.addInitScript(() => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('match.coach.v1', 'true'); });
    const p = await ctx.newPage(); await p.goto(`${B}/match-lab`, { waitUntil: 'networkidle' }).catch(() => {}); await p.waitForTimeout(2500);
    await p.getByText('Chemical', { exact: false }).first().click().catch(() => {}); await p.waitForTimeout(800);
    await p.getByTestId('match-dev-force-trap').click();
    r.lab = { url: '', toast: await p.getByTestId('match-toast-trap').waitFor({ timeout: 20000 }).then(() => true).catch(() => false) }; r.lab.url = p.url().replace(B, '');
    await ctx.close(); }
  res.force = r;
}
if (MODE === 'vec') { // v4.1: tiles whose content has a combining vector arrow (U+20D7) - shoot each, check the drawing
  const out = [], seen = new Set();
  for (let game = 0; game < 4 && out.length < 6; game++) {
    const { ctx, p } = await open({ level: [45, 30, 60, 20][game] });
    for (let i = 0; i < 50 && out.length < 6; i++) {
      const found = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].filter((e) => /^match-tile-\d-\d$/.test(e.dataset.testid) && (e.getAttribute('aria-label') ?? '').includes('\u20D7'))
        .map((e) => ({ id: e.dataset.testid, label: e.getAttribute('aria-label'), arrows: e.querySelectorAll('[data-testid$="-vec"]').length, wanted: ((e.getAttribute('aria-label') ?? '').match(/\u20D7/g) ?? []).length,
          aligned: [...e.querySelectorAll('[data-testid$="-vec"]')].every((v) => { const base = v.children[0].getBoundingClientRect(), ar = v.children[1].getBoundingClientRect(); const bx = base.left + base.width / 2, ax = ar.left + ar.width / 2; return Math.abs(bx - ax) < 2.5 && ar.top < base.top; }) })));
      for (const f of found) if (!seen.has(f.label)) { seen.add(f.label); await p.getByTestId(f.id).screenshot({ path: `${OUT}/vec_tile_${out.length}${SUF}.png` }).catch(() => {}); out.push(f); }
      await p.evaluate(() => globalThis.__matchAuto?.(3)); await p.waitForTimeout(80);
    }
    await ctx.close();
  }
  res.vec = out;
}
if (MODE === 'omega') { // the "Fcf = mω² R" anchor (L30): the tile must show lowercase ω, drawn in a face that has the right glyph
  let ctx, p;
  for (let game = 0; game < 8; game++) {
  ({ ctx, p } = await open({ level: 30 + 5 * (game % 3) }));
  if (game === 0) res.glyphs = await p.evaluate(async () => { await document.fonts.ready; // root cause: compare the drawn glyphs
    const draw = (ch, fam) => { const c = document.createElement('canvas'); c.width = 60; c.height = 60; const x = c.getContext('2d'); x.font = `40px "${fam}"`; x.fillText(ch, 5, 45); return c.toDataURL(); };
    return { geist700_omega_equals_Omega: draw('ω', 'Geist-700') === draw('Ω', 'Geist-700'), geist600_omega_equals_Omega: draw('ω', 'Geist-600') === draw('Ω', 'Geist-600') }; });
  for (let i = 0; i < 80; i++) { if (await p.evaluate(() => !![...document.querySelectorAll('[data-testid^="match-tile-"]')].find((e) => (e.getAttribute('aria-label') ?? '').includes((process.env.NEEDLE || 'mω²'))))) break; await p.evaluate(() => globalThis.__matchAuto?.(3)); await p.waitForTimeout(80); }
  if (await p.evaluate(() => !![...document.querySelectorAll('[data-testid^="match-tile-"]')].find((e) => (e.getAttribute('aria-label') ?? '').includes((process.env.NEEDLE || 'mω²'))))) break;
  await ctx.close(); }
  await p.waitForTimeout(400);
  res.omega = await p.evaluate(() => { const t = [...document.querySelectorAll('[data-testid^="match-tile-"]')].find((e) => (e.getAttribute('aria-label') ?? '').includes((process.env.NEEDLE || 'mω²'))); if (!t) return null;
    const sp = [...t.querySelectorAll('span, div')].find((e) => e.textContent === 'ω'); return { label: t.getAttribute('aria-label'), shown: [...t.querySelectorAll('div[dir="auto"]')].map((e) => e.textContent).join(' | '), omegaFont: sp ? getComputedStyle(sp).fontFamily : null, testid: t.dataset.testid }; });
  if (res.omega) await p.getByTestId(res.omega.testid).screenshot({ path: `${OUT}/omega_tile${SUF}.png` });
  await p.screenshot({ path: `${OUT}/omega_board${SUF}.png` }); await ctx.close();
}
if (MODE === 'play') { // play a whole game with seeded-random swipes; capture the first learned / peek / ice / trap / rescue, then results
  const chapter = process.env.CH || LOM, level = Number(process.env.LV || 20), tag = process.env.TAG || 'lom20', look = process.env.LOOK || 'dark';
  const { ctx, p, posts, ready } = await open({ chapter, level, name: chapter === LOM ? 'Laws of Motion' : 'Chemical Bonding', look });
  await p.evaluate(() => { // how long each trap toast stays on screen (in-page clock, independent of the test's pace)
    const life = (globalThis.__toastLife = []); let on = null;
    new MutationObserver(() => { const el = document.querySelector('[data-testid="match-toast-trap"]');
      if (el && !on) on = performance.now(); else if (!el && on) { life.push(Math.round(performance.now() - on)); on = null; } }).observe(document.body, { childList: true, subtree: true });
  });
  const r = { ready, start: await hud(p), seen: {}, swipes: 0 };
  let x = Number(process.env.SEED || 7);
  const dirs = ['left', 'up', 'right', 'down'];
  const has = (id) => p.evaluate((id) => !!document.querySelector(`[data-testid^="${id}"]`), id);
  for (let i = 0; i < Number(process.env.MAX || 400); i++) {
    if (await has('match-results')) break;
    if (await has('match-coach')) await p.getByTestId('match-coach-skip').click();
    x = (Math.imul(x, 1664525) + 1013904223) >>> 0;
    await swipe(p, dirs[x >>> 30]); r.swipes++;
    await p.waitForTimeout(60);
    if (!r.seen.learned && await has('match-learned-0')) {
      r.seen.learned = i; await p.waitForTimeout(350); await p.screenshot({ path: `${OUT}/learned_strip_${tag}${SUF}.png` });
      await p.getByTestId('match-learned-0').click(); await p.getByTestId('match-peek').waitFor();
      r.peek = await p.getByTestId('match-peek').textContent(); await p.waitForTimeout(800);
      r.peekSource = await p.getByTestId('match-peek-source').textContent();
      await p.screenshot({ path: `${OUT}/learned_peek_${tag}${SUF}.png` }); await p.getByTestId('match-peek-close').click();
    }
    if (!r.seen.ice && await p.evaluate(() => [...document.querySelectorAll('[data-testid$="-ring"]')].length > 0)) { r.seen.ice = i; await p.waitForTimeout(300); await p.screenshot({ path: `${OUT}/ice_${tag}${SUF}.png` }); }
    if (!r.seen.trap && await has('match-toast-trap')) {
      r.seen.trap = i; const t0 = Date.now(); await p.screenshot({ path: `${OUT}/trap_toast_${tag}${SUF}.png` });
      r.trapText = await p.getByTestId('match-toast-trap').textContent(); r.frost = await has('match-tile-') && await p.evaluate(() => !!document.querySelector('[data-testid$="-frost"]'));
      await swipe(p, 'up'); await swipe(p, 'left'); r.swipes += 2; // play continues under the toast
      await p.waitForTimeout(3300); r.trapToastMs = await p.evaluate(() => globalThis.__toastLife.slice());
    }
    if (!r.seen.rescue && await has('match-toast-rescue')) { r.seen.rescue = i; r.rescueText = (await p.getByTestId('match-toast-rescue').textContent()).slice(0, 160); r.livesAfterRescue = (await hud(p)).lives; await p.screenshot({ path: `${OUT}/stuck_rescue_${tag}${SUF}.png` }); }
  }
  await p.getByTestId('match-results').waitFor({ timeout: 20000 }).catch(() => {});
  await p.waitForTimeout(800);
  r.results = await has('match-results');
  if (r.results) {
    r.score = await p.getByTestId('match-results-score').textContent(); r.verified = await p.getByTestId('match-results-verified').textContent();
    r.next = await p.getByTestId('match-next-level').textContent();
    r.levels = await p.evaluate(() => localStorage.getItem('match.levels.v1'));
    await p.screenshot({ path: `${OUT}/results_${tag}.png`, fullPage: true });
  }
  r.posts = posts; res[tag] = r;
  await ctx.close();
}
if (MODE === 'finish') { // real swipes, then the dev-only auto-play to the end: results = the server replay; level saved; setup badge
  const chapter = process.env.CH || LOM, level = Number(process.env.LV || 20), tag = process.env.TAG || 'lom20', look = process.env.LOOK || 'dark';
  const { ctx, p, posts } = await open({ chapter, level, look });
  for (const d of ['left', 'up', 'right', 'down', 'left']) await swipe(p, d);
  const r = { afterSwipes: await hud(p) };
  for (let k = 0; k < 20 && !(await p.evaluate(() => !!document.querySelector('[data-testid="match-results"]'))); k++) { await p.evaluate(() => globalThis.__matchAuto?.(200)); await p.waitForTimeout(700); }
  await p.getByTestId('match-results').waitFor({ timeout: 20000 });
  await p.waitForTimeout(600);
  Object.assign(r, { score: await p.getByTestId('match-results-score').textContent(), verified: await p.getByTestId('match-results-verified').textContent(), next: await p.getByTestId('match-next-level').textContent(),
    lives: await p.getByTestId('match-results-lives').textContent(), levels: await p.evaluate(() => localStorage.getItem('match.levels.v1')), posts });
  await p.screenshot({ path: `${OUT}/results_${tag}_${look}.png`, fullPage: true });
  await p.goto(`${B}/match?subject=${chapter.includes('-chem-') ? 'chemistry' : 'physics'}`); await p.getByTestId(`match-chapter-${chapter}-badge`).waitFor({ timeout: 40000 }); await p.waitForTimeout(1500);
  r.setupBadge = await p.getByTestId(`match-chapter-${chapter}-badge`).textContent();
  res[tag] = r; await ctx.close();
}
if (MODE === 'rescue') { // crowd the board with the dev auto-play, then real swipes until a stuck board costs a life
  const { ctx, p } = await open({ level: 40 });
  const r = {};
  for (let k = 0; k < 400; k++) {
    if (k % 6 === 0) await p.evaluate(() => globalThis.__matchAuto?.(8));
    const before = (await hud(p)).lives;
    await swipe(p, ['left', 'up', 'right', 'down'][k % 4]); await p.waitForTimeout(80);
    if (await p.evaluate(() => !!document.querySelector('[data-testid="match-toast-rescue"]'))) {
      await p.waitForTimeout(120); await p.screenshot({ path: `${OUT}/stuck_rescue_dark${SUF}.png` });
      Object.assign(r, { livesBefore: before, livesAfter: (await hud(p)).lives, toast: (await p.getByTestId('match-toast-rescue').textContent()).slice(0, 200), ghosts: await p.evaluate(() => document.querySelectorAll('[data-testid^="match-ghost-"]').length), swipes: k });
      break;
    }
    if (await p.evaluate(() => !!document.querySelector('[data-testid="match-results"]'))) { r.ended = k; break; }
  }
  res.rescue = r; await ctx.close();
}
if (MODE === 'misc') { // pause / resume / quit (JRN-9430), offline practice (JRN-9431), Coming soon + ceiling note (JRN-9434, REQ-9436)
  const { ctx, p, posts } = await open({});
  for (const d of ['left', 'up', 'right']) await swipe(p, d);
  await p.waitForTimeout(400);
  const t0 = await tiles(p);
  await p.getByTestId('match-pause').click(); await p.getByTestId('match-pause-sheet').waitFor();
  await swipe(p, 'down'); const movesPaused = (await hud(p)).moves; // input frozen: the sheet covers the board
  await p.getByTestId('match-resume').click(); await p.waitForTimeout(300);
  const same = JSON.stringify(await tiles(p)) === JSON.stringify(t0);
  const lv0 = await p.evaluate(() => localStorage.getItem('match.levels.v1'));
  await p.getByTestId('match-pause').click(); await p.getByTestId('match-quit').click(); await p.getByTestId('match-quit-confirm').click();
  await p.waitForTimeout(2500);
  res.pause = { movesPaused, sameBoardAfterResume: same, afterQuitPath: new URL(p.url()).pathname, posts: [...posts], levelsUnchanged: lv0 === (await p.evaluate(() => localStorage.getItem('match.levels.v1'))) };
  // offline: the pack is cached on this "phone" now; block the session API and play again
  const p2 = await ctx.newPage(); const posts2 = [];
  await p2.route('**/api/match/v1/sessions**', (r) => r.abort()); await p2.route('**/api/match/v1/packs/**', (r) => r.abort());
  p2.on('request', (r) => { if (r.method() === 'POST' && r.url().includes('/match/v1/')) posts2.push(r.url()); });
  await p2.goto(`${B}/match/play?chapter_ids=${LOM}&level=20`); await p2.getByTestId('match-board').waitFor({ timeout: 60000 }); await p2.waitForTimeout(800);
  res.offline = { badge: await p2.getByTestId('match-practice-badge').textContent().catch(() => null) };
  await p2.screenshot({ path: `${OUT}/offline_practice_dark${SUF}.png` });
  for (let k = 0; k < 6 && !(await p2.evaluate(() => !!document.querySelector('[data-testid="match-results"]'))); k++) { await p2.evaluate(() => globalThis.__matchAuto?.(300)); await p2.waitForTimeout(600); }
  res.offline.results = await p2.getByTestId('match-results-verified').textContent().catch(() => null);
  res.offline.next = await p2.getByTestId('match-next-level').textContent().catch(() => null);
  res.offline.postsAttempted = posts2.length;
  // setup: JEE Maths Coming soon; Laws of Motion at L 100 -> the ceiling note
  const p3 = await ctx.newPage();
  await p3.goto(`${B}/match?subject=maths`); await p3.getByTestId('match-section-maths').waitFor({ timeout: 40000 }); await p3.waitForTimeout(1500);
  res.setup = { mathsSoon: await p3.evaluate(() => [...document.querySelectorAll('[data-testid$="-badge"]')].filter((e) => e.textContent === 'Coming soon').length),
    mathsRows: await p3.evaluate(() => document.querySelectorAll('[data-testid="match-section-maths"] [aria-disabled="true"]').length) };
  await p3.screenshot({ path: `${OUT}/setup_coming_soon_dark${SUF}.png` });
  await p3.goto(`${B}/match?subject=physics`); await p3.getByTestId(`match-chapter-${LOM}`).waitFor({ timeout: 40000 }); await p3.waitForTimeout(1200);
  await p3.getByTestId(`match-chapter-${LOM}`).click();
  const box = await p3.getByTestId('match-level').boundingBox();
  await p3.mouse.move(box.x + 20, box.y + box.height / 2); await p3.mouse.down(); await p3.mouse.move(box.x + box.width - 2, box.y + box.height / 2, { steps: 8 }); await p3.mouse.up(); await p3.waitForTimeout(400);
  res.setup.ceilingNote = await p3.getByTestId('match-level-note').textContent();
  await p3.screenshot({ path: `${OUT}/setup_ceiling_note_dark${SUF}.png` });
  await ctx.close();
}
await b.close();
if (Object.keys(res).length) { fs.writeFileSync(`/app/memory/product/phase94b/check_${MODE}${process.env.TAG ? '_' + process.env.TAG : ''}.json`, JSON.stringify(res, null, 1)); console.log(JSON.stringify(res, null, 1)); }
