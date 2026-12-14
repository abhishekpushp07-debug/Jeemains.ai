## 2026-12-14: cleanup audit (read-only, nothing cut). Waiting for the owner's yes, then one pocket at a time, build + suites after each:
1. Frontend: 33 files nobody imports (2,189 lines: 24 unused ui/*.jsx, radix toast + use-toast, SeriesStreak.js (Home has its own copy),
   ResultAnalysis + lib/deepInsights, MockSectionScores, HighChanceStrip, constants/testIds) + 25 unused packages (14 @radix-ui, axios,
   cmdk, cra-template, embla-carousel-react, input-otp, react-hook-form, @hookform/resolvers, zod, react-resizable-panels, vaul).
2. Backend: services/ (568 lines, never imported), old loose scripts in /app/backend root (backend_test*.py, test_*.py, import_supplied,
   withdraw_qa_fixtures: 6,270 lines), /app root test_*.py etc. (936) + 18 screenshots, analysis.py's old build_analysis (v1, 92 lines;
   the app uses analysis_build.build_analysis).
3. Merge the two identical 4 MB-part uploaders (admin/matched/upload.js = admin/score200/upload.js).
4. Last, with a fresh-install test: backend packages never imported (pandas, boto3, reportlab, passlib, python-jose, requests-oauthlib,
   aiofiles, jq, s5cmd).
Not cutting: raw <button> vs <Button> (496 vs 686), Auth.js vs SignInPop.js, data/jee_pyq (derivatives.py reads source_audit), tests,
test_reports, memory, docs. No git branch (platform checkpoints + Rollback). Other 8 SEO items: reviewer to send the list.



## 2026-12-11 (India): Run Your Institute hidden from students except 7004186276 (record: CHANGELOG end). Open:
- Owner deploys it. To open it for all later: Super Admin › Institutes › "Everyone" › Save. Institute work itself is paused by the owner.



## 2026-12-10 (night): "Padhai" master switch + per-type read toggles built on the PREVIEW (record: CHANGELOG end). Open:
- Owner deploys it (the live site still runs the reading without this switch). Live starts Band: nothing read until he turns it On.
- Until then the live brake is Yaad's "AI calls a day" = 1. Optional: "read only today's AITS paper" mode (owner asked about cost).



## 2026-12-10 (evening): plan.md Phase 1 (six pockets) built on the PREVIEW (record: CHANGELOG end). Open:
- Owner writes "deploy" (never during a live AITS window). On the first live start: Run Your Institute for everyone with every part,
  "Naya Matched students ko" and "Sirf mera hal dikhao" go On once; within 15 minutes the no-hands reading builds cards (free) and
  reads the 100-card sample, then the whole database at the 20 Dec pace. Watch Super Admin › Matched › Yaad (status card).
- Keep the Universal Key topped up (Profile › Manage plan › Universal Key; auto top-up). A balance stop carries on by itself hourly.
- Phase 2 / 3 of plan.md stay for later (BITSAT then NEET readers, multi-branch, question sharing, Vimeo progress, new question types,
  JLive Command Phase 2, messaging, online fees, Android, NeetLive). Optional: the day's share counts UTC days like the daily limit.



## 2026-12-10 (later): Run Your Institute Phase 3 pocket 2 "Lecture courses" built on the PREVIEW (record: CHANGELOG end). Open:
- Owner writes "deploy"; then Super Admin › Institutes switch "video" (one switch for online classes + courses) to test accounts, then all.
- Next video pockets, one at a time: a parent nudge for lectures not opened; a teacher's "who has not watched this chapter" list;
  Vimeo player progress (its player API) like YouTube. Video files are never uploaded to JeeLive (links only).


## 2026-12-10: Run Your Institute Phase 3 pocket 1 "Online classes" built on the PREVIEW (record: CHANGELOG end). Open:
- Owner writes "deploy" (not during a live AITS window), then turns Super Admin › Institutes switch "video" to test accounts, then all.
- Next video steps, each its own pocket: class attendance from joins (opt-in), lecture playlists by chapter, a parent nudge for
  lectures not opened. Uploading video files stays out (2 GB Drive limit; links only).


## 2026-12-09 (late night): JLive Command feed Phase 1 built on the PREVIEW (record: CHANGELOG top). Open:
- Owner writes "deploy" (never during a live AITS window); then the dashboard checks /feed/health and /practice (all_match true),
  compares one day's numbers and a few PDF sha-256s, and only then turns its new screens on. Rollback: Super Admin › Dashboard access › Switch off.
- The app's server must send APP_SERVER_KEY in X-JL-Relay on signup/start/submit, or those stay "unknown" (MESSAGE_FOR_APP.md).
- Phase 2 (needs the dashboard + app teams): joint PDF fingerprint check, numbers matched against the website's pages, a safe
  correction flow for grades and ranks. Phase 3: instant updates, ready-made summaries for 1 lakh students, class comparisons, NeetLive.
- Not website scope: app Rapid Fire summary (/api/ceo/v2/rapid-fire/summary) is the app team's.


## 2026-12-09 (night): Run Your Institute Phase 2 pockets 1-6 built on the PREVIEW (record: CHANGELOG top). Open:
- Owner publishes, then turns the six switches On in Super Admin one by one (homework, omr, roles, reports, public, workload).
- Pocket 7 (multiple-correct / paragraph / decimal) waits until JeeLive's own player and scoring support those types.
- Phase 3: video pocket 1 (online classes + recorded lectures, links only) is DONE on the preview (2026-12-10 block above).
  Networks, messages, the app and payments still need outside services: only when the owner says so.



## 2026-12-09 (13:30 IST): NeetLive app side
- Owner pastes docs/neetlive/11_APP_AGENT_ASK.md (or NeetLive_App_Agent_Ask.pdf) into the JeeLive app agent's chat when it is free; its reply
  (Part F shape) goes to the NeetLive website agent before gate G9. The NeetLive website work does not wait for it.


## 2026-12-09 (later): NeetLive guide done (/app/docs/neetlive). Open for the owner:
- Save to GitHub so the new NeetLive agent gets the repo with docs/neetlive; give it the first message in docs/neetlive/README.md.
- OWNER DECIDES items in the guide: NeetLive domain, Play Store app, Score 200's NEET name, chapter minutes, series dates, strapline, SVG logo.
- JeeLive items unchanged below (read-only production check after publishing, paid 100-card sample, Mock 5/7 pictures, Rapid Fire real-device check).


## 2026-12-09: plan.md Phases 1-3 built on the PREVIEW. Open:
- Publish after the day's AITS window (not during a live mock); then a read-only production check.
- NEET UG / BITSAT readers (AI) are not built: their cards stay "waiting"; preview BITSAT tests are all in the Library (0 cards there).
- "NEET Live ki website aur app par yahi engine": NEET Live is a separate product, not in this repo; the packs are ready to copy.
- Owner: paid 100-card sample + 10-20 review, then full run toward 20 Dec (target, not measured). Older open items unchanged below.


## 2026-12-08 (later): "Hataye hue" removed-matches log DONE on the PREVIEW (record in /app/memory/hc900/MATCHED_ENGINE.md).


## 2026-12-08 (late night): Matched engine Phase 1, all 8 pockets built + tested on the PREVIEW (owner publishes). Record:
/app/memory/hc900/MATCHED_ENGINE.md. Testing agent iteration_344 100%/100%. Next (owner): publish; press the paid 100-card sample in
Matched › Yaad › database reading; review 10–20 cards; then the full run toward 20 Dec; turn "Naya Matched students ko" On when ready.


## 2026-12-08 (night, later): owner's plan.md = no "AI" word on student / public screens. DONE on the PREVIEW (owner publishes).
Record + change list: /app/memory/hc900/NO_AI_WORD.md. Not "JEE experts" (would claim people wrote machine text): "Auto-generated" /
"Astra". Guard: `python3 tests/no_ai_word_check.py` before every publish. App note: docs/app_reply_no_ai/MESSAGE_FOR_APP.md (Save to
GitHub). Phase 2 = new name + logo pictures (still "SCORE 200+ WITH AI"). After that: plan_ek_sawaal_ek_card.md (below).

## 2026-12-08 (night): NEXT JOB = /app/plan/plan_ek_sawaal_ek_card.md "Ek sawaal, ek card: poora database 20 Dec tak padha hua" (Hinglish).
Owner 8 Dec: "Do not ask me anything… I give you full authority… Always work in small and perfect pockets… be very, very sensitive to
what we have already built." Build Phase 1 in order 1a (cards, no AI, no money) -> 1b (sample 100, then full run to 20 Dec, guards) ->
1c (own solution only, switch Off), each pocket its own tests + publish. Follow /app/memory/LEAN_CONTEXT.md. Old Rapid Fire plan kept in
/app/plan/plan_rapid_fire_no_signin.md (unchanged).
- LIVE inventory 8 Dec (deployer, read-only, run 86107766; report /app/deployer-agent-docs/RCA_86107766-06d1-432d-9e41-fb72e94e1491.MD):
  On: app_first, seo google_pages + pyq, level homes + tags, question-tags door, AITS analysis chapter names, HC open (3 subjects),
  Student Choice + misfire, all solution switches. Off / absent: rapid_fire (keep Off), Matched extra_on + second_on (default False),
  30 PYQ matched_papers on=false (correct: they are the database; matched_intake puts 2025-26 PYQ aside every 15 min), Yaad absent
  (no tejas_yaad_settings, no tejas_yaad_cards yet; calls_a_day default 600), tejas_ai_settings owner-budget absent (default 300).
  Counts: AITS cards 3,750 (attached 3,600, held 150; read done 1,547, failed 271, none 1,932; attached never read 1,782). Reals 2,250
  (read 61, queued 1,812, failed 377). hc_items 877 (P 300 / C 286 / M 291, all tag + level by machine, 0 AI-read). matched_ai_daily used
  1,500 only on 1 Dec + 4 Dec, nothing since (main worker never kicked after 4 Dec). ai_solutions empty. Trial routes live.
  Mock 5 / 7 still held (owner has not pressed "Dobara koshish karo").
- Known gap for 1b: tejas/yaad_read.py has NO 3-in-a-row guard yet (a bad reply fails a card after 1 try for AstraUnavailable); the
  Matched guard (matched_ai._miss / _why, picture check) is the model to reuse.

## 2026-12-08 (later): owner chose the website pockets while the app team works. DONE on the preview (owner publishes):
small fixes, Speed Phase 2 (iteration_342 145/145), Matched one-paper trial + money guards. High Chance Phase 5 was already built (4 Dec).
Owner said: PYQ solution pictures are ours ("Hamari apni hain, dikhate raho") -> keep showing them. Paid one-paper trial APPROVED
("Haan, ek paper padho"). NEXT: owner publishes -> Super Admin › Matched › Real papers › "Ek paper padho (trial)" -> picks one paper ->
"Padhna shuru karo" (~30 min, ~$9 est.). Then check the report (deployer read-only) + quality of a sample of reads, and tell the owner.
Note for him: Matched's main AI switch is On by default (no settings doc on live); "AI chalao" / saving Settings starts the main worker,
which also reads the 1,782 waiting AITS cards (up to 1500 calls a day). The trial button is separate and never starts it.
Still open: Mock 5/7 "Dobara koshish karo" + live confirm; Rapid Fire switch Off until the app's LIVE reply.

## 2026-12-08: owner answers + app's ask. Friends/gangs excluded for guests: ACCEPTED. Open Cups + Store for guests: keep as built, app
must confirm in writing no real prize / no real money for guests. App's ask DONE on preview: connect over 120/min/network -> 302 back with
guest=1&state (no code), bad link still 400 (rapid_fire_link_api 50/50, adv 42/42). MESSAGE_FOR_APP.md has an "Update 8 Dec" section.
Owner must Save to GitHub + publish so the app team can read the contract.

## 2026-12-08 (IST night): app team report (owner pasted). Guest play built on the APP PREVIEW only (not published): browser arena
opens as "Guest N" with no PIN screen; native sign-in screen has a QUIZ button; Guest N permanent/never reused; 60 new guests/network/hour;
guests excluded from Friends, gangs, inbox, duel code, Dream, Mission, notifications; open Cups + Store allowed (ask: no prizes / no real money
for guests, point 16); sign-up nudge on the result screen (exact words of point 17 not confirmed). Website silent login NOT built: the v2
contract was not on GitHub (they saw main 5aa6231 = 7 Dec 07:40 UTC; our contract commit d78f6c8 is 09:36 UTC, after it) -> owner must
"Save to GitHub" from this website job (or paste the file to them). Their note for us: docs/app_reply_rf_v2/MESSAGE_FOR_WEBSITE.md in THEIR
repo (not here). Website switch stays Off. Four missing Rapid Fire pictures (spark, friends, coins, trophy) are in the app's storage; the
website never references or touches them.

## 2026-12-07: Rapid Fire no sign-in wall, Phase 1 website half DONE on the PREVIEW (owner publishes; dormant). Next:
- Owner forwards docs/app_reply_rf_v2/MESSAGE_FOR_APP.md to the app team. Owner turns Super Admin "Rapid Fire: ek hi sign-in" On ONLY
  after their LIVE reply with real laptop + iPhone Safari TEST results (point 18). Phase 2 (native "Continue with JEELIVE.AI") and
  Phase 3 (Super Admin Rapid Fire metrics) not started.
- Super Admin Mock 5/7: fix built + redeploy queued 7 Dec. Owner then opens each in Fix -> "Dobara koshish karo" -> it moves to
  "Live ke liye taiyaar" -> Live. Then confirm on live via deployer (read-only: both mocks published, set_id present, no publish_hold).
- After that (owner's order): solution-picture ownership + paid one-paper AI reading trial (needs explicit approval/cost).
- Still open from before: IndexNow first live receipt, How-we-check/PDF fixes live check after this deploy, R5 real devices.



## 2026-12-06: Contact page DONE on the PREVIEW (owner publishes; `/app/memory/hc900/CONTACT.md`). Owner decides: Android phone
signed-out visitors (switch On) do not see the footer behind the bottom tabs, so no visible Contact link there (same as Privacy today).


## 2026-12-06: sign-out -> homepage + homepage sign-in pop-up DONE on the PREVIEW (owner publishes). Owner decides (`/app/memory/hc900/SIGNIN_POP.md`):
- /login's PIN box is 14 px, so iPhone Safari zooms in on tap there (the pop-up uses 16 px). After publish: check the bottom sheet with
  the keyboard and autofill on a real iPhone.

## 2026-12-06: plan Phase 1 DONE on the PREVIEW (owner publishes). Next (`/app/memory/hc900/RAPID_FIRE_WEB.md`):
- Owner forwards /app/docs/app_reply_v8/MESSAGE_FOR_APP.md to the app team. Phase 2 (read-only checks of direct play, back link,
  end card) ONLY after the app's changes are live. Phase 3 (Apple card wrap, Safari blur, real High Chance mocks, written AI Solution
  sample, live test-pass door): each needs the owner's own plan. Sign-out from /home -> /login?next=%2Fhome: FIXED (see above).

## 2026-12-06: Safari-engine check DONE (preview). Owner decides on 4 small findings (`/app/memory/hc900/RAPID_FIRE_WEB.md`):
- Rapid Fire in the header at 768-1023 px (DONE in plan Phase 1 above); Apple card text-wrap balance; optional lighter result blurs on Safari
  (only if a real iPhone shows lag); app-team note: a "Back to jeelive.ai" link on the arena sign-in page.


## 2026-12-05: Rapid Fire web link DONE on the PREVIEW (owner publishes). Record: `/app/memory/hc900/RAPID_FIRE_WEB.md`.
- After publish: on a laptop, header RAPID FIRE / Home card / result link open jeelive-mobile.emergent.host/api/arena in the
  same tab; on an Android phone the QUIZ orb still opens Google Play in a new tab.
- Waiting on the owner: ChatGPT launch audit (`hc900/CHATGPT_AUDIT_2026-12-05.md`), point 1 "Matched shift / full-mock
  answer-save mismatch" first, read-only; capacity track still waits for the hosting reply.


## 2026-12-05: Speed plan Phase 1 DONE on the PREVIEW (NOT deployed). Record: `/app/memory/hc900/SPEED_PHASE1.md`.
- Deploy only on the owner's one final "haan". After deploy: check live / and /jee-main/free-mock-tests HTML still has one
  #root + google-site-verification + the route-preload script; AITS page loads; sign-in + a paper + a result work.
- Phase 2 for the owner to choose: critical CSS inline, early API read from the HTML, dead CSS, staged load test on a copy
  (1k -> 100k) and the optional live read-only test 2-4 a.m. IST (<= 2,000 visitors). Upstash should sit in the app's region.
- 5x on first visits was NOT reached (slow-4G floor ~2.3 s while the CSS is one global file); 3.2x for paper -> result.



## 2026-12-05: auth pages out of Google (deploy dispatched)
- After the deploy: live https://jeelive.ai/robots.txt has no Disallow; raw HTML of /login and /signup has noindex.
- Owner in Search Console: Pages › "Indexed, though blocked by robots.txt" › Validate fix; Removals › temporary removal of
  /login, /signup, /forgot-pin, /owner-login for faster drop (Google re-crawls in days to a few weeks).


## 2026-12-05: JEE Guides desk + app look round 3 DONE on the PREVIEW; the owner publishes
- Owner: Super Admin › Guides -> upload the 3 articles with the slugs jee-main-mock-score-leak, how-to-review-jee-main-pyqs,
  jee-main-two-pass-mock-strategy (or put "slug: ..." on top), Publish. They are live at /guides/<slug> at once (JS page) and in
  /api/guides/sitemap.xml; the NEXT deploy writes them as no-JS HTML and into /sitemap.xml (prerender reads the live API).
- After publish, check on a phone signed out: /guides, one article with JS off (view-source), /sitemap.xml, footer link;
  /exams/jee-main hub, /high-chance count card, /series/all-india-jee cards, /misfire chapter sheet.
- Not done: articles published between deploys are JS-rendered until the next deploy (Worker has no server rendering).
- Optional polish: HIGH CHANCE ribbon a bit narrower/stronger pink like the app.


## 2026-12-05: app look round 2 DONE on the PREVIEW; owner is sending 5 more app shots
- Next: the owner's next 5 screenshots, same rule (one small pocket per screen, local CSS, no shared rule changes).
- After publish, check on a phone: WingFire/Bloodline inside, /exams/bitsat, a result's tabs + bottom bar, My Tests kind row.
- Android: send WEBSITE_REPLY_V7.md 4.6 (kind_counts, kind=score200/mock) with the 2.2 Solution-start note.


## 2026-12-05: app look on the website (D1-D6) + SEO static gap DONE on the PREVIEW; the owner publishes
- After publish, check on live: "/" raw HTML has canonical + og:url; an unknown URL in a plain browser ends with noindex;
  /score-200, /exams/bitsat, Home Misfire, My Tests, a result's Report download card on a phone.
- Real HTTP 404 needs an Emergent Worker change (deployer 2026-12-04); nothing in the app repo can do it.
- Next look pockets, same rule (small, isolated): Rank page glossy tiles vs app_rank_* shots; Student Choice inner screens vs
  app_student_choice / app_choice_chapters; Dream College meter (purple head, black body) once a student has a dream set.
- Housekeeping, owner's word needed: ~790 old `tejas_isolated_book170_*` test DBs on the preview MongoDB (not the app's DB).


## 2026-12-05: plan/plan12.md (SEO seo2.pdf + Matched "PYQ = our database") on the PREVIEW; the owner publishes
- P0: owner publishes. Then on live:
  - Within 15 minutes the 30 by-hand 2025 / 2026 PYQ "real papers" are set aside: `tejas_matched_papers` on=false, aside=database, and a `matched.pyq_to_database` audit. The deployer can read this.
  - curl the 13 SEO URLs (raw HTML with title, H1, canonical and text).
  - `/sitemap.xml` served as XML (the Cloudflare Worker could fall back to the app shell: check).
  - Google Rich Results Test on `/` and `/jee-main/free-mock-tests`.
- P0: the Yaad database (tejas_yaad_cards) does not exist on live yet. The 2:30 AM IST nightly refresh (no AI) builds it, or "Taaza karo" does. Matched against the whole database needs it.
- P1: Android app builds the Score 200 tags fetch (docs/app_reply_v7/MESSAGE_FOR_APP.md) and is checked on a real phone.
- P2 (platform, not code): a real HTTP 404 for unknown URLs needs Emergent's serving layer.
- Superseded 5 Dec: "one Abhyaas on a past shift" below. The owner ruled that 2025 / 2026 PYQs are our database. Abhyaas and Rehearsal are out of the Matched menu, but their screens and records are kept.


## 2026-12-04: Last phase, Phase 1 DONE on the PREVIEW (not deployed). Record: `/app/memory/hc900/PHASE1_LAST.md`.
- P0: owner publishes. With it, Solution and High Chance chapter-wise / coverage / Mere mocks are On for every student (owner's choice); Off one with a tap if anything is wrong.
- P0 after publish: three clean 15-minute upkeep runs on live, with Yaad carry-on and the nightly refresh; first live Physics PDF 300/300/300 when the owner uploads it.
- P1: owner presses "Padhai chalao" on live when ready to spend; then one Abhyaas on a past shift to judge the matches before trusting them.
- Open (not this phase): the readiness check lists pre-existing hard deletes in the nightly integrity repair (integrity.py 208/223), the one-time staff cleanup (cohorts.py 93) and TTL indexes on tejas_events / tejas_analysis; change only on the owner's word. Old iteration 135/137 and test_ai_pause suites still fail in their own harnesses; not used by reg1e.
- Phase 2 (app) and Phase 3 of plan/plan.md only when the owner says so.



## 2026-12-04: High Chance "Machine se kaato" + two buttons + Tag Bank DONE on the PREVIEW (not deployed). Record: `/app/memory/hc900/PHASE1_MACHINE.md`. After the owner's `deploy`: on live, Physics/Chemistry/Maths re-uploaded with "Machine se kaato", samajh-card checked, then the Tag Bank per subject (Dekho → Lagao). Next (only on the owner's yes): plan Phase 2 "Matched ki Yaad", Phase 3 "Matched poore database se"; old plan's "Mere mocks" screen (server door 31/31 done) and the Phase 5A owner page budget / inline repair stay open.


## 2026-12-03: NEET Life guide is READY in `/app/memory/neet_life_guide/` (start at README.md). Next, only when the owner says so: owner picks one of the three Home designs, forks this job as "NEET Life", and that job follows 00_FIRST_DAY.md (own database, new deployment, new GitHub repo). Open gaps in the atlas: `/competitions/:id`, `/studio/imports/:id`, and code-sent login states (no sample data). App-first Phase 1 is deployed on jeelive.ai; its switch was Off at the last check.

## 2026-12-01 (23:05 UTC): Android "App-first" Phase 1 + owner switch DONE on the PREVIEW (not deployed). The switch is OFF on the preview. After `deploy`: owner turns it On in Super Admin home ("Android par App-first"), checks on a real Android phone signed out, and turns it Off with one tap if anything is wrong. Open: Phase 2 of plan/plan.md only when the owner asks; a real-phone check (Android Chrome opening the Play Store app from a direct link) is not done yet.


## 2026-12-01 (18:20 UTC): QUIZ orb in the phone bottom bar DONE on the PREVIEW (not deployed). When the app's guide + pictures reach GitHub, compare exact colours/sizes with BottomTabs.js / app-theme.css .quiz-orb and adjust only if they differ.


## 2026-12-01 (17:30 UTC): Score 200 "sab ek saath" bar DONE on the PREVIEW (not deployed). After `deploy`: on live, Score 200 › Mocks aur Crop → "Sab ka Crop check Pass" → "Pass walon ke Samples banao" → tick / "Sab chuno" → "Chune hue Live karo"; then the series switch Live as before.


## 2026-12-01 (15:30 UTC): six pockets DONE on the PREVIEW (not deployed): TEST copy marks + exclusions + back link, Score 200 tags, app reply 07, High Chance's own PDF upload. Next:
- P0: owner writes `deploy`; then on live: Admin → Students → 7004186276 "Test account lagao" + "Aage ke AITS"; High Chance → subject → "PDF upload karo" with the real PDFs → "List mein jodo".
- P0: owner presses Save to GitHub so the app reads handoff/website_to_app/06_TEST_PASS_AITS.md and 07_JAWAB_1DEC.md.
- P1 (app): read `test_pass` instead of the `testpass-` id; nothing to do for High Chance.
- Open: Wing Fire WF-06-23 (597 vs 598) gallery review; Score 200 real banks + DNA files upload by owner; get_ready_iso188 "book-mock set built" (pre-existing). Old uploads already joined to High Chance from other machine tests (if any on live) stay in the list until the owner removes them.


## 2026-12-01 (08:30 UTC): "Aage ke AITS" DONE on the PREVIEW (not deployed). Next for it:
- P0: owner writes `deploy` → owner marks 7004186276 "Test account lagao" + "Aage ke AITS" on live → account opens jeelive.ai/test-pass.
- P1: app side: small "Aage ke AITS" screen per handoff/website_to_app/06_TEST_PASS_AITS.md (show only when GET /api/test-pass/aits is 200).
- Known, accepted: copy page back link says "Back to JEE Main tests"; an attempt already finished stays in the account's history after the pass is removed.
- Still open from before: Wing Fire WF-06-23 figure (597 vs 598) owner gallery review; Score 200 live upload by owner.


## 2026-12-01, 06:40 UTC: Score 200 v2 + High chance via the main upload machine, DONE on the PREVIEW (not deployed). Read this block first.
- Done: app look (Target tile, "Weightage Precised Mocks" box with recipe chips, phase 2-6 headings, BITSAT below Score 200 on the hub, Home BITSAT tile -> SCORE 200), request_key = same paper, route-aware engine (24 x 20 seeds both series), DNA workbooks applied (isolated), main machine's second cut for Score 200 (t200_machine.py, 1,800/1,800 both series), High chance takes its questions from tests the main upload machine built ("Upload machine ke tests" -> "List mein jodo"; old upload form removed, old uploads still listed). Details: CHANGELOG 2026-12-01 06:40.
- Open, owner's word needed: deploy; WF-06-23 (real figure in PDF p.599, text says no visual: 598 vs 597, credited 576 unchanged) -> owner looks in the Mock 06 gallery; upload the real banks + DNA files in preview Super Admin, gallery review, switches; save the website project to GitHub so the app can read handoff/website_to_app/05_SCORE200_CONNECTION.md (pod has no git remote).
- Not yet shown: the app client against these doors, a real negative/zero numerical item answered end to end, concurrent device edits for Score 200. The main machine's READER does not read Score 200 PDFs (measured: 4 of 1,800 questions), so Score 200 keeps its own reader; only the machine's cutting engine is used (as the second cut).

## 2026-12-01: Score 200 (Bloodline + Wing Fire) is DONE on the PREVIEW (not deployed).
- Open, owner's word needed: deploy; WF-06-23 figure decision; upload the real banks + gallery review + switches on live Super Admin; the app builds its Score 200 screens from /app/handoff/website_to_app/05_SCORE200_CONNECTION.md.
- Not yet shown: cross-client (app) parity, a real negative/zero numerical key item, concurrent device edits for Score 200.


## 2026-11-30, 19:05 UTC: the owner's 30 Nov pockets + app sync pack are DONE on the PREVIEW (not deployed). Read this block first.
- Done: 180-min cap (Student Choice, Misfire Mock), no daily limit on Student Choice / High chance (Misfire 5/day kept), PYQ/BITSAT Medium from the website, Matched in the website Dream meter (no rank), Class 11/12 tabs, AITS friend compare, store review account mark. Pack for the app: /app/handoff/website_to_app/. Details: memory/CHANGELOG.md (30 Nov, 19:05).
- Still open, owner's word needed: deploy; mark the store review accounts B and C (Super Admin › Students); turn the tags switches On together with the app; connect the two previews; Matched paid AI run; High chance and Organic Mix real questions; the app's answer on 12.2 (is jeelive-mobile.emergent.host the published app?).
- Not done yet from the review plan (plan/plan.md §7): blocking PIN change / Forgot PIN on review accounts ("baad me dekhte").
- Known: the Dream meter counts a Matched paper at the same full-mock threshold as other mocks (about 90% of 75 questions and half the marks), not exactly 75.

## 2026-11-30, 17:30 UTC: the owner's 3 pockets are DONE on the PREVIEW (not deployed).
- Done: tags door for papers students make (Student Choice, Misfire Mock, High chance), highlight `cards` (0-2 a paper, from published Matched shifts, also shown on the website under the Score), APP_SERVER_KEY saved by the owner (preview + live slots; checked in process: right key trusted, wrong or none ignored). Older Misfire Mock crash with High chance misfires fixed. Details: memory/CHANGELOG.md (30 Nov), app note memory/APP_ANSWER_UPDATE_2026-11-30_pockets.md.
- Still open, owner's word needed: deploy; plan/plan.md Phase 1 pack and Phase 2 pockets a-g (not started); the same APP_SERVER_KEY in the app project; Matched paper in the website's own Dream meter (owner #3); the app's answer on the `concept` name for High chance and on the card words; the full 12-charan Charan 12 (plan/plan_12_charan_approved_2026-11-30.md).
- Known, not changed: the website keeps the tags door answer in browser memory for a session (a shift taken back shows its card until reload); server side within about 90 s.


## 2026-11-27, 22:32 IST (owner, talk only, screenshot of the app chat): the app will answer the 7 questions in a file (live read only) and push it. Owner told the app: "pictures busy" must not happen; no name → show "Learner"; "Meri details" the same on phone and website, saved by the WEBSITE (not the app's server). Builder proposed (not built): a signed-in website door for Meri details in the rank.profile.v1 shape (app via its /api/jl proxy; signed-out stays in the browser), the same "Learner" rule on both sides, pre-cutting every PYQ picture once after the deploy; order: Student Choice → this sync packet → N3 look → N7 Home → N5/N6.


## 2026-11-27, night (owner, talk only): TAGS CHANGED from 10 to 20. AI scores every question (AITS and the 2027 papers) on the same 20 tags, each 0–100. Matched has two gates: (1) the same concept mixture, (2) more than 70% match. Builder gave a proposed 20-tag list, a match formula and an Excel format (Tag list / Sawaal / Jodi sheets). The owner will send judged examples; only then is the formula fixed. Owner's answers (same night): (1) a tag's 0–100 is its WEIGHT in that question; (2) match at 70% AND ABOVE (>= 70); (3) the concept-mixture gate uses 5 tags (to confirm which five; builder's reading: tags 1–5 = Chapter, Topic, Main subtopic, Doosra concept, Teesra concept); LEVEL (owner, later the same night, replaces "3 grades"): AI gives each question a level score out of 100, then a band: Easy <= 25, Easy to medium 26–40, Medium 41–55, Medium to hard 56–72, Hard 73–83, Extremely hard >= 84. The owner confirmed: ALL 6 bands stay. Matched stays in memory only, NOT built now; Student Choice first, when the owner sends the logic. One AITS upload is enough (AI reads the stored records later; chapter-wise and Student Choice get the same card through Jod). The 2027 upload place (memory-based + NTA) is NOT built (Matched H4).


## 2026-11-27, night (owner, talk only): Student Choice is to be built TODAY ("App jaisa poora"), Matched later. Wait for the owner's logic text, talk the plan through, build only on his go. Misfire checked by reading the app code: the app reads the website's own /api/my/misfire, /my/misfire/summary, /my/chapters through its pass-through proxy (/api/jl), so one account = one Misfire (not tested on a phone).


## 2026-11-27, late evening: reply v5 for the app written (docs/app_reply_v5/WEBSITE_REPLY_V5.md). The app's answer file memory/WEBSITE_REPLY_V4_APP_ANSWER.md is NOT on its branch App yet (checked); v4 is public at raw.githubusercontent.com/abhishekpushp07-debug/Jeemains.ai/main/docs/app_reply_v4/WEBSITE_REPLY_V4.md (byte-identical).
- Live lacks N1 (proof: live GET /api/rank/cutoff/options 404, preview 200). That explains the app's "display_name never comes on live": live sends it only when a name is saved. Fixed on preview; reaches live with the owner's deploy.
- Student Choice: owner will send the app's logic; save it, talk first, build only on his go.


## 2026-11-27, evening: B1 + N2 done on the PREVIEW (not deployed). This block overrides line 4–5 below: the owner answered the colours ("Website app jaisi bane") and "App jaisa karo" (Cut off replaces Percentile se rank) — N2 and the Rank part of N3 are done.
- NEXT, in order: Student Choice "App jaisa poora" after the owner sends the app's full logic (doors A/B/C, Super Admin pool switch, made paper `test_kind` "choice", no rank) → the rest of N3 (red Misfire card, coloured My Tests tabs) only on the owner's word → N5 class_level after live's 81-test list → N6 → N7 → Matched. N4 QA students: deferred by the owner.
- Production: deployer could not reach the deployment ("v3 deployment not found"); the live PYQ 503 cause and the CDN cache rewrite stay unverified.


## 2026-11-27, afternoon: packet N1 is on the PREVIEW only; reply v4 written. Read this block first; it is newer than the "midday" block below (whose Rapid Fire line is now old: the marks open Google Play on the preview).
- DONE on preview, tested (iteration_233, no issue): `display_name` always in a student's answer; catalogue `per_page` (1..100, default 12); Rank relay lets `cutoff/options`, `cutoff`, `pdf/cutoff` through; Rapid Fire marks → Google Play. Live has none of it until the owner writes `deploy`.
- GUIDE: docs/app_reply_v4/WEBSITE_REPLY_V4.md (status table of the app's 27 Nov note, the name contract, catalogue, the app's Cut off doors as read, the ten pictures compared, load numbers, questions). Kept out of frontend/public.
- P0, ASK THE OWNER before any look change: his words on the colours did not say which side is right. Options: the website takes the app's look (Rank always black with glossy tiles, red Misfire card, coloured My Tests tabs) / the app takes the website's / he sends the palette. No colour is touched until he answers.
- NEXT PACKETS, small, in this order: N2 Rank page (Cut off tool from the two doors; "Meri details" in the browser under `rank.profile.v1` in the app's shape; rank entry; "Percentile se rank" is NOT removed without the owner's word) → N3 colours/look after the owner's answer → N4 two test students (a mark on the profile; left out of class figures, leaderboards, series rank, dashboard, exports; free of the 3-names limit; nothing deleted; the owner makes the accounts with his own spare numbers) → N5 `class_level` (owner-approved list; live's 81 tests must come from the app side) → N6 chapter minutes by the ratio (3.2 / 2.4 / 1.6, rounded up, 180 at most) + `test_kind` on My Tests items → N7 Home (Student Choice box, Explore chips, share card, Dream meter with 0 of 5) → Student Choice doors A/B/C → Matched.
- OPEN, not closed: the app's report that `display_name` is missing on live. Code reading says it is sent whenever a name is saved; never checked signed in on live. Asked the app for the raw auth/me answer and the leaderboard `you` row.
- KNOWN OLD, not from N1: tests/test_iter154_pin_auth_isolated.py and tests/test_iter155_pin_retest_isolated.py fail 3 each (they expect October's limits: 5 wrong PINs, a three-field student list); the same six fail on the code as committed before N1. Three unused imports in tejas/exam_navigation.py (ruff F401) are older too.
- HOUSEKEEPING, nothing removed: two throw-away test databases are still on the preview's MongoDB (`tejas_isolated_book170_19f082e9`, 14 documents; `tejas_isolated_window177_66e69d`, 90 documents, 8 MB), left by older failing suites. They are not the app's database. Dropping them needs the owner's word.
- Dream and Mission through the website answer 503 for the preview's students (the app's production server does not know them). Still to check on live with a real student after a deploy.


## 2026-11-27, midday: THE OWNER DEPLOYED to https://jeelive.ai (his action; the agent never deploys without the word `deploy`). His turn was TALK ONLY: no application file changed. Read this block first; it overrides "Nothing is deployed" in the block below.
- LIVE, read signed out only, nothing written (27 Nov 11:00–11:15 UTC): health 200; the page chunks hold "Jod banao", `links-show-switch`, "Line hatao", `display-name-edit`; GET /api/admin/links/jee-main and /api/admin/pictures/source-line/status → 401 (there); a GET on the POST/PUT doors auth/phone, auth/phone/signup, auth/pin, auth/pin/reset, auth/refresh, auth/logout, profile/display-name → 405 (there); /api/choice/bank, /api/choice/papers, /api/matched, /api/arena/ticket → 404 (not built); series 50 slots 2026-12-09 … 2027-01-27. CAUTION: the public series answer forces `ready` false and `set_id` null for a day that is not visible, so it does NOT say whether the AITS books are uploaded on live. /api/openapi 404 is by design. The app's server (public reads): /api/app/switches matched false; /api/matched 0 shifts; /api/choice/bank 401; /api/arena 200.
- ONE ACCOUNT TEST (test only): backend/tests/one_account259.py, 35/35, 27 Nov 11:01 UTC, under /root/p2/solo.sh, log /root/p2/one259.log (copy test_reports/one_account259.log), record test_reports/iteration_232.json (run by the builder, NOT the testing agent). Disposable database made and dropped by the suite itself; the app's own preview database counted before and after: identical (2 students, 6 sessions, 8 attempts, 0 question records, 4 operations, 252 sets). "The app" = an httpx client with no Origin / Sec-Fetch and its own cookie jar (as app book v3 Part 6 describes the app's server). NOT the real app server, NOT a phone.
  - Proven: sign-up on either side signs in on the other with the same id; 409 on a second sign-up; a number typed four ways = one account; a display name set on one side is read on the other; one attempt across both (start twice = the same attempt, answers both ways, one result, My Tests, Misfire ids `<attempt>:<question>`, try / done); PIN change and Forgot PIN keep the id and end the other sessions; refresh; sign-out per device; foreign Origin 403 origin_denied, no Origin let in; wrong PINs for a number counted together.
  - AS BUILT (tejas/phone.py, unchanged): per address (the hop left of Cloudflare in X-Forwarded-For; anything further left is ignored) 60 sign-ups + PIN changes + resets together per clock quarter hour, and 100 wrong PINs within 15 minutes → that address waits 15 minutes, RIGHT PINs too. Run with all app requests from one address: the 61st sign-up 429; after 100 wrong PINs a right PIN 429 (Retry-After > 800 s); a browser at another address untouched. If the app's production server reaches jeelive.ai through Cloudflare from one public address, every app student shares the two counts. WHETHER LIVE IS SO IS NOT KNOWN (asked of the app side). Session renewal is not counted. The capacity report's Cloudflare "Just a moment…" finding (one address, preview) is the same kind of risk at the edge.
  - App book v3 Part 6.2 says the app's Forgot PIN uses the website OWNER's reset because "the website has no public reset". The public door POST /api/auth/pin/reset exists since 15 Nov (commit e927036) and is on live. Asked of the app side: move to it, and say how the owner's reset is reached today.
- NOTE FOR THE APP AGENT: docs/app_reply_v3/WEBSITE_REPLY_V3.md (the reply to app book v3; kept OUT of frontend/public on purpose: it gives the sign-in limits). Decisions written in it under the owner's authorisation:
  - The website will build Student Choice's doors A/B/C and Matched's two doors exactly as app book v3 writes them. The sketches in plan/phase_HI_guide.md 6.6 and 7.8 (/api/choice/{exam}/…, /api/matched/summary, …) are dropped for the public contract; `exam` stays a parameter (universal rule).
  - History kinds will be `choice` and `matched` (today the door takes all | mock | pyq | chapter | practice and refuses anything else).
  - No `max_per_subject`; a made paper is not cut at 180 min (the owner's rule "75, aur koi seema nahi"); no rank on a made paper.
  - Matched: until the app adds fields, the 10-tag count goes into `tag` ("8 / 10 match"); proposed added fields `score` and `matched_tags` on a question of ours, `basis` (memory | official) on a shift.
  - A match that points at an All India day not yet ended is held back (the owner moved the Matched card to the first shift's day, 20 Jan, while the series runs to 27 Jan).
  - Matched needs public, non-expiring picture links; the website has none today (paper links are signed, two days at most).
- In app book v3 (2.4b) but missing from the guide's pocket list until now: the per-shift "Attempt all matched" paper of OUR matched questions, with `question_id` written next to each. Add it to pocket H7.
- STUDENT NAME: exists (My Tests › "Leaderboard naam", DisplayName.js, PUT /api/profile/display-name, names.py: 2–20, 3 changes a day; the owner can only remove: DELETE /api/admin/students/{id}/display-name). A phone account has no `name`; sign-up asks phone + PIN only. The owner asked for "a place to edit the student's profile name": ASKED which he means (a clearer place for the student / at sign-up, or the owner writing a student's name). Nothing built.
- THE WEBSITE'S RAPID FIRE MARK still says "coming soon on the app" (BottomTabs.js); app book 5.3 asks for a plain link to the app's /api/arena. Standing rule: no Rapid Fire change without the owner's word → ASKED.
- FOR THE OWNER ON LIVE (his own presses, told to him): "Line hatao" once when no live exam runs (its first run on real storage); the storage badge and one small upload before the AITS books (Packet E never ran on the real Supabase); upload both AITS books; "Jod banao"; look at his list; then the switch.
- NEXT when the owner says go (order unchanged): the Maths chapter-wise book through the app's reader and the join on the bench (file is here; Physics chapter-wise still not received) → C1c → AI trial H0 → …; Student Choice's doors and Matched as in the guide, with the app book's addresses. A fix for the one-address limit only after the app side's answers and the owner's word (it touches sign-in: load the clerk-auth skill's custom-auth recipe first).


## 2026-11-26, night: BUILDING HAS STARTED (owner: "I authorise you to take all the decisions"). Read this block first; it overrides the words "guide only, no code" in every block below. Nothing is deployed.
- Owner's 5 golden rules (26 Nov, 23:45 IST) are at the top of memory/PRD.md.
- Pocket S1, the printed address 'Source: AITS Mock 04 / Q68' is hidden from students (decision taken by the builder under the owner's authorisation: guide section 8, way 1 "Chhupao"):
  - tejas/book_pdf_worker.py: a crop asked with mask='source' paints the heading address white and answers `masked`. tejas/book_publish.py: source_questions asks for the mask; a published question keeps the address apart in `printed_source` (never in a student's pack: packs.seal has an allowlist) and its words go on without that line. tejas_core.py: `printed_address`, `without_source` (one pattern, the same as SOURCE in the worker; a test compares the two). tejas/attempts.py (delivered, results), tejas/misfire.py (view) and tejas/duplicates.py (fingerprint) use `without_source`, so papers and Misfire rows frozen before this are shown without the line too (they are not rewritten).
  - Hidden only when a HEADING line is an address ("… N / Q N"). A line of the question itself that begins with "Source:", and a heading such as "Source: JEE Main 2019 (9 Jan, Shift 1)", stay.
  - The Draft (Super Admin) keeps the line in its words, so nothing is lost for linking.
- Pocket R1, page reader: a picture a PDF places on a page but hides completely behind a clip path no longer counts as a picture of the page (tejas/book_pdf_worker.py `placed_images`). Found on the owner's AITS book 26–50: Mock 45 was held on page 2938 (Q46) with "crop boundary crosses text or a diagram". His two AITS books place 9,000+ such invisible pictures (leftovers of the tool that made the PDF). A picture that shows, whole or in part, counts as before; a turned page, or a page where the two readings do not agree, is read as before.
- Measured on the owner's real files (isolated databases, no AI): AITS 1–25 and 26–50 are 3,803 pages each; the app reads 50 mocks, 3,750 questions, every mock 75 (Maths 1–25, Physics 26–50, Chemistry 51–75; 20 MCQ + 5 numerical a subject), a key and a worked solution for each, 180 min, +4/−1. Upload to Draft: about 9 minutes a book on this machine. The line is printed once on every question and once on every solution; with the mask it is painted out of 7,500 / 7,500 pictures; 0 of 15,750 cut pieces carry it.
- Link without AI, measured: all 1,250 questions of the Chemistry chapter-wise Draft (as the app read it) meet their AITS question by the printed address alone: same type 1,250, same answer 1,250, same words 1,250; no address used twice; every AITS Chemistry question is used once. Maths (the app has not read this book; my own page scan): 1,250 addresses found, words the same for all (the 250 "differences" are the words "Numerical response" my scan kept), 4 answers differ only because my scan misread them. Physics chapter-wise book: not seen.
- Correction: an earlier custom scan said Chemistry had 1,203 rows and 13 different answers. Both were faults of that scan (it missed chapter 09 Solutions, 47 questions). The app's own Draft has 1,250 and no difference. No answer key was changed.
- RE-RUN DONE after R1 (26 Nov, 18:26–19:17 UTC, one suite at a time, logs /root/p2/r1_chain.log + /root/p2/d_regress.log + /root/p2/r1_*.log + /root/p2/d_reg_*.log): 48 suites, 1,684 checks, 1,665 passed, 19 failed. New suites: hidden_picture249 22/22, source_hidden248 30/30. Owner's real books through the real app: AITS 1–25 9/9, AITS 26–50 9/9 (all 50 mocks ready, Mock 45 included), Chemistry chapter-wise 11/11 (24 chapters, 1,250 questions, none held). The 19 failed lines are in 8 older suites (master_jee_series_iso181 7, book_publishing_rules_iso170 4, book_scale_iso171 3, get_ready_iso188 1, get_ready_iso189 1, media_warm_iso217 1, publish_fail_iso211 1, book_publishing_iso170 1) and each is the same line as in that suite's log of 24–25 Nov, before this work (compared line by line). They are old test faults, not fixed here. png_small218 was run with 5 pages a book (12/12); its full size run was not repeated.
- First run, before R1: 39 runs, 1,498 checks, 1,478 passed; of the 20 failed, 1 was Mock 45 (fixed by R1), 12 lines in 6 suites are the same lines as in logs from before this work, 7 are the old master_jee_series_iso181 test. png_small218 ran out of its 420 s (a timing suite; re-run with 5 pages a book). Runner: /root/p2/r1_all.sh -> /root/p2/r1_chain.log, /root/p2/d_regress.log; read-only scans of the four books: /root/p2/hidden_<tag>.log.
- R1 read-only scan of the four real books, finished 26 Nov 18:26 UTC (no database, /root/p2/hidden_<tag>.log, /root/link/hidden_<tag>.pkl): AITS 1–25 7,241 placed / 7,234 hidden completely / 7 kept; AITS 26–50 3,758 / 3,748 / 10; Chemistry chapter-wise 3,250 / 3,246 / 4; Maths chapter-wise 2,488 / 2,486 / 2. Drawing proof (page drawn with its pictures taken out = same outside the shown ones): 672 + 483 + 409 + 295 pages proven, 0 "PROOF FAILED". Not provable by drawing: 32 + 54 + 8 + 22 pages; every left-out picture on them is an inline picture with a box of no area (0,0,0,0), which cannot show anything. Reader effect over 1,975 pages with a hidden picture: 1,945 read exactly as before, 29 differ only in the count of pictures, 1 was held and is read whole now (AITS 26–50 page 2938); 0 newly held, 0 region changed.
- R1 does NOT change READER_VERSION (7): a Draft read before R1 is not read again by itself; a held mock needs the owner's "Dobara padho" after this code is live.
- NOT DONE in S1: tests that are ALREADY Live keep the pictures cut before this change (their whole-question and solution pictures still show the line; only their words are cleaned when shown). The app's hand-off says live has 81 chapter-wise tests / 3,750 questions (Physics 30, Chemistry 24, Maths 27), which are these books. Pocket S1b (next line) is built for this. Preview has no Live test made from a book (0), so it is proven on the owner's real Chemistry book in a disposable database, not on live data.
- Pocket S1b BUILT (preview only, NOT deployed): "Line hatao" in Super Admin › storage badge box (frontend/src/components/master/SourceRepaint.js; backend tejas/source_repaint.py; owner-only routes /api/admin/pictures/source-line/status|start|stop, listed in route_contracts.py).
  - What it does: for tests made from PDFs (sets with book_import_id; never a verified PYQ paper, never the cut pieces) each whole-question and solution picture is cut once more from the same PDF with mask='source'. It is switched ONLY when (a) the saved picture still has its recorded fingerprint, (b) the new picture differs from it inside the painted box alone (pixel compare, so pictures saved before and after the 23 Nov "make smaller" step both work), (c) the store gives the new bytes back. The new object is `<file id>.clean.png` beside the old one, in the same store (Supabase stays Supabase, Emergent stays Emergent, so the picture proof's "all in one store" still holds). The old object is never removed or overwritten; the file record keeps `source_mask.from` {path, sha256, size}.
  - File record marks: source_mask.state = cut (made after S1, nothing to do) | painted | none (no address in it) | left + reason (could not be proven: stays exactly as it was, listed for the owner with test · Q · sawaal/solution, tried again on the next press).
  - One run at a time on all servers (tejas_operations _id 'source-repaint', 600 s lease). Supabase away: the run waits and carries on by itself (jobs.wake_storage / jobs.maintenance call source_repaint.resume). "Roko" stops after the pictures in hand. Nothing is deleted anywhere in this code.
  - Picture number (tejas_operations _id 'picture-epoch', field n; only counts up): +1 after a test's pictures were switched. Every server then forgets its built picture parts (media._parts) and asset revisions: by a look every 5 s, or at once when a link signed under a newer number reaches it (no database read for that). Part links are named `…-{exp}-v{n}-{sig}.bin` once n > 0, so a CDN or a browser cannot answer a new link with a part it kept. While n = 0 (no repaint ever ran) link names and signatures are byte for byte what they were. A link handed out before the run still opens (it gives the new pictures from the server; a copy a CDN/phone already holds under that old address stays until it expires, at most 2 days). Hence the note in the box: run it when no live exam is on.
  - asset_revision of the affected questions changes (the picture's fingerprint changed), so the app loads those pictures again. The frozen paper (pack), the test record, scores and attempts are not written.
  - NOT covered: a report PDF a student already generated keeps the old picture inside it (reports are made once and reused); the owner's own "Try as student" copies.
  - For the app side (next hand-off): part links may now carry `v<number>-` before the signature; links are opaque, nothing else changes.
  - Tests: tests/source_repaint250.py 41/41 and the browser walk tests/ui_repaint250.py 11/11 (desk + 390 px; screenshots /app/.screenshots/ui250). 
  - WHOLE RE-RUN AFTER S1b: DONE 26 Nov 21:44–23:16 UTC, one suite at a time (/root/p2/r2_chain.log, /root/p2/r2_regress.log, /root/p2/r2_*.log). New and real-book suites: source_repaint250 41/41, hidden_picture249 22/22, source_hidden248 30/30, aits_real247 a 9/9 and b 9/9 (all 50 mocks ready), book_speed211 11/11, cut_cases210 41/41, reader_v7_edges213 OK, book_reader_regressions178 29/29, key_table_split190 12/12, png_small218 with 5 pages 12/12. Older suites: 42 suites, 1,580 checks, 1,560 pass, 20 fail. All 20 failing lines are the very same lines as in the logs from before this work (compared line by line: media_cdn_iso198 1, media_warm_iso217 1, get_ready_iso188 1, get_ready_iso189 1, publish_fail_iso211 1, master_jee_series_iso181 7, book_publishing_iso170 1, book_publishing_rules_iso170 4, book_scale_iso171 3). They are old test faults, not fixed here. No new failure.
  - FULL-SIZE RUN (tests/source_repaint_full251.py, the whole Chemistry book): PASSED on the second run, 26 Nov 23:30 – 27 Nov 00:45 UTC: 10/10 (/root/p2/c1_source_repaint_full251.log). Upload to Draft 247 s (24 chapters, 1,250 questions, none held); Draft to Live 1,327 s (all 24 chapters); "Line hatao" pressed once: 2,500 pictures, all 2,500 with the line, done in 1,220 s, none left, no failure; every picture switched to a new one beside the old one; no old picture removed or overwritten; every new picture differs from the old one only inside the heading 'Source' line, and that line is white; the tests themselves untouched; the picture proof of all 24 tests passes. Storage was the fake Supabase at the wire, so the seconds are this pod's, not real Supabase's. First attempt (a fault of the test, not of the app): upload to Draft 247 s (24 chapters, 1,250 questions, none held); then only 18 of 24 chapters went Live in 1,052 s, so the test stopped before "Line hatao" was pressed. The app's audit shows three "Master status → live" presses of 6, never the fourth; the likely cause is the TEST's own sign-in (15 minutes) running out during the walk, not the app. The test now renews its sign-in and checks every press, and that is the run that passed.
- Pocket C1a BUILT (preview only, NOT deployed): "Jod: ek sawaal, ek record", shown under Super Admin › exam › All India Test Series (guide sections 4.4, 5.2 key 1, 5.3, 5.4, part of 5.10).
  - Files: backend/tejas/question_link.py (the printed address, a question's own words, the locks; plain reading, no database), backend/tejas/question_records.py (collection `tejas_question_records`; owner-only GET /api/admin/links/{exam slug} and POST /api/admin/links/{exam slug}/run; one run at a time on all servers: tejas_operations _id 'question-link:<slug>', 180 s lease), frontend/src/components/master/QuestionLinks.js (mounted in features/admin/master/MasterType.js for a type of kind 'aits'), styles at the end of master.css, two indexes in tejas/db.py, two entries in tejas/route_contracts.py, router in server.py.
  - What a run does ("Jod banao" / "Dobara jodo"): reads the Drafts of every All India paper upload and every chapter-wise upload of that exam; one record per printed address (series + mock + question number; record id is made from them, so the same address is always the same record). A paper question that prints no address uses its paper's heading and its number. A paper copy and a chapter copy sit on one record only when the locks open: same kind, same answer (MCQ: the right option's words when the four options are four different readable values, else letter and option must both agree; numerical: compared as a number), same subject, words alike (0.80 of 5-letter runs; for MCQ the question above the options must be alike by itself, because many questions share the same four options). A lock that stays shut: not joined, state 'review', reason in the owner's words. The record keeps its own copy of the words (8,000 letters at most), answer, subject, chapter (number, title, printed name), places and question ids.
  - Never written by it: uploads, Drafts, pages, tests, files, attempts, jobs, accounts (checked by fingerprint in the test). Nothing is deleted: when every printed copy of a record goes away the record stays as state 'gone' with its words, answer and chapter. No AI.
  - The screen: six counts (records, joined in both, paper only, chapter only, for the owner, without an address), "made at … / a Draft changed since" line, a row for every paper (how many of its 75 are joined), the owner's list (address, reason, where the other copy is; first 50), the uploads that were read.
  - Measured on the owner's books as the app read them (no database): AITS 26–50 + Chemistry chapter-wise = 2,500 records in 0.21 s (2.9 MB); 625 of 625 chapter questions whose paper is in that half join, 0 for the owner; 265,000 wrong pairs of the same subject and kind: 0 joined; two different AITS questions are at most 0.72 alike in the sample (lock asks 0.80). AITS 01–25 was read again by the app (aits_real247 a: 9/9) and both halves measured together on 27 Nov: 3,750 records in 0.33 s (4.4 MB as stored); all 1,250 Chemistry chapter questions joined to their paper, 25 in every one of the 50 mocks, none for the owner.
  - NOT in C1a (next, in this order): C1b = chapter names of joined AITS questions in analysis, behind a switch; C1c = key 2 (word search for a question with no address), the owner's "Wahi hai / Alag hai" with both pictures, "Khud jodo", breaking a join, the run starting by itself after an upload (today only the button). The Maths chapter-wise book has not been read by the app yet; Physics not seen.
  - Tests: tests/question_link_unit252.py 33/33 (no database), tests/question_records_build253.py 15/15 (no database; both AITS halves), tests/question_records_iso254.py 36/36 (real app, disposable database: owner-only doors, one run at a time, every lock, changed answer, missing and misprinted address, upload deleted and uploaded again, another exam, Library). Browser walk tests/ui_links255.py + bridge tests/links_bridge255.py: 14/14 (desk + 390 px; screenshots /app/.screenshots/ui255; /root/p2/ui255.log). The two long real-book runs after C1a: source_repaint_full251 10/10, aits_real247 a 9/9 (/root/p2/c1_chain.log). The older suites: run once after C1a + C1b together, see the last line of the C1b block.
- Pocket C1b BUILT (preview only, NOT deployed): chapter names of joined AITS questions in the student's analysis, behind the owner's switch (guide 5.7 row 1, 5.8). Tests: see the last line of this block.
  - The switch: inside the "Jod" box (Super Admin › exam › All India Test Series), "AITS ke analysis mein chapter ke naam dikhao". Off as it starts. Owner-only PUT /api/admin/links/{exam slug}/analysis, body exactly {"on": true|false}; each press that really changes it is audited, and a press that changes nothing writes nothing (so the record of changes cannot be filled by repeated presses; presses at the same moment end plainly On or Off). It is kept on the exam's row in tejas_operations ('question-link:<slug>': show_chapters, names_mark). Other servers follow within 30 s.
  - What On does: when an analysis of an All India paper is built (tejas/analysis_api.py `load`), a question that has no chapter of its own gets the chapter name of its record. Only then do the existing analysis parts show for it: chapter-wise table, "Marks kis chapter se gaye", the Chapter column in Qs by Qs. Nothing is written into the paper, the frozen pack, the answers, the ledger or the score; the result page is unchanged; rank is unchanged.
  - Which record gives a name: one that is joined now (state 'linked'), or was joined and its chapter upload went away since ('paper' with chapter_ok true). A record on the owner's list ('review'), or one whose chapter copy was never proven against the paper's copy, gives none. New field `chapter_ok` on a record says so.
  - Older attempts: a record now remembers every question id it ever had (`seen`, new index question_record_by_seen), so an attempt on a paper from before its corrected version still finds its chapter. The record a question sits on now always decides first (function `names_from`).
  - Kept analyses: the cache mark gets one more part only while the switch is On, made from the names themselves; so Off = exactly the old mark (old kept analyses are used as they are), and On rebuilds an analysis once, and again only when a name changes.
  - NOT in C1b: the series hub's "weak spots across days" (it reads the frozen score summary, which has no chapter), Misfire's chapter filter, topic / level / tags (those need the AI pockets: C2). Records made by a "Jod banao" from before C1b have no `chapter_ok` / `seen` until "Dobara jodo" is pressed once (the real database has no record yet, so nothing to migrate).
  - Tests: tests/question_names256.py (real app, disposable DB: Mock 06 given a day and built, a student sits it, switch Off / On / Off, join broken and mended, corrected-version ids, doors, audit) 19/19. The switch inside the owner's browser walk tests/ui_links255.py: 17/17. New walk tests/ui_names257.py + bridge tests/names_bridge257.py (owner flips the switch, the student's analysis page is read: Performance, chapter table, Qs by Qs, top stats unchanged, Off again; desk + 390 px; screenshots /app/.screenshots/ui257): 16/16. All run 27 Nov 01:10–01:17 UTC, one at a time (/root/p2/c1b_chain.log). Small extra: on a phone the Qs by Qs card now prints the chapter after the subject when a question has one (QsByQs.js; before, a chapter was never shown on the phone card).
  - ONE-AT-A-TIME LOCK (new): every chain is now started as `bash /root/p2/solo.sh bash <chain> …`; solo.sh holds /root/p2/suite.lock and refuses a second start. Reason: at 01:03 UTC a chain shell was stopped while its suite was still alive and a new chain was started, so two copies of question_names256 ran together for about 2 minutes (each in its own disposable database; nothing of the app's own database was touched). Both were stopped and thrown away, their two databases were dropped by their own clean-up, and the suite was run again alone: that is the 19/19 above.
  - THE TESTING AGENT'S FIRST PASS (27 Nov, about 01:35–01:58 UTC) WAS CUT OFF at its time limit and wrote NO report file; its closing summary is not relied on. What its own logs show (/root/p2/t1_*.log, ui250.log, ui255.log, ui257.log), each run alone under the lock: question_link_unit252 33/33, question_records_build253 15/15, question_records_iso254 36/36, question_names256 19/19, source_hidden248 30/30, hidden_picture249 22/22, source_repaint250 41/41, ui_repaint250 11/11, ui_links255 17/17, ui_names257 16/16. Its new edge suite tests/question_names_edge258.py ended 8 of 12. The 4 failed lines, read one by one by the builder: (3, two lines) the test read the question list under a wrong key (the answer says `items`); (8) it changed the chapter name in a place the join never reads (the join reads the line printed on the Draft); (7) it counted the audit by a field the audit does not have, and expected a line for every press. None was a fault in what a student or the owner sees. One thing was tightened in the app because of (7): a press of the switch that changes nothing now writes nothing (before, every press wrote an audit line and a new time). The suite was put right and made harder by the builder (a real chapter-wise test is sat and its analysis is the same Off and On; the report PDF is read with the switch On / Off / On; six presses in a row and eight at the same moment; an exam where the join was never made): 22/22. After the change to the switch, run again alone: question_names256 19/19, ui_links255 17/17, ui_names257 16/16, question_records_iso254 36/36 (27 Nov 02:15–02:26 UTC, /root/p2/c1b_fix.log; runner /root/p2/c1b_fix.sh, copy in backend/tests/runners). The 54 older suites were then run once more after this change, one at a time under the lock (27 Nov 02:43–02:56 UTC, /root/p2/c1_regress.log; the 01:16 run's logs are kept in /root/p2/keep_0116): 1,918 checks, 1,898 pass, 20 fail; every suite's total and every failing line is identical to the 01:16 run and to the run before C1 (the same 20 old lines in the same 9 suites, NOT fixed); no new failure. solo.sh was put right too: it refused its own command when the command line named a test; it now looks only for a python process that is running a test, and still refuses while one is alive (both checked).
  - THE TESTING AGENT'S SECOND PASS: DONE, report /app/test_reports/iteration_231.json (27 Nov 02:30–02:40 UTC). It started the one chain under the lock and the suites' own logs (read by the builder afterwards, times match) say: question_names_edge258 22/22, question_names256 19/19, ui_links255 17/17, ui_names257 16/16, FIXDONE 02:39:47 (/root/p2/c1b_fix.log). Its reading of the code found no fault on six points (a press that changes nothing writes nothing; presses together leave no half state; nothing written into attempt, pack, test, ledger or score; Off = the old cache mark; a practice / chapter-wise attempt is never touched; the report PDF prints a chapter name as plain text). Screenshots at desk and 390 px: nothing broken. It changed no file. Afterwards: no suite or bridge alive; the app's own database has 0 question records, 0 link rows, 0 switch audits. WHAT THIS PASS DID NOT COVER: C1a's own suites and S1b's were run by the first pass only (logs, no report); the 54 older suites after the last change were run by the builder, not by the testing agent (02:43–02:56 UTC, same result as before, see above). Still not proven anywhere: real Supabase, real phones, the Maths chapter-wise book through the join, any load figure.
  - WHOLE RE-RUN OF OLDER SUITES AFTER C1a + C1b: DONE 27 Nov 01:16–01:30 UTC, one suite at a time under the lock (/root/p2/c1_regress.log, /root/p2/c1_reg_*.log; compared by /root/p2/c1_compare.py, copy in backend/tests/runners). 54 suites (the 42 of the S1b re-run + 8 storage suites, analysis_iso195 62/62, db_audit_iso194 71/71, test_integrity176_isolated 32/32, question_records_iso254 36/36): 1,918 checks, 1,898 pass, 20 fail. The 20 failing lines are the very same lines as before this work, compared line by line with the random request id taken out (media_cdn_iso198 1, media_warm_iso217 1, get_ready_iso188 1, get_ready_iso189 1, publish_fail_iso211 1, master_jee_series_iso181 7, book_publishing_iso170 1, book_publishing_rules_iso170 4, book_scale_iso171 3). They are old test faults, NOT fixed here, and must not be read as "all green". No new failure. The testing agent's pass for C1a/C1b: see the two lines above (first pass cut off, second pass iteration_231).
- After C1: the AI pockets, Matched, Student Choice's three doors (order in plan/phase_HI_guide.md section 11).
- Files kept across pod restarts: /root/pdfengine/aits/a.pdf and b.pdf (the two AITS books), /root/pdfengine/chemistry_chapterwise.pdf, /root/pdfengine/aits_maths.pdf, /root/link/ (scan and join scripts, real_a.pkl / real_b.pkl = the AITS as the app read it, draft.pkl = the Chemistry Draft), /root/aitsv_out/ (pictures looked at by eye).
- App side (their hand-off, version 3 of 26 Nov; there is NO version 4): docs/app_book_v3/BOOK.md is byte-identical to the newest download. Their Publish reached their server (browser Rapid Fire with the Misfires tab is live, by their word); new phone colours and Matched need a new Android build and a first iOS build; the 320 px title is already fixed. Owner's 10 screenshots are in /root/appbook/ (owner_shots2 = the last five: pages of the same hand-off + Misfire list + Student Choice "Aapka paper" sheet).



## 2026-11-26, evening: FOURTH and current version of plan/phase_HI_guide.md (guide only, no code, nothing deployed). Read this block first; it overrides every block below where they differ.
- Owner's fourth message (26 Nov): (1) use Emergent's Sol 6.1 / 6.2 as the fallback rung; (2) he made the AITS first, then had ChatGPT rearrange the SAME questions chapter-wise into new PDFs; the AITS must be read once and the chapter-wise linked without AI (he asked whether plain search can do it); only the level has to carry over; cost must not double; he has held back the AITS upload for this; AITS, chapter-wise and Matched are one question database in different PDFs; (3) build it universal: a second app (transcribed "Niche Life", probably NEET Live; ASKED, not confirmed) will be a copy of this code with another theme, exam, papers and content; its Super Admin must already have all of this and its content is read again.
- CORRECTION of the third version: its linking numbers were measured on the OLD library bank (78 tests / 3,900 q). That bank is NOT the AITS question set (old chemistry 1,150 vs new chemistry 1,250: 0 identical, best likeness 0.36). The owner was told.
- FOUND 26 Nov (read only):
  - Two chapter-wise books of the AITS collection are on this pod: /root/pdfengine/chemistry_chapterwise.pdf (2,527 pages, 24 chapters, 1,250 q = 1,000 MCQ + 250 integer; also in the preview DB as one Draft book, 24 chapter mocks, all ready, 0 issues, new look, question piece `q` on 1,250 of 1,250) and /root/pdfengine/aits_maths.pdf (title page says "CHAPTER-WISE MATHEMATICS, SPACED EDITION"; 2,530 pages, 27 chapters, 1,250 q). Physics and the 50-paper AITS PDF itself were NOT seen.
  - Every question prints three lines: "Question N", "Source: AITS Mock 04 / Q68", "CH 01 / chapter name". Addresses: chemistry 1,250 distinct, mocks 1–50, 25 each, numbers 51–75 (51–70 MCQ, 71–75 integer); maths 1,250 distinct, mocks 1–50, 25 each, numbers 1–25 each exactly once. The solution page prints the same Source line. The reader stores these typed words per question at upload (`tejas_book_mocks.questions.text`; `book_publish.SOURCE` already parses the line) and the typed worked solution per page region (`tejas_book_pages.regions.text`, sections Concept / Given / steps / Check / Answer / Insight / shortcut / mistakes).
  - Universal key model list (GET {proxy}/llm/models, list only, no question sent): 100 names; has gpt-6-sol, gpt-5.6-sol, gpt-6-astra, gpt-6-luna, claude-opus-5-5; has NO gpt-6.1-sol / gpt-6.2-sol (exactly 100 names came back; limit / page / after parameters returned the same 100; no call was made to those names). The earlier playbook consult did not list them either.
  - Word-search simulation (5-letter shingles of the question words, Jaccard >= 0.30, 0.12 clear of the runner-up, same type, same answer VALUE, one-to-one; a damaged second copy linked back): old bank 3,900: 3% damage 99.9% auto, 6% 99.5%, 10% 95.0%, 15% 56.1%; new chemistry 1,250: 98.9 / 98.6 / 94.1 / 54.2%; wrong links 0 in every run; 156 held-out questions with no twin: 0 wrongly linked. Synthetic damage, not two real PDFs. New chemistry has 9 questions (4 groups, "Match List-I with List-II") that share an identical lead-in; their whole text differs (my test cut the question part at the first "(A)", which in these questions is the List-I item, so the real linker must use the whole words). In the test the search sends them to the owner list; the printed address links them cleanly. The 71 "CH line touches a question piece" hits in /tmp/link/leak2.log are FALSE positives of that check (its case-insensitive search for "CH " also hit words such as "Which" in the first line of the question; checked on one example, chapter 1 Q43, whose piece starts at y 0.0898 while the CH line ends at 0.0741 and whose rendered piece shows only the question); the Source line touches 0 pieces.
  - Source-line exposure (owner told; his decision pending): solution crops contain the Source line 1,250 / 1,250; whole-question crops (`q_refs`, still built for every question) 1,250 / 1,250; website pieces (`c_refs`) 0 / 1,250; `accessible_text` (= the typed words incl. the Source line) is in the student test payload for book-published tests (ran attempts.delivered on a draft question shaped as publish shapes it; no Live new-look test exists in preview). The app packet documents only the whole-picture route, so the app may show the line inside the question (not verifiable here).
- DESIGN in the fourth guide:
  - One record per question, three faces (AITS paper, chapter test, Matched). Link keys in order: printed address (series + printed mock number + printed question number) -> locks (same type, same answer value, words alike) -> word search when no address -> owner list ("Wahi hai / Alag hai") -> "Khud jodo". Works from Draft and in any upload order; a chapter-wise book uploaded first creates records under the printed AITS addresses. Record keeps its own copy of words and solution, survives Library / delete; re-upload re-links without AI; changed words or answer go to a "badla hua" list.
  - AI reads each record once, tags (9 of 10 slots; chapter comes from the chapter book) + level, from picture + words + PRINTED solution; it does not write a solution for AITS-collection questions. Optional switch "AI se key bhi jaanchwao", Off. Chapter-wise costs 0 calls. Estimate (assumed 2,500 in / 1,000 out + second opinion 2,500 / 800; not measured): about $0.04 per question, about $150 for 3,750 (third version said $400). Real January papers unchanged ($400–700, AI writes solutions).
  - Ladder: rung 1 own OpenAI gpt-6.2-sol, rung 2 own OpenAI gpt-6.1-sol, rung 3 own Anthropic claude-opus-5-5, rung 4 universal key trying gpt-6.2-sol, gpt-6.1-sol, gpt-6-sol in that order (first one the key lists; today gpt-6-sol). The whole job can run with no owner key: gpt-6-sol + claude-opus-5-5 on the universal key.
  - Universal (golden rule 17): new code names no exam; subjects, counts, minutes, dates, tag-slot names, tag list, match threshold, real-paper structure labels, Student Choice minutes per question and maximum all come from per-exam / per-series settings; every screen sits inside the exam; routes use {exam}; every pocket's tests also run a made-up second exam. Old JEE-bound code is left alone and listed at handoff time (grep counts: built-in series id in 8 server + 12 website files; "JEE Main" in 30 + 21; brand name in 14 + 33).
  - Section numbers changed: 4 record, 5 link, 6 Matched, 7 Student Choice, 8 Source-line decision, 9 universal, 10 what stays safe, 11 pockets, 12 dates, 13 risks, 14 all remaining work, 15 app, 16 needs.
  - Pocket order now: S1 (only if he chooses "hide": strip the Source line from student pictures and words; touches book_publish.py in two places) -> C1 (records + link + "Jod" screen + chapter names for AITS; no AI) -> H0 trial (<= 150 calls, can run on the universal key) -> H1 -> H2 -> H3 -> C2 -> H4–H6 -> I0–I5 -> H7–H8.
- Notes for whoever builds C1 (not yet verified against a real AITS paper PDF, which was never seen): today's mock-heading pattern (`book_reader.MOCK`, used with `.match`) reads "Mock 04" / "Test 4" / "JEE Main Mock 04" but NOT a heading that starts with "AITS Mock 04"; a published set keeps `mock_number` = the mock's ORDER in the book, not the printed number; by the code (book_publish.py line 348) `original_number` is not removed at publish while `coverage_key`, `cut` and `source_regions` are, but no set published by the current engine exists in preview to confirm it (the existing sets carry no `original_number`); so the AITS-side address must be taken from the Draft mock (label + `original_number`) or the heading pattern must be widened. The link must compare the WHOLE typed words (minus the three header lines), not the part before the first "(A)". Scratch scripts and logs of the 26 Nov measurements are in /tmp/link (may not survive a restart).
- Waiting for the owner: approval of the guide; the Source-line decision (hide / keep chapter-wise Draft until the AITS ends / leave); ONE AITS paper PDF (the chapter-wise PDF is no longer needed; Physics welcome); permission for the 150-call trial; the real name and exam of the second app; the app's showcase screenshots and files; a memory-based paper if he has one. His own OpenAI / Claude key is optional now.


## 2026-11-26, later: THIRD and current version of plan/phase_HI_guide.md (guide only, no code). Read this block first; it overrides the Phase H / I block below where they differ.
- Owner's new decisions (third message of 26 Nov):
  - AI key is a setting with a fallback ladder: first ChatGPT Sol 6.2 or 6.1, then Claude Opus 5.5, then Emergent itself. Guide section 3: rung 1 own OpenAI key `gpt-6.2-sol`, rung 2 own OpenAI key `gpt-6.1-sol`, rung 3 own Anthropic key `claude-opus-5-5`, rung 4 Emergent universal key `gpt-6-astra` (builder's choice: the model already proven in this app). Names and order editable on a new Super Admin screen "AI ki setting". Permanent trouble (key rejected, balance over, model missing) closes a rung and work moves down; temporary trouble retries 3 times on the same rung. Second opinion always from the other company's model. Every record keeps the model that read it. Keys only through the secure secrets card, never in chat.
  - The 3,750 AITS questions are the same questions as in the JEE Main chapter-wise tests. He asked that the chapter-wise tests get the same card (chapter, level, all 10 tags) without a second AI call, and that the chapter-wise Analysis shows them. Guide sections 4.4 and 5: the AI record belongs to the question, not the paper; identity = fingerprint of the typed words the PDF reader already extracts (letters and digits, printed number removed; same idea as duplicates.fingerprint); exact match links by itself in both directions, a near match goes to an owner list (one tap), no match gets a card only on the owner's press "Inhe bhi padhao"; a differing answer key between the two places is flagged. Analysis overlay at build time behind its own switch (paper never written to; score and rank unchanged; kept analyses rebuild once): Qs by Qs gets chapter, topic, level, 10 tags; Difficulty gets the AI estimate labelled as such until 50 students replace it; the weak list groups by topic and subtopic.
  - He asked for one final guide holding everything discussed and all remaining work: section 12 of the guide.
- Pockets renumbered: H0 trial (preview only, at most 150 AI calls: each rung once, 20 questions by both models, 10 made-up twin / opposite pairs, fingerprint check on one AITS PDF + one chapter PDF if supplied), H1 AI route + "AI ki setting", H2 tag list, H3 AI reading + "AI ki padhai" screen, first deploy; C1 chapter-wise linking, C2 tags in Analysis (chapter-wise and AITS) + app packet; H4 real-paper upload, H5 matching, H6 approval screen, second deploy before 20 Jan; H7 student page / card / API (needs the app's showcase files), third deploy before 28 Jan; H8 NTA switch and April; I0–I5 Student Choice unchanged.
- Facts gathered on 26 Nov for this version (read only):
  - Model ids and prices read on the providers' own pages: `gpt-6.2-sol` text + image in, structured output, $2 / $10 per 1M tokens, Batch 50%; `claude-opus-5-5` $4 / $20 per 1M, image input. `gpt-6.1-sol` only from a web search. The Emergent playbook's universal-key list has `gpt-6-astra`, `gpt-6-sol`, `claude-opus-5-5` and does NOT list `gpt-6.1-sol` / `gpt-6.2-sol`, so Sol 6.2 most likely needs the owner's own OpenAI key; H0 tries one call. emergentintegrations LlmChat sends a non-Emergent key straight to the provider via litellm (`provider/model`) and sends pictures the same way for every provider (code read, not run). The app has only EMERGENT_LLM_KEY today.
  - Rough cost given to the owner as an estimate, not a measurement (assumed 4,000 tokens in + 4,000 out per reading call, 4,000 + 2,000 for the second opinion): about $0.10 per question, about $400 for all 3,750 AITS questions, $400–700 for the January real papers. Universal-key rate unknown.
  - Preview chapter bank per subject: Physics 29 tests / 1,450 q (1,218 MCQ + 232 numerical), Chemistry 23 / 1,150 (1,029 + 121), Maths 26 / 1,300 (1,151 + 149). An AITS needs 1,000 MCQ + 250 numerical per subject over 50 days, so the preview bank cannot be the same set as an AITS (numerical too few, Chemistry 1,150 < 1,250). Live bank not seen. The owner was told.
  - Fingerprint of the typed words over those 3,900 questions: 3,900 distinct, no two alike; question part only (options cut off): 3,898 distinct, 2 too short. Sample of 60: likeness to the nearest different question in the same subject: middle 0.43, 90th percentile 0.77, highest 0.92. Hence near matches are never linked automatically. An AITS PDF and a chapter PDF of the same question were never compared (none in preview).
  - Live, public: /api/series/all-india-jee shows 50 days 9 Dec–27 Jan, all upcoming, none with a paper showing ready. /api/admin/master/pictures/x/retry is 404 on live (Packet E part 2 not deployed); /api/admin/storage/health and /api/ceo/v1/summary answer 401 (exist).
  - Analysis: level comes from student results at 50 attempts (65%+ Easy, under 35% Tough), then the paper's own tag or a hint (class_stats.hints_for), then an early level at 10; analyses are cached 14 days with a mark (analysis_api.load) that will need the card version added.
- Still needed from the owner: approval of the guide; permission for the 150-call trial; his OpenAI key (and Anthropic key if he wants) through the secure card; one AITS paper PDF + one chapter-wise PDF holding some of the same questions; the app's showcase screenshots and files (before H7 and I4 only); a memory-based paper PDF if he has one.
- One consequence the owner was told (risk 12 in the guide; his call, the machine blocks nothing): AITS questions are already open in the chapter-wise tests, so a student who did chapter-wise has seen them before the AITS day.



## Owner's Phase H "Matched" and Phase I "Student Choice" (2026-11-26, talk only; nothing built; guide written; the owner's decisions of 26 Nov are in the next lines)
- GUIDE (read first): plan/phase_HI_guide.md. Guide only, no code. Next: the owner sends screenshots and files of the app's two showcase screens; the guide is then re-edited so website and app use one API contract; build only after his approval.
- Owner decided on 26 Nov (these replace the "undecided" list below where they differ). H: a match needs the same chapter, topic and mix of subtopics, the same formula and the same solution path ("soul"); the full question and full solution of every question are stored, not only a card; every shift is matched against all 50 days; an approval screen with pass one / pass selected / pass all; two upload places per shift, memory-based first and then NTA; he will add his own ChatGPT or Claude key if needed. I: the pick list shows the full question without options or solution; time = 80 min per 25 Maths, 60 per 25 Physics, 40 per 25 Chemistry questions; no rank but the normal mock analysis; at most 75 questions, no other limit.
- Memory items are named Phase J–N in the guide: J parked student features (Galti Notebook exists as Misfire since 21 Nov and is missing from the app packet; Subject Rank and the Seekh Reminder on the get-ready screen are not built), K chapter and level tags + mock-to-mock trend, L storage (rest of E, F, G), M PDF Engine 2.0 Phase 2/3, N load test, CDN and owner-side items.
- FINAL GUIDE (second version, 26 Nov) replaces the first one in the same file; its sections are 0–11. The first version's 22 open questions are closed: the owner answered some and told the builder to decide the rest himself (marked "Maine rakha" in the guide).
- Owner decided in his second message of 26 Nov (these override anything older below):
  - Match rule: every question gets at least 10 tags; a real-paper question matches an AITS question when 7 or 8 of the 10 tags match. Guide: 10 fixed tag slots (chapter, topic, main subtopic, second idea, main formula, supporting formula, solution path, deciding step, what is asked, set-up); threshold is a setting, default 7. Matched shows the count and the matched tag names.
  - A match from an AITS day that came after the shift still counts and is shown like any other. No extra line.
  - Subject Rank and Seekh Reminder are NOT to be built. Phase J is closed.
  - AI is the priority. The owner is holding back the AITS papers until the Super Admin AI section exists, so that the AI reads each paper at upload: full question, full solution, 10 tags, level. AITS Day 1 is 9 Dec 2026. Pockets H0 (trial, at most 150 AI calls, preview only), H1 (tag list), H2 (AI reading + screen) come first, then the first deploy. He was told: if the section is not live in time, upload anyway; older papers are read later.
  - Student Choice list shows only the question piece that the new-look cutter already makes (part `q` of `c_refs`), one picture per question, no option pictures. Builder's choice for old-look tests: numerical questions show their picture, MCQ show the typed question words with the options cut off.
- Design rules written into the guide for "one thing must not break another": new files and new collections; every new feature has its own switch, Off by default; existing files touched only at a named short list (server.py, route_contracts.py, db.py, one guarded line in jobs.maintain, MasterType.js, HomeParts.js, ExamHub.js, one analysis file); Student Choice mocks are kept outside tejas_sets and start through their own route; pocket I0 is read-only (the 25 lines in 14 files that work from an attempt's set_id). A deploy ships the whole preview, so the first deploy also carries Packet E.
- Misfire and the app (checked 26 Nov): live jeelive.ai answers 401 on /api/my/misfire and /api/my/chapters (the routes exist) and the live bundle has the /misfire page. The app packet in docs/ never mentions Misfire and the app server publishes no API list, so whether the app's Misfire reads the website's route is NOT verified. The owner was given a one-minute test.
- Still needed from the owner: approval of the guide, permission for the 150-call trial, the app's showcase screenshots and files (needed before H6 and I4 only), and a memory-based paper PDF if he has one.
Naming: these are the owner's product phases, not sections H / I of the storage plan in plan/plan.md. Phase H takes over the "Phase G: AI reading of the question bank" talk further below.
- Phase H as the owner said it: (1) the day after the All India series ends (28 Jan 2027) the dashboard series card turns into "Matched"; the app team has already built a showcase screen. (2) In Super Admin an AI reads every All India series question with its options, answer and solution (50 days x 75 = 3,750), and what it learns is kept in the database, because an agent session ends. (3) Under the series, a place to upload the real JEE Main 2027 papers by attempt and by shift. (4) The AI reads each paper and writes detailed solutions. (5) Question-wise matching of each shift's 75 questions against the 3,750; shown on the website and supplied to the app.
- Phase I as the owner said it: from the JEE Main chapter-wise bank only, a student picks chapters (any mix of subjects), a count per chapter or one total, sees the chapter-wise question list on the next page, ticks questions himself or presses "Select Random", and builds his own mock. The app has a showcase; Super Admin needs its side.
- Found by reading on 26 Nov (preview only; live unknown): the chapter bank is 78 JEE Main chapter tests x 50 = 3,900 questions (Physics 29, Chemistry 23, Maths 26 chapters), each with a picture, typed words, options, answer, worked solution and `topic` = chapter name; no level on any; all 78 sit in the Library in preview. No series paper exists in preview, so a real series paper was not looked at. AI: one gateway (`astra.py`, 300 calls a day unless a limit is set), a two-pass solve-and-check exists, automatic solving is switched off in code since 22 Oct (`AI_SOLVING_PAUSED`), and nothing compares questions by meaning (`duplicates.py` matches exact words inside one section and subject). An attempt copies its questions when it starts, so a personal mock would not change under a student.
- Raised with the owner, undecided: what counts as a match (same question with new numbers / same concept and method / same chapter only; the last would make every shift 75 of 75); owner approval of every match; JEE Main 2027 session 1 is 20-24 and 28 Jan with two shifts for Paper 1 (read on 26 Nov in NTA's public notice of 24 Oct 2026; the Paper 1 days, the session 2 dates and the answer-key date are not in that notice) while the series runs to 27 Jan, so only series days before a shift should count and a day that has not opened must never be shown; where the papers come from, when, and with or without the key; AI cost not measured, trial on one paper first; for Student Choice: how much of a question the pick list shows, time and marking, no rank, repeats, limits, which chapters are in the pool.
- Asked the owner for: screenshots of the app's two showcase screens (they decide which fields the API must give).


## Super Admin storage machine: what is left (2026-11-26; plan/plan.md, memory/HANDOFF_2026-11-25_SUPER_ADMIN_STORAGE.md)
- Live since 25 Nov: Packets A–D. Preview only, NOT deployed: Packet E steps 1–4 (picture proof for a PDF mock, a written mock, and a built test switched on again).
- Backlog only, by the owner's word on 26 Nov ("old data is not needed"): copy of old Emergent pictures to Supabase before Live. What he was told: an old test whose pictures are split between the two stores stays Live if it is Live, but cannot be switched on again once it is switched Off, sent to the Library or taken off its day; the badge's "Purani files › copy" may make it whole (untested, and it also copies PYQ files); new tests cannot split while Supabase stays set up; the number of split tests on live is unknown.
- P1: "Pictures ki poori jaanch" button (full read + fingerprint in the background; reports only, never switches a Live mock Off).
- P1, owner to decide: for a written Draft going Live, keep the reason on the row with Dobara chalao (today a 12-second note).
- P1: one run of the proof against real Supabase for a written photo and for a test switched on again (so far only the PDF path was run on real Supabase).
- P2: the older doors (paper import, chapter book, book "resume mock", automatic import) refuse with the reason but keep no row line and no retry.
- P2: `tests/master_jee_series_iso181.py` still asks for 1 and 5 Dec (the JEE series starts 9 Dec): 3/10 since the dates changed; the test needs new dates, not the app.
- Then Packet F (per-mock fallback to Emergent after 5 minutes or on the owner's press, never a split mock) and Packet G (owner-controlled Emergent → Supabase move with byte + hash check).
- Deploy only when the owner writes exactly `deploy`.



## Owner's "Phase G": AI reading of the question bank (2026-11-25, talk only; nothing built; needs approval)
Not the storage plan's Packet G (owner-controlled Emergent → Supabase move). The owner named this work "phase g" and asked to do Packet E first.
- What was found by reading the code and the preview database (not reproduced on a live student screen):
  - Chapter-wise PDFs: the chapter name is read (printed heading or PDF bookmarks) and saved on the test (`chapter_title`, `chapter_subject`), but `book_publish` never writes `topic` on the questions. Analysis groups by each question's `topic`, so students see the subject and no chapter.
  - Levels: `analysis_rules.difficulty_for` uses student results (50 attempts; 65%+ correct Easy, under 35% Tough), then the paper's own tag, else "Not rated". `book_ai.py` saves a fixed `'difficulty': 'Moderate'` for AI-written solutions, which then shows as the paper's own level.
  - The PDF reader uses no AI (preview: 2,527 pages read, 0 by AI). The duplicate alert (`duplicates.py`) matches exact words only.
- P1, no AI: copy the chapter name of a chapter-wise test onto its questions (`topic`), new and already-built tests; Analysis then shows the chapter. Full mocks stay without chapters.
- P1, no AI: remove the fixed "Moderate" (store no level there) so it is not shown as the paper's level.
- P1, AI, needs approval + cost trial on ONE chapter first: one reading pass over every question (picture + words) saving a card per question: chapter, concepts, type of calculation, level estimate. Levels shown as an estimate until student data replaces them.
- P1, after the real JEE Main paper is supplied (owner said: session on 25 Jan, paper a few days later): AI reads each real question, shortlists from the cards, compares the top few, the owner approves each match, then students see "we had this question".
- Owner can also set level and chapter by hand in Master (already listed under Analysis 2.0 Phase 2).
- Open questions for the owner: a screenshot of the Analysis screen that shows the wrong thing; whether the books print "Level 1 / Level 2" headings; approval of the one-chapter trial.


## PDF Engine 2.0 — next (2026-11-21)
- P1 Phase 2 (needs owner approval): "chipke hue" options (5 held questions in the unboxed books), app guide + PDF format guide, diagram beside options / option on next page / two-column pages, scanned PDFs without AI, plain-word options as real text, "dobara padho" for old Drafts, solution pictures trimmed the same way, JEE Main PYQ in the new look.
- P1 Readability on phones: wide question pictures start small at 390 px (zoom button fixes it); consider a bigger starting zoom or a hint.
- P2 Speed: boxed 2,527-page book scan ~7 min (old engine without boxes ~5.5 min); measure upload → Draft time inside the app on preview.
- Stale suite expectations to refresh: master_iso181 (JEE series 50 days, AITS type on the exam page), structure_iso173 (AITS student section).


# Analysis 2.0 Phase 1 (2026-11-19)
- DONE (preview): website 8 sections + Comparative + Leaderboard + Solutions cards + (i) texts styled and browser-checked; PDF report with cover/contents/charts/journey; app packet addendum /downloads/jeelive-app-update-2026-11-19.zip.
- P0: deploy when the owner says "deploy". After deploy, tell the app team the 19 Nov addendum is live (it says "preview only").
- P1 (Phase 2, needs approval): mock-to-mock trend (last 5), owner sets Difficulty/chapter tags in Master, subject-wise Rank and Percentile, Galti notebook.
- P1 (Phase 3, needs approval): 1 to 2 lakh load test, owner paper report, target score follow-up.
- OPEN (owner's call): an isolated test database from an earlier session is still on the preview MongoDB: tejas_isolated_book170_436fa878 (14 synthetic TEST_ students, written 13:38–13:42 UTC on 19 Nov, nothing running against it, not the app database). This session did not create it, so it was not removed. Drop it only if the owner agrees.
- P2: analysis.py still has an unused old build_analysis (analysis_build.py is the live one).

# Rank 6 tools + Mission share gate + result sparkle + Dream college (2026-11-18)
- DONE (preview, iteration_199/200): public /rank with 6 jewel tools (Rank predictor, Percentile se rank, Target marks, College predictor JEE/BITSAT/COMEDK, College compare, Dream college), PDFs, WhatsApp share; Mission page + share gate after every fresh submission; result sparkle (40%+ or own best); Dream College Meter on Rank, Results (full mocks) and Home.
- DONE 2026-11-19 (preview, iteration_201): Rank restyled to the app's look and design notes (black-metal jewel tiles, tool-colour form bands, purple College summary, metal Rank Card, numbered medal coins); Mission count-up 1.2 s + 'Aapka impact card par dikhega' note.
- DONE 2026-11-19 (preview, iteration_202/203): app hand-off pack applied. Rank/Mission/Dream come live from the app server via backend/tejas/app_connect.py (local data deleted, pack connect_check 22/22). App Dream College Meter + chart, app card stat boxes, the app's 'Dream unlocked' WhatsApp picture card for a crossed dream (Dost ko dikhao).
- P0 after deploy: on live jeelive.ai, sign in as a student and check Mission (/api/mission/me) and Dream (/api/dream) load from the app server (cannot be checked in preview).
- P1: deploy when the owner asks. P2: signed-out visitors see no bottom tabs/Rapid Fire mark (tabs show only when signed in). P2: share gate is per browser (localStorage) like the app's per-phone lock; BITS seat cell in compare shows a dash (no seat data).
- WAITING on owner: Rapid Fire Play Store link (then make the gem/tab/card open it). Rapid Fire stays a non-clickable picture until then.

# App theme + navigation (2026-11-18)
- DONE (preview, iteration_198): light default + dark switch, phone bottom tabs, Home like the app, My Tests chips, player/results/analysis re-themed.
- P1: deploy when the owner asks. P2: light-mode polish of admin/Super Admin screens (not re-themed by hand).

# Analysis 2.0 + sign-in limit + capacity (2026-11-18)
- DONE 2026-11-18: jeelive.ai serves the new code (/api/media/probe.bin 200). Still check on live: sign-in counts only wrong PINs and the 401 message shows tries left.
- P0 (app team): build from /downloads/jeelive-app-update-2026-11-18.zip (docs/app_packet/APP_UPDATE_2026-11-18.md), P0 items first: picture text, time capture, Analysis 2.0.
- DONE 2026-11-18 (preview): Leaderboard name field on My Tests profile box. P1: deploy; consider a "Set your name" link in the leaderboard/analysis when the student has no name.
- P0 (platform support, owner sends docs/SERVER_SIZE_REQUEST.md): Cloudflare must not challenge /api calls from shared IPs; ~24 workers + 8 vCPU DB for 1 lakh, ~48 + 16 for 2 lakh; ask how many workers run per pod.
- P0 (owner action): CDN links are built (preview). Set up a pull CDN for https://jeelive.ai/api/media/* (docs/CDN_SETUP.md), save its address in the MEDIA_CDN_URL live slot (secure card opened 2026-11-18), then deploy; after deploy `curl -I <cdn>/api/media/probe.bin` twice must show a HIT and `x-media-cdn` = the CDN address. Without it pictures still come from the server.
- P0 (deploy): picture questions now send `text: ""` (player + results) so the app stops showing machine text under the picture; confirm on the app after deploy.
- P1: RedOS app should switch from /assets/pack to /assets/links (APP_INTEGRATION.md §15). Results-page review pictures still load privately one by one (lazy, not the start rush).
- P1: TEJAS_INFLIGHT_AUTH (4) caps sign-in at ~50–60/s per process; size with cores. Read lane 16 gives 'busy' in pack/result bursts (website retries).
- P1: class_stats rebuild is O(finishers) (~5 ms each, ~8 min at 1 lakh); make it incremental.
- P2: tests/test_iter156_pin_hour_budget_isolated.py tests the removed hourly budget; replace with tests/wrong_pin_iso197.py. analysis.py still has an unused old build_analysis (analysis_build.py is the live one).
- P2: Comparative waterfall '+0' step has no label; sticky result tabs cover a block title while scrolling (cosmetic).


# Owner editing power (2026-11-16)
- P0: User said "Deploy" on 2026-11-16; deploy queued (deployer job bcd75d41-4661-4f5a-bead-654e0ffe34d2), outcome not yet confirmed. Carries edit questions, typed options, upload resume, Library Delete, Live/Off switches.
- P0 after deploy: owner re-uploads the 33 MB AITS PDF; if it stops, note the part number shown.
- P1: Editing a question of a paper that is already Live / has a day (built set) still needs a corrected version; not built.
- P2: Platform file storage cannot delete file bytes (DELETE 405); Library Delete removes database records only.


# Simple PIN (2026-11-15)
- P0: User said "Deploy" on 2026-11-15; deploy queued (deployer job bcd75d41-4661-4f5a-bead-654e0ffe34d2), outcome not yet confirmed. Carries Forgot PIN, fresh start migration and Library work. After deploy: check /api/auth/pin/reset is in the live openapi, Library on live, JEE Main PYQ still shows its papers, and the app agent switches its Forgot Password screen to it.
- P0 (owner action): send docs/SERVER_SIZE_REQUEST.md to platform support.
- Live read-only report (2026-11-15, deployer): healthy. Last 5 deploys succeeded, serving dded31fd (12:29Z). 2 pods, 0 restarts/OOM, tier_4 Elite, CPU req 2/limit 4, mem 8/16 Gi per pod (earlier "2×1 vCPU" note was wrong). Cron maintenance 200s, 189 runs in 7 d, first nightly repair done. 24 h: one 503 on a studio asset, no 500/502/504. Largest collections: book_pages 8,962, question_solutions 7,100, files 5,564. 14 student profiles (1 new in 7 d). Not visible to the deployer: per-pod CPU use, slow requests/520s (no latency in logs), app-vs-web User-Agent, DB byte size, slow queries, backups (ask platform support/Atlas).
- P1 (open choice): no guard stops an outside PIN reset during a student's running live paper; add one if the owner asks.
- P2: Archiving single tests by id does not move their source PDF to the Library (only section/fresh start do), so such a PDF never shows "Back from the Library".
- P2: Existing students pay the old 196 ms PIN check once on their first sign-in after deploy.
- Phase 2 (separate approval): staged load test, overload waiting line, 100 MB streaming upload, faster large PDFs, decimal answers, open browser checks, history lookups at 1 lakh.


# Master Phase 1 (2026-11-15)
- P0: Wait for the user's go-ahead before deploying Master to jeelive.ai. On deploy the sets index series_date_1 is replaced by series_day_unique (done at startup by db.indexes()). The same deploy runs the one-time fresh start on production (only JEE Main PYQ stays; every other test, the 62-day JEE series papers and uploads go to the Library; series dates kept). After deploy: check the Library on live and that JEE Main PYQ still shows 30 papers.
- P0 after deploy: owner makes one real PDF upload and one written mock on live; ask for a screenshot if anything fails.
- P1: Not yet seen in a real browser (backend suite only): replacing mocks with a new PDF end to end, Library restore, a series day while it is open, and photo / Excel file bytes sent by a real browser.
- DONE 2026-11-15 (preview): general chapter reader (headings, bookmarks, owner-marked starts, subjects) and Draft preview (Try as student). Deploy only with the Master go-ahead.
- P1: Results page after a private preview links back to the exam, not to Master (cosmetic). The student-facing source line of PDF tests shows the upload file name; ask the user whether to hide it.
- P1: The mobile app must read GET /api/series to show series cards for new exams (docs/APP_INTEGRATION.md section 14).
- Phase 2 (needs approval): next year's series and archive of the old one; add or change a written question inside a PDF mock; copy a mock or move it to another exam; search and filters; drag to reorder; confirm many numerical questions at once.
- Phase 3 (needs approval): scanned and two-language PDFs; a reviewer per exam; per-mock report; change history.


# Active roadmap


## Chapter-wise solutions reader (2026-11-16)
- P0: Deploy when the user says "Deploy". After deploy every unpublished PDF is re-read automatically by reader v4 (published papers and owner repairs kept); 'bitsat maths final' should show 31 ready chapters + Mathematical Induction held for Q37/Q38 crop.
- P2: a published old-label mock that owns only part of a bookmark chapter leaves that chapter held after a plan switch (not the case on the live book).

## Simple start + get-ready + AITS results (2026-11-16)
- P0: Deploy when the user says "Deploy" — the live site still has the slow "Check my device" until then.
- Note: AITS solutions now open during the live day (owner's choice); a student who finishes early can share them with later starters.

## AITS dates + owner early access (2026-11-16)
- P0: Deploy only when the user says "Deploy". On deploy, the one-time JEE dates job runs on live: series becomes 9 Dec 2026 – 27 Jan 2027; live papers on 1–8 Dec (or after 27 Jan) lose their day and show under "without a day" for the owner to give again.
- Known minor: anonymous GET /api/sets/{id} still 404s for owner early papers (UI uses /api/my/sets/{id}, so no effect).

## Super Admin content management (2026-11-14)
- P0: The user asked to deploy on 2026-11-14. The deploy was dispatched (job bcd75d41-4661-4f5a-bead-654e0ffe34d2); the outcome is not confirmed yet. On the first production start, cleanup_once() moves BITSAT mocks + chapter-wise and JEE Main chapter-wise into the Library (PYQ untouched). After the deploy, check /super-admin/library on live and that the BITSAT/JEE Main PYQ sections still show their papers.
- P1: In AITS books whose numerical questions have no "Numerical/Section B" heading, every numerical question is held. Each one then needs one Held-fixer save. Option: a bulk "these are numerical, keys as printed" confirm for each mock.
- P2 (cosmetic): ReadyAction uses the native date-time input; the shadcn date and time picker could replace it.
- Waiting for content: new BITSAT mocks, chapter-wise and PYQ, and new JEE Main chapter-wise (the user will supply them).


## Native mock-book reader (2026-11-14)
- P0: Deploy the reader fix only on the user's go-ahead. After deploy, the live 4,481-page JEE book re-reads by itself (READER_VERSION changed; recover() picks it up). Owner repairs and published-mock pages are kept; no AI is used. Then check on live: expected ~35/50 mocks ready and ~19 questions held for review.
- P1: The 19 held JEE questions (mostly Q20/Q45/Q70, last question of a section) need the owner's quick check in Attention Needed: the print does not show their options/answer type clearly enough to publish safely.
- P2 (cosmetic): 2 crop pairs (Mock 7 p543, Mock 49 p4305) where a tall bracket physically overlaps the line above; a straight cut cannot separate them.


## 1-lakh simultaneous exam (2026-11-14)
- P0: Deploy (integrity + speed + 15-min start window) dispatched 2026-11-14 on the user's "Go Live". Confirm live build, then that the first maintenance run fixed 13 orphan ranking entries, 7 orphan score records and retried 1 report job (Super Admin › Overview › Data health).
- P2: Instant score means a student who submits early can learn whether single answers were right while late starters are still writing (inherent to the user's choice). Option: hide the topic breakdown until the end.
- P2 (cosmetic): make the live score number larger on the results card.
- P0 (infra, needs platform/Emergent support, not code): measured CPU per student over a 3-hour JEE paper is about 0.9–1.25 CPU-seconds (150 saves, 75 visits, start, submit, grade, results). 1 lakh students need about 10–12 vCPU of backend on average and ~10 vCPU to admit everyone within 2 minutes, plus a MongoDB tier for ~1,400 answer writes/s. Production today is 2 pods x 1 vCPU limit: about 10,000 starts per minute and roughly 16–22k students sitting the exam at the same time. Ask platform support for more replicas/CPU (or autoscaling) and a larger DB tier, then run one staged load test on that setup before a 1-lakh event.
- P0 (infra): Cloudflare 520 / 30 s hangs on live remain an edge issue outside the app.
- P1: For fixed-end live exams, open a start window (e.g. 15 min) so starts spread out; a student delayed at start loses time because deadline = min(start + duration, exam end).
- P1: Admission control rejects (503 + retry) rather than queueing; under overload a few saves can retry for 30+ s (client keeps local drafts). Consider a short bounded wait queue.
- P2: Session cache eviction is per pod; another pod may accept an old session for up to 10 s after logout/PIN change.


## Organised Super Admin (2026-11-14)
- P0: Production deploy dispatched 2026-11-14 (user-approved; job bcd75d41-4661-4f5a-bead-654e0ffe34d2), outcome not yet confirmed. After it is live, check /super-admin on live, built-in exams/sections seed (3 exams, 7 sections) and one phone preview link (then turn it off).
- P0 (carried): confirm on production that a real combined-book upload reads and processes (stall fix deploy outcome was pending).
- P1: Toasts at top centre briefly cover the admin breadcrumb (cosmetic). Import schedule form uses native date inputs.
- P1: Visibility cache is per process (5 s TTL, refreshed on structure/start/detail/list calls); multi-pod hide/show may lag a few seconds on list endpoints.
- P1: Obsolete old suites (book_publishing_iso170, rules170, scale171, bridges 170/171) assume auto-publish; replace with structure_iso173 / structure_imports_iso174.
- P2 (from QA174, optional): QR code in the phone preview dialog so the owner can scan instead of copy.
- Phase 2 (separate approval): tags/filters, bulk move, multi-book queue, section scheduling, hard scans/bilingual, layout profiles, All India direct upload. Phase 3: per-exam reviewer assignment, quality/usage reports, bulk scheduling.


## Book publishing (2026-11-13)
- UPDATE 2026-11-13 late night (overrides the lines below where they differ):
  - P0: The stall fix has never been deployed. No deploy run of any status exists after 10:25:43Z on 2026-11-13 (deployer); the fix was saved 19:48–20:33Z. The user approved the deploy at 22:05Z and it was dispatched about 22:13Z; outcome pending. Then confirm the live bundle contains "Connection problem on part".
  - P0: The fix files are uncommitted in git (HEAD e602cf1 is older). Make sure a checkpoint exists before any deploy.
  - P0: No signed-in session has called /api/admin/books* on production and there are 0 books there. Get one real upload done by the owner (/owner-login, email + password) and a screenshot with the time if it fails.
  - P0: maintenance cron approved by the user (22:05Z); WEBHOOK_CRON_SECRET added in preview and verified there (dispatcher 200, 2 expired preview attempts closed and graded, endpoint checks 7/7). After the deploy, confirm on production that the key exists and that POST /api/cron/maintenance arrives with 200. Expected first-run effects: 13 expired attempts closed (11 with no answers), 12 submitted attempts graded, 1 old report job re-dispatched. Unknown until then whether a production dispatcher is scheduled at all.
  - P1: Stale-tab error page. The edge returns the HTML page (200) for a missing /static/js file, so a tab opened before a deploy shows "We couldn't open this screen" on its next screen change. Possible fix: reload once automatically when a screen file fails to load. Not confirmed as the page the user saw; not approved yet.
  - P1: Slowness not reproduced. All stalls measured from the preview pod fell in one two-minute window in which unrelated hosts stalled too (17 of 20 in the same second), so the pod cannot be used to judge the site. Needs a screenshot with the time from the user, or edge analytics from platform support.
  - P1: 100 MB PUT to real object storage unproven. Storage has no delete API; ask before running a probe that writes there.

- P0: User deployed on 2026-11-13; live serves the new build (routes + bundle checked from outside, no login). No real publisher PDF has been run in preview (0 books) or on production (deployer reports 0 books). Validate with one real owner-supplied PDF; pod memory headroom for a 100 MB upload on production is unmeasured (preview peak ~580 MB RSS vs 4Gi limit).
- P0: Redeploy needed. Production still has the stall: any book over 340 pages stops reading until the owner presses "Retry saved work" (each press gives 340 more pages). Fix is in preview, tested 270/270 in isolated DBs. Deploy only on the user's word.
- P0: WEBHOOK_CRON_SECRET missing in preview and production, so scheduled maintenance never runs (expired attempts are only closed when someone opens them; interrupted jobs are not recovered after a pod restart). Needs the user's go-ahead because it changes production behaviour. Follow the scheduled-recurring-tasks skill.
- P0: Unknown whether the production container permits the PDF sandbox (chroot + seccomp as root). Watch the first real upload there.
- P1: User's "site slow / error page" not reproduced. Ask for a screenshot with the time; edge analytics need platform support.
- P1: receive() joins all parts in memory and put_object sends up to 100 MB in one request with a 120 s timeout; real object storage has only been proven with files up to ~18 MB. Test one large real file in preview.
- P2: /health on live returns the SPA HTML with 200, not a health check; the real probe is /api/health.
- P1: Owner login is email/password (/owner-login); phone+PIN accounts are students. Phone-based owner login would need explicit approval.
- P2 perf: incremental rebuild (each matching step re-scans all pages, ~4.7s at 1,500 pages/150 mocks); stream upload parts to disk instead of in-memory join (~580MB peak at 100 MB).
- P1: Two-column worked-solution continuation coverage; browser check of BookUpload resume-after-pause and BITSAT bonus UI.
- P2 (cosmetic): round coordinate display, hide response-format for non-question regions, cleaner instruction-page listing, larger series breadcrumb.
- Phases 2/3 (layout profiles, bilingual, delegated editors) need separate approval.


## P0 — release and production reliability (2026-10-27)
1. Code-only live redeploy QUEUED/accepted (job bcd75d41-4661-4f5a-bead-654e0ffe34d2) after passing backend168/frontend167. Publication NOT confirmed; tool says do not redispatch/poll/wait, deployment panel and system notification report outcome. Preserve production DB/secrets/accounts/attempts/academic data; no historical reset/import operation.
2. LIVE30-secondCloudflare520transportfault remains unresolved. Deployer confirmed hung requests never reach healthy backend pods; platform intervention required, outside available repo/preview tools. Support says support@emergent.sh; no actual incident ticket opened. Support's returned Job ID was malformed: authoritative deployment04241398-cdb1-4ca5-8232-874011d24cc3; RCA402afcbe-cbe8-4eb7-aa1b-491fa5beb602.MD. Do not repeat malformed ID. Verify bounded public health/catalogue and served final assets after rollout; do not do production-load tests or customer test writes.
3. Completed app increment: all-ref geometry + once-per-page low-res validation, losslessPNG1largepages, source singleflight64MiB, no duplicatecropcache; private per-user12MiB RAMblobcache/4requests/logoutclear,401singleflight, boundednextquestionprefetch, one-usefresh5sstartpayload, compiledfontpreloads/loginCLS, attempt-routeabort/keyfix. Measured final168Jan1163ms/Apr354ms cold vs4667/9126; warm6–7ms; 400RGBpixelidentical; sourceGET7→1; Janpayload-8.6% andrenderCPU-15%vs164; co-locatedseriesmax135ms/healthp951ms. TeststorageMOCKEDlocaloriginalPDFbytes; no productionRTT/500kclaim. Frontend167productionbuild+9race/21Nodepassed; broader164loadpassed100logical/30concurrency.
4. Remaining observed latency limitation: one April image max400.6ms in168, p95122ms and unchangedbytes; not independently reproduced, do not label definitively environmental. Global4G/realobjectstore latency/capacity remain unqualified.

## P1 — decisions only if evidence requires
- ExistinggoodDBindexesnotrewrite; expandisolateduserattemptfanoutandcheckqueryplannerbeforetargetedindexhint/additiveindex.
- ManagedRediscurrentlyNOTprovisioned/no credentials. Do not installpretendlocalRedis or silentlybuyservice. Consider onlymeasuredsharedpublicimmutablemetadata workload, behindfeatureflag withcanonicalfallback andseparatecost/credentials approval.
- A process-renderworker onlyifDisplayListcostreductiondoesnotresolveeventloopstarvation; no unboundedprocess/queue growth.

## Existing constraints / open items
- No newOTP/payments/RapidFirebackend or studenthistoryreset.
- Canonical liveAPI https://jeelive.ai/api; nativeaccount/attempt identity preserved. OldhandoffZIPsdatedsnapshots; futureexportsneedlatestUIcontracts.
- Oneincomplete23Jan2025S1 source excluded(no inventedQ48–50).
- Original30verifiedPYQ2250Qs preserved. Baseline163notedQ2headerfragment onJan24S1; inspectALLitsrefs beforedeclaringcontentmissing; do not alteracademicmappingforperformance.
- PrivateingressclientIPlimitneedsoperatortrustedproxyconfiguration. Four-digitPINtemporarylockouttrade-off documented. Owner/studentcredentials alreadyrequestedreset completed; never repeat.
- No500kconcurrency claim. Horizontalfleet, MongoHA, externalcache, recovery/workerfleet qualification needseparateproduction-scaleevidence/approval.

## Added 2026-11-23
- P1: AITS hub redesign is in preview only. Owner to check it, then publish.
- DONE in preview: website side of the CEO dashboard (brief section 9). P0: keys are saved; publish, then check /api/ceo/v1/summary on jeelive.ai with the key and the page_open counts once on live.
- DONE in preview: AITS all-days analysis (subject trend, you vs average vs topper, accuracy/time, weak list) + normal result buttons on the day page. P1: chapter tags for AITS questions (owner's choice how) so "bar-bar galat chapter" shows real chapters; check the analysis once with real students after 9 Dec.
- P1: owner to name the CEO "enhancer" if it is not the /alerts endpoint. P2: more events (test_start, analysis_open, solution_open…) and nightly daily facts only if the dashboard needs them.


## Added 2026-12-03 — High Chance 900 plan
- DONE in preview (not deployed): Phase 1 (High Chance PDF Hatao / Wapas lao, add-all, 300 names).
- DONE in preview (not deployed): Phase 2 (chapter rule + chapters card, "Chapter nahi diya", near-name warning, tags sheet download with ids, id-first upload, number-only warning, chapter-wise switch Off / test / all, Excel sample with id). Details `/app/memory/hc900/PHASE2.md`.
- DONE in preview (not deployed): Phase 4 student screens (two big buttons, chapter ticks, Khud chuno, counts with Zyada x2, review box, fresh counts on change) + coverage bar "..% list dekh li"; all behind the switch (Off). Details `/app/memory/hc900/PHASE4.md`.
- P0 next (needs owner approval): turn the switch to "Sirf test account" and try it on the preview; then Phase 5 "मेरे High Chance mocks" + stats (plan.md).
- P2 (small): dark-mode contrast of the shared main button (old style, seen during Phase 4 checks).
- DONE in preview (not deployed): Phase 3 chapter-wise server (chapter list, review, weightage + Khud chuno mocks, all-started-mocks memory, switch-gated) and Chapter Gaps (owner number, NTA 2026 syllabus units, no-numerical flag). Details `/app/memory/hc900/PHASE3.md`.
- P1: Phases 3-5 (chapter-wise weightage selection, Student Choice-like chapter screen, My High Chance mocks + stats). P1: Phases 6-8 (JEE Main practice Solution button, 10 min/question, 5 h − paper time, saved AI solution only). P2: Phase 9 app handoff pack, Phase 10 staged publish.
- Owner decisions parked: Library "fresh start" can move HC PDFs to the Library (P1_01 note 5).
- DECIDED 2026-12-03: chapter-wise HC PDFs stay JEE Main question-record sources (owner wants every question available to Matched).
- LAST PHASE (owner, 2026-12-03, not now; owner's words "Dumar cross. We'll take it up in the last phase, not now."): Matched over EVERY question of the database (PYQ, AITS, Student Choice, Bloodline, Wing Fire, High Chance) with proper sourcing. Matched claims "this question's soul was already on our app" (with guideline videos); the claimed questions come from memory-based or NTA JEE Main 2027 January and April attempts. Today Matched joins only AITS question records ("Jod").
- Phase 2 (approved 2026-12-03) defaults, the owner did not pick: chapter-wise PDF's chapter name counts for its questions (read, never written back; new joins store it; tags sheet wins); near-name warning includes small spelling differences; number-only old sheet warns, Lagao still allowed.
- P2 (small, optional): near-name warning for short forms (Matrices / Matrix, SHM); a careful number-only warning after a reorder when no sheet was ever applied (tried, taken back because it changed an old message).
- P2: index on choice papers (user_id, test_kind) if students' High Chance history grows large (chapter-wise memory reads all started mocks).


## Next (2026-12-04)
- P0 (owner's yes): publish the website live with every new switch Off. Then send `docs/app_reply_v7` + MESSAGE_FOR_APP.md to the app job.
  Then the owner sets Solution and chapter-wise to "test" for the TEST phones 9000004281/82, and the app tests at 390/340 px and on his Android phone.
- P0 after Play Store release: Solution switches to "all", one kind at a time (chapter-wise tests first). Watch the owner page counts for a day.
- P1: on live, re-upload Physics / Chemistry / Maths PDFs with "Machine se kaato" (AI se padho only if the machine cannot read one).
  Turn Yaad "Padhai chalao" on when ready (it uses Matched's daily AI allowance).
- P2: owner bank list (`GET /api/admin/matched/bank`) builds every shift's view on each load. Add a light summary if shifts grow large.
- P2: AI-page day is UTC (resets 5:30 AM IST), while the Solution owner page's "today" is IST.
- Later (not now): Dumar cross; NEET Live; analysis PDF "Solution dekha".

## Next (2026-12-03, superseded by 2026-12-04 above)
- P0: Publish Phase 5A, then owner re-uploads Physics / Chemistry / Maths PDFs with "PDF upload karo".
- P1: "Theek karo" — fill answer/chapter for held AI-read questions; owner-set daily AI page limit.
- P1: Phase 5 "Mere mocks aur ginti" screen (server door done, 31/31).
- Later: website-to-app pack, Solution phases (not before Play Store build), Dumar cross.


## Next (2026-12-06) — while the app team builds
- App's rf v1 reply received 6 Dec (memory/APP_RF_V1_REPLY_2026-12-06.md; our answer docs/app_reply_rf_v1/MESSAGE_FOR_APP.md).
  App LIVE 7 Dec 01:28 IST; website published + live-checked 7 Dec. R1-R3 done and live. R4 DONE 7 Dec 11:19 IST (signed in on live:
  /api/dream 200, /api/mission/me 200). R5 real iPhone Safari + real laptop game is the owner's (no real device here).
- SEO resumed 7 Dec (owner: full authority, never stop). Pockets 6b, 6c, 7, 8, 9, 10, 11 DONE on the PREVIEW (not yet published);
  independent test iteration_340, hardening applied. Two owner answers still open (whose solution pictures are in the PYQ folder;
  one-paper AI reading trial yes/no). Details hc900/SEO_PHASE1.md.
  R2 card line DONE on preview; R3 keep https://jeelive.ai/. Waiting on app: one-line "LIVE" + time, and their TEST account (via owner).
  Then: R4 signed-in Dream/Mission status codes on live + R5 one full game on a real iPhone Safari and a real laptop (end card, Back).
- DONE 2026-12-06: Apple card even lines; login PIN boxes 16px. Still owner's call: tribeapp.pro analytics blocked in
  Safari tests (pre-existing, check its dashboard for Safari data); staff (owner) login password box is still 14px (iPhone zoom there).
- SEO Phase 1 (2026-12-06): pockets 1-5 DONE (assetlinks, prerender .env fix, PYQ data + switches, PYQ pages, owner card, hub links).
  NEXT (owner queued these two on 6 Dec, after the app's rf v1 work): "Try It Free" (tap an option on each PYQ page, see right/wrong
  before the solution opens) and "Chapter PYQ Pages" (chapter-wise PYQ pages + weightage table from Matched's saved chapter tags).
  6a "Try It Free" DONE on preview 6 Dec (tap an option / type a number -> right or wrong, then the solution opens).
  6b-11 DONE on preview 7 Dec. NEXT: owner publishes; then Super Admin › Google pages On + publish again; pages grow only as
  Matched reads more papers (owner's AI choice, costs money). Bing: import the site from Search Console in Bing Webmaster Tools.

- Owner decisions: real High Chance mocks, AI Solution sample, live test-pass entry; 100k load test needs hosting + written approval.



## Next (2026-12-09) — Run Your Institute after the second stage
- Second stage (7 pockets) DONE on the PREVIEW, independently tested (iteration_347). Not published; the five Super Admin switches
  (bank, print, parents, followup, fees) stay Off until the owner turns them on after publishing.
- P1: owner publishes when ready, then turns switches on one by one in Super Admin › Institutes.
- P1: check the bank picker with real published AITS / High Chance / chapter tests (the preview catalog was empty; tested on fixtures).
- P2 (later stage, from the plan): homework uploads, OMR results, more staff roles, reports; fee receipt numbering reset check at April.
- Kept as decisions: native date pickers; whole-number numerical answers (JEE Main); in-app reminders only (no SMS/WhatsApp).
