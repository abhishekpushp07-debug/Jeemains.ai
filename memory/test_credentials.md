# Test credentials (Wit Cards)

Phase 1–2: no accounts; guest only. Phase 3 adds phone + 4-digit PIN accounts (no OTP).

## Fixed TEST accounts (is_test: true, preview only, never real numbers)
The values are unchanged; only where they are kept has changed (Phase 25).
| key | name | phone | PIN | (dormant code) | exam |
|---|---|---|---|---|---|
| test-1 | Test Asha | 6000000101 | 1357 | TSTA-2345 | JEE |
| test-2 | Test Bharat | 6000000102 | 2468 | TSTB-3456 | NEET |
| test-3 | Test Chitra | 6000000103 | 3579 | TSTC-4567 | (none) |
| test-4 | Test Dev | 6000000104 | 4826 | TSTD-5678 | JEE |
| test-5 | Test Esha | 6000000105 | 5937 | TSTE-6789 | JEE |
| test-6 | Test Farhan | 6000000106 | 6148 | TSTF-7892 | JEE |
| test-7 | Test Gauri | 6000000107 | 7259 | TSTG-8923 | JEE |
| test-8 | Test Harsh | 6000000108 | 8361 | TSTH-9234 | JEE |
| test-9 | Test Isha | 6000000109 | 9472 | TSTI-2345 | JEE |

**Where they live (since Phase 25):**
- The source of truth is the untracked, git-ignored `backend/.test_accounts.json`. Another file can be used through `WC_TEST_ACCOUNTS_FILE`. No phone, PIN or recovery code is in tracked code.
- Code and tests read them only through `features/accounts/test_accounts.py`: `T.phone(1)`, `T.pin(1)`, `T.code(1)` and `T.name(1)` for test-1, and so on.
- **Preview only.** The seeds refuse unless `WC_ALLOW_TEST_SEED=1` is set. Nothing at app start calls them, so a production start or deploy creates no TEST accounts, gangs or boards. Never add this flag to `backend/.env`: new `.env` keys are copied to production on deploy. Set it only on the command line, as below. The tests' own seed calls pass it themselves (`seed_env()`).
- If the JSON file is lost, write it again from the table above in the same shape: `{"accounts": [{"test_key", "name", "phone", "pin", "code", "exam"}]}`.

**Reset them** to the values above at any time. This works by update only (never delete): it restores the name, number, PIN, code and exam, undeletes the account, and clears its wrong-try limits.
```
cd /app/backend && WC_ALLOW_TEST_SEED=1 python3 -m features.accounts.seed_test
cd /app/backend && WC_ALLOW_TEST_SEED=1 python3 -m features.duels.seed_gangs   # the 2 TEST gangs (members by test number)
```
Throwaway numbers for "create account" tests: `60000002xx`. Mark them test with `{"$set": {"is_test": true}}`.

## How to sign in
- **UI:** Me → "Sign in / Create account" (`me-sign-in-button`) → tab `entry-tab-signin` → `entry-phone-input`, `entry-pin-input` → `entry-submit`.
- **API:** `POST /api/account/signin {"phone":"6000000101","pin":"1357"}` returns `{token, account}`. Send `Authorization: Bearer <token>`, e.g. `GET /api/me`.
- **Web token storage:** the `wc_session_token` key in localStorage, JSON-encoded string. A guest id is kept under `witcards.guest_id`. On a phone the token is in the secure store (Keychain/Keystore).
- **Wrong-try limits:** 5 per number per 15 min for PIN or recovery code, and 30 wrong tries per IP. After lock tests, re-run the seed.

## Endpoints
`POST /api/account/create | signin | forgot-pin | change-pin | recovery-code | signout | delete | merge`, `GET /api/me`, `PUT /api/me/exam`, `POST /api/guest`

## Revision 2 (owner): no recovery code
Forgot PIN = mobile number + new PIN twice (`POST /api/account/forgot-pin {phone, pin, pin2}` returns "Your new PIN is set."; an unknown number gets the same 200 answer since P117, so the endpoint never reveals whether a number has an account). Since P118 a reset does NOT sign other devices out: a device signed in before the reset sees `pin_reset_notice: true` on `GET /api/me` and may `POST /api/account/change-pin {pin, pin2}` without `current_pin`; deleting the account is refused for 7 days after a reset; the 24 h reward hold stays. Recovery codes are switched off (dormant in code), so the code column is unused.

