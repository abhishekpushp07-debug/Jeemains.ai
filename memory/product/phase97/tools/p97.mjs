// Phase 97 UI smoke on the PREVIEW (dev web build, real backend, DEV_ROUTES=1). Guests tscheck-p97u-*; setup (friends,
// blocks, throwaway gangs) through the local API. Rounds are played with the dev seam __matchAuto.
// usage: node p97.mjs room|war|cup|solo|boards -> /app/memory/product/phase97/check_97u_<mode>.json + shots/*.webp
import { createRequire } from 'module';
import fs from 'fs'; import { execSync } from 'child_process';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const MODE = process.argv[2] || 'room';
const B = process.env.BASE || 'https://witcards-jee--7dwx0gi8.preview.emergentagent.com', L = 'http://localhost:8001/api', OUT = '/app/memory/product/phase97/shots';
const CH = 'jee-phy-11-laws-of-motion';
fs.mkdirSync(OUT, { recursive: true });
const RUN = Date.now().toString(36).slice(-5);
const res = { mode: MODE, run: RUN, steps: {}, made: { rooms: [], cups: [], gangs: [], guests: [] } };
const api = async (gid, method, path, body) => { const r = await fetch(`${L}${path}`, { method, headers: { 'X-Guest-Id': gid, 'Content-Type': 'application/json' }, ...(body ? { body: JSON.stringify(body) } : {}) }); const j = await r.json().catch(() => null); return { s: r.status, j }; };
const b = await chromium.launch();
const shot = async (p, n) => { const f = `/tmp/${n}.png`; await p.screenshot({ path: f }); execSync(`python3 -c "from PIL import Image; im=Image.open('${f}').convert('RGB'); im.thumbnail((560,1200)); im.save('${OUT}/${n}.webp','WEBP',quality=60)" && rm -f ${f}`); };
async function player(tag, width = 390) {
  const c = await b.newContext({ viewport: { width, height: width < 360 ? 640 : 844 } });
  const gid = `tscheck-p97u-${RUN}-${tag}`; res.made.guests.push(gid);
  await c.addInitScript((gid) => { localStorage.setItem('witcards.guest_id', JSON.stringify(gid)); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.decor.v1', 'true'); localStorage.setItem('match.portal.dev', 'true'); }, gid);
  const p = await c.newPage(); p.errs = []; p.on('pageerror', (e) => p.errs.push(String(e).slice(0, 160))); p.gid = gid;
  return p;
}
const step = async (k, f) => { const t0 = Date.now(); try { res.steps[k] = { ...(await f()), ms: Date.now() - t0 }; } catch (e) { res.steps[k] = { error: String(e).slice(0, 300), ms: Date.now() - t0 }; } console.log(k, JSON.stringify(res.steps[k]).slice(0, 600)); };
const setup = async (p) => { await p.goto(`${B}/match?subject=physics&chapter=${CH}`); await p.getByTestId('match-duel-quick').waitFor({ timeout: 180000 }); await p.waitForTimeout(1200); };
const txt = (p, id) => p.evaluate((id) => (document.querySelector(`[data-testid="${id}"]`)?.innerText ?? '').trim(), id);
const has = async (p, id) => (await p.getByTestId(id).count()) > 0;
const friend = async (host, other) => { const code = (await api(other.gid, 'GET', '/rf/friends/code')).j.code; const r = await api(host.gid, 'POST', '/rf/friends', { code }); other.pid = r.j?.friend?.pid ?? other.pid; return r.s; };
async function playOut(p, done, maxS = 200) { // swipe until this seat's round is over
  await p.waitForFunction(() => !document.querySelector('[data-testid$="-countdown"]'), null, { timeout: 20000 }).catch(() => {});
  const t0 = Date.now();
  while (Date.now() - t0 < maxS * 1000) { for (const d of done) if (await has(p, d)) return d; await p.evaluate(() => globalThis.__matchAuto?.(30)); await p.waitForTimeout(3500); }
  return null;
}
const reward = async (p, id) => ({ amount: await txt(p, `${id}-amount`), zero: await txt(p, `${id}-zero`), all: await txt(p, id) });

if (MODE === 'room') {
  const H = await player('host'), F1 = await player('f1'), F2 = await player('f2', 320), F3 = await player('f3');
  let rid = null;
  await step('setup-friends', async () => ({ f1: await friend(H, F1), f2: await friend(H, F2), f3: await friend(H, F3), block: (await api(F1.gid, 'POST', '/rf/blocks', { pid: F3.pid })).s, pids: [F1.pid, F2.pid, F3.pid] }));
  await step('JRN-9708-create', async () => {
    await setup(H); await shot(H, 'setup_group_entries');
    await H.getByTestId('match-group-friends').click(); await H.getByTestId('match-group-friends-sheet').waitFor(); await shot(H, 'room_entry_sheet');
    await H.getByTestId('match-room-create').click(); await H.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
    rid = new URL(H.url()).searchParams.get('id'); res.made.rooms.push(rid);
    await H.getByTestId('match-room-invite-open').click(); await H.getByTestId('match-room-invite-sheet').waitFor();
    for (const f of [F1, F2]) { await H.getByTestId(`match-room-friend-${f.pid}`).click(); await H.waitForFunction((id) => /Invited|invite/i.test(document.querySelector(`[data-testid="match-room-friend-${id}-state"]`)?.innerText ?? '') && !/Sending/.test(document.querySelector(`[data-testid="match-room-friend-${id}-state"]`)?.innerText ?? ''), f.pid, { timeout: 10000 }); }
    const st = { f1: await txt(H, `match-room-friend-${F1.pid}-state`), f2: await txt(H, `match-room-friend-${F2.pid}-state`) };
    await H.getByTestId('match-room-invite-close').click();
    return { rid, code: await txt(H, 'match-room-code'), invites: st };
  });
  await step('JRN-9708-join-inbox', async () => {
    const out = {};
    for (const [k, f] of [['f1', F1], ['f2', F2]]) {
      await setup(f); await f.getByTestId('match-duel-inbox').waitFor({ timeout: 30000 }); out[k] = await txt(f, 'match-duel-inbox');
      if (k === 'f2') await shot(f, 'room_inbox_banner_320');
      await f.getByTestId('match-duel-inbox-accept').click(); await f.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
    }
    return out;
  });
  await step('JRN-9708-blocked-invite', async () => {
    await H.getByTestId('match-room-invite-open').click(); await H.getByTestId('match-room-invite-sheet').waitFor();
    await H.getByTestId(`match-room-friend-${F3.pid}`).click(); await H.waitForTimeout(2500);
    const s = await txt(H, `match-room-friend-${F3.pid}-state`); await shot(H, 'room_invite_blocked');
    await H.getByTestId('match-room-invite-close').click(); return { f3: s };
  });
  await step('JRN-9708-rival-start', async () => {
    await H.getByTestId('match-room-add-rival').click(); await H.waitForFunction(() => document.querySelectorAll('[data-testid^="match-room-seat-"]:not([data-testid*="empty"])').length >= 4, null, { timeout: 15000 });
    await shot(H, 'room_lobby_4seats');
    await H.getByTestId('match-room-start').click();
    await Promise.all([H, F1, F2].map((p) => p.getByTestId('match-duel-board').waitFor({ timeout: 30000 })));
    await H.waitForTimeout(3500);
    for (const p of [H, F2]) await p.evaluate(() => globalThis.__matchAuto?.(12));
    await H.waitForTimeout(3000); await shot(H, 'room_play_strips_390'); await shot(F2, 'room_play_strips_320');
    const chips = await F2.evaluate(() => [...document.querySelectorAll('[data-testid^="match-room-chip-"],[data-testid^="match-room-strip-"]')].map((e) => e.getAttribute('data-testid')).filter((x) => /-(\d)$/.test(x)));
    return { chips320: chips, toggle: await has(F2, 'match-room-strips-toggle') };
  });
  await step('JRN-9708-result', async () => {
    const done = ['match-room-waiting-result', 'match-room-result'];
    await Promise.all([H, F1, F2].map((p) => playOut(p, done)));
    const out = {};
    for (const [k, p] of [['host', H], ['f1', F1], ['f2', F2]]) { await p.getByTestId('match-room-result').waitFor({ timeout: 200000 }); await p.waitForTimeout(1500); out[k] = { outcome: await txt(p, 'match-room-outcome'), reward: await reward(p, 'match-room-reward') }; }
    out.places = await H.evaluate(() => [...document.querySelectorAll('[data-testid^="match-room-place-"]')].map((e) => e.innerText));
    await shot(H, 'room_result_390'); await shot(F2, 'room_result_320');
    return out;
  });
  res.errs = [H, F1, F2, F3].flatMap((p) => p.errs);
}

if (MODE === 'war') {
  const A1 = await player('a1'), A2 = await player('a2'), B1 = await player('b1', 320), B2 = await player('b2');
  let gb = null, wid = null;
  await step('setup-gangs', async () => {
    const mk = async (o, m, name) => { const g = (await api(o.gid, 'POST', '/rf/gangs', { name, emblem: 'lion', kind: 'gang', pids: [] })).j; res.made.gangs.push(g.id); await friend(m, o); const d = (await api(o.gid, 'GET', `/rf/gangs/${g.id}`)).j; const code = d?.invite_code ?? d?.gang?.invite_code; return { id: g.id, join: (await api(m.gid, 'POST', `/rf/gangs/${g.id}/join`, { code })).s }; };
    const a = await mk(A1, A2, `tscheck A ${RUN}`), bb = await mk(B1, B2, `tscheck B ${RUN}`); gb = bb.id; return { a, b: bb };
  });
  await step('JRN-9709-challenge', async () => {
    await A1.goto(`${B}/match/gangwar?chapter_ids=${CH}&level=1&title=Laws%20of%20Motion`); await A1.getByTestId('match-gangwar-mine').waitFor({ timeout: 180000 });
    await A1.getByTestId('match-gangwar-search-input').fill(`tscheck B ${RUN}`); await A1.getByTestId('match-gangwar-search').click();
    await A1.getByTestId(`match-gangwar-rival-${gb}`).waitFor({ timeout: 15000 }); await shot(A1, 'gangwar_setup');
    await A1.getByTestId(`match-gangwar-rival-${gb}`).click(); await A1.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
    wid = new URL(A1.url()).searchParams.get('id'); res.made.rooms.push(wid); return { wid, shown: await txt(A1, 'match-room-code') };
  });
  await step('JRN-9709-join', async () => {
    for (const p of [A2, B1, B2]) { await p.goto(`${B}/match/gangwar`); await p.getByTestId('match-gangwar-join-input').waitFor({ timeout: 180000 }); await p.getByTestId('match-gangwar-join-input').fill(wid); await p.getByTestId('match-gangwar-join').click(); await p.getByTestId('match-room-lobby').waitFor({ timeout: 30000 }); }
    await A1.waitForFunction(() => document.querySelectorAll('[data-testid^="match-room-seat-"]').length >= 4, null, { timeout: 15000 });
    await shot(A1, 'gangwar_lobby'); return { a: await txt(A1, 'match-war-lobby-side-A'), b: await txt(A1, 'match-war-lobby-side-B') };
  });
  await step('JRN-9709-play-result', async () => {
    await A1.getByTestId('match-room-start').click();
    await Promise.all([A1, A2, B1, B2].map((p) => p.getByTestId('match-duel-board').waitFor({ timeout: 30000 })));
    await A1.waitForTimeout(3500); for (const p of [A1, B1]) await p.evaluate(() => globalThis.__matchAuto?.(12)); await A1.waitForTimeout(3000);
    await shot(B1, 'gangwar_play_sides_320');
    const done = ['match-room-waiting-result', 'match-room-result'];
    await Promise.all([A1, A2, B1, B2].map((p) => playOut(p, done)));
    const out = {};
    for (const [k, p] of [['a1', A1], ['b1', B1]]) { await p.getByTestId('match-room-result').waitFor({ timeout: 200000 }); await p.waitForTimeout(2500); out[k] = { outcome: await txt(p, 'match-room-outcome'), reason: await txt(p, 'match-war-reason'), record: await txt(p, 'match-war-record'), reward: await reward(p, 'match-room-reward') }; }
    await shot(A1, 'gangwar_result'); return out;
  });
  res.errs = [A1, A2, B1, B2].flatMap((p) => p.errs);
}

if (MODE === 'cup') {
  const C = await player('c1');
  await step('JRN-9710-cup', async () => {
    await C.goto(`${B}/match/cups?chapter_ids=${CH}&level=1&title=Laws%20of%20Motion`); await C.getByTestId('match-cups-open').waitFor({ timeout: 180000 });
    await C.waitForTimeout(2000); await shot(C, 'cups_hub_night');
    const night = { card: await has(C, 'match-night'), time: await txt(C, 'match-night-time'), content: await txt(C, 'match-night-content') };
    await C.getByTestId('match-cup-open-4').click(); await C.getByTestId('match-cup').waitFor({ timeout: 30000 });
    const cid = new URL(C.url()).searchParams.get('cup'); res.made.cups.push(cid);
    await shot(C, 'cup_lobby');
    const rounds = [];
    for (let i = 0; i < 3; i++) {
      const r = await Promise.race([C.getByTestId('match-duel-screen').waitFor({ timeout: 90000 }).then(() => 'duel'), C.waitForFunction(() => document.querySelector('[data-testid^="match-cup-end-"]'), null, { timeout: 90000 }).then(() => 'end')]);
      if (r === 'end') break;
      if (i === 0) { await C.getByTestId('match-duel-board').waitFor({ timeout: 30000 }); await C.waitForTimeout(4000); await C.evaluate(() => globalThis.__matchAuto?.(10)); await C.waitForTimeout(2500); await shot(C, 'cup_duel_rival_strip'); }
      await playOut(C, ['match-duel-result']); await C.getByTestId('match-duel-result').waitFor({ timeout: 200000 }); await C.waitForTimeout(1200);
      rounds.push({ outcome: await txt(C, 'match-duel-outcome'), you: await txt(C, 'match-duel-result-score-you'), rival: await txt(C, 'match-duel-result-score-rival'), you2: await txt(C, 'match-duel-result-seat-you'), rival2: await txt(C, 'match-duel-result-seat-rival'), note: await txt(C, 'match-duel-cup-pay-note') });
      if (i === 0) await shot(C, 'cup_duel_result');
      await C.getByTestId('match-duel-back-bracket').click(); await C.getByTestId('match-cup').waitFor({ timeout: 30000 }); await C.waitForTimeout(1500);
      if (i === 0) await shot(C, 'cup_bracket_break');
    }
    await C.waitForFunction(() => document.querySelector('[data-testid^="match-cup-end-"]'), null, { timeout: 240000 });
    await C.waitForTimeout(1500); await shot(C, 'cup_end');
    const end = await C.evaluate(() => document.querySelector('[data-testid^="match-cup-end-"]')?.getAttribute('data-testid'));
    return { cid, night, rounds, end, title: await txt(C, 'match-cup-end-title'), prize: await txt(C, 'match-cup-reward') || await txt(C, 'match-cup-no-prize'), bracket: await txt(C, 'match-cup-bracket') };
  });
  res.errs = C.errs;
}

if (MODE === 'solo') {
  const S = await player('s1');
  const url = `${B}/match/play?exam=JEE&subjects=physics&chapter_ids=${CH}&level=1&names=${encodeURIComponent(JSON.stringify({ [CH]: 'Laws of Motion' }))}`;
  await step('JRN-9701-solo-reward', async () => {
    await S.goto(url); await S.getByTestId('match-play-block').waitFor({ timeout: 180000 }); await S.waitForTimeout(1500);
    const t0 = Date.now(); while (Date.now() - t0 < 200000 && !(await has(S, 'match-results'))) { await S.evaluate(() => globalThis.__matchAuto?.(2)); await S.waitForTimeout(3000); } // >= 20 s and >= 6 moves
    await S.getByTestId('match-reward').waitFor({ timeout: 30000 }); await S.waitForTimeout(1500); await shot(S, 'solo_result_reward');
    return { verified: await txt(S, 'match-results-verified'), reward: await reward(S, 'match-reward') };
  });
  await step('JRN-9702-forced-zero', async () => {
    await S.getByTestId('match-again').click(); await S.getByTestId('match-play-block').waitFor({ timeout: 60000 }); await S.waitForTimeout(1500);
    const t0 = Date.now(); while (Date.now() - t0 < 60000 && !(await has(S, 'match-results'))) { await S.evaluate(() => globalThis.__matchAuto?.(30)); await S.waitForTimeout(2500); } // a fast round: under 20 s
    await S.getByTestId('match-reward').waitFor({ timeout: 30000 }); await S.waitForTimeout(800); await shot(S, 'solo_result_zero');
    return { verified: await txt(S, 'match-results-verified'), reward: await reward(S, 'match-reward') };
  });
  res.errs = S.errs;
}

if (MODE === 'rival') { // "Rival finished" on the strip while you keep playing (a practice rival clears fast)
  const R = await player('r1', 320);
  await step('rival-finished-strip', async () => {
    await setup(R); await R.getByTestId('match-duel-practice-rival').click(); await R.getByTestId('match-duel-board').waitFor({ timeout: 60000 });
    await R.waitForFunction(() => !document.querySelector('[data-testid="match-duel-countdown"]'), null, { timeout: 15000 });
    const t0 = Date.now(); let seen = null;
    while (Date.now() - t0 < 80000 && !seen) { await R.evaluate(() => globalThis.__matchAuto?.(1)); await R.waitForTimeout(1500); if (await has(R, 'match-duel-rival-strip-finished')) seen = Date.now() - t0; }
    const stillPlaying = await has(R, 'match-duel-board');
    await shot(R, 'duel_rival_finished_320');
    await R.evaluate(() => globalThis.__matchAuto?.(30));
    await playOut(R, ['match-duel-result']); await R.getByTestId('match-duel-result').waitFor({ timeout: 150000 }); await R.waitForTimeout(1500); await shot(R, 'duel_result_reward_320');
    res.made.duels = [new URL(R.url()).searchParams.get('id')];
    return { seenAfterMs: seen, stillPlaying, label: await txt(R, 'match-duel-rival-strip-finished'), reward: await reward(R, 'match-duel-reward'), outcome: await txt(R, 'match-duel-outcome') };
  });
  res.errs = R.errs;
}

if (MODE === 'room2') { // 97u: a non-invitee joins by code; the lobby lists invites (pending / joined / declined)
  const H = await player('h2'), F1 = await player('i1'), F2 = await player('i2'), X = await player('x1', 320);
  await step('setup', async () => ({ f1: await friend(H, F1), f2: await friend(H, F2) }));
  await step('97u-room-code-join', async () => {
    await setup(H); await H.getByTestId('match-group-friends').click(); await H.getByTestId('match-room-create').click(); await H.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
    res.made.rooms.push(new URL(H.url()).searchParams.get('id'));
    await H.getByTestId('match-room-invite-open').click(); for (const f of [F1, F2]) { await H.getByTestId(`match-room-friend-${f.pid}`).click(); await H.waitForTimeout(1200); } await H.getByTestId('match-room-invite-close').click();
    const code = await txt(H, 'match-room-code');
    await setup(F1); await F1.getByTestId('match-duel-inbox').waitFor({ timeout: 30000 }); await F1.getByTestId('match-duel-inbox-accept').click(); await F1.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
    await setup(F2); await F2.getByTestId('match-duel-inbox').waitFor({ timeout: 30000 }); await F2.getByTestId('match-duel-inbox-later').click(); await F2.waitForTimeout(1500);
    await setup(X); await X.getByTestId('match-group-friends').click(); await X.getByTestId('match-room-code-input').fill(code); await shot(X, 'room_code_join_320'); await X.getByTestId('match-room-join').click(); await X.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
    await H.waitForTimeout(2500); await shot(H, 'room_lobby_invites');
    const inv = await H.evaluate(() => [...document.querySelectorAll('[data-testid^="match-room-invite-"][data-testid$="-status"]')].map((e) => e.innerText));
    const seats = await H.evaluate(() => document.querySelectorAll('[data-testid^="match-room-seat-"]:not([data-testid*="empty"])').length);
    return { code, nonInviteeSeated: await has(X, 'match-room-lobby'), seats, invites: inv, f2Banner: await has(F2, 'match-duel-inbox') };
  });
  res.errs = [H, F1, F2, X].flatMap((p) => p.errs);
}

if (MODE === 'war2') { // 97u: pick your gang, the war reaches the other gang's inbox and both Open wars lists (no ID passing)
  const A1 = await player('wa1'), A2 = await player('wa2'), B1 = await player('wb1', 320), B2 = await player('wb2');
  let ga = null, gb = null;
  await step('setup-gangs', async () => {
    const mk = async (o, m, name) => { const g = (await api(o.gid, 'POST', '/rf/gangs', { name, emblem: 'lion', kind: 'gang', pids: [] })).j; res.made.gangs.push(g.id); await friend(m, o); const d = (await api(o.gid, 'GET', `/rf/gangs/${g.id}`)).j; return { id: g.id, join: (await api(m.gid, 'POST', `/rf/gangs/${g.id}/join`, { code: d?.invite_code })).s }; };
    const extra = (await api(A1.gid, 'POST', '/rf/gangs', { name: `tscheck Z ${RUN}`, emblem: 'wolf', kind: 'gang', pids: [] })).j; res.made.gangs.push(extra.id); // a 2nd gang: the pick matters
    const a = await mk(A1, A2, `tscheck A ${RUN}`), bb = await mk(B1, B2, `tscheck B ${RUN}`); ga = a.id; gb = bb.id; return { a, b: bb, extra: extra.id };
  });
  await step('97u-war-pick-challenge', async () => {
    await A1.goto(`${B}/match/gangwar?chapter_ids=${CH}&level=1&title=Laws%20of%20Motion`); await A1.getByTestId(`match-gangwar-gang-${ga}`).waitFor({ timeout: 180000 });
    await A1.getByTestId(`match-gangwar-gang-${ga}`).click(); await A1.getByTestId('match-gangwar-search-input').fill(`tscheck B ${RUN}`); await A1.getByTestId('match-gangwar-search').click();
    await A1.getByTestId(`match-gangwar-rival-${gb}`).waitFor({ timeout: 15000 }); await shot(A1, 'gangwar_pick_gang');
    await A1.getByTestId(`match-gangwar-rival-${gb}`).click(); await A1.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
    const wid = new URL(A1.url()).searchParams.get('id'); res.made.rooms.push(wid);
    return { wid, sideA: await txt(A1, 'match-war-lobby-side-A'), idShown: await has(A1, 'match-room-code') };
  });
  await step('97u-war-inbox-open-wars', async () => {
    await setup(B1); await B1.getByTestId('match-duel-inbox').waitFor({ timeout: 30000 }); const banner = await txt(B1, 'match-duel-inbox'); await shot(B1, 'gangwar_inbox_320');
    await B1.getByTestId('match-duel-inbox-accept').click(); await B1.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
    const viaOpen = {};
    for (const [k, p, g] of [['a2', A2, ga], ['b2', B2, gb]]) {
      await p.goto(`${B}/match/gangwar`); await p.getByTestId('match-gangwar-open').waitFor({ timeout: 180000 });
      await p.getByTestId(`match-gangwar-gang-${g}`).click();
      await p.waitForFunction(() => document.querySelector('[data-testid^="match-gangwar-open-mg_"][data-testid$="-join"]'), null, { timeout: 20000 });
      if (k === 'b2') await shot(p, 'gangwar_open_wars');
      await p.locator('[data-testid^="match-gangwar-open-mg_"][data-testid$="-join"]').first().click(); await p.getByTestId('match-room-lobby').waitFor({ timeout: 30000 });
      await p.goto(`${B}/match/gangwar`); await p.getByTestId("match-gangwar-open").waitFor({ timeout: 120000 }); await p.getByTestId(`match-gangwar-gang-${g}`).click();
      await p.waitForFunction(() => document.querySelector('[data-testid$="-seated"]'), null, { timeout: 20000 }); viaOpen[k] = 'seated shown';
    }
    await A1.waitForTimeout(2500); await shot(A1, 'gangwar_lobby_2v2');
    return { banner, viaOpen, a: await txt(A1, 'match-war-lobby-side-A'), b: await txt(A1, 'match-war-lobby-side-B') };
  });
  res.errs = [A1, A2, B1, B2].flatMap((p) => p.errs);
}

if (MODE === 'cup2') { // 97u: an open 4-cup joined from the list; a private cup joined by its code alone
  const C1 = await player('k1'), C2 = await player('k2', 320), P1 = await player('q1'), P2 = await player('q2');
  const hub = async (p) => { await p.goto(`${B}/match/cups?chapter_ids=${CH}&level=1&title=Laws%20of%20Motion`); await p.getByTestId('match-cups-open').waitFor({ timeout: 180000 }); };
  await step('97u-open-cup-list', async () => {
    await hub(C1); await C1.getByTestId('match-cup-open-4').click(); await C1.getByTestId('match-cup').waitFor({ timeout: 30000 }); const cid = new URL(C1.url()).searchParams.get('cup'); res.made.cups.push(cid);
    await hub(C2); await C2.getByTestId(`match-cups-open-${cid}-join`).waitFor({ timeout: 20000 }); const row = await txt(C2, `match-cups-open-${cid}`); await shot(C2, 'cups_open_list_320');
    await C2.getByTestId(`match-cups-open-${cid}-join`).click(); await C2.getByTestId('match-cup').waitFor({ timeout: 30000 }); await C2.waitForTimeout(2200);
    const st = await txt(C2, 'match-cup-status'); await shot(C2, 'cup_lobby_joined_320');
    return { cid, row, sameCup: new URL(C2.url()).searchParams.get('cup') === cid, status: st };
  });
  await step('97u-private-cup-code', async () => {
    await hub(P1); await P1.getByTestId('match-cup-private').click(); await P1.getByTestId('match-cup-code').waitFor({ timeout: 30000 }); const cid = new URL(P1.url()).searchParams.get('cup'); res.made.cups.push(cid);
    const code = (await txt(P1, 'match-cup-code')).replace(/^Code\s*/, '');
    await hub(P2); await P2.getByTestId('match-cup-code-input').fill(code); await shot(P2, 'cup_private_code'); await P2.getByTestId('match-cup-join-code').click(); await P2.getByTestId('match-cup').waitFor({ timeout: 30000 }); await P2.waitForTimeout(2200);
    return { code, sameCup: new URL(P2.url()).searchParams.get('cup') === cid, status: await txt(P2, 'match-cup-status'), night: await txt(P2, 'match-night-countdown') };
  });
  res.errs = [C1, C2, P1, P2].flatMap((p) => p.errs);
}

if (MODE === 'boards') {
  const P = await player('bd'), P320 = await player('bd2', 320);
  await step('JRN-9712-9713-boards', async () => {
    await P.goto(`${B}/match/boards`); await P.getByTestId('match-boards-screen').waitFor({ timeout: 180000 }); await P.waitForTimeout(2500); await shot(P, 'boards_league');
    const league = { empty: await has(P, 'match-league-empty'), rows: await P.evaluate(() => document.querySelectorAll('[data-testid^="match-league-row-"]').length), text: (await txt(P, 'match-league-empty')).slice(0, 120) };
    await P.getByTestId('match-boards-tab-india').click(); await P.getByTestId('match-india-me').waitFor({ timeout: 30000 }); await P.waitForTimeout(1000); await shot(P, 'boards_all_india');
    await P320.goto(`${B}/match/boards`); await P320.getByTestId('match-boards-tab-india').waitFor({ timeout: 180000 }); await P320.getByTestId('match-boards-tab-india').click(); await P320.getByTestId('match-india-me').waitFor({ timeout: 30000 }); await shot(P320, 'boards_all_india_320');
    return { league, india: { rows: await P.evaluate(() => document.querySelectorAll('[data-testid^="match-india-row-"]').length), me: await txt(P, 'match-india-me') } };
  });
  res.errs = [...P.errs, ...P320.errs];
}

fs.writeFileSync(`/app/memory/product/phase97/check_97u_${MODE}.json`, JSON.stringify(res, null, 1));
console.log('MADE', JSON.stringify(res.made)); console.log('ERRS', JSON.stringify(res.errs ?? []).slice(0, 400));
await b.close();
