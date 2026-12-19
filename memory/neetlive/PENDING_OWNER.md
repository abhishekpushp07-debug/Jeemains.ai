# NeetLive.ai: waiting for the owner (or the platform)

None of these stop work. Safe default in brackets until decided.

## Owner ki ek list (Phase 103b, 14 Dec 2026): sab kuch ek jagah, simple Hinglish mein
Neeche ke purane sections sirf record hain. Kaam isi list se karo. Inmein se koi bhi kaam app ko rokta nahi hai.

| # | Kya karna hai | Kahan / kaise | Jab tak nahi hota |
|---|---|---|---|
| 1 | **Domain: DONE (verified 14 Dec 2026).** neetlive.ai aur www.neetlive.ai dono par /api/health 200 ok, TLS sahi, storage_root_ok true | Kuch karna baaki nahi | nothing pending |
| 2 | Pehla asli NEET paper upload karo | Super Admin › Handbook 01: upload, phir Content check (sab green), phir Live | Library khaali rehti hai |
| 3 | Asli NEET PYQ papers aur unki keys | Section `neet-ug:pyq` mein publish karo, phir "Google pages: NEET UG PYQ" card On karo | PYQ Google pages band rehte hain (404) |
| 4 | Chapter-wise books (82 chapters) aur Student Choice | Content check › Chapter pool: har subject mein kam se kam 45 tayyar questions, phir tile On karo | Tile Off rehti hai |
| 5 | All India NEET Test Series: dates aur papers | "Ab kya karna hai" batata hai 50 mein se kitne din ke paper hain | Koi series scheduled nahi |
| 6 | Score 650 ka asli bank (Bloodline / Wing Fire PDF + DNA Excel) aur series ke naam | NEET_SCORE650_BANK_FORMAT.md ke format mein (180 questions) | Sirf TEST bank aur working names |
| 7 | Tags workbooks aur Engine Pack (Matched / Level aur Tags) | Phase 72 / 75 ke format mein | Matched aur Levels khaali rehte hain |
| 8 | NeetLive guides | Super Admin › Guides mein articles upload karo | Koi guide nahi dikhti |
| 9 | Witcircle connect day | WITCIRCLE_FEED_KEY aur WITCIRCLE_SERVER_URL deploy settings mein daalo, redeploy karo, phir switch On karo. Rank / Rapid Fire contract Witcircle se lo | Feed 503 off deta hai |
| 10 | Wit Card key | WITCARD_FEED_KEY (Witcircle key se alag), redeploy karo, phir Wit Card feed On karo. WITCARD_HANDOVER.md unki team ko bhejo | Wit Card ko 503 off milta hai |
| 11 | Search Console aur IndexNow | DNS TXT se neetlive.ai verify karo, sitemap.xml submit karo, INDEXNOW_KEY set karo | Google khud dhoondhta hai, IndexNow kuch nahi bhejta |
| 12 | Production owner password: **saved 17 Dec 2026 (Secrets › Live); agle redeploy par lagu hoga** | Redeploy ke baad sirf Secrets › Live wale ADMIN_EMAIL + ADMIN_PASSWORD se sign in hoga. Purana owner login band ho jaata hai (Phase 106), account aur data rehte hain | Redeploy tak production purane owner login par hai |
| 13 | Contact email, tagline, SVG logo, Play Store package | Brand settings mein / deploy settings mein | Contact email nahi dikhta, PNG logo, App-first Off |
| 14 | NEET rank / college data (app team se) | Rank, Dream, Mission ke liye | "Thodi der mein try karo" (503) |
| 15 | Platform se poochhna (Emergent Support): `/static/*` ke liye long cache, aur asli 301 / 404 | Support ticket | Abhi bhi sab theek chalta hai, sirf thoda dheema hai |
| 16 | 10M students tak scale karna (CDN, MongoDB cluster, Redis, workers) | CAPACITY_10M.md › F7, INFRA_PLAN.md §3 | Is pod par ≈ 2,000 full-flow students tak napa gaya hai |
| 17 | Pillow 12 → 13 upgrade | Iske liye alag tested pocket chahiye (DEPENDENCY_AUDIT_P103.md) | Pillow 12 hi chalta rehta hai |
| 18 | **Redeploy (18 Dec ke baad ka kaam):** owner sync ka asli fix (Phase 107 P0) + App connection | Save → Redeploy, phir agent se prod_check104 chalwao | Production par owner sync nahi chal raha: purana password hi chalta hai |
| 19 | **Witcircle app ki LIVE key** | Redeploy ke baad https://neetlive.ai › Super Admin › App connection › "Naya app key banao", key app team ko alag se bhejo (APP_GO_LIVE_P107.md) | App ka server neetlive.ai se baat nahi kar sakta |
| 20 | WEBSITE_CEO_TOKEN (optional, kam se kam 24 akshar) | Deploy settings › Secrets › Live, phir redeploy | /api/ceo/signups 503 deta hai |
| 21 | **Witcircle Rank API (Phase 109: koi key nahi):** sirf `WITCIRCLE_APP_API`: live slot `https://jeelive-mobile.emergent.host`, test slot app team ka testing address (kabhi students ke liye nahi) | Secrets mein daalo, phir Super Admin › Witcircle › Rank switch On, phir redeploy (APP_GO_LIVE_P107.md) | Rank page pehle jaisa: koi naya card nahi, 0 requests |
| 22 | **App team ko files bhejo (Phase 109):** Super Admin › App connection › "App team ke liye files" (contract, merged handover with 6 khule sawaal, 2 chapter files) | 4 files download karke app team ko bhejo; key alag se | Experimental Skills ab app team ki table se; baaki 6 sawaal khule |
| 23 | **Package folder git se bahar:** DONE (Phase 108 close-out): `.gitignore` mein `memory/neetlive/incoming/`; files disk par hain | - | - |
| 24 | **NEET Rapid Fire / Quiz button (Phase 112b): sirf Redeploy karo.** NEET arena ka address (`https://jeelive-mobile.emergent.host/api/arena?exam=neet`) ab NeetLive site config mein built-in hai. App team ne arena publish kar diya hai (title "NEET Rapid Fire", PCB). Koi Secret nahi chahiye; `REACT_APP_RAPID_FIRE_ARENA_URL` sirf tab, jab address badalna ho (woh built-in ko override karta hai). Website khud `&class=11/12/dropper` jodti hai (na ho to 12). `REACT_APP_PLAY_STORE_URL` baad mein, jab Play Store listing NEET / Witcircle dikhaye | Tab tak Android par bhi browser arena khulta hai; App Store button kabhi nahi | Preview par Quiz button dikh raha hai; production par redeploy ke baad |
| 25 | **Rank production mein On (redeploy ke baad):** preview par Rank On hai (live host, 19 Dec check: tables, AIR, college tools chalte hain) | Redeploy ke baad production Super Admin › Witcircle › Rank switch On karo (Phase 111 ka one-time apply bhi yeh kar dega) | Rank page pehle jaisa |
| 26 | **Launch switches (Phase 111):** redeploy → the switches apply by themselves (one time, audited); AI sirf aapke button dabane par chalta hai | Sirf redeploy. Phir Super Admin home › Switches dekho; koi switch band karna ho to wahi link | Pehle jaise sab Off |
| 27 | **NEET Rapid Fire sign-in (Phase 113): student apne NeetLive naam se khele.** (1) Super Admin › App connection › **Rapid Fire key banao** (sirf ek baar dikhti hai, Copy karo); (2) woh key app ke Rapid Fire card mein paste karo; (3) app team ko bolo "keys ready"; (4) **Redeploy**. Production ke liye key production ke Super Admin mein banao (preview ki key sirf preview ke liye) | Tab tak Rapid Fire sab ko guest ki tarah kholta hai (koi error nahi); key do tak chal sakti hai: nayi banao, app mein lagao, purani retire karo | Key nahi bani: connect → guest=1, exchange / check → 503 |
| 28 | **Storage: Supabase pehle, Emergent safety net (Phase 114).** Secrets mein SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY (ya SUPABASE_SECRET_KEY) aur SUPABASE_BUCKET: Live mein `neetlive`, Test mein `neetlive-test`. Phir **Redeploy, jab owner kahe** | Koi setting na ho ya Supabase fail ho to nayi files Emergent mein jaati hain; site kabhi band nahi hoti | Storage card par bucket aur ginti (Supabase / Emergent / Supabase fail) dikhti hai |

