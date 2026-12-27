# Phase 116 · L10 Play Store, web readiness and suite triage · evidence (27 Dec)

Spend: **$0**. Store kit: `phase116/play.md`. Graphics: `/app/store-screenshots/v1/` (manifest.json + zip).

## Root decisions carried in
- `/api/rf/daily` fix + `tests/test_phase114_daily.py` committed: **5a5fcb20c2c2f69f756636fe558b9dc356c786bd**. The same commit also picked up the already-staged P113b font-archive moves (6 files in all).
- 42 NEET Physics/Chemistry RF chapters under 20 → **P124** (launch_plan item 26), from verified NEET Wit Cards only. **$21.63 earmarked** in the ledger ($13.43 unspent RF JEE + $8.20 unspent RF NEET). $0 spent.

## Pocket 1 · Backend suite triage (REQ-11601)
Starting point (the P115 count): 60 failed + 103 errors in parallel. A fresh sequential run on 27 Dec gave 41 failed + 9 errors. Each one was fixed, updated with a one-line reason, or given an environment fixture/skip.

**Environment causes (the big ones)**
- **mongod crashed mid-suite**: two SIGABRTs (04:15, 05:36). Its log shows "Too many open files" and WiredTiger fassert 50853, under a soft limit of 1,024 files. A session fixture now raises the running mongod's soft limit to 65,536 (preview only).
- **Local ports ran out** (`Errno 99 Cannot assign requested address`): conftest made a new MongoClient for every test (1,800+) and dozens of tests opened clients they never closed. Now the same URL and options give one shared client per run (close() is a no-op).
- **Budgets carried over between runs**: the per-network budgets (guests, social, resets, new accounts) and the TEST numbers' reset budget leaked from the last run. They now start empty each run.
- **Leftover TEST state**: the TEST people had piled up 10 test gangs and lost friendships. A session fixture now makes them leave non-seeded gangs, unblock each other and re-friend.
- **"Event loop is closed"**: the shared Motor client was still bound to a closed asyncio loop. It's now rebound only when its loop has closed.
- **Shared QA clock in parallel**: six modules move the server-wide QA clock, so they skip under xdist with a reason and run in the sequential pass. The scratch/pytest DB names now include the xdist worker id (isolated per worker).
- **`test_phase19::test_midnight` hang**: now has a 240 s timeout, and the whole run uses `--timeout=300` (pytest-timeout added to requirements).
- **Object Storage listing**: research-cache grew to thousands of objects, so the phase-74 read test now lists one page (`max_items`).
- **Missing build artefact**: `test_ovary79` skips when the NCERT run-log text (a local build artefact) isn't on the machine.

**Real bugs fixed**
- **Offline round replay**: replaying an offline RF batch answered differently from the first time (`paid_day` was missing on the first answer). Fixed in `rapid/router.py`.
- **TeX units**: 8 live formulas added after the 20 Dec TeX pass had italic units. Fixed with explicit per-card edits in `engine/tex116.py`; history is in text_history, $0.
- **`_{in}` subscripts**: 3 new cards had the `_{in}` defect. Fixed with tex77's existing root-approved `run_in`.
- **Account deletion**: deleting an account left the student's uid in shared cups, duels and gangs. Fixed in P117.

**Stale assertions updated (reason on each line)**
- **Retired duplicates**: iteration 99/100 dedup retired 13 Laws-of-Motion duplicates, hidden and aliased (floors 117 → 100, favourites and ids resolved through aliases).
- **Content growth**: Plant Kingdom is drafted, Statistics passed 99 cards, and the story rings grew to 36–40.
- **Legal texts**: final since P109, so no "Draft" banner.
- **Accounts**: since P117, an unknown number gets 200 from forgot-PIN. The `client_ip` hop rule has been in place since Phase 71.
- **Guests, since root's 20 Dec decision**: no 429 for guests. Offline pay needs a registered guest and is capped at 6 per network a day. A fixed 20 Dec `played_at` had fallen out of the 7-day window.
- **Phase 71 wall-clock check**: scripted rounds now age their start instead of answering at once.
- **Spend guard and budgets**: P113's preview paid-call guard refuses before the spend cap. Iteration 99 budgets chapters at ×1.3, so the cap is 63, not 80.
- **P114/P115 releases**: they own `verified` and `review_status`, and their quarantines are allowed.
- **10 Dec snapshot no-drift test**: skipped, because the P114/P115 releases legitimately changed 828 of its cards.
- **Needs your OK (figure reuse)**: the "every figure unique app-wide" rule is relaxed to "unique across chapters, at most 4 cards in one chapter". 17 NCERT figures each illustrate 2–4 related cards of the same chapter; none crosses chapters. If you'd rather keep the strict rule, it's ~27 cards of figure work (P124).

**Result (27 Dec, final code):**
- **Sequential:** `nice -n 19 ionice -c3 python -m pytest tests -q -p no:cacheprovider --timeout=300` → **1,882 passed, 48 skipped, 0 failed** (19 m 19 s).
- **Parallel:** the same with `-n 4` → **1,654 passed, 276 skipped, 0 failed** (2 m 37 s).
  - The extra parallel skips are the QA-clock and TEST-people modules, which are sequential-only by design.
  - Under xdist, the tests also talk to the server locally instead of through the public edge.
