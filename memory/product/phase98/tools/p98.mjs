// Phase 98b UI smoke on the PREVIEW (dev web build). Guests tscheck-p98u-*. usage: node p98.mjs learn|traps|revise
import { createRequire } from 'module';
import fs from 'fs'; import { execSync } from 'child_process';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const MODE = process.argv[2] || 'learn', GID = process.env.GID || `tscheck-p98u-${Date.now().toString(36).slice(-5)}`;
const B = 'https://witcards-jee--7dwx0gi8.preview.emergentagent.com', OUT = '/app/memory/product/phase98/shots', CH = 'jee-phy-11-laws-of-motion';
const res = { mode: MODE, gid: GID, steps: {} };
const b = await chromium.launch();
const c = await b.newContext({ viewport: { width: 390, height: 844 } });
await c.addInitScript((gid) => { localStorage.setItem('witcards.guest_id', JSON.stringify(gid)); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.coach.decor.v2', 'true'); localStorage.setItem('match.decor.v1', 'true'); localStorage.setItem('match.portal.dev', 'true'); }, GID);
const p = await c.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
const shot = async (n) => { await p.screenshot({ path: `/tmp/${n}.png` }); execSync(`python3 -c "from PIL import Image; im=Image.open('/tmp/${n}.png').convert('RGB'); im.thumbnail((560,1200)); im.save('${OUT}/${n}.webp','WEBP',quality=58)" && rm -f /tmp/${n}.png`); };
const step = async (k, f) => { try { res.steps[k] = await f(); } catch (e) { res.steps[k] = { error: String(e).slice(0, 300) }; } console.log(k, JSON.stringify(res.steps[k]).slice(0, 700)); };
const has = async (id) => (await p.getByTestId(id).count()) > 0;
const txt = (id) => p.evaluate((id) => (document.querySelector(`[data-testid="${id}"]`)?.innerText ?? '').trim(), id);
const playUrl = (lv, extra = '') => `${B}/match/play?exam=JEE&subjects=physics&chapter_ids=${CH}&level=${lv}&names=${encodeURIComponent(JSON.stringify({ [CH]: 'Laws of Motion' }))}${extra}`;
const board = async () => { await p.getByTestId('match-play-block').waitFor({ timeout: 180000 }); await p.waitForTimeout(1200); return p.getByTestId('match-board-card').boundingBox(); };
const swipe = async (bb, dx, dy, y0) => { const x = bb.x + bb.width / 2, y = y0 ?? bb.y + bb.height / 2; await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.move(x + dx, y + dy, { steps: 4 }); await p.mouse.up(); };
const toEnd = async (slow) => { const t0 = Date.now(); while (Date.now() - t0 < 240000 && !(await has('match-results'))) { await p.evaluate((n) => globalThis.__matchAuto?.(n), slow ? 2 : 30); await p.waitForTimeout(slow ? 3000 : 3500); } await p.getByTestId('match-results').waitFor({ timeout: 30000 }); await p.waitForTimeout(2500); };
const sendReport = async (reason) => { await p.getByTestId('match-report-sheet').waitFor({ timeout: 10000 }); await p.getByTestId(`match-report-reason-${reason}`).click(); await p.getByTestId('match-report-note').fill('98b smoke: please ignore'); const count = await txt('match-report-count'); await p.getByTestId('match-report-send').click(); await p.waitForFunction(() => document.querySelector('[data-testid^="match-report-result-"]'), null, { timeout: 15000 }); const out = { count, code: await p.evaluate(() => document.querySelector('[data-testid^="match-report-result-"]').getAttribute('data-testid')), msg: await p.evaluate(() => document.querySelector('[data-testid^="match-report-result-"]').innerText) }; return out; };

if (MODE === 'learn') {
  await step('setup-due-speed', async () => { const ms = []; let label = ''; for (let i = 0; i < 5; i++) { const t0 = Date.now(); await p.goto(`${B}/match?subject=physics&chapter=${CH}`); await p.getByTestId('match-revise-label').waitFor({ timeout: 180000 }); ms.push(Date.now() - t0); label = await txt('match-revise-label'); } await shot('setup_revise_none'); return { label, loadToLabelMs: ms, disabled: await has('match-revise-none') }; });
  await step('JRN-nudge-L3', async () => {
    await p.goto(playUrl(3)); const bb = await board(); const t0 = Date.now();
    await p.waitForFunction(() => document.querySelector('[data-testid^="match-nudge-"]'), null, { timeout: 15000 }); const at = Date.now() - t0;
    const dir = await p.evaluate(() => document.querySelector('[data-testid^="match-nudge-"]').getAttribute('data-testid')); await shot('nudge_L3');
    const m0 = await txt('match-hud-moves'); await swipe(bb, 0, -90); await p.waitForTimeout(400);
    const gone = !(await p.evaluate(() => !!document.querySelector('[data-testid^="match-nudge-"]'))); const m1 = await txt('match-hud-moves');
    await p.waitForTimeout(9500); const again = await p.evaluate(() => !!document.querySelector('[data-testid^="match-nudge-"]'));
    return { appearedAfterMs: at, dir, clearedBySwipe: gone, movesBefore: m0, movesAfter: m1, secondNudge: again, seam: await p.evaluate(() => globalThis.__matchNudge?.()) };
  });
  await step('JRN-hold-report-queued', async () => {
    const tid = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].find((e) => e.innerText.trim().length > 3)?.getAttribute('data-testid')); const tb = await p.getByTestId(tid).boundingBox();
    const clock0 = await txt('match-hud-time').catch(() => '');
    await p.mouse.move(tb.x + tb.width / 2, tb.y + tb.height / 2); await p.mouse.down(); await p.waitForTimeout(900); await shot('hold_view'); await p.mouse.up();
    await p.getByTestId('match-hold-report').waitFor({ timeout: 4000 }); await shot('hold_report_chip');
    await p.getByTestId('match-hold-report').click(); const saved = await txt('match-hold-report-saved');
    return { saved, playing: await has('match-play-block'), noSheetDuringRound: !(await has('match-report-sheet')), clock0 };
  });
  await step('JRN-results-queued-report', async () => {
    await toEnd(true); await shot('results_rows');
    const r = await sendReport('unclear'); await shot('report_sent'); await p.getByTestId('match-report-close').click(); return r;
  });
}
if (MODE === 'learn' || MODE === 'unfin') {
  await step('JRN-open-card-unfinished', async () => {
    await p.goto(playUrl(5)); await board(); await p.evaluate(() => globalThis.__matchAuto?.(4)); await p.getByTestId('match-results').waitFor({ timeout: 200000 }); await p.waitForTimeout(3000); await shot('results_not_finished');
    const rows = await p.evaluate(() => [...document.querySelectorAll('[data-testid]')].map((e) => e.getAttribute('data-testid')).filter((x) => /^match-(unfinished|trap|learned)-row-\d+-(open-card|card-unavailable|star|report)$/.test(x)));
    const open = rows.find((x) => /unfinished-row-\d+-open-card/.test(x)); let card = null, back = false;
    if (open) { await p.getByTestId(open).click(); await p.waitForTimeout(3500); card = p.url(); await shot('open_card_from_unfinished'); await p.goBack(); await p.waitForTimeout(2500); back = await has('match-results'); }
    return { rows, open, card, backToResults: back };
  });
  await step('JRN-star-important', async () => {
    const st = await p.evaluate(() => [...document.querySelectorAll('[data-testid$="-star"]')].map((e) => e.getAttribute('data-testid'))); if (!st.length) return { stars: 0 };
    await p.getByTestId(st[0]).click(); await p.waitForTimeout(800); const on = await has(`${st[0]}-on`); await shot('results_star_on');
    await p.getByTestId(st[0]).click(); await p.waitForTimeout(600); const offAgain = await has(`${st[0]}-off`); await p.getByTestId(st[0]).click(); await p.waitForTimeout(600);
    const favs = await p.evaluate(() => Object.keys(localStorage).filter((k) => /mark|fav/i.test(k)).map((k) => [k, localStorage.getItem(k).slice(0, 200)]));
    await p.goto(`${B}/cards/important`); await p.waitForTimeout(6000); await shot('witcards_important_deck'); const deck = (await p.evaluate(() => document.body.innerText)).slice(0, 400);
    return { star: st[0], filled: on, tapAgainRemoves: offAgain, favs, deck };
  });
}
if (MODE === 'learn') {
  await step('JRN-report-row-duplicate', async () => {
    await p.goto(playUrl(1)); await board(); await toEnd(false);
    const rep = await p.evaluate(() => [...document.querySelectorAll('[data-testid$="-report"]')].map((e) => e.getAttribute('data-testid'))); if (!rep.length) return { rows: 0 };
    await p.getByTestId(rep[0]).click(); const first = await sendReport('wrong_fact'); await p.getByTestId('match-report-close').click();
    await p.getByTestId(rep[0]).click(); const dup = await sendReport('wrong_fact'); await shot('report_duplicate'); await p.getByTestId('match-report-close').click();
    return { row: rep[0], first, dup };
  });
}
if (MODE === 'learn' || MODE === 'swipes') {
  await step('Q-9803-learned-card-swipes', async () => {
    await p.goto(playUrl(3)); let bb = await board(); let issued = 0, recog = 0, shown = 0, shotDone = false; const t0 = Date.now();
    while (issued < 30 && Date.now() - t0 < 200000) {
      if (await has('match-results')) { await p.getByTestId('match-again').click(); bb = await board(); }
      await p.evaluate(() => globalThis.__matchAuto?.(5)); await p.waitForTimeout(500);
      if (!(await has('match-learned-card'))) continue;
      shown++; if (!shotDone) { await shot('learned_card'); shotDone = true; }
      const cb = await p.getByTestId('match-learned-card').first().boundingBox().catch(() => null); if (!cb) continue; bb = await p.getByTestId('match-board-card').boundingBox();
      for (let k = 0; k < 3 && (await has('match-learned-card')); k++) { const s0 = await p.evaluate(() => globalThis.__matchSwipes ?? 0); await swipe(bb, k % 2 ? 90 : -90, 0, cb.y + cb.height / 2); await p.waitForTimeout(190); issued++; recog += (await p.evaluate(() => globalThis.__matchSwipes ?? 0)) - s0; }
    }
    return { cardsSeen: shown, swipesOverCard: issued, recognised: recog, dropped: issued - recog };
  });
}
if (MODE === 'learn' || MODE === 'l11') {
  await step('nudge-absent-L11', async () => { await p.goto(playUrl(11)); await board(); await p.waitForTimeout(10500); return { nudge: await p.evaluate(() => !!document.querySelector('[data-testid^="match-nudge-"]')), seam: await p.evaluate(() => globalThis.__matchNudge?.()) }; });
}