## Purana record (history, isse pehle ke phases)

## Owner decides
| # | Item | Why it's needed | Safe default now |
|---|---|---|---|
| P1 | Domain + DNS (neetlive.ai) | FRONTEND_URL, CORS_ORIGINS, share links, sitemap, Search Console | preview URL |
| P2 | Play Store package name + listing | App-first, Rapid Fire links, app connection | App-first Off |
| P3 | All India NEET Test Series dates | G6 series schedule | none scheduled |
| P4 | Tagline under the logo | G2 brand | none |
| P5 | SVG logo | G2 brand (PNG uploads exist) | PNG logo |
| P6 | Score 650 series names | G7 | working names |
| P7 | Own Supabase / Upstash / CDN / scaled MongoDB accounts | G11 storage + cache + scale | Emergent storage, MongoDB-fallback cache, no CDN (measured Phase 1) |
| P8 | **ADMIN_EMAIL / ADMIN_PASSWORD saved 17 Dec 2026; takes effect at the next redeploy (Phase 106 owner sync).** Live-slot secret values re-entered for NeetLive (JWT_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD, WEBHOOK_CRON_SECRET, FRONTEND_URL; live slots still hold the copied values) | production must not run on JeeLive's values | no deploy until done |
| P9 | Contact email | footer, privacy, support | none shown |
| P10 | NEET rank / college data (from the app team) | G9 Rank, Dream, Mission | blank app address → 503 "try again" (measured Phase 1) |
| P11 | The owner's NEET content files | G4 upload | empty Library |

