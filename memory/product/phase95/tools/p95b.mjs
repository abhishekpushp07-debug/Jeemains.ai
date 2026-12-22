// Phase 95 part 2: the Phase 95 journeys on the DEV web build (Metro :3000, __DEV__ + EXPO_PUBLIC_DEV_ROUTES=1) against
// the REAL backend (EXPO_PUBLIC_BACKEND_URL; no interception of the catalog). The server flag stays OFF: the portal is
// flipped with the dev-only local override (localStorage match.portal.dev = true). Rounds are finished with the dev
// seam window.__matchAuto (random swipes through the normal entry path). Modes: rounds | resume | offline | regress.
// One browser profile is shared across modes (storageState /tmp/p95b_state.json) so the guest's history accumulates.
import { createRequire } from 'module';
import fs from 'fs'; import { execSync } from 'child_process';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const MODE = process.argv[2] || 'rounds';
const B = process.env.BASE || 'http://localhost:3000', OUT = '/app/memory/product/phase95/shots', STATE = '/tmp/p95b_state.json';
const JSON_OUT = `/app/memory/product/phase95/check_p2_${MODE}.json`;
const b = await chromium.launch();
const res = { mode: MODE, base: B, journeys: {} };
const J = async (id, f) => { const t0 = Date.now(); try { res.journeys[id] = { ...(await f()), ms: Date.now() - t0 }; } catch (e) { res.journeys[id] = { error: String(e).slice(0, 300), ms: Date.now() - t0 }; } console.log(id, JSON.stringify(res.journeys[id]).slice(0, 300)); };
const shot = async (p, name) => { const f = `/tmp/${name}.png`; await p.screenshot({ path: f }); execSync(`python3 -c "from PIL import Image; Image.open('${f}').convert('RGB').save('${OUT}/${name}.webp','WEBP',quality=80)" && rm -f ${f}`); };
const ids = (p, re) => p.evaluate((re) => [...document.querySelectorAll('[data-testid]')].map((e) => e.dataset.testid).filter((t) => new RegExp(re).test(t)), re);
const txt = async (p, id) => (await p.getByTestId(id).first().innerText().catch(() => '')).trim();

async function ctxOf({ exam = 'JEE', override = true, fresh = false } = {}) {
  const c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, ...(!fresh && fs.existsSync(STATE) ? { storageState: STATE } : {}) });
  await c.addInitScript(([exam, override]) => {
    localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('witcards.look', JSON.stringify('light'));
    localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.decor.v1', 'true');
    if (override) localStorage.setItem('match.portal.dev', 'true'); else localStorage.removeItem('match.portal.dev');
  }, [exam, override]);
  return c;
}
const events = []; // every POST /events answer seen
const watch = (p) => p.on('response', (r) => {
  if (!r.url().includes('/api/match/v1/events') || r.request().method() !== 'POST') return;
  let body = null; try { body = JSON.parse(r.request().postData() || 'null'); } catch { /* */ }
  const e = { status: r.status(), offline: body?.offline, sid: !!body?.session_id, cleared: body?.cleared, sets: body?.sets_completed?.length };
  events.push(e); r.text().then((t) => { e.body = t.slice(0, 160); }).catch(() => null);
});
const home = async (p) => { await p.goto(`${B}/home`); await p.getByTestId('home-stories-row').waitFor({ timeout: 180000 }); await p.waitForTimeout(3000); };
/** play the board with the dev seam until results (or give up) */
async function finish(p, maxS = 150) {
  await p.getByTestId('match-board').waitFor({ timeout: 90000 });
  const t0 = Date.now();
  while (Date.now() - t0 < maxS * 1000) {
    if (await p.getByTestId('match-results').count()) break;
    await p.evaluate(() => globalThis.__matchAuto?.(40)); await p.waitForTimeout(4000);
  }
  await p.getByTestId('match-results').waitFor({ timeout: 30000 });
  await p.waitForTimeout(2500);
  return { verified: await txt(p, 'match-results-verified'), score: await txt(p, 'match-results-score'), attribution: await txt(p, 'match-results-attribution') };
}
const play = async (p, ch, level = 1) => { await p.goto(`${B}/match/play?chapter_ids=${ch}&level=${level}&names=${encodeURIComponent(JSON.stringify({}))}`); return finish(p); };

