// Phase 95 checks on the PRODUCTION web build (expo export -> /root/p95/ex, served on :8095 with SPA fallback). The
// server switch is simulated by intercepting GET /api/match/v1/catalog (the real answer, with features.portal set),
// since the backend flag is still landing. Modes: flags | resting | resume | perf. Shots -> phase95/shots/*.webp (q80).
import { createRequire } from 'module';
import http from 'http'; import fs from 'fs'; import path from 'path'; import { execSync } from 'child_process';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const MODE = process.argv[2] || 'flags';
const ROOT = process.env.ROOT || '/root/p95/ex', PORT = 8095, B = `http://127.0.0.1:${PORT}`, OUT = '/app/memory/product/phase95/shots';
fs.mkdirSync(OUT, { recursive: true });
const types = { '.js': 'application/javascript', '.html': 'text/html', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.json': 'application/json', '.webp': 'image/webp' };
const srv = http.createServer((q, r) => { let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(ROOT, 'index.html'); r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(PORT);
const b = await chromium.launch();
const res = {};
const shot = async (p, name, clip) => { const f = `/tmp/${name}.png`; await p.screenshot({ path: f, clip }); execSync(`python3 -c "from PIL import Image; Image.open('${f}').save('${OUT}/${name}.webp', 'WEBP', quality=80)" && rm -f ${f}`); };
/** portal: undefined = the real catalog untouched; {JEE, NEET} = features.portal set; 'down' = the API refuses; 'empty' = no sets */
async function ctxOf({ exam = 'JEE', portal, look = 'light' } = {}) {
  const c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, colorScheme: look });
  await c.addInitScript(([exam, look]) => { localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('witcards.look', JSON.stringify(look)); localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.coach.decor.v2', 'true'); }, [exam, look]);
  await route(c, portal);
  return c;
}
// the catalog is served from the local backend's real answer (no remote round trip, so on/off are timed alike)
const CAT = await (await fetch('http://localhost:8001/api/match/v1/catalog')).json();
async function route(c, portal) {
  await c.unroute('**/api/match/v1/catalog').catch(() => {});
  await c.route('**/api/match/v1/catalog', async (rt) => {
    if (portal === 'down') return rt.abort();
    const j = JSON.parse(JSON.stringify(CAT)); delete j.features?.portal;
    if (portal === undefined) return rt.fulfill({ status: 200, contentType: 'application/json', json: j });
    if (portal === 'empty') { j.exams = j.exams.map((e) => ({ ...e, set_count: 0, subjects: e.subjects.map((s) => ({ ...s, set_count: 0, chapters: [] })) })); j.features = { ...j.features, portal: { JEE: true, NEET: false } }; }
    else {
      const { mathsZero, ...flags } = portal; j.features = { ...j.features, portal: flags };
      if (mathsZero) j.exams = j.exams.map((e) => e.exam !== 'JEE' ? e : { ...e, subjects: e.subjects.map((x) => x.subject === 'Mathematics' ? { ...x, set_count: 0, chapters: [] } : x) }); // Maths before its content landed
    }
    return rt.fulfill({ status: 200, contentType: 'application/json', json: j });
  });
}
const ids = (p, re) => p.evaluate((re) => [...document.querySelectorAll('[data-testid]')].map((e) => e.dataset.testid).filter((t) => new RegExp(re).test(t)), re);
const home = async (p) => { await p.goto(`${B}/home`); await p.getByTestId('home-stories-row').waitFor({ timeout: 60000 }); await p.waitForTimeout(2500); };

if (MODE === 'flags') {
  { const c = await ctxOf({ portal: { JEE: true, NEET: false, mathsZero: process.env.MATHS !== 'live' } }), p = await c.newPage(); await home(p);
    res.jeeOn = { portals: await ids(p, '^match-portal-[a-z]+-(on|soon|resting)$'), badges: await p.evaluate(() => [...document.querySelectorAll('[data-testid$="-badge"]')].map((e) => e.textContent)), storyRings: await ids(p, '^story-ring-(?!dream)'), dream: (await ids(p, '^story-ring-dream$')).length };
    await shot(p, 'home_JEE_portals_on');
    const box = await p.getByTestId('match-portal-maths').boundingBox(); await shot(p, 'maths_coming_soon', { x: box.x - 30, y: box.y - 12, width: box.width + 60, height: box.height + 24 });
    await p.getByTestId('match-portal-maths').click(); await p.waitForTimeout(600); res.jeeOn.mathsTapPath = new URL(p.url()).pathname;
    await p.getByTestId('match-portal-physics').click(); await p.getByTestId('match-setup').waitFor({ timeout: 30000 }); await p.waitForTimeout(1500);
    res.jeeOn.physicsTap = { url: p.url().replace(B, ''), chips: await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-subject-"]')].filter((e) => e.getAttribute('aria-selected') === 'true' || e.getAttribute('aria-checked') === 'true').map((e) => e.dataset.testid)) };
    await p.goto(`${B}/match?subject=chemistry&chapter=jee-chem-11-redox-reactions`); await p.getByTestId('match-count').waitFor({ timeout: 30000 }); await p.waitForTimeout(2500);
    res.jeeOn.deepLink = { path: new URL(p.url()).pathname, count: await p.getByTestId('match-count').textContent() };
    await c.close(); }
  { const c = await ctxOf({}), p = await c.newPage(); await home(p); // the real catalog: no features.portal yet = off
    res.jeeOff = { portals: await ids(p, '^match-portal-'), storyRings: await ids(p, '^story-ring-[a-z0-9-]+$') };
    await shot(p, 'home_JEE_flag_off');
    for (const u of ['/match', '/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=5', '/match?subject=chemistry&chapter=jee-chem-11-redox-reactions', '/match-lab']) { await p.goto(B + u); await p.waitForTimeout(5000); res.jeeOff[u] = { path: new URL(p.url()).pathname, setup: await p.getByTestId('match-setup').count(), board: await p.getByTestId('match-board').count() }; }
    await c.close(); }
  { const c = await ctxOf({ exam: 'NEET', portal: { JEE: true, NEET: false } }), p = await c.newPage(); await home(p);
    res.neetOn = { portals: await ids(p, '^match-portal-'), storyRings: await ids(p, '^story-ring-[a-z0-9-]+$') };
    await shot(p, 'home_NEET_unchanged'); await c.close(); }
}
if (MODE === 'resting') {
  const c = await ctxOf({ portal: { JEE: true, NEET: false } }), p = await c.newPage(); await home(p); // the switch on -> cached
  await route(c, 'down'); await home(p);
  res.down = { portals: await ids(p, '^match-portal-[a-z]+-(on|soon|resting)$'), crashed: !(await p.getByTestId('home-screen').count()) };
  await shot(p, 'home_JEE_resting');
  await p.getByTestId('match-portal-physics').click(); await p.waitForTimeout(3000); res.down.tap = { path: new URL(p.url()).pathname, banner: await p.getByTestId('match-resting').textContent().catch(() => null) };
  await route(c, 'empty'); await home(p);
  res.empty = { portals: await ids(p, '^match-portal-[a-z]+-(on|soon|resting)$') }; await p.getByTestId('match-portal-physics').click(); await p.waitForTimeout(800);
  res.empty.tapPath = new URL(p.url()).pathname; res.empty.note = await p.getByText('Match is resting — try again soon').count();
  await c.close();
}
if (MODE === 'resume') {
  const c = await ctxOf({ portal: { JEE: true, NEET: false } }), p = await c.newPage();
  await p.goto(`${B}/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=1`); await p.getByTestId('match-board').waitFor({ timeout: 60000 }); await p.waitForTimeout(1500);
  const swipe = async (dir) => { const box = await p.getByTestId('match-board').boundingBox(); const cx = box.x + box.width / 2, cy = box.y + box.height / 2, d = 90; const [dx, dy] = { up: [0, -d], down: [0, d], left: [-d, 0], right: [d, 0] }[dir]; await p.mouse.move(cx, cy); await p.mouse.down(); for (let i = 1; i <= 4; i++) await p.mouse.move(cx + (dx * i) / 4, cy + (dy * i) / 4); await p.mouse.up(); };
  const hud = () => p.evaluate(() => Object.fromEntries(['match-hud-time', 'match-hud-moves', 'match-hud-lives', 'match-tiles-left'].map((t) => [t, document.querySelector(`[data-testid="${t}"]`)?.getAttribute('aria-label') ?? document.querySelector(`[data-testid="${t}"]`)?.textContent])));
  const tiles = () => p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].filter((e) => /^match-tile-\d-\d$/.test(e.dataset.testid)).map((e) => e.dataset.testid).sort().join(','));
  for (const d of ['left', 'up', 'right', 'down', 'left', 'up']) { await swipe(d); await p.waitForTimeout(450); }
  res.before = { ...(await hud()), board: await tiles() };
  await p.reload(); await p.waitForTimeout(500); await p.goto(`${B}/match`); await p.getByTestId('match-resume-prompt').waitFor({ timeout: 30000 }); await p.waitForTimeout(600);
  res.prompt = { title: await p.getByTestId('match-resume-title').textContent(), line: await p.getByTestId('match-resume-line').textContent() };
  await shot(p, 'resume_prompt');
  await p.getByTestId('match-resume-yes').click(); await p.getByTestId('match-board').waitFor({ timeout: 30000 }); await p.waitForTimeout(1200);
  res.after = { ...(await hud()), board: await tiles() }; res.sameBoard = res.after.board === res.before.board;
  for (let i = 0; i < 160 && !(await p.getByTestId('match-results').count()); i++) { await swipe(['left', 'up', 'right', 'down'][(i * 7 + (i >> 2)) % 4]); await p.waitForTimeout(260); }
  await p.getByTestId('match-results').waitFor({ timeout: 120000 }); await p.waitForTimeout(1500);
  res.results = (await p.getByTestId('match-results').innerText()).split('\n').filter((l) => /verified|CLEARED|OUT OF|ROUND|Built from/i.test(l));
  res.cleared = await p.evaluate(() => [localStorage.getItem('match.resume.head.v1'), localStorage.getItem('match.resume.log.v1')]);
  // expiry: a saved round from 25 h ago can only be abandoned
  await p.goto(`${B}/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=1`); await p.getByTestId('match-board').waitFor({ timeout: 60000 }); await swipe('left'); await p.waitForTimeout(600);
  await p.evaluate(() => { const k = 'match.resume.head.v1'; let v = localStorage.getItem(k); let o = JSON.parse(v); const s = typeof o === 'string'; if (s) o = JSON.parse(o); o.startedAt -= 25 * 3600 * 1000; const out = JSON.stringify(o); localStorage.setItem(k, s ? JSON.stringify(out) : out); });
  await p.goto(`${B}/match`); await p.getByTestId('match-resume-prompt').waitFor({ timeout: 30000 });
  res.expired = { title: await p.getByTestId('match-resume-title').textContent(), resumeBtn: await p.getByTestId('match-resume-yes').count(), abandon: await p.getByTestId('match-resume-abandon').count() };
  await p.getByTestId('match-resume-abandon').click(); await p.waitForTimeout(500); res.expired.afterAbandon = await p.getByTestId('match-resume-prompt').count();
  await c.close();
}
if (MODE === 'badge') { // level badges + REQ-9509 prefetch after Home idle + JRN-9509 offline practice from the prefetched pack
  const c = await ctxOf({ portal: { JEE: true, NEET: false } });
  await c.addInitScript(() => { const now = Date.now(); localStorage.setItem('match.levels.v1', JSON.stringify(JSON.stringify({ 'jee-phy-11-laws-of-motion': { level: 7, at: now }, 'jee-phy-11-work-energy-and-power': { level: 4, at: now - 1000 }, 'jee-chem-11-redox-reactions': { level: 12, at: now - 2000 } }))); });
  const p = await c.newPage(); const packs = []; p.on('request', (q) => { if (/\/api\/match\/v1\/packs\//.test(q.url())) packs.push(q.url().split('/packs/')[1]); });
  await home(p); await p.waitForTimeout(6000);
  res.badges = await p.evaluate(() => [...document.querySelectorAll('[data-testid$="-badge"]')].map((e) => `${e.dataset.testid}: ${e.textContent}`));
  res.prefetched = [...new Set(packs)];
  await c.route(/\/api\//, (rt) => rt.abort()); await p.waitForTimeout(500); // the server becomes unreachable (static files stay: on a phone they're in the app)
  res.offlinePortals = await ids(p, '^match-portal-[a-z]+-(on|soon|resting)$');
  await p.getByTestId('match-portal-physics').click(); await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').waitFor({ timeout: 30000 }).catch(() => {});
  await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').click().catch(() => {}); await p.waitForTimeout(400);
  res.setupText = (await p.locator('body').innerText().catch(() => '')).slice(0, 400); res.setupUrl = p.url().replace(B, '');
  await p.getByTestId('match-play').click().catch((e) => { res.playErr = String(e).slice(0, 120); }); await p.getByTestId('match-board').waitFor({ timeout: 30000 }).catch(() => {}); await p.waitForTimeout(1500);
  res.offlineRound = { board: await p.getByTestId('match-board').count(), practice: await p.getByText('Practice · not scored').count() };
  await c.close();
}
if (MODE === 'regress') { // REQ-9515 / Q-9501: the existing features, flag off and on (production build)
  res.regress = {};
  for (const [tag, exam, portal] of [['JEE_off', 'JEE', undefined], ['JEE_on', 'JEE', { JEE: true, NEET: false }], ['NEET_on', 'NEET', { JEE: true, NEET: false }]]) {
    const c = await ctxOf({ exam, portal }), p = await c.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 140)));
    const r = {};
    const page = async (u, sel) => { await p.goto(B + u); const ok = await p.locator(sel).first().waitFor({ timeout: 30000 }).then(() => true).catch(() => false); await p.waitForTimeout(800); const t = await p.locator('body').innerText().catch(() => ''); return ok && !/Unmatched Route|Something went wrong/i.test(t) ? 'ok' : `FAIL (${new URL(p.url()).pathname})`; };
    await home(p);
    r.home = { rankCards: (await ids(p, '^rank-card-(cutoff|world|target)$')).length, explore: await p.getByTestId('home-explore-label').count(), dream: await p.getByTestId('story-ring-dream').count(), portals: (await ids(p, '^match-portal-[a-z]+$')).length, storyRings: (await ids(p, '^story-ring-(jee|neet)-[a-z]+-1[12]$')).length };
    const ring = (await ids(p, '^story-ring-(jee|neet)-[a-z]+-1[12]$'))[0];
    if (ring) { await p.getByTestId(ring).click(); await p.waitForTimeout(3000); r.storyRingTap = new URL(p.url()).pathname; } else r.storyRingTap = 'n/a (JEE rings are portals while the switch is on)';
    await home(p); await p.getByTestId('rank-card-cutoff').click(); await p.waitForTimeout(2500); r.rankCardTap = new URL(p.url()).pathname;
    r.rank = await page('/rank', '[data-testid="rank-screen"]');
    r.important = await page('/cards/important', '[data-testid="cards-page"], [data-testid="important-empty"], [data-testid="cards-loading"]');
    r.rapidFire = await page('/quiz', '[data-testid="arena-screen"]');
    r.rapidDaily = await page('/rapid/daily', 'body');
    r.chapterStories = await page(`/chapter-stories/${exam === 'JEE' ? 'jee-phy-11-laws-of-motion' : 'neet-phy-11-laws-of-motion'}`, 'body');
    r.subject = await page('/subject/physics', 'body');
    r.colleges = await page('/colleges', 'body');
    r.pageErrors = errs;
    res.regress[tag] = r; await c.close();
  }
}
if (MODE === 'perf') { // Home time-to-interactive (second open): navigation start -> the ring row's first ring (story ring, or a live portal) is on screen
  res.perf = { on: [], off: [] };
  for (let i = 0; i < Number(process.env.RUNS || 7); i++) for (const k of ['off', 'on']) {
    const c = await ctxOf(k === 'on' ? { portal: { JEE: true, NEET: false } } : {}), p = await c.newPage();
    if (process.env.WARM !== '0') await home(p); // a returning student: the app (and its cached catalog answer) has been opened once before
    await p.goto(`${B}/home`, { waitUntil: 'commit' });
    const sel = k === 'on' ? '[data-testid="match-portal-physics-on"]' : '[data-testid="story-ring-jee-phy-11"], [data-testid^="story-ring-"]:not([data-testid="story-ring-dream"])';
    await p.locator(sel).first().waitFor({ timeout: 60000 });
    res.perf[k].push(Math.round(await p.evaluate(() => performance.now())));
    await c.close();
  }
  const med = (v) => [...v].sort((a, b) => a - b)[v.length >> 1];
  res.perf.medianOff = med(res.perf.off); res.perf.medianOn = med(res.perf.on); res.perf.delta = res.perf.medianOn - res.perf.medianOff;
}
fs.writeFileSync(`/app/memory/product/phase95/check_${MODE}${process.env.WARM === '0' ? '_cold' : ''}.json`, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
await b.close(); srv.close();
