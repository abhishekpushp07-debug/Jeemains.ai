// Phase 107 (REQ-10709): headless UI smoke against any app URL.  node scripts/p107_smoke_ui.mjs https://<app-url>
// Opens Home, a subject, Colleges, Match, Quiz, Rank, a college page; fails on a blank screen or an uncaught error.
import { createRequire } from "module";
const { chromium } = createRequire("/usr/lib/node_modules/")("@playwright/test");
const B = (process.argv[2] || "http://localhost:3000").replace(/\/$/, "");
const routes = ["/home", "/subject/physics", "/colleges", "/match", "/quiz", "/rank", "/owner-speed"];
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] }); const p = await b.newPage({ viewport: { width: 412, height: 915 } });
const errs = []; p.on("pageerror", (e) => errs.push(e.message));
let fails = 0;
for (const r of routes) {
  const t = Date.now();
  try { await p.goto(B + r, { timeout: 60000 }); await p.waitForFunction(() => (document.querySelector("#root")?.innerText || "").trim().length > 10, null, { timeout: 45000 });
    console.log("PASS", r, `${Date.now() - t}ms`); } catch (e) { fails++; console.log("FAIL", r, String(e).slice(0, 120)); }
}
if (errs.length) { fails++; console.log("FAIL uncaught", errs.slice(0, 3)); }
console.log("UI SMOKE", fails ? `${fails} FAILED` : "OK"); await b.close(); process.exit(fails ? 1 : 0);