if (MODE === 'rounds') {
  const c = await ctxOf({ fresh: true }); const p = await c.newPage(); watch(p);
  await J('JRN-9501', async () => {
    await home(p);
    const portals = await ids(p, '^match-portal-[a-z]+-(on|soon|resting)$'), badges = [];
    for (const s of ['physics', 'chemistry', 'maths']) badges.push(await txt(p, `match-portal-${s}-badge`));
    return { portals, badges, dream: (await ids(p, '^story-ring-dream$')).length, jeeStoryRings: (await ids(p, '^story-ring-jee-[a-z]+-1[12]$')).length };
  });
  await J('JRN-9506-empty', async () => {
    await p.goto(`${B}/match?subject=physics`); await p.getByTestId('match-history').waitFor({ timeout: 90000 }); await p.waitForTimeout(3500);
    return { empty: await txt(p, 'match-history-empty') };
  });
  const cards = [];
  p.on('response', async (r) => { if (/\/api\/match\/v1\/cards\?/.test(r.url())) cards.push({ url: r.url().split('?')[1].slice(0, 120), status: r.status(), json: await r.json().catch(() => null) }); });
  await J('JRN-9502', async () => {
    await home(p);
    await p.getByTestId('match-portal-physics').click(); await p.getByTestId('match-setup').waitFor({ timeout: 90000 });
    await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').waitFor({ timeout: 90000 });
    const url = new URL(p.url()); const subjectOn = await p.getByTestId('match-subject-physics-check').count();
    await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').click(); await p.waitForTimeout(500);
    const count = await txt(p, 'match-count');
    await p.getByTestId('match-play').click();
    const r = await finish(p);
    return { path: url.pathname + url.search, subjectOn, count, ...r };
  });
  await J('JRN-9507', async () => {
    await p.waitForTimeout(3000);
    const open = await ids(p, '^match-open-card-\\d+$'), learned = await ids(p, '^match-learned-\\d+$');
    await shot(p, 'results_open_card');
    if (!open.length) return { learned: learned.length, open: 0, cards };
    await p.getByTestId(open[0]).scrollIntoViewIfNeeded(); await shot(p, 'results_open_card');
    const before = p.url();
    await p.getByTestId(open[0]).click();
    let chooser = 0;
    if (await p.getByTestId('match-card-chooser').waitFor({ timeout: 2500 }).then(() => true).catch(() => false)) { chooser = 1; await p.getByTestId('match-card-choice-0').click(); }
    await p.waitForURL(/chapter-stories/, { timeout: 30000 }); await p.getByTestId('chapter-story-viewer').waitFor({ timeout: 60000 }); await p.waitForTimeout(2500);
    const viewerUrl = new URL(p.url()); const body = (await p.locator('body').innerText()).slice(0, 2000);
    const resolved = cards.flatMap((x) => x.json?.cards ?? []);
    const hit = resolved.find((x) => x.card_id === viewerUrl.searchParams.get('card'));
    await shot(p, 'chapter_stories_from_match');
    await p.getByTestId('chapter-story-close').click().catch(async () => { await p.goBack(); });
    await p.waitForURL(/match\/play/, { timeout: 30000 }); await p.getByTestId('match-results').waitFor({ state: 'visible', timeout: 30000 }); await p.waitForTimeout(800);
    return { learned: learned.length, open: open.length, chooser, cardCalls: cards.length, cardCallUrls: cards.map((x) => x.url), viewer: viewerUrl.pathname + viewerUrl.search, titleShown: !!hit && body.includes(hit.title), title: hit?.title, backTo: new URL(p.url()).pathname, resultsBack: await p.getByTestId('match-results').isVisible(), viewerGone: !(await p.getByTestId('chapter-story-viewer').count()), beforePath: new URL(before).pathname };
  });
  await J('JRN-9507-peek', async () => {
    const l = await ids(p, '^match-learned-\\d+$'); if (!l.length) return { skipped: 'no learned set' };
    await p.getByTestId(l[0]).click(); await p.getByTestId('match-peek').waitFor({ timeout: 5000 });
    const has = await p.getByTestId('match-peek-open-card').count(); await p.getByTestId('match-peek-close').click();
    return { peekOpenCard: has };
  });
  await J('JRN-9506', async () => {
    const r2 = await play(p, 'jee-phy-11-work-energy-and-power'); const r3 = await play(p, 'jee-phy-11-units-and-measurement');
    await p.goto(`${B}/match?subject=physics&chapter=jee-phy-11-laws-of-motion`); await p.getByTestId('match-chapter-jee-phy-11-work-energy-and-power').waitFor({ timeout: 90000 });
    await p.getByTestId('match-chapter-jee-phy-11-work-energy-and-power').click();
    await p.getByTestId('match-history-row-0').waitFor({ timeout: 30000 }); await p.waitForTimeout(1500);
    const rows = []; for (const id of await ids(p, '^match-history-row-\\d+$')) rows.push(await p.getByTestId(id).getAttribute('aria-label'));
    const best = []; for (const id of await ids(p, '^match-best-[a-z0-9-]+$')) if (!/-score$/.test(id)) best.push(await p.getByTestId(id).getAttribute('aria-label'));
    await p.getByTestId('match-history').scrollIntoViewIfNeeded(); await shot(p, 'setup_with_history');
    await p.getByTestId('match-history-toggle').click(); await p.waitForTimeout(400); const collapsed = (await ids(p, '^match-history-row-')).length === 0;
    await p.getByTestId('match-history-toggle').click();
    return { r2: r2.verified, r3: r3.verified, rows, best, collapsed };
  });
  await p.waitForTimeout(4000);
  res.events = events;
  await c.storageState({ path: STATE });
}