if (MODE === 'revise') { // after: python -m features.daily.qa_clock +1d
  await step('JRN-revise-due', async () => {
    await p.goto(`${B}/match?subject=physics&chapter=${CH}`); await p.getByTestId('match-revise-label').waitFor({ timeout: 180000 }); const label = await txt('match-revise-label'); await shot('setup_revise_due');
    if (!(await has('match-revise'))) return { label };
    await p.getByTestId('match-revise').click(); await board(); await shot('revise_round_play'); await toEnd(true); await shot('revise_results_tag');
    return { label, tag: await txt('match-results-revise-tag'), verified: await txt('match-results-verified') };
  });
}

if (MODE === 'hold') { // Report from the Hold view: queued during the round, asked on the results screen
  await step('JRN-hold-report-queued', async () => {
    await p.goto(playUrl(3)); await board(); await p.evaluate(() => globalThis.__matchAuto?.(3)); await p.waitForTimeout(1500);
    const tid = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].find((e) => e.innerText.trim().length > 3)?.getAttribute('data-testid')); const tb = await p.getByTestId(tid).boundingBox();
    const t0 = await txt('match-hud-time');
    await p.mouse.move(tb.x + tb.width / 2, tb.y + tb.height / 2); await p.mouse.down(); await p.waitForTimeout(900); const holdShown = await has('match-longpress'); await shot('hold_view'); await p.mouse.up();
    await p.getByTestId('match-hold-report').waitFor({ timeout: 4000 }); await shot('hold_report_chip');
    await p.getByTestId('match-hold-report').click(); await p.waitForTimeout(300); const saved = await txt('match-hold-report-saved'); await shot('hold_report_saved');
    await p.waitForTimeout(1500); const t1 = await txt('match-hud-time');
    return { tile: tid, holdShown, saved, noSheetDuringRound: !(await has('match-report-sheet')), timeBefore: t0, time2sLater: t1 };
  });
  await step('JRN-results-queued-report', async () => { await toEnd(true); const r = await sendReport('unclear'); await shot('report_sent'); await p.getByTestId('match-report-close').click(); return r; });
}
if (MODE === 'story') { // TRAPS covered on the MOCKED dev story (/match/lab-traps): no live traps at preview levels
  await step('JRN-traps-open-card-mocked', async () => {
    await p.goto(`${B}/match/lab-traps?chapter=${CH}`); await p.getByTestId('match-trap-row-0-report').waitFor({ timeout: 180000 });
    await p.waitForFunction(() => document.querySelector('[data-testid="match-trap-row-0-open-card"],[data-testid="match-trap-row-0-card-unavailable"]'), null, { timeout: 20000 }); await shot('traps_story_rows');
    const unavailable = await has('match-trap-row-0-card-unavailable'); let card = null, back = false;
    if (!unavailable) { await p.getByTestId('match-trap-row-0-open-card').click(); await p.waitForTimeout(3500); card = p.url(); await shot('open_card_from_trap'); await p.goBack(); await p.waitForTimeout(2500); back = await has('match-trap-row-0-report'); }
    await p.getByTestId('match-trap-row-0-star').click(); await p.waitForTimeout(600); const starOn = await has('match-trap-row-0-star-on');
    await p.getByTestId('match-trap-row-0-report').click(); const rep = await sendReport('wrong_match'); await p.getByTestId('match-report-close').click();
    return { trapText: (await txt('match-trap-0')).slice(0, 160), unavailable, card, backToResults: back, starOn, report: rep };
  });
}