## Phase 13 (Rapid Fire)
- Guests play with X-Guest-Id (the app makes one). Backend tests use throwaway guests `rf-test-*` and throwaway accounts 60000003xx (PIN 5172).
- Phase 14: testers' throwaway accounts on 60000006xx (PIN 5172, "TEST Merge", is_test). Rewards live in `rf_profiles` per player uid.


## Phase 15 (live matches, friends, rooms)
- test-4/5/6 (and test-1, test-3) are for two-player and room tests. Re-seed (update only): `cd /app/backend && python -m features.accounts.seed_test`.
- Friends now: test-4, test-5, test-6, test-1 and test-3 are all friends with each other (set by tests/measure_phase15.py). tests/test_phase15.py removes and blocks some links on its own, then restores them.
- API: sign in → `Authorization: Bearer <token>`. Friend Code `GET /api/rf/friends/code`; add `POST /api/rf/friends {code}`; Quick Match `POST /api/rf/duels {exam, picks:[{subject, chapter}], mode:"random", count, request_id}`; a code duel uses mode "invite", then `POST /api/rf/duels/join {code, exam}`.
- Answer `POST /api/rf/duels/{id}/answer {index, choice, outcome:"answer"|"skipped"|"timed_out"}`; the live socket is `wss://<host>/api/rf/duels/{id}/ws` and its first frame is `{"token": "<bearer token>"}` or `{"guest": "<guest id>"}`.
- Rooms: `POST /api/rf/challenges {exam, pids, picks}`; accept, decline, start and cancel each have their own route. The banner comes from `GET /api/rf/inbox`.
- A good chapter: `{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}`.


## Phase 16 (watching, gangs, Gang Wars)
- TEST gangs (update-only seeding: `cd /app/backend && python -m features.duels.seed_gangs`):
  - "Wit Toppers" G7E5700000A: leader test-4, plus test-5. Invite code 7E570A0A.
  - "Formula Force" G7E5700000B: leader test-6, plus test-1. Invite code 7E570B0B.
- Invite link: /rapid/join-gang?g=<gang id>&c=<invite code>.
- test-7, test-8 and test-9 are for 3-vs-5 wars. They are not friends with the others.
- Live strip: `GET /api/rf/duels/live`. Watch a match: `GET /api/rf/duels/{id}/watch`.
- Gang War: `POST /api/rf/challenges {exam, picks, gang_id, rival_gang_id}`.

## Phase 18 (Knockout Cups, Cup Night, crown, Cheer Squads)
- No new accounts. Friends cups: test-1/3/4/5/6 are mutual friends; test-7 is NOT a friend (use for "Add this player with their Friend Code first.").
- test-4 has won cups (crown shows next to the name); test-5 had a live 16-player cup (it closes by itself).
- **Cup Night QA clock (preview only, off by default; production has no such row):**
  - `cd /app/backend && python -m features.cups.qa_clock 18:50 --fresh` → Cup Night reads 6:50 pm IST, new empty night
  - `python -m features.cups.qa_clock 19:10` (7:10 doors open), `19:55` (reminder), `19:59` (draw a minute later) — same night, clock keeps running
  - `python -m features.cups.qa_clock off` → real IST clock. Always switch it off after testing.
- Throwaway guests for cups: any `X-Guest-Id: t18…` header. Diamonds for squad buys can be given to a throwaway guest profile only.
- API: `POST /api/rf/cups {kind, size, exam, picks, pids, gang_id}`, `GET /api/rf/cups/{id}`, `POST /api/rf/cups/watch {code}`, `GET /api/rf/cups/night?exam=JEE`, `POST /api/rf/cups/night/join {exam}`, `GET /api/rf/cups/cabinet`, `GET/POST /api/rf/squads[/buy|/equip] {id}`.

