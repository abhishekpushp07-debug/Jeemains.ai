# Wit Cards Launch Plan: 30 phases × 25 pockets (P107–P136)

Version: 26 Dec 2026. Owner's words: "Make a list of left work and plan them in 30 phases with 25 pockets each … It should be to simply launch the app now." / "Launch: 2–3 din." / "AI budget: $100 tak." / "NEET state quota: UP, MH, KA, TN, RJ + Bihar, Punjab, Delhi, MP (9)." / "Remove logo place of college, just keep the name."
Standing order: the owner said "You are my CTO … take all the decisions … do not stop … small and perfect pockets … be very, very sensitive to what we have already built … always follow the diamond rules." Root decides everything. Only owner-only actions go to him: the Deploy click, the Publish/Android build and Play Console clicks.

## Diamond rules (apply to every pocket)
1. **Small, isolated, reversible.** A pocket touches one area (its own files, flag or collection). It never disturbs another pocket. Every pocket can be undone with a flag or a revert.
2. **Never delete data or code.** Hide, quarantine or flag instead. Tests never drop Mongo data and use fixed TEST records.
3. **Never guess data.** Use official sources only, with a `sources` table. If it isn't proven, show "not published yet" or the official link.
4. **Verified-only at launch.** Any content that isn't proven stays hidden. It is never shown wrong.
5. **No regression.** Goldens stay 86/86, pixel compares are 0 outside the pocket's own surface, suites are green, and the Speed Score never drops.
6. **Lightest and fastest.** No new heavy SDK and no bundled images or logos. Every pocket reports its bundle KB and payload KB.
7. **Budget.** AI spend has a hard cap of **$100** across all phases. A ledger is kept at `/app/memory/product/budget_ledger.md`. The work stops at each bucket's cap.
8. **Evidence.** Each phase writes an `evidence.md` and ends with an independent test (e2e_tester).

## AI budget buckets ($100 hard cap)
| Bucket | Cap | Phase |
|---|---|---|
| Match W12 audit + 43 rewrites | $13 | P113 |
| RF JEE pending review (~8,477) | $30 | P114 |
| RF NEET unverified (~3,700) + NEET Wit Cards gaps | $30 | P115 |
| BITSAT pending (~3,094) | $10 | P124 |
| Stories/Formula + college copy checks | $7 | P124/P125 |
| Reserve (messy state PDFs, second opinions) | $10 | any; root approves each use |

## Launch definition (CTO decision)
- **Day 0–3 "launch" means:**
  - the production web app is live with everything from 102–106 plus this launch track;
  - a new Android build is published to Play **internal/closed testing**.
- **Play production** depends on the account type, which the owner doesn't know:
  - an *organisation* account can go to production at once;
  - a *personal* account created after Nov 2023 needs 12 testers × 14 days of closed testing first.

  We plan for the personal path; the org path just skips it.
- Anything that isn't perfect by launch stays hidden: no half data.

## Timeline
- **Launch track, P107–P120:** days 0–3.
- **After launch, P121–P136:** ordered by impact.

---

## P107 · L1: Launch safety net + ship the built work
**Exit:** a backup exists and a restore has been drilled; production parity is known; the owner can read the speed meter in production with an admin token; the Deploy checklist is ready.
1. Git tag `pre-launch-107` and record the commit.
2. Mongo backup of the preview DB (all collections) plus a restore drill on a scratch DB.
3. Preview-vs-production parity table: features, flags, env and content release.
4. Env audit via the secrets list: every key production needs is present, and no dev flags are on in production.
5. Dev routes (perf-lab, design-lab, match-lab, face-lab) return 404 or redirect in the production build.
6. Production speed-meter read: an owner-only `GET /api/perf/v1/owner/sessions` behind an admin token. It returns 404 without the token and carries no personal data.
7. An owner speed page in production behind the admin PIN, showing the Speed Score per device and surface.
8. Beacon CORS and rate limit for the production host, so real phones can report.
9. `/api/health/deep`: DB, storage, content release, lanes off, and the version.
10. Production startup guard re-verified: no event-loop block, warm routes, `gc.freeze`.
11. Content release hash parity, plus how content reaches production on Deploy.
12. Production `portal.json` stays JEE ON / NEET OFF (verify only).
13. Builder deployment health check.
14. Production web export: decide the tree-shaking flags for the export (bundle KB recorded).
15. Android config: versionCode/versionName bump plan, package `com.witcards.app`, icons.
16. Expo build sanity (`npx expo config`, no dev plugins in release).
17. The owner's one-screen Deploy checklist.
18. Post-deploy API smoke script against the production URL: health, catalog, rings, colleges, rank meta.
19. Post-deploy headless UI smoke: Home, Formula, Match round, Colleges, RF round.
20. Rollback runbook: platform rollback plus the content release revert.
21. Backend error digest for root, admin only (counts by route and error, no personal data).
22. The frontend error boundary sends anonymous crash counts with the beacon.
23. Production has no content lanes; disk guard noted.
24. `evidence.md`.
25. Independent test.