if (MODE === 'traps') { // the dev Force-trap seam at a look-alike level
  await step('JRN-traps-open-card', async () => {
    await p.goto(playUrl(Number(process.env.LV || 35))); await board(); await p.waitForTimeout(1500);
    await p.getByTestId('match-dev-force-trap').click(); await p.waitForTimeout(1500); const note = await p.getByTestId('match-dev-force-trap').innerText().catch(() => '');
    await toEnd(false); await shot('results_traps');
    const rows = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-trap-row-"]')].map((e) => e.getAttribute('data-testid')));
    const open = rows.find((x) => /-open-card$/.test(x)); let card = null, back = false;
    if (open) { await p.getByTestId(open).click(); await p.waitForTimeout(3500); card = p.url(); await shot('open_card_from_trap'); await p.goBack(); await p.waitForTimeout(2500); back = await has('match-results'); }
    return { forceNote: note, traps: await p.evaluate(() => document.querySelectorAll('[data-testid^="match-trap-"]:not([data-testid*="row"])').length), rows, card, backToResults: back };
  });
}
res.errs = errs;
fs.writeFileSync(`/app/memory/product/phase98/check_98u_${MODE}.json`, JSON.stringify(res, null, 1));
console.log('ERRS', JSON.stringify(errs).slice(0, 300));
await b.close();