## Platform items (orchestrator asks Emergent support)
| # | Item | Found | Status |
|---|---|---|---|
| X1 | Webhook crons post to `https://neet-live-ai--0nm0jzod.preview.emergentagent.com/api/cron/{maintenance,indexnow}` | RESOLVED 9 Dec (Phase 2, measured): that host is this project's own alias. Scheduled runs at 08:30 / 08:45 / 09:00 / 09:15 / 09:30 UTC (`tejas-maintenance-…`) and 09:07 (indexnow) land in this project's `tejas_cron_receipts`, accepted with the rotated secret that exists only in this pod's .env; webhook-cron.log http=502 → 200. The early 502s were from before 08:25, while this backend was down on the missing fitz module | closed, no JeeLive cord |

## Needs content
Full list (37 suites, content kind → NeetLive phase): memory/neetlive/NEEDS_CONTENT.md (Phase 3). Each comes back when the owner uploads NEET content of that kind (P11) or Phase 4 gives it a synthetic fixture.

## Parked for later phases (recorded, not changed in Phase 1)
- Phase 5 (G1): rotate JWT_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD (preview values copied from JeeLive); code addresses `tribeapp.pro` (backend `tejas/jl_track.py:9` COLLECTOR, off while JLIVE_TRACKING_SECRET_KEY is empty), `jeelive.ai`, `jeelive-mobile.emergent.host`.
- Phase 6: `frontend/public/robots.txt` lines 3-4 (`Sitemap: https://jeelive.ai/...`), IndexNow key file `frontend/public/a32d1aaef965f4a45233cd0c11928cf1.txt`, `frontend/public/downloads/**` (JeeLive app-team packs, 40+ files with jeelive words/links; static, fire no request), JLive Command SDK back only from config with NeetLive's own key.
- Phase 6 / 11 (index.html, recorded not changed): `<meta name="google-site-verification" content="7tcj…">` (JeeLive's Search Console tag, line 6), icons `brand/jeelive-crimson-icon.png` (lines 11-12), description "JEELIVE.AI: 100% free student practice for JEE Main, BITSAT and COMEDK…" (line 13), `<title>JEELIVE.AI — 100% Free Exam Practice</title>` (line 27).
- Every screen still says Jeelive.ai / JEE (G2 brand, G3 exam) — expected at G0.

## Phase 4 (no question to the owner; recorded)
- Platform note: Playwright browsers live in /pw-browsers (outside /app,/root) and can vanish on pod restart; reinstall with `PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 -m playwright install webkit chromium` before walks.
- Lead C4 (iPad option tap in ios_journeys walk): root cause not yet proven → player phase re-walk on NEET screens. /rank back/Home-link walk checks = stale walk (harness).
- 161 JeeLive one-off walks have no runner; they come back only when a NEET phase rewrites that screen's walk.

## Phase 5 — live-slot names the owner must enter for NeetLive (names only, never values; platform secret screen)
- Required at live (server refuses to start without them): `JWT_SECRET` (new random, never JeeLive's), `ADMIN_EMAIL`, `ADMIN_PASSWORD` (owner's NeetLive staff login, 20+ mixed characters), `WEBHOOK_CRON_SECRET` (new random), `FRONTEND_URL` (owner's NeetLive domain, OWNER DECIDES the domain).
- Platform-set at live: `MONGO_URL`, `DB_NAME`, `REACT_APP_BACKEND_URL`, `CORS_ORIGINS` (NeetLive domain + preview), `EMERGENT_LLM_KEY`, `INTEGRATION_PROXY_URL`.
- Optional (empty = feature off, "not available"): `JEELIVE_APP_API` + `APP_SERVER_KEY` (NeetLive app server), `JEELIVE_SITE_URL`, `JEELIVE_SHARE_LINK_BASE`, `RAPID_FIRE_RETURN_URLS`, `SUPABASE_URL` / `SUPABASE_SECRET_KEY` / `SUPABASE_BUCKET`, `UPSTASH_REDIS_REST_URL` / `UPSTASH_REDIS_REST_TOKEN`, `MEDIA_CDN_URL`, `JLIVE_TRACKING_SECRET_KEY`, `CEO_DASHBOARD_KEY`, `WEBSITE_CEO_TOKEN`, `CEO_EXCLUDE_PHONES`.
- Any live value copied from JeeLive must be replaced, not kept (same list).
- Note: scheduled cron runs in /var/log/webhook-cron.log now answer 200 (12:07); the Phase 1 wrong-host item stays open until the platform confirms the host.

## Phase 6 (recorded, no question)
- New live-slot names (empty = off): `JLIVE_COLLECTOR_URL`, `INDEXNOW_SITE_URL` (NeetLive's domain, with Phase 9's own IndexNow key), frontend build `REACT_APP_PLAY_STORE_URL`, `REACT_APP_RAPID_FIRE_ARENA_URL` (NeetLive's app / arena, if any).
- ~~Rapid Fire marks visible but inert~~ CLOSED (root ruling, Phase 7 decision 1): every QUIZ / Rapid Fire entry is hidden while Rapid Fire is Off or its address is empty (Phase 7).
- NeetLive Google Search Console verification tag: owner provides at launch (JeeLive's removed).
- /downloads/* answers 404 on the preview dev server; on the production host the SPA shell may answer instead (packet files are gone either way) — re-check after the first NeetLive deploy.
- Old secrets folder /root/p2/old_secrets: delete in Phase 10's record pocket (root ruling).
- Phase 6 fix: the 'Get it on Google Play' badge (landing, footer, SEO pages) is hidden while REACT_APP_PLAY_STORE_URL is empty; NeetLive's own Android package + assetlinks.json come with a NeetLive app (if any).

## Phase 7 (recorded, no question)
- IndexNow key file `frontend/public/a32d1aaef965f4a45233cd0c11928cf1.txt` (JeeLive's key-verification file) still served, by root ruling (Phase 9 replaces it); IndexNow itself sends nothing while INDEXNOW_SITE_URL is empty.
- Rank / Dream / Mission with the app server Off: Rank tools and Dream show their calm empty state, Mission works without counts; no crash, no blank (preview walk 340/390/1440). A NeetLive app server (if any) is the owner's choice.

## Phase 8 (recorded, no question)
- Live-slot names: `CACHE_PREFIX` (nl), `STORAGE_ROOT` (neetlive); if NeetLive ever uses Supabase: `SUPABASE_BUCKET` is required and must be NeetLive's own.

## Phase 9 (recorded, no question)
- X · Live IndexNow: `INDEXNOW_SITE_URL` = the owner's own NeetLive domain (live slot) and `INDEXNOW_KEY` (live slot, same 32-hex value as preview or a new one with its file). Until both are set live, IndexNow sends nothing.
- The production static host must also answer 404 for JeeLive's old key path (`/a32d1aaef965f4a45233cd0c11928cf1.txt`); the file is no longer in the build, so it can only appear as the app shell. Check after the first deploy.

## Phase 10 · G1 closed — what only the owner can do on the live site (recorded, no question)
- V · Live-slot values (Secrets screen, never in chat): JWT_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD, WEBHOOK_CRON_SECRET (new NeetLive values), CACHE_PREFIX=nl, STORAGE_ROOT=neetlive, INDEXNOW_KEY (the preview value or a new one with its file).
- V · The NeetLive domain: FRONTEND_URL / CORS for live, then INDEXNOW_SITE_URL = that domain.
- After the first deploy: check that /a32d1aaef965f4a45233cd0c11928cf1.txt and /downloads/… answer 404 on the live host (absent from the build, measured Phase 10).
- Old preview secrets: deleted 9 Dec 2026 15:07 UTC; old values cannot be re-tested any more (by design).

## Phase 11 (recorded, no question)
- SVG logo: when the owner's vector arrives, add it to frontend/public/brand/ and change logoLight / logoDark in frontend/src/brand.json (one place).
- Strapline under the logo: none for now.
- Wording: title "NeetLive.ai — Free NEET UG mock tests" and the meta description are the plan's words; the owner may change them (pages.json site + home, public/index.html).
- The logo artwork's wordmark reads 'Neetlive.ai' (small l), while the name in text is 'NeetLive.ai' (decision: app name neetlive.ai). Owner's asset; the vector / SVG version can settle the letter case.

## Phase 11.1 (closed / recorded)
- Closed: strapline = "Crack NEET with Live Power" (owner, 9 Dec); SVG logo = traced from the owner's master picture (his hand-written SVGs did not match it; comparison in docs/neetlive/brand/owner_2026-12-09/final/compare/).
- Phase 84 (app team): convert docs/neetlive/brand/owner_2026-12-09/final/neetlive-mark.svg / neetlive-logo-wide.svg to an Android Vector Drawable (res/drawable/neetlive_logo.xml), not PNG (owner's instruction).

- MOVED → Phase 19 item 2 (root ruling, Dec 2026; done there, see NEETLIVE_GATES Phase 19). Was: (Phase 18, iteration 367) Copy that names a colour no longer matches it: result / analysis "Class mein aap kahan khade ho" says "Laal column mein aap ho" (components/analysis/Overview.js:68, explain.js:17 "Laal column woh hai…") and the Rank legend says "laal patti = closing rank" (components/rank/RankUi.js:196), but those marks are royal blue now. REQ-183 forbids copy changes in Phase 18, so the words wait for the owner (suggestion: "Neela column mein aap ho" / "neeli patti = closing rank"). Colour is not the only signal there (the column is also labelled).

- (Phase 20, G2) Owner look-through: open /super-admin/brand (colour board, logos, 166 before / after pairs, Download PDF) and say yes or name changes. Pending by ruling; does not block G3.
- (Phase 21, not blocking) All India NEET Test Series is seeded hidden with the JEE dates as placeholders (9 Dec, 50 days, 00:01–20:59); owner confirms NEET series dates in Phase 30.
- (Phase 22, not blocking) NEET 2027 paper subtitle is 'The real NEET UG 2027 paper.'; owner may reword it in Master (type settings).
- (Phase 23, not blocking) Score 650 needs NEET Bloodline / Wing Fire releases (180 questions, 45 a subject) to fill its bank; the machine is sized and named for them.
- DECIDED: G4 (root, Phase 26 start) — hold stays ON; lifted with the Super Admin key-correction picker in G4. Was: Phase 25 (not blocking): NTA final keys usually change a few NEET questions (2026: one dropped → +4 to all, one with two keys). Applying such a correction to students who already sat a paper needs studio publish + re-grade, which the Packet-1 safety hold keeps off (503). Owner choice: lift the REGRADE / PUBLICATION hold (and then a Super Admin key-correction picker with NEET wording, plus re-ranking on the corrected version), or keep corrections for papers nobody has sat yet. The engine is already proven behind the hold (tests/scoring_iso25.py).

- (Phase 30, not blocking) All India NEET Test Series dates: LOCAL PLACEHOLDER 1 Feb 2027, 50 days (to 22 Mar 2027), times 12:01 AM / 8:59 PM / 11:59 PM IST. The series stays hidden ("Series coming soon") until the owner sends the real dates and sets it Live in Master › NEET UG › All India Test Series. The dates live in one place (backend/assets/exams/site.json + frontend/src/exam-site.json "series"), so hub, streak and insights agree.

- (Phase 31, not blocking) Final landing words (defaults now: "Crack NEET with Live Power." + "Free NEET UG mock tests.") and the Mission story line (default "NeetLive.ai: 100% free NEET UG prep. Abhishek Pushp ne ise apne kharche par banaya hai.").
- (Phase 31, not blocking) NEET UG marks → rank data and MBBS / BDS college data (NTA / MCC, owner-approved) for the Rank tools; until then Rank shows "jald aa rahe hain".

## Production (P31-PROD, measured 10 Dec 2026 on https://neet-mock-live.emergent.host, read-only, signed out)
- Health 200. Landing shows NeetLive and "Crack NEET with Live Power." at 390 and 1440; no JEE / BITSAT / COMEDK words; 0 requests to tribeapp.pro or any JeeLive host (hosts: the app, assets.emergent.sh, ap.emergent.sh, static.cloudflareinsights.com).
- PLATFORM: the old JeeLive IndexNow key path /a32d1aaef965f4a45233cd0c11928cf1.txt and /downloads/… answer HTTP 200 with the app shell, which shows the app's "Page not found" (the files are gone from the build; the key text is not served). A true HTTP 404 needs the host's static fallback to exclude these paths — platform setting.
- PLATFORM (Phase 32, cause found from the outside): production blocks every path ending in openapi.json before the app (even /api/sets/openapi.json, which the app itself answers with its own enveloped 404 on preview) with a bare 404, while /api/health/ reaches the app (307). In code the owner-only route is unconditional (401 signed out / 403 student / 200 owner, never in the schema). Nothing to change in code; if the owner wants the route on production, it is a platform routing setting.
- /exams → /exams/neet-ug (client side; signed out lands on /login?next=%2Fexams%2Fneet-ug).
- Custom domain neetlive.ai not yet serving (DNS / TLS): it resolves to 3.33.130.190 / 15.197.148.33 and the TLS handshake fails (root check after the Phase 54 republish, Dec 2026). Owner + platform domain link; not code. When it serves: see DECISIONS.md › "Final domain" for the settings that follow it.
- Owner / platform: live secrets (live slots), the own domain, the live IndexNow key + file (INDEXNOW_SITE_URL / INDEXNOW_KEY), production's own Super Admin credentials, and the G2 after-pictures to retake on the real domain.

## Phase 33 (recorded; never blocks)
- PENDING (owner, non-blocking): one real NEET book PDF (any coaching mock book the owner has the rights to) to confirm the print styles the reader was proven on with synthetic TEST books only (NEET_READER_NOTES.md): option style (A)–(D) or (1)–(4), key table shape, "Solution N" headings, Hindi pages, two-column pages. Upload it through Super Admin → Books when ready; nothing waits for it.
- Platform (Phase 39): 6 MB upload parts are proven on the preview's isolated suite; the production proxy's request-size limit for a 6 MB part is not measured yet (read-only production rules) — checked in Phase 39 B with the 100 MB upload.

## Phase 34 (recorded)
- Production (owner check before the next deploy, never in chat): the live slot STORAGE_ROOT must be exactly `neetlive`. From Phase 34, NeetLive storage refuses every request while it differs (so no file can ever land at the shared top level). If the value is something else, the next deploy shows "Storage is closed…" in Super Admin until it is corrected on the Secrets screen.

## Phase 36 (recorded; never blocks)
- PENDING (owner, non-blocking): one real chapter-wise NEET book (any subject, rights held) to confirm the ChapterSplit on a true print. Upload it through Master › NEET UG › Chapter-wise Tests › Upload when ready, then check its split in ChapterSplit. The Chapter-wise switch (that section's Show / Hide) stays Off until the owner turns it On.
- PENDING (owner, non-blocking, after the next deploy): check that production keeps the app's own Cache-Control on /api/media/pack/… (expected `public, max-age=31536000, s-maxage=…, immutable`). The preview proxy rewrites it to no-store (Cloudflare DYNAMIC), so the browser picture cache can only work where the platform passes it through.

## Phase 37 (recorded)
- PENDING (owner, non-blocking): the real NEET UG PYQ papers (2016 onward, one a year) and their official answer keys. Paste or write each into Master › NEET UG › PYQ, import the official key in the Answer key tab and decide every difference shown. Only TEST papers are used until then.

## Phase 38 (recorded)
- PENDING (owner / platform): Emergent object storage cannot delete objects (no delete API). The TEST clean-up found 1262 TEST objects (1261 in the one TEST book's own folder, 1 probe) and recorded them in tejas_storage_left. They can be removed when the platform offers delete, or by moving originals to Supabase (where delete works).
- Phase 39: production capacity (pictures an hour with real storage, memory with two owners uploading) to be re-measured in Phase 91; preview numbers are in CAPACITY_P39.md.

## Phase 63 (recorded; never blocks) — engines that look complete only with the owner's own content
- Chapter-wise: real NEET chapter books (82 chapters) uploaded and split, then the Chapter-wise switch On (it stays Off on the preview). Student Choice draws only from Live chapter-wise questions, so it stays "Student Choice abhi band hai" until then and the owner's Choice switch is On.
- Misfire Mock: needs students' own wrong answers (real attempts) and the owner's Misfire switch On.
- Solution button: only papers with written or picture solutions show one; NEET papers uploaded with an answer key only have none.
- Level aur Tags: the owner's tags workbooks (Phase 72 W) for question tags and card levels.
- Competitions: none until the owner schedules one. Book series: none until the owner publishes a NEET book series. Guides: none until the owner publishes NEET guides (the list and a missing guide are calm today).

## Phase 66 (recorded; root decision 11 Dec) — the real NEET Score 650 bank
- The real NEET Score 650 bank (Bloodline / Wing Fire PDF + DNA Excel) must follow `memory/neetlive/NEET_SCORE650_BANK_FORMAT.md` (180 slots, 4 × 45 MCQ, IDs `BL-01-001`, the Bloodline layout). Super Admin → Score 650 → "PDF aur Dry run" → "Format aur sample" downloads the format PDF, a synthetic TEST bank PDF and its DNA Excel template for the content team. A bank in another shape means the reader is adapted first (a phase of its own).
- The two series tabs keep their machine names; the owner names them when the real bank comes.

## Phase 75 (Matched on NeetLive)
- **The owner's NEET tags workbooks** (Source A "Question Tags" + "Search Evidence", Source B "Cards") and the **Engine Pack** (.zip) for the All India NEET series: same columns as JeeLive's (the code's own lists in `matched_sources.py` / `matched_pack.py`), 50 mocks × 180, ids `AITS-M01-Q001`, P / C / B / Z, single-correct MCQ only. A synthetic TEST set in exactly this shape is made by `backend/tests/neet_matched_maker.py` (it runs in `matched_neet_iso75`, 84/84). Headers that name the exam read "NEET UG" ("19 Repetition in NEET UG PYQs", "20 NEET UG 2027 match potential", "Hit in NEET UG 2027?"). "2025/2026 items out of 475" is JeeLive's PYQ count and waits for the owner's NEET wording.
- **The owner's review of the first paid "100 ka namoona"** before any full Yaad read (Phase 77): nothing reads until the owner presses, and the full run waits for this review.

## Phase 83 (Witcircle feed, NeetLive → Witcircle), waiting for Phase 84 / 86
- **Witcircle's server address** (where its server pulls from, for the allow-list and the handover pack).
- **The new shared key `WITCIRCLE_FEED_KEY`**, entered in the secure secret screen and never a JeeLive key. Until then every feed door answers 503 `{off: true}`. After that the owner turns Super Admin › Witcircle feed On.
- **The Rank / Rapid Fire contract from Witcircle** (Phase 84 inbound, Phase 86 real connection): field names, their rank release rule, and how Rapid Fire comes back.
- **Decision for Phase 84:** may Witcircle receive the keys of ordinary Live papers (mocks / PYQ / chapter-wise / Score 650) to grade on its side? v1 says no: keys go out globally only for released series days, otherwise inside a submitted attempt's result.
- **Owner to confirm (provisional decision, Phase 84):** Witcircle does not get ordinary papers' keys. Its students take tests through NeetLive's student APIs and NeetLive grades them; keys leave only as in feed v1. To be revisited with Witcircle's contract.

## Phase 87 (NEET PYQ pages + NEET Guides)
- **Real NEET PYQ papers and their keys:** only TEST papers exist. Once the owner publishes real papers in section `neet-ug:pyq`, the "Google pages: NEET UG PYQ" card shows their ready count. The owner checks the 10-page sample, then turns "PYQ pages" (and later "Google pages") On, and the next deploy builds the pages.
- **The owner's check of the sample pages** (plan pocket W).
- **Real NeetLive guides:** none of JeeLive's are carried over. The owner uploads articles in Super Admin › Guides.
- **IndexNow on the live site:** needs `INDEXNOW_KEY` (and the domain serving `neetlive.ai`); the preview never sends.

## Phase 89 / 90 (G10 II)
- **Owner: the domain.** Link neetlive.ai in Emergent Deploy → Domain, replace the registrar's parking A records 3.33.130.190 / 15.197.148.33 with the records Emergent shows, then set `FRONTEND_URL=https://neetlive.ai` and redeploy (steps in G10_OWNER_SUMMARY.md).
- **Owner: Search Console.** Verify the `neetlive.ai` domain property by a DNS TXT record and submit `sitemap.xml`. The app's verification slot stays empty.
- **Owner, after the domain serves:** check that https://neetlive.ai/<INDEXNOW_KEY>.txt shows the key (the build writes it while the key is set). Until then IndexNow sends nothing, by design.
- **Owner:** check the 10 sample pages once the real papers are published (pending allowed).
- **Platform (optional):**
  - True HTTP 301 for the old JEE addresses, and HTTP 404 (with `404.html`) for unknown addresses, at the static host. Today the redirect files move visitors and the 404 shell is noindex.
  - Cache headers for static pages: the host sends `no-cache, no-store` on every static reply. A cache rule for the hashed `/static/*` files would help speed.

## Phase 91 / 92 (G11 I), CTO decisions 12 Dec 2026
- **Static no-store: PLATFORM-PENDING.**
  - Needs an Emergent platform rule: long-cache the hashed `/static/*` files (`Cache-Control: public, max-age=31536000, immutable`).
  - Owner to raise with Emergent Support. We do not work around the host.
  - The hashed file names stay as they are, ready for it.
  - Public API replies already send `Cache-Control: public`; the edge rewrite is the same request.
- **Third-party scripts: decided (DECISIONS.md, Phase 92).**
  - The Emergent platform script is kept.
  - PostHog is kept but loads after first paint, and never on question / answer screens.
- **Infrastructure accounts (CDN, MongoDB cluster, Redis, workers): PARKED for Phase 96, owner-pending.** Not asked again before then.

## How to switch on Student Choice (owner, plain words)
- **Why it isn't open yet:** it is Off by design. All Student Choice switches default Off. Production also has no published chapter-wise papers yet.
- **Owner change (12 Dec, "Icon to dikhna hi chahiye"):** the Student Choice tile now always shows on student Home (NeetLive only). While Choice is closed the tile says "jaldi khulega", and tapping it opens the calm "Student Choice abhi band hai" card. This replaces the old G7 rule that hid the tile.
- **Steps:**
  1. Publish chapter-wise papers first.
  2. Open **Super Admin → Student Choice**.
  3. Turn on **"Sawaal khud chunna"**, **"Random mock"** and / or **"Random sawaal"**.
  4. Press **Save**.
- Full steps are in G7_OWNER_SUMMARY.md.

## Phase 101 (G11) close-out, 14 Dec 2026
- **Nothing new is asked of the owner to close Phase 101.** It is BUILT and waits for the independent check.
- **To go beyond this pod's measured ceiling (≈ 2,000 full-flow students):** the gap list in CAPACITY_10M.md › F7 and INFRA_PLAN.md §3. These are a separate load-generator machine, app workers behind a **sticky** load balancer (this also removes the extra session reads per paper open: 1.34 → about 1.0 at 1,000 students [estimate]), managed / sharded MongoDB, the CDN rules and managed Redis. 10M is a design target, not demonstrated.

## Phase 103e (launch safety), 14 Dec 2026: for the owner, in plain words
- **Deploy:** follow `memory/neetlive/DEPLOY_GUIDE_OWNER.md` (Hinglish): save to GitHub `neetlive`, press Deploy, then 3 read-only checks (health, sign-in page, Super Admin sign-in).
- **Production owner password:** set your own value in the deploy settings (ADMIN_EMAIL / ADMIN_PASSWORD); the preview password is preview-only.
- **Domain (non-blocking):** link neetlive.ai + www in Emergent Deploy → Domain (G10_OWNER_SUMMARY), then set `FRONTEND_URL=https://neetlive.ai` and redeploy. Until then the app works on its emergent.host address (writes from its own address are allowed since Phase 103e).
- **Witcircle keys (non-blocking):** WITCIRCLE_FEED_KEY / WITCIRCLE_SERVER_URL stay unset until the Witcircle connect day; the feed and relays stay Off.
- **Dependencies (decide later):** Pillow 12 → 13 (owner-upload picture decoding) needs its own tested pocket; the frontend advisories are build-time tooling only (DEPENDENCY_AUDIT_P103.md).
- **Kept by design (deploy check):** run-once staff stat cleanup, retention timers (PRIVACY_NOTE_P103.md), `.env` not in GitHub. Reasons in SECURITY_REVIEW_P103.md §6.

## Phase 105 (Wit Card feed), owner items
- **Wit Card key:** get the Wit Card key from the Wit Card team, or generate a long random one and share it with them out of band (never in chat or code). It must be different from the Witcircle key.
- **Set it and redeploy:** put it in the deploy settings as `WITCARD_FEED_KEY`, then redeploy. Optionally also set `WITCARD_SANDBOX_KEY` for their testing.
- **Switch On:** after the redeploy, turn Super Admin › Witcircle feed › **Wit Card feed** On. Until then Wit Card gets 503 off; production is unchanged while these are unset.
- **Handover:** send the Wit Card team `memory/neetlive/WITCARD_HANDOVER.md` and `scripts/neetlive/witcard_examples/`. Tell them that Rank / Dream / Mission / Rapid Fire come from Witcircle's server.
- **Key change later:** set `WITCARD_FEED_KEY_NEXT`, redeploy, let Wit Card switch, then retire the old key on the card.

## Phase 102 (content readiness), owner items
- **First real paper:** follow Handbook 01 (Super Admin › Handbook). Upload, run the Content check (every line green), then Live. A failing paper does not go Live and shows the reason.
- **Student Choice:** check Content check › Chapter pool. Every subject needs at least 45 ready chapter-wise questions (the limits in use) before you turn the Student Choice tile On.
- **Series:** "Ab kya karna hai" shows how many of the 50 series days have a paper. Give each day its paper.
- **Partners:** the Witcircle / Wit Card keys are still not set (Phase 105 items above).