## P108 · L2: Colleges show names only (no logo or monogram boxes)
**Exit:** no college anywhere shows a cover, monogram or photo box; names lead; 0 blank rows; smaller payload; no new assets.
1. Inventory every college picture/monogram use: CollegesHome row :162, Top :187, Dream :144, CollegePage hero :64, StoriesRow Dream :138, Compare, rank cards, medical, search, shortlist, share.
2. Design rule: a typographic glass row (name in 1–2 lines, then city · state, then a type chip, then the existing figures). No box.
3. List row: remove the cover thumb and give the name full width. Keep fixed row heights (0 blanks).
4. Top cards: typographic glass cards.
5. Colleges Dream card: name, "Mera Dream" and the target rank, with no cover.
6. College page hero: a typographic hero (big name, type, city), no monogram.
7. Medical hero: remove `monoTop` and use the same typographic hero.
8. Home Dream bubble with a college chosen: keep the 3D target art and show the college's short name in the pill. This also fixes the old plain-disc bug.
9. Compare screen: names only, check alignment.
10. Rank result cards (JoSAA/COMEDK/BITSAT/NEET): names only.
11. Search result rows.
12. Shortlist and favourites rows.
13. College share cards: name only.
14. Cover/photo fetch paths behind a flag (code kept) → 0 image requests from Colleges.
15. Backend list payloads drop the hero/hero_thumb/preview fields behind a versioned flag (KB before/after).
16. Stop the college photo prefetch.
17. Accessibility labels: the name is read first.
18. Shots: light/dark, 412×915.
19. Tablet and fold layouts.
20. Fling test: 0 blanks, ≥ 57 fps at 4×.
21. Payload and bundle KB before/after.
22. Pixel compare outside the college surfaces = 0.
23. Unit tests: long names, 2-line truncation, Hindi/English.
24. `evidence.md`.
25. Independent test.

## P109 · L3: Launch scope freeze and finishing surfaces
**Exit:** every screen has proper empty, error and offline states; no placeholder text; Play-required account and policy flows work.
1. Feature-flag inventory with production values.
2. Labs and dev tools hidden in production (verify P107-5 holds).
3. "Soon" items are consistent (English, LR, NEET Match) and lead nowhere broken.
4. Scan for placeholder, lorem and TODO text that students can see.
5. Empty states on every list.
6. Error states on every screen (glass card + Retry).
7. Offline banner and cached reads.
8. Copy check (English/Hindi typos) on all screens.
9. App name, splash and icon final.
10. Onboarding: choose exam, first Home.
11. Account: guest, then PIN, then recovery code; forgot-PIN flow.
12. Delete-account flow, in the app and as a public web URL (Play requirement).
13. Privacy and terms pages final and open without login.
14. Support contact in the app.
15. App version shown on the Me screen.
16. No console noise in production.
17. Unused assets out of the bundle (KB report).
18. Analytics stays minimal and anonymous.
19. No notification permission asked at launch.
20. Deep-link scheme check.
21. Android back button on every screen.
22. Orientation, tablet and fold sanity.
23. Large font scale: no clipping on the main screens.
24. `evidence.md`.
25. Independent test.