## Phase 19 (All India Rapid)
- Test board: test accounts (is_test) and guests whose X-Guest-Id starts with `t19` or `qa` play on a separate test board; real players never see them.
- **All India QA clock (preview only, off by default; production has no such row):**
  - `cd /app/backend && python -m features.daily.qa_clock 23:59:30` (today, IST) · `python -m features.daily.qa_clock 2020-01-20T23:59:30` (any day) · `python -m features.daily.qa_clock +1d` (next day) · `python -m features.daily.qa_clock off`.
  - QA days used by tests: 2020-01-xx, 2020-02-01 (2,000 synthetic test-board rows, `synthetic: true`), 2020-03-xx (500-player load). Always switch the clock off after testing.
- API: `GET /api/rf/daily?exam=JEE|NEET`, `POST /api/rf/daily/start {exam}`, `POST /api/rf/daily/answer {exam, i, choice|null, skip}`, `POST /api/rf/daily/finish {exam}`, `GET /api/rf/daily/board?exam&day`, `GET /api/rf/daily/misses?exam&day`.

## Arena checks after Phase 19 (daily pop-up)
- RETIRED (root, iteration_116): the old browser check `rf-start-sprint-lom` waits for a stale testid `home-screen`. Do not run it; Rapid Fire start is covered by `p45-regression-chapter-rf`.
- The Arena shows "TODAY'S BIG MATCH" once a day per session. Old checks rf-start-sprint-lom, rf-battles-history and p15-quickmatch-guest-bot-leave must close it first: after opening /quiz, wait up to 4 s for `daily-popup-exit` and tap it (helper: `/app/tests/ui_helpers.py` → `await open_arena(page, URL)` or `await dismiss_daily_popup(page)`).

## Phase 20 (Store, Vault, Rush, quests, profiles)
- Update-only: no seed changes. Avatar art is 18 small webp files in backend/static/avatars, served at `GET /api/rf/art/avatar/{id}.webp`.
- Throwaway guests `t20…` (X-Guest-Id). Coins/diamonds are given to these test profiles directly in Mongo (`rf_profiles.coins`, `rf_profiles.diamonds.{red,blue,emerald,gold,kohinoor}`), marked is_test.
- Screenshot guests: `t20shots01` (rich, Galaxy Queen + Kohinoor frame + Phoenix entry), `t20shots02` (100 coins, Owl Scholar + Gold frame).
- Rush/quests progress per IST day lives in `rf_day_stats` `_id "<uid>:<YYYY-MM-DD>"` (gems, sprints, correct, wins); set it directly to test claims. Midnight follows the daily QA clock.
- API: `GET /api/rf/shop`, `POST /api/rf/shop/buy {id, rid?}`, `POST /api/rf/shop/equip {id}` or `{id:null, slot}`, `GET /api/rf/vault`, `GET /api/rf/rush`, `POST /api/rf/rush/claim {id:"1|3|6|10|15"}`, `GET /api/rf/quests`, `POST /api/rf/quests/claim {id}`, `GET /api/rf/players/{pid|me}`, `POST /api/rf/profile/name {name}`.
- Measurements: `cd /app/backend && set -a && . ./.env && set +a && PYTHONPATH=/app/backend python tests/measure_phase20.py`.

## Phase 21 (Trophy Room, Friends League, Gang War legends, Champions Wall, crown share)
- Update-only: the only data change is a one-time backfill at startup. For any profile with XP and no `exam_stats`, it sets `exam_stats.{exam}` = {xp, wins}, so XP earned before this phase counts on the All India board. It never overwrites.
- Test isolation: `test_player: true` on profiles of is_test accounts and QA guests `t19…/t20…/t21…/qa…`. They see only the test XP board and test champions on the Champions Wall.
- League week = Monday 00:00 to Sunday 23:59 IST on the daily QA clock. Jump to the week turn with `cd /app/backend && python -m features.daily.qa_clock monday` (always finish with `... qa_clock off`).
- Weekly totals live in `rf_week_stats` `_id "<uid>:<YYYY-Www>"` (xp, wins). Podium claims are once-only docs in `rf_claims` `_id "<uid>:league:<week>"`.
- Screenshot data: `cd /app/backend && set -a && . ./.env && set +a && PYTHONPATH=/app/backend python tests/shots_phase21.py`. It makes 4 is_test friend accounts (Aarav Mehta, Diya Rao, Kabir Singh, Meera Iyer; PIN 4826), weekly/last-week XP and throwaway test cups `t21shot*`. The token for Aarav is written to /tmp/t21_token. Remove the cups with `--clean`.
- API: `GET /api/rf/trophy/board?exam=JEE|NEET`, `GET /api/rf/league/friends`, `POST /api/rf/league/friends/claim`, `GET /api/rf/league/gangwar`, `GET /api/rf/cups/champions`.
- Tests: `cd /app/backend && python -m pytest -q tests/test_phase21.py`.

