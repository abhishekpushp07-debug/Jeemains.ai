// Phase 96b smoke: Match live duels on the PREVIEW (dev web build, real backend with DEV_ROUTES=1, real 20 s bot wait).
// Guests are tscheck-p96b-*; portal via the dev-only local override. Rounds are played with the dev seam __matchAuto.
// usage: node p96.mjs quick|bot|code   -> /app/memory/product/phase96/check_96b_<mode>.json + shots/*.webp
import { createRequire } from 'module';
import fs from 'fs'; import { execSync } from 'child_process';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const MODE = process.argv[2] || 'quick';
const B = process.env.BASE || 'https://witcards-jee--7dwx0gi8.preview.emergentagent.com', OUT = '/app/memory/product/phase96/shots';
fs.mkdirSync(OUT, { recursive: true });
const RUN = Date.now().toString(36).slice(-5);
const res = { mode: MODE, run: RUN, steps: {}, duels: [] };
const b = await chromium.launch();
const shot = async (p, n) => { const f = `/tmp/${n}.png`; await p.screenshot({ path: f }); execSync(`python3 -c "from PIL import Image; im=Image.open('${f}').convert('RGB'); im.thumbnail((640,1400)); im.save('${OUT}/${n}.webp','WEBP',quality=70)" && rm -f ${f}`); };
async function player(tag, width = 390, fixed = null) {
  const c = await b.newContext({ viewport: { width, height: width < 360 ? 640 : 844 } });
  const gid = fixed ?? `tscheck-p96b-${RUN}-${tag}`;
  await c.addInitScript((gid) => { localStorage.setItem('witcards.guest_id', JSON.stringify(gid)); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.decor.v1', 'true'); localStorage.setItem('match.portal.dev', 'true'); }, gid);
  const p = await c.newPage(); p.errs = []; p.on('pageerror', (e) => p.errs.push(String(e).slice(0, 160)));
  p.gid = gid; return p;
}
const step = async (k, f) => { const t0 = Date.now(); try { res.steps[k] = { ...(await f()), ms: Date.now() - t0 }; } catch (e) { res.steps[k] = { error: String(e).slice(0, 300), ms: Date.now() - t0 }; } console.log(k, JSON.stringify(res.steps[k]).slice(0, 400)); };
const setup = async (p, ch = 'jee-phy-11-laws-of-motion') => { await p.goto(`${B}/match?subject=physics&chapter=${ch}`); await p.getByTestId('match-duel-quick').waitFor({ timeout: 180000 }); await p.waitForTimeout(1500); };
const duelId = (p) => new URL(p.url()).searchParams.get('id');
const txt = (p, id) => p.evaluate((id) => (document.querySelector(`[data-testid="${id}"]`)?.innerText ?? '').trim(), id);
async function playOut(p, maxS = 170) { // swipe until this seat's round is over (waiting / result)
  await p.waitForFunction(() => document.querySelector('[data-testid="match-duel-board"],[data-testid="match-duel-waiting-result"],[data-testid="match-duel-result"]'), null, { timeout: 90000 });
  await p.waitForFunction(() => !document.querySelector('[data-testid="match-duel-countdown"]'), null, { timeout: 15000 });
  const t0 = Date.now();
  while (Date.now() - t0 < maxS * 1000) {
    if (await p.getByTestId('match-duel-waiting-result').count() || await p.getByTestId('match-duel-result').count()) break;
    await p.evaluate(() => globalThis.__matchAuto?.(30)); await p.waitForTimeout(3500);
  }
}
const result = async (p) => { await p.getByTestId('match-duel-result').waitFor({ timeout: 150000 }); await p.waitForTimeout(1200); return { outcome: await txt(p, 'match-duel-outcome'), reason: await txt(p, 'match-duel-reason'), you: await txt(p, 'match-duel-result-score-you'), rival: await txt(p, 'match-duel-result-score-rival'), h2h: await txt(p, 'match-duel-h2h') }; };
const countdownEnd = (p) => p.evaluate(() => new Promise((res) => { const t0 = Date.now(); let seen = false; const tick = () => { const c = document.querySelector('[data-testid="match-duel-countdown"]'), b = document.querySelector('[data-testid="match-duel-board"]'); if (c) seen = true; if (b && !c) return res({ at: Date.now(), sawCountdown: seen }); if (Date.now() - t0 > 40000) return res(null); requestAnimationFrame(tick); }; tick(); }));
const strip = async (p) => ({ score: await txt(p, 'match-duel-rival-strip-score'), tiles: await txt(p, 'match-duel-rival-strip-tiles'), name: await txt(p, 'match-duel-rival-strip-name'), tag: await txt(p, 'match-duel-rival-strip-rival-tag') });

if (MODE === 'quick') {
  const A = await player('qa'), Bp = await player('qb', 320);
  await step('JRN-9601-pair', async () => {
    await setup(A); await setup(Bp);
    await A.getByTestId('match-duel-quick').click(); await A.getByTestId('match-duel-waiting').waitFor({ timeout: 30000 }); await shot(A, 'duel_waiting_finding');
    await Bp.getByTestId('match-duel-quick').click();
    const ends = Promise.all([countdownEnd(A), countdownEnd(Bp)]);
    await A.getByTestId('match-duel-countdown').waitFor({ timeout: 30000 }).catch(() => null); await shot(A, 'duel_countdown');
    const [ea, eb] = await ends;
    res.duels.push(duelId(A));
    return { a: duelId(A), b: duelId(Bp), same: duelId(A) === duelId(Bp), countdownEndA: ea, countdownEndB: eb, endsApartMs: ea && eb ? Math.abs(ea.at - eb.at) : null };
  });
  await step('JRN-9604-strips', async () => {
    await Promise.all([A, Bp].map((p) => p.getByTestId('match-duel-board').waitFor({ timeout: 60000 })));
    await A.waitForFunction(() => !document.querySelector('[data-testid="match-duel-countdown"]'), null, { timeout: 15000 });
    const s0 = await strip(A);
    // B swipes; A must see B's score change; time it (post-to-strip latency, rough)
    const before = await strip(A); const t0 = Date.now();
    await Bp.evaluate(() => globalThis.__matchAuto?.(12));
    await A.waitForFunction((v) => (document.querySelector('[data-testid="match-duel-rival-strip-score"]')?.innerText ?? '') !== v || (document.querySelector('[data-testid="match-duel-rival-strip-tiles"]')?.innerText ?? '') !== '–', before.score, { timeout: 20000 }).catch(() => null);
    const seenMs = Date.now() - t0;
    // dropped frames on A over 30 swipes (rAF gaps > 2 frames), while B's updates stream in
    const frames = await A.evaluate(async () => { let last = performance.now(), dropped = 0, n = 0, stop = false; const loop = (t) => { const g = t - last; if (g > 34) dropped += Math.round(g / 16.7) - 1; last = t; n++; if (!stop) requestAnimationFrame(loop); }; requestAnimationFrame(loop); globalThis.__matchAuto?.(30); await new Promise((r) => setTimeout(r, 30 * 160 + 600)); stop = true; return { dropped, frames: n }; });
    await Bp.evaluate(() => globalThis.__matchAuto?.(10)); await A.waitForTimeout(2500);
    await shot(A, 'duel_play_strip_390'); await shot(Bp, 'duel_play_strip_320');
    return { s0, after: await strip(A), bSees: await strip(Bp), seenMs, frames };
  });
  await step('JRN-9605-result', async () => {
    await Promise.all([playOut(A), playOut(Bp)]);
    const ra = await result(A), rb = await result(Bp);
    await shot(A, 'duel_result_win_lose'); await shot(Bp, 'duel_result_320');
    return { A: ra, B: rb };
  });
  res.errors = [...A.errs, ...Bp.errs];
}

if (MODE === 'bot') {
  const C = await player('bot');
  await step('JRN-9602-rival', async () => {
    await setup(C);
    const t0 = Date.now();
    await C.getByTestId('match-duel-practice-rival').click();
    await C.waitForFunction(() => location.pathname === '/match/duel', null, { timeout: 30000 });
    const sawWaiting = await C.evaluate(() => new Promise((res) => { let w = false; const t1 = Date.now(); const tick = () => { if (document.querySelector('[data-testid="match-duel-waiting"]')) w = true; if (document.querySelector('[data-testid="match-duel-countdown"]') || document.querySelector('[data-testid="match-duel-board"]')) return res(w); if (Date.now() - t1 > 30000) return res('timeout'); requestAnimationFrame(tick); }; tick(); }));
    const toCountdownMs = Date.now() - t0; await shot(C, 'duel_rival_instant_countdown');
    await C.getByTestId('match-duel-board').waitFor({ timeout: 45000 }); const joinedS = Math.round((Date.now() - t0) / 1000);
    res.duels.push(duelId(C));
    await C.waitForFunction(() => !document.querySelector('[data-testid="match-duel-countdown"]'), null, { timeout: 15000 });
    const s1 = await strip(C); await C.evaluate(() => globalThis.__matchAuto?.(20)); await C.waitForTimeout(9000); const s2 = await strip(C);
    await shot(C, 'duel_play_rival');
    await playOut(C); await shot(C, 'duel_waiting_for_rival'); const r = await result(C); await shot(C, 'duel_result_rival');
    return { sawWaiting, toCountdownMs, joinedS, s1, s2, result: r };
  });
  res.errors = C.errs;
}

if (MODE === 'code') {
  const D = await player('ca'), E = await player('cb');
  await step('JRN-9603-code', async () => {
    await setup(D); await setup(E);
    await D.getByTestId('match-duel-challenge').click(); await D.getByTestId('match-duel-friend-sheet').waitFor({ timeout: 15000 }); await D.waitForTimeout(1500);
    await shot(D, 'duel_challenge_sheet');
    await D.getByTestId('match-duel-share-code-open').click(); await D.getByTestId('match-duel-invite').waitFor({ timeout: 30000 });
    const code = await txt(D, 'match-duel-code'); await shot(D, 'duel_invite_code');
    await E.getByTestId('match-duel-join-open').click(); await E.getByTestId('match-duel-code-input').fill('ZZZZZZ'); await E.getByTestId('match-duel-join').click();
    await E.getByTestId('match-duel-code-note').waitFor({ timeout: 15000 }); const bad = await txt(E, 'match-duel-code-note');
    await E.getByTestId('match-duel-code-input').fill(code); await E.getByTestId('match-duel-join').click();
    await Promise.all([D, E].map((p) => p.getByTestId('match-duel-board').waitFor({ timeout: 60000 })));
    res.duels.push(duelId(D));
    return { code, expiry: await txt(D, 'match-duel-code-expiry').catch(() => ''), badCode: bad, same: duelId(D) === duelId(E) };
  });
  await step('JRN-9606-reload', async () => {
    await E.waitForFunction(() => !document.querySelector('[data-testid="match-duel-countdown"]'), null, { timeout: 15000 });
    await E.evaluate(() => globalThis.__matchAuto?.(10)); await E.waitForTimeout(3000);
    const movesBefore = await E.getByTestId('match-hud-moves').getAttribute('aria-label').catch(() => '');
    await E.reload(); await E.getByTestId('match-duel-board').waitFor({ timeout: 90000 }); await E.waitForTimeout(1500);
    return { movesBefore, movesAfter: await E.getByTestId('match-hud-moves').getAttribute('aria-label').catch(() => ''), countdown: await E.getByTestId('match-duel-countdown').count() };
  });
  await step('JRN-9607-forfeit', async () => {
    await E.getByTestId('match-duel-forfeit').click(); await E.getByTestId('match-duel-forfeit-confirm').waitFor({ timeout: 5000 }); await shot(E, 'duel_forfeit_confirm');
    await E.getByTestId('match-duel-forfeit-yes').click();
    const re = await result(E), rd = await result(D); await shot(D, 'duel_result_forfeit_win');
    return { E: re, D: rd };
  });
  res.errors = [...D.errs, ...E.errs];
}

if (MODE === 'friends') { // REQ-9602 friend invite + inbox banner, REQ-9609 watch, h2h; guests befriended through the shared (Rapid Fire) friends API
  const F1 = await player('f1', 390, 'tscheck-p96b-xf1'), F2 = await player('f2', 390, 'tscheck-p96b-xf2'), F3 = await player('f3', 390, 'tscheck-p96b-xf3');
  let host = null, guest = null, watcher = null;
  await step('JRN-9612-friends-shared', async () => {
    await setup(F1); await F1.getByTestId('match-duel-challenge').click(); await F1.getByTestId('match-duel-friend-sheet').waitFor({ timeout: 15000 });
    await F1.waitForFunction(() => document.querySelectorAll('[data-testid^="match-duel-friend-P"]').length > 0, null, { timeout: 20000 });
    const rows = await F1.evaluate(() => [...document.querySelectorAll('[data-testid^="match-duel-friend-P"]')].map((e) => e.innerText.replace(/\s+/g, ' ')));
    await shot(F1, 'duel_challenge_friends');
    return { rows };
  });
  await step('JRN-9603-inbox', async () => {
    await F1.locator('[data-testid^="match-duel-friend-P"]').first().click();
    await F1.getByTestId('match-duel-invite').waitFor({ timeout: 30000 });
    await setup(F2); await setup(F3);
    for (const p of [F2, F3]) if (await p.getByTestId('match-duel-inbox').count()) guest = p;
    watcher = guest === F2 ? F3 : F2; host = F1;
    if (!guest) throw new Error('no inbox banner on either friend');
    await shot(guest, 'duel_inbox_banner');
    await guest.getByTestId('match-duel-inbox-accept').click();
    await Promise.all([host, guest].map((p) => p.getByTestId('match-duel-board').waitFor({ timeout: 60000 })));
    res.duels.push(duelId(host));
    return { guest: guest.gid, sameDuel: duelId(host) === duelId(guest), pidParam: new URL(host.url()).searchParams.get('pid') };
  });
  await step('JRN-9610-watch', async () => {
    await host.waitForFunction(() => !document.querySelector('[data-testid="match-duel-countdown"]'), null, { timeout: 15000 });
    await host.evaluate(() => globalThis.__matchAuto?.(14)); await guest.evaluate(() => globalThis.__matchAuto?.(14));
    await watcher.goto(`${B}/match?subject=physics&chapter=jee-phy-11-laws-of-motion`); await watcher.getByTestId('match-duel-live').waitFor({ timeout: 40000 });
    await watcher.locator('[data-testid^="match-duel-live-md_"]').first().click(); await watcher.getByTestId('match-duel-watch').waitFor({ timeout: 30000 }); await watcher.waitForTimeout(4000);
    await shot(watcher, 'duel_watch_live');
    const seats = []; for (const i of [0, 1]) seats.push(await txt(watcher, `match-duel-watch-seat-${i}-score`));
    return { seats, board: await watcher.getByTestId('match-duel-board').count() };
  });
  await step('JRN-9605-h2h', async () => {
    await Promise.all([playOut(host), playOut(guest)]);
    const r = await result(host); await shot(host, 'duel_result_h2h');
    await watcher.getByTestId('match-duel-watch-result').waitFor({ timeout: 60000 }).catch(() => null); await shot(watcher, 'duel_watch_result');
    return { host: r, guest: await result(guest), watchResult: await txt(watcher, 'match-duel-watch-result') };
  });
  res.errors = [...F1.errs, ...F2.errs, ...F3.errs];
}

if (MODE === 'rematch') { // REQ-9610 with a practice rival: Rematch starts a fresh duel with the bot at once
  const C = await player('rm');
  await step('JRN-9611-rematch', async () => {
    await setup(C); await C.getByTestId('match-duel-practice-rival').click();
    await C.getByTestId('match-duel-board').waitFor({ timeout: 60000 }); const first = duelId(C); res.duels.push(first);
    await playOut(C); await result(C);
    await C.getByTestId('match-duel-rematch').click();
    await C.waitForFunction((f) => new URL(location.href).searchParams.get('id') !== f, first, { timeout: 30000 });
    await C.waitForFunction(() => document.querySelector('[data-testid="match-duel-board"],[data-testid="match-duel-waiting"],[data-testid="match-duel-countdown"]'), null, { timeout: 60000 });
    const second = duelId(C); res.duels.push(second);
    await C.waitForTimeout(2500); await shot(C, 'duel_rematch_started');
    const state = await C.evaluate(() => ['match-duel-board', 'match-duel-waiting', 'match-duel-countdown'].filter((t) => document.querySelector(`[data-testid="${t}"]`)));
    await C.getByTestId('match-duel-forfeit').click().catch(() => null); await C.getByTestId('match-duel-forfeit-yes').click().catch(() => null); await C.waitForTimeout(1500);
    return { first, second, fresh: first !== second, state };
  });
  res.errors = C.errs;
}
fs.writeFileSync(`/app/memory/product/phase96/check_96b_${MODE}.json`, JSON.stringify(res, null, 1));
await b.close();