## P110 · L4: Content quality gate (no AI cost)
**Exit:** validators exist for every content type; broken items are quarantined (not deleted); every chapter keeps its minimum; the budget ledger and cost estimator are ready.
1. Launch content rules: verified-only serving and a minimum per chapter.
2. Wit Cards validator: empty, duplicate, broken markdown/LaTeX, length.
3. RF validator: 4 options, exactly one key, no duplicate options, explanation present, LaTeX renders.
4. Match validator: golden rules and tile length.
5. Stories validator: slide images exist and SVGs render.
6. Colleges validator: required fields, valid state/city, no duplicates.
7. Rank-data validator: monotonic ranks and valid categories.
8. Run everything and report counts per chapter.
9. Safe mechanical auto-fixes (whitespace, stray characters) with a diff log.
10. Quarantine broken items (hidden flag).
11. Unify the NEET vs "NEET UG" syllabus labels with a mapping (no data loss).
12. NEET Wit Cards gap: map 32 vs 52 chapter ids and list the truly missing ones.
13. Measure what RF serves today (verified vs pending).
14. Chapter minimum counts after quarantine.
15. RF duplicates across chapters (`wc.duplicate_of`).
16. Answer-key sanity heuristics.
17. Formula image presence.
18. Content release built with quarantine.
19. Release notes and hashes.
20. Student-visible diff report.
21. Budget ledger file (the $100 buckets above).
22. Exact cost estimator per bucket (items × tokens × price).
23. Spend guard: every AI job stops at its bucket cap.
24. `evidence.md`.
25. Independent test.

## P111 · L5: NEET state quota cutoffs A (UP, Maharashtra, Karnataka, Tamil Nadu, Rajasthan)
**Exit:** official 2025 state-quota closing ranks or marks for the 5 states; spot-checked; served by the API; release flag per state.
1. Source register: UP DGME, MH State CET Cell, KEA, TN Selection Committee, RUHS. Official URLs only.
2. Fetch the 2025 round results and allotment PDFs. Store the raw files with hashes (no edits).
3. Schema: state, year, round, college, course, quota (govt/private/management/NRI), category, closing rank or marks, source.
4. UP parser.
5. UP validation (monotonic; counts vs seats).
6. Maharashtra parser.
7. Maharashtra validation.
8. Karnataka parser.
9. Karnataka validation.
10. Tamil Nadu parser (rank and cutoff marks).
11. Tamil Nadu validation.
12. Rajasthan parser.
13. Rajasthan validation.
14. Match college names to our medical college ids (exact table, then reviewed fuzzy matches).
15. Resolve the unmatched list. Nothing is left silently unmatched.
16. Category mapping per state.
17. "Not published" handling per round.
18. API `GET /api/rank/neet/state?state=&course=&quota=&category=`.
19. Spot-checks: 20 random rows per state against the PDFs.
20. Sources line in the app ("Official: <body>, 2025").
21. Domicile and eligibility note per state (copied from official text, not invented).
22. Release flag per state: a state is ON only once it is proven.
23. Data size (gz) and load cost.
24. `evidence.md`.
25. Independent test.

## P112 · L6: NEET state quota B (Bihar, Punjab, Delhi, MP) + state UI
**Exit:** all 9 states proven or clearly "not published"; students can pick a state and see state-quota cutoffs on NEET Rank and the medical college pages.
1. Bihar source and fetch (BCECEB).
2. Bihar parse and validate.
3. Punjab source and fetch (BFUHS).
4. Punjab parse and validate.
5. Delhi source and fetch (Delhi state quota counselling).
6. Delhi parse and validate.
7. MP source and fetch (DME MP).
8. MP parse and validate.
9. College matching for the 4 states.
10. Category mapping for the 4 states.
11. UI: a state picker in NEET Rank (remembered).
12. UI: state-quota rows on the medical college page.
13. UI: "Meri chances" with state quota, using the exact data only.
14. Label: state merit rank differs from AIR, so show official guidance and never guess a state rank.
15. Compare includes state quota.
16. States not yet covered keep their official link.
17. State data lazy-loaded (bundle unchanged).
18. Speed check on NEET Rank (Speed Score unchanged).
19. Shots in light and dark.
20. Accessibility.
21. API and UI tests.
22. Spot-checks: 20 per state.
23. Release flags.
24. `evidence.md`.
25. Independent test.