## Phase 22 (Rank shell, Meri details, JEE Main Rank World)
- No seed changes. Meri details live in `rank_details` `_id "a:<account id>"` or `"g:<guest id>"`, as {jee, at}. `at` is the phone's save time in ms, and the newest save wins; a removal is saved as `jee: null`.
- API: `GET/PUT /api/profile/rank-details` {jee, at}, `GET /api/rank/meta`, `POST /api/rank/estimate` {marks, level, category, pwd}, `POST /api/rank/percentile` {percentile, category, pwd}, `GET /api/rank/chart?category=&pwd=`.
- Web: localStorage `witcards.look` = '"light"|"dark"' sets the Home theme; the Rank tab shows the opposite theme. For NEET, set `witcards.exam` = '"NEET"'.
- Tests: `tests/test_phase22_accuracy.py` (Q-140, compares against the reference module, tests only) and `tests/test_phase22_details.py` (Q-142).

## Deploy content fill (all phases)
- `data/bundle/` holds our exported content: content_cards (23,761), witcards (40), content_tables (12) and content_meta, plus `manifest.json` with sha256 checksums. `files.json` holds sha256 for the 73 Rank, syllabus, art, avatar and squad files.
- On every start, `features/content/bootstrap.py` checks the checksums and inserts only missing documents; it never overwrites. Status: `GET /api/health/content`.
- To rebuild after adding content: `cd /app/backend && set -a && . ./.env && set +a && python -m content_build.export_bundle`.

## Phase 37a: guests use every feature
- No sign-in is needed for any feature. Any fresh `X-Guest-Id` header (e.g. `p37<random>`) works for friends, Friend
  Codes, gangs, rooms, code duels and Friends Cups. A guest shows as "Guest · XXXX" until it sets a display name.
- Still account-only: sign-in (restore on a new phone), change PIN, forgot / reset PIN.
- Social budget: 40 friend adds / room joins / gang joins + invites per player per 15 min (both guests and accounts).
  Guests behind one IP share 150. Direct calls to localhost:8001 skip the IP budget. To reset: delete the
  `auth_limits` keys `social:<uid>` and `social_ip:<ip>`.
- Merge tests in `tests/test_phase37a.py` create throwaway accounts on 6001xxxxxx (PIN 5172), marked `is_test`.

## Phase 37b: gentle sign-in invitation (test-only controls)
- In the preview (Metro dev bundle, `__DEV__` true) the app exposes `globalThis.__witInvite`. Production builds have
  `__DEV__` false, so the controls don't exist there.
  - `__witInvite.reset()`: clears the counters and counts the first session as begun 3 min ago.
  - `__witInvite.setNow(epochMs)` / `__witInvite.advance(ms)`: fake the clock. The rule uses IST days.
  - `__witInvite.moment("rapid"|"favourite"|"dream"|"streak"|"rank"|"compare")`: raise a value moment.
  - `__witInvite.state()`: the counters plus `now`, `busy` and `open`.
- Example (Playwright): `await page.evaluate(() => { __witInvite.reset(); __witInvite.setNow(Date.UTC(2026,11,14,4,30)); __witInvite.moment("compare"); })`.
  The sheet's testIDs: `invite-sheet`, `invite-sign-in`, `invite-later`, `invite-sheet-scrim`.
- Device key: `witcards.invite` (localStorage on web). Server mirror: `GET/PUT /api/rf/invite` (guest header).
- Pure rule tests: `cd /app/frontend && node --experimental-strip-types src/account/invite/rule.test.ts`.