if (MODE === 'resume') {
  const c = await ctxOf(); const p = await c.newPage(); watch(p);
  const hud = async () => ({ time: await txt(p, 'match-hud-time'), moves: await p.getByTestId('match-hud-moves').getAttribute('aria-label').catch(() => ''), lives: await p.getByTestId('match-hud-lives').getAttribute('aria-label').catch(() => '') });
  await J('JRN-9508', async () => {
    await p.goto(`${B}/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=2`); await p.getByTestId('match-board').waitFor({ timeout: 90000 });
    await p.evaluate(() => globalThis.__matchAuto?.(6)); await p.waitForTimeout(2500);
    const before = await hud();
    await p.reload(); await p.goto(`${B}/match`); await p.getByTestId('match-resume-prompt').waitFor({ timeout: 90000 });
    const line = await txt(p, 'match-resume-line');
    await p.getByTestId('match-resume-yes').click(); await p.getByTestId('match-board').waitFor({ timeout: 60000 }); await p.waitForTimeout(800);
    const after = await hud();
    const r = await finish(p);
    const left = await p.evaluate(() => Object.keys(localStorage).filter((k) => /match\.resume/.test(k)));
    // abandon path
    await p.goto(`${B}/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=2`); await p.getByTestId('match-board').waitFor({ timeout: 90000 });
    await p.evaluate(() => globalThis.__matchAuto?.(4)); await p.waitForTimeout(2000);
    await p.reload(); await p.goto(`${B}/match`); await p.getByTestId('match-resume-prompt').waitFor({ timeout: 90000 });
    await p.getByTestId('match-resume-abandon').click(); await p.waitForTimeout(1500);
    const gone = !(await p.getByTestId('match-resume-prompt').count());
    const left2 = await p.evaluate(() => Object.keys(localStorage).filter((k) => /match\.resume/.test(k)));
    return { before, line, after, ...r, savedAfterFinish: left, abandonHidesPrompt: gone, savedAfterAbandon: left2 };
  });
  await p.waitForTimeout(3000); res.events = events; await c.storageState({ path: STATE });
}