## P113 · L7: Match launch quality (W12 audit + must-haves)
**Exit:** the W12 audit is done within $13; flags are resolved; the badge overlap is fixed; Match is smooth on low-end phones; goldens 86/86.
1. W12 audit run on 2,426 sets ($13 bucket).
2. Apply the 43 tile rewrites.
3. Flags: fix or quarantine each one.
4. Goldens 86/86.
5. Review the Coming-soon chapters.
6. "New" badge never covers names (tabs, rings, bubble).
7. Low-end smoothness on the game board (UI-thread only).
8. Light haptics on match and mismatch (native; respects the setting).
9. Optional sound, off by default, with a toggle.
10. First-time guide (3 cards, skippable, shown once).
11. Results screen opens ≤ 400 ms.
12. Resume robustness (kill and reload).
13. Duel invite flows.
14. Group play.
15. Rewards ledger stays idempotent.
16. Daily limits.
17. Offline practice.
18. Error states.
19. Leaderboards.
20. Server-side result validation (anti-cheat basics).
21. Duel WebSocket load test.
22. Shots.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P114 · L8: Rapid Fire JEE verification ($30)
**Exit:** every pending JEE RF item is accepted, fixed or quarantined; chapter minimums hold; spend ≤ $30.
1. Define the pending set (~8,477).
2. Pilot: 200 items to measure the error rate.
3. Choose the cheapest reliable checker (yes/no key check, then an LLM fix only when needed).
4. Exact estimate and cap.
5. Physics batch.
6. Physics outcomes (accept/fix/quarantine).
7. Chemistry batch.
8. Chemistry outcomes.
9. Maths batch.
10. Maths outcomes.
11. A second opinion on disagreements.
12. Fix explanations.
13. LaTeX render check.
14. Dedup.
15. Chapter minimums.
16. Difficulty tag sanity.
17. Content release.
18. Student diff report.
19. RF gameplay smoke.
20. Ledger update.
21. Root spot-check of 50 items.
22. Rollback path.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P115 · L9: Rapid Fire NEET verification + NEET Wit Cards gaps ($30)
**Exit:** NEET RF items are verified, fixed or quarantined; missing NEET Wit Cards chapters are filled from verified material, or show "Soon".
1. Define the NEET unverified set (~3,700) after the label unification.
2. Pilot 200.
3. Checker choice.
4. Estimate and cap.
5. Physics batch and outcomes.
6. Chemistry batch and outcomes.
7. Botany batch.
8. Botany outcomes.
9. Zoology batch.
10. Zoology outcomes.
11. Second opinion.
12. Explanations.
13. LaTeX and images.
14. Dedup.
15. Chapter minimums.
16. NEET Wit Cards: list the missing chapters (from P110-12).
17. Fill from the existing verified RF and content cards (no invented facts).
18. Verify the new cards.
19. Wit Cards UI shows the new chapters, or "Soon" for any still empty.
20. Important deck coverage for NEET.
21. Content release.
22. Ledger.
23. Root spot-check of 50.
24. `evidence.md`.
25. Independent test.

## P116 · L10: Play Store and web launch readiness

**Status 27 Dec: built, $0.** Evidence `phase116/evidence.md`, store kit `phase116/play.md`, graphics `/app/store-screenshots/v1/`. Open for root: the relaxed figure-reuse rule (same chapter, ≤ 4 cards).
**Exit:** every store asset and policy answer is ready; the build meets the current Play requirements; the web SEO basics are done.
1. Account-type paths documented (personal: 12 testers × 14 days; organisation: direct).
2. Target API level (current Play rule) verified for the build.
3. 16 KB page-size alignment.
4. Minimal permissions (blocked list verified).
5. Data safety form answers.
6. Content rating questionnaire answers.
7. Public privacy policy URL.
8. Public account-deletion URL.
9. Reviewer access notes (guest mode).
10. Store texts: short and long descriptions in English and Hindi.
11. Phone and tablet screenshots (store-screenshots skill).
12. Feature graphic 1024×500.
13. Icon 512.
14. Category, contact and website.
15. Ads declaration: none.
16. No misleading "official" claims.
17. Disclaimer: not affiliated with NTA/MCC/JoSAA.
18. Release notes.
19. Version code plan.
20. App Bundle via Publish: the owner's steps.
21. Internal testing track steps.
22. Closed testing plan (testers list template).
23. Web: title, meta, OG image, manifest, robots and sitemap.
24. `evidence.md`.
25. Owner checklist (one screen).