## Phase 39b: TEST colleges (preview only, never production)
Two clearly marked test colleges for the College cover / Story viewer: `test-engineering` ("TEST · Wit Cards Engineering
Sample", stream engineering) and `test-medical` ("TEST · Wit Cards Medical Sample", stream medical, the only NEET college).
Their facts come from the 39a test fixture (not real); their photos are real free-licence Commons photos already in our
store, captioned "Test photo: <college> campus (not this college)". They carry `test_data: true`.
- Import (fetches the photos through the normal pipeline, ~1 min):  `cd /app/backend && python -m features.colleges.testdata --import`
- Remove (colleges, stories, story pictures, Dream picks of them, the import log): `cd /app/backend && python -m features.colleges.testdata --remove`
- Remove only one: `cd /app/backend && python -m features.colleges.testdata --remove test-medical` (or `test-engineering`); only "TEST · " colleges can be removed this way.
- Phase 41 max-length college "TEST · Wit Cards Max-Length Sample" (`/colleges/test-max`, engineering): every text field at its checker limit (summary 280, 8 cards × 8 points of 220 chars, 140-char captions / news / updates). Import: `cd /app/backend && python -m features.colleges.testdata --import-max`; remove only it: `python -m features.colleges.testdata --remove test-max` (plain `--remove` removes all three). Test data only, never for production.
- Phase 42a college.v3 college "TEST · Wit Cards V3 Sample" (`/colleges/test-v3`, engineering): all 12 sections in college.v3 (pre-split tabs), 6 tabs each (Contact 5 + the end tab), every tab at the limits. Import (~10 s, photos reused from our store): `cd /app/backend && python -m features.colleges.testdata --import-v3`; remove only it: `python -m features.colleges.testdata --remove test-v3`. Currently imported (contact has 2 versions, for the roll-back CLI: `python -m features.colleges.importer --versions test-v3` / `--rollback test-v3 [--to N]`).
- Phase 42a Q-404 fit colleges "TEST · Wit Cards Fit Sample Alpha … Hotel" (`test-fit-alpha` … `test-fit-hotel`, 568 random checker-accepted tabs at the limits): `python -m features.colleges.testdata --import-fit` (~30 s); remove all 8: `python -m features.colleges.testdata --remove fit`. Currently REMOVED (kept out of the preview's Colleges list); import them again to re-run Q-404.
- Phase 42c scroll fixture: 420 TEST colleges a stream with no stories ("TEST · Wit Cards Scroll Sample …", ids `test-many-…`), for Colleges Home at 400+: `python -m features.colleges.testdata --import-many`; remove all 840: `python -m features.colleges.testdata --remove many`. Currently REMOVED.
- Phase 42c NIRF refresh hook test file: any `{"list": "NIRF 2026 Engineering", "rows": [...]}`; `python -m features.colleges.refresh nirf FILE --dry` (tests use test-v3 in a scratch DB; never run it without --dry on the preview DB unless asked).
- Phase 42c QA sheet: `cd /app/backend && /root/.qa/bin/python -m features.colleges.qa <college-id> --web /tmp/webX` (fit41 + contrast at 340/390, light/navy; `/root/.qa` is a separate venv with playwright + pillow using /usr/bin/chromium; export first with `cd /app/frontend && npx expo export -p web --output-dir /tmp/webX`). Sheets in `/app/memory/product/phase42/proof/qa/<id>/`.
- Phase 42c pocket runner: `python -m features.colleges.pocket engineering_top200 1 --dry` / `medical_top200 1 --dry` (DRY = nothing written; drafts + reports in `backend/data/colleges/drafts/`, git-ignored). Never run it without --dry on the preview DB unless asked (that imports the college for real into the preview).
- Phase 42c shared exam feed: `GET /api/colleges/updates?stream=engineering|medical`; it is also the `shared` field of `GET /api/colleges/{id}/section/updates` (published Updates sections: test-engineering, test-medical; test-max / test-v3 have 6 own tabs, so the feed is past the cap). Check links: `python -m features.colleges.updates_feed check`.
- Phase 42a API: `GET /api/colleges/{id}` is still the whole page (installed builds); `GET /api/colleges/{id}?cover=1` is the light cover the new app reads (stories are `lazy` stubs); `GET /api/colleges/{id}/section/{key}` one whole section.
- Open: `/colleges/test-engineering`, `/colleges/test-medical` (exam NEET lists only the medical one); viewer `/colleges/story/<id>?s=<story>`.
- v1 samples read as stories: `/colleges/iit-bombay`, `/colleges/nit-trichy`, `/colleges/r-v-college-of-engineering`.
- With the medical one removed, NEET Colleges shows "Medical colleges jald aa rahe hain".

## Match live duels (phase 96a, backend) — dev seams
- Duel routes (/api/match/v1/duels/*) answer only when the exam's portal flag is on, OR the backend runs with env `DEV_ROUTES=1`
  (not in backend/.env on purpose: a new .env key would be copied to production). The portal flag stays OFF.
- With `DEV_ROUTES=1` only: `MATCH_DUEL_BOT_WAIT_S=<seconds>` shortens the 20 s wait before the practice rival joins a Quick Match.
- Auth: the usual Match headers - `X-Guest-Id: <any id>` (guest) or `Authorization: Bearer <session token>`. Two different guest ids
  are two players. Friends/blocks are Rapid Fire's shared rf_friends / rf_blocks (by uid "g:<guest id>" / "a:<account id>").
- Tests: `cd /app/backend && python -m pytest -q tests/test_match_phase96.py` (isolated <DB_NAME>_pytest_match96; never the live DB).

### DEV_ROUTES=1 on the preview backend (root, 22 Dec, phase 96 ops) — PREVIEW ONLY; REMOVE BEFORE ANY PRODUCTION CHECK
- Set in the supervisor program env of [program:backend] (/etc/supervisor/conf.d/supervisord.conf `environment=…,DEV_ROUTES="1"`), NOT .env; no code default. Production stays off.
- The platform rewrites supervisord.conf on a container restart; the watchdog's `preview_dev_routes_guard` (features/witcards/engine/watchdog.py, hosted by wc_postgate, every 5 min, preview APP_URL only) re-adds it and restarts the backend only. Remove that guard call + the env entry before any production check.
- Backend effect: opens /api/match/v1/duels/* only (nothing else in the backend reads DEV_ROUTES). MATCH_DUEL_BOT_WAIT_S is unset (real 20 s bot wait). Portal flags untouched (JEE/NEET false).
- Testers: use `X-Guest-Id: tscheck-…` guests; delete any smoke duels from match_duels afterwards.

### Match learning day clock (phase 98a) — preview/dev seam
- The Match revision queue (`/api/match/v1/learning/*`, Leitner due days, the 20-reports-a-day limit) reads the IST day from RF's QA-shiftable day clock, `features.daily.clock`. It is imported the same way the Match boards do it; there is no Match-only clock row.
- Jump a day: `cd /app/backend && python -m features.daily.qa_clock +1d` (or `2026-12-25T10:00:00`). Back to real time: `python -m features.daily.qa_clock off`. This also moves All India Rapid / league days on the preview, so always switch it off afterwards. Production has no `rf_qa` row, so production runs on the real clock.
- The learning routes use the same gate as every Match route: the exam's portal flag, or `DEV_ROUTES=1` on the preview.
- Owner review CLI: `python -m features.match.reports list | show <set_id> | resolve <set_id> keep|retire --by "<who: why>"`.
- Test players for reports: RF's rule (t19/t20/t21/qa guests, accounts with is_test) plus guests whose id or name starts with "tscheck". Their reports never count towards a pause.

## Owner speed page (Phase 107)
- Route: /owner-speed · token = backend env OWNER_ADMIN_TOKEN (preview value: tAlqg3rcGudbPWMJsQgwCaHb) · header X-Owner-Token

## Phase 135 heavy-user TEST accounts
Deleted at "close phase 135" (30 Dec 2026); no perf135 logins exist any more.

## Phase 144 (player report + block)
- Uses the fixed TEST accounts test-1 (reporter / blocker) and test-2 (the second account, reported / blocked), plus test-3 for the daily-limit check. Phones and PINs are as listed above for test-1..test-3 (`features/accounts/test_accounts.py`). `tests/test_phase144_moderation.py` cleans the reports and blocks between them before and after each run.