if (MODE === 'offline') {
  const c = await ctxOf(); const p = await c.newPage(); watch(p);
  await J('JRN-9509', async () => {
    await home(p); await p.waitForTimeout(6000); // idle prefetch
    await c.route('**/api/**', (rt) => rt.abort()); // the API is gone (the app's own bundle still loads from Metro)
    await p.getByTestId('match-portal-physics').click(); await p.getByTestId('match-setup').waitFor({ timeout: 60000 });
    await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').waitFor({ timeout: 60000 });
    const banner = await txt(p, 'match-resting');
    await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').click(); await p.getByTestId('match-play').click();
    await p.getByTestId('match-practice-badge').waitFor({ timeout: 60000 });
    const r = await finish(p);
    await p.waitForTimeout(2500);
    const queued = await p.evaluate(() => { const r = localStorage.getItem('match.events.v1'); try { const v = JSON.parse(r); const q = typeof v === 'string' ? JSON.parse(v) : v; return q.map((x) => ({ offline: x.ev.offline, sid: !!x.ev.session_id, chapters: x.ev.chapter_ids })); } catch { return r; } });
    await c.unroute('**/api/**');
    await p.evaluate(() => window.dispatchEvent(new Event('online'))); await p.waitForTimeout(5000);
    const after = await p.evaluate(() => localStorage.getItem('match.events.v1'));
    return { banner, practice: 1, ...r, queuedWhileOffline: queued, queueAfterOnline: after, offlineEventsSent: events.filter((e) => e.offline).map((e) => e.status) };
  });
  await J('JRN-9510', async () => {
    await c.route('**/api/**', (rt) => rt.abort());
    await home(p);
    const portals = await ids(p, '^match-portal-[a-z]+-(on|soon|resting)$');
    await shot(p, 'home_JEE_resting_dev');
    await c.unroute('**/api/**');
    return { portals, crashed: !(await p.getByTestId('home-stories-row').count()) };
  });
  res.events = events; await c.storageState({ path: STATE });
}

if (MODE === 'regress') {
  for (const [name, exam] of [['JEE_on', 'JEE'], ['NEET_on', 'NEET']]) {
    const c = await ctxOf({ exam }); const p = await c.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 200)));
    const r = {};
    await home(p);
    r.home = { rankCards: (await ids(p, '^rank-card-[a-z]+$')).length, dream: (await ids(p, '^story-ring-dream$')).length, portals: (await ids(p, '^match-portal-[a-z]+$')).length, storyRings: (await ids(p, '^story-ring-(jee|neet)-[a-z]+-1[12]$')).length };
    if (exam === 'NEET') { await p.getByTestId('story-ring-neet-physics-11').click(); await p.waitForURL(/stories/, { timeout: 60000 }); r.neetStoryRing = new URL(p.url()).pathname; }
    // JRN-9504: a Chapter Story from the chapter grid
    const ch = exam === 'JEE' ? 'jee-phy-11-laws-of-motion' : 'neet-phy-11-laws-of-motion';
    await p.goto(`${B}/chapter/${ch}`); await p.getByTestId('story-rail').waitFor({ timeout: 90000 }).catch(() => null);
    const rings = await ids(p, '^story-ring-[a-z0-9-]+$');
    if (rings.length) { await p.getByTestId(rings.find((x) => !/-(name|new|seen)$/.test(x))).click(); await p.getByTestId('chapter-story-viewer').waitFor({ timeout: 60000 }).then(() => { r.chapterStory = 'ok'; }).catch(() => { r.chapterStory = 'no viewer'; }); await p.getByTestId('chapter-story-close').click().catch(() => null); await p.waitForTimeout(800); r.storyBack = new URL(p.url()).pathname; }
    else r.chapterStory = 'no rail';
    for (const [k, u, id] of [['rank', '/rank', null], ['important', '/cards/important', null], ['rapidFire', '/quiz', null], ['colleges', '/colleges', null]]) {
      await p.goto(`${B}${u}`); await p.waitForTimeout(6000); const t = (await p.locator('body').innerText()).trim();
      r[k] = t.length > 40 && !/Unmatched Route|Something went wrong/i.test(t) ? 'ok' : `bad: ${t.slice(0, 80)}`; void id;
    }
    await p.goto(`${B}/chapter/${ch}`); await p.waitForTimeout(5000); r.star = (await p.getByTestId('chapter-star').count()) ? 'present' : 'missing';
    r.pageErrors = errs;
    res.journeys[`JRN-9512_${name}`] = r; console.log(name, JSON.stringify(r));
    await c.close();
  }
}

fs.writeFileSync(JSON_OUT, JSON.stringify(res, null, 1));
await b.close();
