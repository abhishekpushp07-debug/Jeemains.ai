// Phase 96b follow-up: rival-strip delay on the PREVIEW. Two tscheck- guests Quick Match each other; B plays, A's strip is
// watched every frame. delay = (A's strip shows B's new score) - (B's own HUD shows it), i.e. B's own animation removed;
// raw = from B's swipe. Also logs B's /progress posts (rate, 429s). usage: node p96lat.mjs -> check_96b_latency.json
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.BASE || 'https://witcards-jee--7dwx0gi8.preview.emergentagent.com';
const LEAD = Number(process.env.LEAD ?? 2);
const RUN = Date.now().toString(36).slice(-5);
const res = { run: RUN, duels: [], lead: [], burst: [], posts: [] };
const b = await chromium.launch();
async function player(tag, width) {
  const c = await b.newContext({ viewport: { width, height: width < 360 ? 640 : 844 } });
  const gid = `tscheck-p96c-${RUN}-${tag}`;
  await c.addInitScript((gid) => { localStorage.setItem('witcards.guest_id', JSON.stringify(gid)); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.decor.v1', 'true'); localStorage.setItem('match.portal.dev', 'true'); }, gid);
  const p = await c.newPage(); p.errs = []; p.on('pageerror', (e) => p.errs.push(String(e).slice(0, 160))); return p;
}
const watch = (p, ids) => p.evaluate((ids) => { // every frame: log [t, ...texts] when any changes
  const log = []; globalThis.__log = log; let prev = '';
  const tick = () => { const v = ids.map((id) => (document.querySelector(`[data-testid="${id}"]`)?.innerText ?? '').trim()); const k = v.join('|'); if (k !== prev) { prev = k; log.push([Date.now(), ...v]); } requestAnimationFrame(tick); }; tick();
}, ids);
const num = (s) => Number(String(s).replace(/[^0-9-]/g, '')) || 0;
const getLog = async (p) => (await p.evaluate(() => globalThis.__log.slice())).map(([t, s, x]) => ({ t, score: num(s), tiles: x, moves: num(x) }));
const over = async (p) => (await p.getByTestId('match-duel-waiting-result').count()) + (await p.getByTestId('match-duel-result').count()) > 0;
const pct = (a, q) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.min(s.length - 1, Math.ceil(q * s.length) - 1)] : null; };
const stats = (xs) => ({ n: xs.length, p50: pct(xs, 0.5), p95: pct(xs, 0.95), max: xs.length ? Math.max(...xs) : null });

async function duel(round) {
  const A = await player(`a${round}`, 390), Bp = await player(`b${round}`, 320);
  const isP = (q) => q.url().includes('/progress') && q.method() === 'POST';
  Bp.on('request', (q) => { if (isP(q)) { q.__e = { t: Date.now(), status: null, body: JSON.parse(q.postData() || '{}') }; res.posts.push(q.__e); } });
  Bp.on('response', (r) => { if (isP(r.request()) && r.request().__e) r.request().__e.status = r.status(); });
  for (const p of [A, Bp]) { await p.goto(`${B}/match?subject=physics&chapter=jee-phy-11-laws-of-motion`); await p.getByTestId('match-duel-quick').waitFor({ timeout: 180000 }); await p.waitForTimeout(1500); }
  await A.getByTestId('match-duel-quick').click(); await A.getByTestId('match-duel-waiting').waitFor({ timeout: 30000 });
  await Bp.getByTestId('match-duel-quick').click();
  for (const p of [A, Bp]) { await p.getByTestId('match-duel-board').waitFor({ timeout: 60000 }); await p.waitForFunction(() => !document.querySelector('[data-testid="match-duel-countdown"]'), null, { timeout: 15000 }); }
  const id = new URL(A.url()).searchParams.get('id'); res.duels.push(id);
  await watch(A, ['match-duel-rival-strip-score', 'match-duel-rival-strip-tiles']); await watch(Bp, ['match-hud-score', 'match-hud-moves']);
  await A.waitForTimeout(700);
  // paced: one swipe every 650 ms (each send on the leading edge); burst: __matchAuto(30) (~160 ms apart, trailing edge)
  const swipes = [], t0 = Date.now();
  while (!(await over(Bp)) && Date.now() - t0 < 150000) {
    if (round < LEAD) { swipes.push(Date.now()); await Bp.evaluate(() => globalThis.__matchAuto?.(1)); await Bp.waitForTimeout(650); }
    else { swipes.push(Date.now()); await Bp.evaluate(() => globalThis.__matchAuto?.(30)); await Bp.waitForTimeout(3000); }
  }
  await A.waitForTimeout(1500);
  const la = await getLog(A), lb = await getLog(Bp); res.logs = [...(res.logs ?? []), { round, a: la.slice(0, 400), b: lb.slice(0, 400) }];
  // every strip change on A (score / tiles) -> the first post B sent with that state -> when B's own HUD first showed
  // that post's move count (B's own swipe + animation done). delay = A's strip - B's HUD; raw = A's strip - B's swipe.
  const posts = res.posts.filter((p) => p.t >= t0 - 2000);
  let pk = `${la[0]?.score}|${la[0]?.tiles}`;
  for (const e of la) {
    const k = `${e.score}|${e.tiles}`; if (k === pk || e.tiles === '–' || e.tiles === '') { pk = k; continue; } pk = k;
    const post = posts.find((p) => p.t <= e.t && p.body.score === e.score && String(p.body.tiles_left) === e.tiles); if (!post) continue;
    const hb = lb.find((x) => x.moves >= post.body.moves); if (!hb || hb.t > e.t + 50) continue;
    const sw = swipes.filter((t) => t <= hb.t).at(-1);
    (round < LEAD ? res.lead : res.burst).push({ delay: e.t - hb.t, raw: sw ? e.t - sw : null, sendToStrip: e.t - post.t, score: e.score, tiles: e.tiles, moves: post.body.moves });
  }
  res.errs = [...(res.errs ?? []), ...A.errs, ...Bp.errs];
  for (const p of [A, Bp]) { const t = Date.now(); while (Date.now() - t < 200000 && !(await over(p))) { await p.evaluate(() => globalThis.__matchAuto?.(30)); await p.waitForTimeout(3500); } }
  await A.getByTestId('match-duel-result').waitFor({ timeout: 150000 }).catch(() => null);
  await A.context().close(); await Bp.context().close();
}
for (let r = 0; r < 3; r++) await duel(r);
// B's send rate: max posts in any 1 s window, and 429s
let maxPerS = 0; for (const p of res.posts) maxPerS = Math.max(maxPerS, res.posts.filter((q) => q.t >= p.t && q.t < p.t + 1000).length);
const ts = res.posts.map((p) => p.t).sort((x, y) => x - y), gaps = ts.slice(1).map((t, i) => t - ts[i]).sort((x, y) => x - y);
res.summary = { lead: stats(res.lead.map((x) => x.delay)), leadRaw: stats(res.lead.map((x) => x.raw)), burst: stats(res.burst.map((x) => x.delay)), all: stats([...res.lead, ...res.burst].map((x) => x.delay)),
  posts: res.posts.length, posts429: res.posts.filter((p) => p.status === 429).length, maxPostsIn1s: maxPerS, minGaps: gaps.slice(0, 5), sendToStrip: stats([...res.lead, ...res.burst].map((x) => x.sendToStrip)), errs: (res.errs ?? []).length };
fs.writeFileSync('/app/memory/product/phase96/check_96b_latency.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res.summary)); console.log('DUELS', res.duels.join(','));
await b.close();