## P117 · L11: Security and privacy audit

**Status 27 Dec: built, $0.** Evidence `phase117/evidence.md`. Open risk carried from Phase 71: PIN reset by number only (recovery codes off).
**Exit:** no high or critical findings open.
1. Run the security audit agent on the backend and frontend.
2. PIN brute-force limits.
3. Recovery code safety.
4. IDOR check on every user route.
5. Admin/dev routes locked in production.
6. CORS tightened for production.
7. Rate limits on public routes.
8. WebSocket auth for duels.
9. Input validation and size limits.
10. Security headers (web).
11. Secrets never in the bundle (scan).
12. Logs contain no personal data.
13. Dependency vulnerability audit.
14. File and storage access rules.
15. Beacon abuse limits.
16. Backup encryption and retention.
17. Account deletion really deletes personal data.
18. Children/teen safety copy (education app).
19. Fix the high findings.
20. Fix the medium findings.
21. Re-audit.
22. Pen-test style API fuzz on the main routes.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P118 · L12: Scale and reliability for launch day

**Status 27 Dec: built, $0; evidence in `phase118/evidence.md`.**
- **10k exit NOT met on the test box:** 5k p95 19 ms with 0 errors. At 10k the server sheds 32% as fast 503 + Retry-After,
  with p95 815 ms. The wall is the single preview mongod (~5k ops/s), not the app; root/owner need to confirm the
  production Mongo tier.
- **Incident 12:52 UTC:** a socket-URL load stack ran in production mode and re-published the 22 Dec Match release plus
  the 02:26 content bundle into the preview DB.
  - Restored from the immutable packs/releases. The integrity check is all green.
  - Guards and tests added (`older_than_db`, `_keep_newer`, socket = local).
- **Before Deploy:** re-export `data/bundle` (it lacks the P116 TeX fixes).

**Exit:** 10,000 concurrent students simulated with p95 ≤ 300 ms and 0 errors; monitors live.
1. Load model for launch day.
2. 1k, then 5k, then 10k load test.
3. Slow-query log and the missing indexes.
4. Indexes added (no data change).
5. Cache headers and static caching.
6. Hot-endpoint memo/cache.
7. Duel WebSocket scale.
8. DB connection pool sizing.
9. Backpressure and timeouts.
10. Graceful degradation (Match resting, cached reads).
11. Uptime monitor on `/api/health/deep`.
12. Error-rate alert.
13. Daily backup in production.
14. Restore drill in production (scratch).
15. Disk and memory headroom.
16. Cold-start warmers.
17. Content release rollback drill.
18. Beacon ingest under load.
19. Rate limits under load.
20. Soak test, 2 h.
21. Cost check of the infra.
22. Runbook: what to do if something breaks.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P119 · L13: Full launch regression
**Exit:** every feature passes on JEE and NEET, in light and dark, on phone, tablet and fold; Speed Score ≥ the P106 level.
1. Onboarding and exam choice.
2. Home (all tiles, Formula, Dream, Match).
3. Wit Cards: all subjects, Important.
4. Formula rows and screen.
5. Rapid Fire solo.
6. RF battles and daily.
7. Match solo, duel and group.
8. Rank JEE (Main, Advanced, JoSAA, CSAB).
9. Rank: COMEDK, WBJEE, BITSAT.
10. NEET Rank, MCC and the 9 states.
11. Colleges: list, search, page, compare, shortlist.
12. Dream College.
13. Stories viewer.
14. Account: PIN, recovery, delete.
15. Me and settings.
16. Offline and errors.
17. Tablet and fold.
18. Large font.
19. Android back button.
20. Speed Score lab run.
21. Pixel baseline set for the launch.
22. Data spot-checks.
23. Fix pockets for any failure.
24. `evidence.md`.
25. Independent full test.