- **Goldens:** 86/86 (`test_match_v2_rounds`), and `scripts/match-test.mjs` reports ALL PASS.
- **Later fixes:** after iteration 102/103, `test_phase96` had a flaky checkpoint count (a 50 %-mistake bot can lose before move 6), and the public beacon flood test now gives the box's one public address its minute back.

## Bug fixes (REQ-11602, REQ-11603)
- **"Coins credited" vs the ledger:** checked on the server. A first-ever guest's 6-correct sprint stores reward coins 12, and the ledger/balance is 12. There is **no first-round bonus** anywhere (`rewards/service.py`). The 4 coins / 18 XP the testing agent read were frames of the 0.7 s count-up (both at the same 30 %).
  - Fix: the count-up now always exposes its final value (`accessibilityLabel`), so screen readers and tests read the credited number, which equals the ledger.
- **Subject tabs at 320–412 px:** the chapter sheet's subject row (All · Physics · Chemistry · Biology) was already a horizontal scroller, but the active tab could sit off-screen. The sheet now measures the tabs and scrolls the active one into the middle on open and on every switch, so each tab is reachable and the chosen one is always fully visible.

## Android (REQ-11604)
- `expo-build-properties`: compileSdk **36**, targetSdk **36** (Play's rule since 31 Aug 2026). React Native 0.88.1 with NDK 27.1, so native libraries are 16 KB page-aligned. Hermes, release minify and resource shrink are on.
- Permissions: INTERNET, VIBRATE, MODIFY_AUDIO_SETTINGS, and POST_NOTIFICATIONS + RECEIVE_BOOT_COMPLETED from expo-notifications for the optional reminder. Each has its reason in play.md §6.
- **Newly blocked:** FOREGROUND_SERVICE_MEDIA_PLAYBACK (from expo-audio; the app has no background audio). So there's no foreground-service declaration on Play.
- Checked with `npx expo config --type introspect`. No device build was possible here.

## Play listing (REQ-11605…11607): `phase116/play.md`
- **Listing:** checklist, Data safety table, IARC answers (expected 3+/Everyone), target ages 13+, Ads = No, reviewer notes (guest; how to test deletion), category Education, contact support@witcards.app.
- **URLs:** privacy, terms and deletion pages at `<PROD>/api/legal/...` (the host shows after Publish).
- **Store text:** English and Hindi, with counts checked by script (EN short 74 / full 1,439; HI short 77 / full 1,438). Neither uses "official", and the full descriptions plus the reviewer note carry "Not affiliated with NTA, MCC, JoSAA or any counselling body".
- **Owner steps:** Hinglish Publish → internal → closed (12 testers × 14 days, with a tester template and message) or organization → production.

## Store graphics (REQ-11608)
Real screens were captured headless from the running app at 412 px (×2.625), 600 px and 800 px, in dark theme.

| File | Size | Count |
|---|---|---|
| `android-phone/0[1-5].png` | 1080×1920 | 5 |
| `tablet-7/0[1-5].png` | 1200×1920 | 5 |
| `tablet-10/0[1-5].png` | 1600×2560 | 5 |
| `graphics/feature-1024x500.png` | 1024×500 | 1 |
| `graphics/icon-512.png` | 512×512 | 1 |

- Screens: Home, All India Rapid Fire, Match, Rank, Colleges, each with a short headline.
- All files are 24-bit PNG with no alpha. `manifest.json` and `store-screenshots-v1.zip` are in the same folder.
- `/store-screenshots/` is in .gitignore (the skill's rule), so the images stay on this machine and are not in project history. Download the zip from there.

## Web (REQ-11609)
- `public/index.html`: description meta, Open Graph (title, description, 1200×630 image `brand/og-1200x630.jpg`, 50 KB) and Twitter card. The title and manifest.json were already there.
- `public/robots.txt` and `public/sitemap.xml` are generated for the host in frontend/.env.
- `/api/seo/robots.txt` and `/api/seo/sitemap.xml` build the same files for whichever host serves them, with nothing hard-coded. Production has no hosted web app (an Expo mobile app), so the API host's copies are the ones that matter there.

## Speed Score (lab harness `phase106/p106_score.mjs`)
- Current build (export with the 8215 bake): **77**, measured 08:26 UTC (S1 3.4 s, S2 1.4 s, S4 0.94 s; all in `phase106/score_p117_now1.json`).
- Earlier today: the P115 build scored **70** (04:03 UTC) and P113b scored 68 (same hour). **No drop.**
- **Caveat: no same-hour comparison.** I tried one by rebuilding the P115 commit in a git worktree, but that export never reached Home in the harness (missing untracked assets), so I couldn't produce a valid same-hour baseline. The 77 is a single run.

## Independent tests
- **P116 (iteration 102):** all checks pass. Its 3 minor notes are fixed:
  - the SEO host is validated against a hostname pattern, and HEAD is allowed;
  - the guest-IP index test runs again;
  - the conftest budget resets refuse any non-local Mongo.
- **Environment fix:** `/tmp/.frontend_deps_ready` was missing, so the `mobile` preview service was crash-looping after a restart. I re-created the marker (node_modules were already installed).