## P120 · L14: Launch day
**Exit:** production is live and smoke-green; the Android build is in testing; monitoring is on.
1. Final go/no-go list.
2. Freeze tag `launch-1.0`.
3. Backup.
4. The owner clicks Deploy.
5. Production API smoke.
6. Production UI smoke.
7. Content release check in production.
8. Portal flags in production.
9. Speed meter is receiving from production.
10. The owner clicks Publish for the Android build.
11. Internal testing install check by the owner.
12. Closed testing opened (or production, if an org account).
13. Store listing submitted.
14. Web link shared.
15. Monitor errors for the first hour.
16. Monitor errors at 24 h.
17. Hotfix lane ready.
18. Beacon dashboard check.
19. First real-phone Speed Score read.
20. Owner feedback captured.
21. Launch notes.
22. Rollback held ready.
23. Lanes stay off in production.
24. `evidence.md`.
25. Root launch report.

## P121 · L15: Phone speed fix round 1 (real readings)
**Exit:** the owner's phone Speed Score is measured, and the worst metric is fixed.
1. Read the owner's sessions (web link and APK).
2. Rank the worst metrics per surface.
3. Cold start on the phone (Hermes bytecode, root providers).
4. Warm start on the phone.
5. Tap latency on the phone.
6. Screen opens on the phone.
7. Scroll fps on the phone.
8. Jank during transitions on the phone.
9. Native pre-mount (the P106 web lever, gated by device class).
10. FlashList on the native lists.
11. Pause decorations on native while scrolling.
12. Defer native start work.
13. Image decode sizes on native.
14. Native memory.
15. Low-end tier tuning from real devices.
16. Re-measure.
17. Fix pockets.
18. Pixel compare.
19. Suites.
20. Ledger (no AI).
21. Owner phone re-check.
22. Score report.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P122 · L16: Lighter glass screens (S7 jank)
**Added by root (26 Dec, from P113b):** split the web start-up JS (671 KB br today, target ≤ 560, Plan 450). Reanimated (641 KB raw) and gesture-handler (267 KB) sit in `__common`, together with app code that Metro shares across 2+ routes. Split those routes so the initial load gets only Home's code. Size table: `phase113b/evidence.md`.
**Exit:** janky frames during navigation ≤ 5 % in the lab and on the phone, with the look unchanged at a glance.
1. Element count per screen (baseline).
2. Flatten the glass layers into a single-layer material.
3. Pre-baked gradients.
4. Shadow budget per screen.
5. Home.
6. Subject screen.
7. Colleges.
8. Match setup.
9. Quiz arena.
10. Rank.
11. Me.
12. Stories viewer.
13. Formula.
14. Chunked mount on every screen.
15. Theme context split, finished.
16. Re-score the lab.
17. Re-score the phone.
18. Pixel and look review.
19. Fixes.
20. Low-end checks.
21. Tablet.
22. Suites.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P123 · L17: Launch-week watch and hotfixes
**Exit:** crash-free sessions ≥ 99.5 %, the error rate falling, and the owner's feedback handled.
1–7. Daily error digests (days 1–7), each with fix pockets.
8. Crash grouping.
9. Top-crash fix.
10. Slow-endpoint fix.
11. Content error reports from students.
12. Fix the content errors.
13. Speed meter regressions.
14. Store review responses (draft).
15. Feedback inbox.
16. FAQ copy.
17. Data corrections.
18. Backup checks.
19. Cost check.
20. Retention numbers (anonymous).
21. Fix pockets.
22. Weekly report.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P124 · L18: BITSAT + Stories/Formula perfection ($10 + part of $7)
1–10. BITSAT pending (~3,094): pilot, checker, batches by subject, outcomes, release.
11–20. Stories: slide counts, formula images, LaTeX, links, seen-state checks, release.
21. Ledger.
22. Spot-checks.
23. Tests.
24. `evidence.md`.
25. Independent test.

26. **NEET RF content gap (root, 27 Dec):** build Rapid Fire questions for the 42 NEET Physics/Chemistry chapters that have < 20 RF questions, **only from verified NEET Wit Cards**, then verify (P115 checker + figures) and release. Funded from the unspent RF leftovers: **$13.43 (launch-rf-jee) + $8.20 (launch-rf-neet) = $21.63, earmarked**. Nothing spent before launch.

## P125 · L19: Colleges data perfection, engineering
1. Field fill report (fees, seats, NIRF, type, city, state, website).
2–10. Official-source fills by group (IIT, NIT, IIIT, GFTI, state, private, deemed, BITS, other).
11. Duplicates and merges (no deletes).
12. City/state normalisation.
13. Fees source table.
14. Seats from the seat matrices.
15. NIRF 2025.
16. Website and official links.
17. Copy check (part of the $7 bucket).
18. Search keywords.
19. Release.
20. Spot-checks.
21. UI empty fields hidden.
22. Speed check.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P126 · L20: Colleges data perfection, medical
Same 25 pockets as P125 for MBBS/BDS colleges: NMC seats, fees (`medical_fees.json`), type (govt/private/deemed/AIIMS/JIPMER/ESI), state, matching with the MCC and 9 state datasets, release and tests.

## P127 · L21: JEE counselling data perfection
1. JoSAA 2025: all rounds R1–R6 complete check.
2. JoSAA 2026 rounds present.
3. CSAB rounds per institute.
4. JAC Delhi data check.
5. COMEDK 2026 check.
6. WBJEE check.
7. BITSAT cutoffs 2022–2026 check.
8. JEE Main marks → percentile → rank check.
9. JEE Advanced check.
10. Seat matrix check.
11. Category and gender-pool mapping.
12. Home-state (HS/OS) quota check.
13. Trend labels ("last year").
14. Evaluate MHT-CET (official sources).
15. Evaluate KCET (official sources).
16. Decide on MHT-CET/KCET (official-only; else "not yet").
17. Release flags.
18. Spot-checks: 20 per dataset.
19. API tests.
20. UI checks.
21. Speed check.
22. Sources table.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P128 · L22: NEET state quota C (GJ, WB, KL, TG, AP, HR, OD)
Same 25 pockets as P111 for the next 7 states. States beyond these keep their official link.

## P129 · L23: Play production release and store optimisation
1. Closed-testing tracker (12 testers × 14 days) or the org fast path.
2. Tester feedback triage.
3. Pre-launch report fixes.
4. Android vitals check (ANR, crash, slow frames).
5. Production access application.
6. Staged rollout 10 %.
7. Then 50 %.
8. Then 100 %.
9. Store listing A/B texts.
10. Screenshots v2.
11. Hindi listing.
12. Ratings prompt after a happy moment.
13. Review replies.
14. The app updates path (new builds; OTA is not present: evaluate expo-updates).
15. Version 1.0.x notes.
16. Crash-free goal.
17. Size check (APK/AAB MB).
18. Device coverage.
19. Tablet listing.
20. Web SEO check.
21. Owner checklist.
22. Monitoring.
23. Tests.
24. `evidence.md`.
25. Root report.

## P130 · L24: Match polish 2 + share cards
1–10. Match: sound pack, haptics tuning, animations on low-end phones, streaks, daily goal, tutorial v2, a11y, results share.
11–20. Share cards: Formula of the day, Dream College card (name and target rank), RF score card. Each is an image rendered on the server, small, with no personal data.
21. Speed check.
22. Shots.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P131 · L25: NEET Match part 1 (content)
1–20. The NEET Match set factory from verified NEET cards only, by subject and chapter, with verification and level tagging within the remaining budget. Use the reserve only after root approval; otherwise code-only checks.
21. Goldens for the NEET rules.
22. Release flags off.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P132 · L26: NEET Match part 2 (game + portal)
1–20. NEET subject tabs (Physics, Chemistry, Botany, Zoology), the ∞ bubble on NEET Home, the portal flag, duels, rewards, QA and speed.
21. Preview ON.
22. Owner Deploy.
23. Tests.
24. `evidence.md`.
25. Independent test.

## P133 · L27: English content
1–25. The English syllabus, sources, the Wit Cards format, verified content, the RF bank, the "Soon" → live switch, tests and evidence. Budget only after a new owner approval; otherwise it stays "Soon".

## P134 · L28: LR content
1–25. The same pockets as P133 for Logical Reasoning.

## P135 · L29: Retention
1–25. Reminders (opt-in), streaks, weekly progress, an exam countdown (official dates only), a gentle comeback nudge, notification permission only on opt-in, a quiet-hours rule, tests and evidence.

## P136 · L30: v1.1 release
1–25. Full regression, Speed Score ≥ 90 on the lab and the owner's phone, security re-check, load re-check, store update, release notes, backup, Deploy and Publish, monitoring, evidence and the final report.
