# Wit Cards: PRD (living)

Source of truth: `/app/memory/product/` (overview.md, phase1/requirement.md, phase1/journeys.md). The old app's history is in `/app/jeelive_reference/memory/` and is not this app's spec.

## Problem
Wit Cards is an ultra-light, elegant phone app for JEE and NEET with three features: Rank, Rapid Fire (the "Quiz" tab) and Stories. It runs on its own server and database, makes no runtime calls to the old app, has a frosted and glossy glass look (dark smoked and light pearl), and is near-monochrome. The plan has 30 phases (see overview.md).

## Architecture
- **Frontend:** Expo SDK 58 with expo-router, in `/app/frontend`. Tabs (Home, Rank, Phoenix Quiz, Battles, Mission), plus the chooser, Me, /subject/[id] and /colleges. One module per pocket under `src/`.
- **Backend:** FastAPI in `/app/backend`. `core/` plus `features/<name>/` (router, models, service), with every route under `/api`. MongoDB `home_config`.
- **Old app:** a read-only copy in `/app/jeelive_reference/`. It is never bundled or served.

## Personas
- Guest student (JEE or NEET)
- Signed-in student (Phase 3)
- Owner

## Done
- **2026-12-10, Phase 1 Revision 3:** traced Phoenix in a 68 pt glossy bubble; traced warrior icon for Battles; luminous drifting backdrop and lucid glass; pink (light) / crimson (dark) whisper on the 2×2 tiles; Rank cards (Cut off, Rank World, Target marks) below the grid opening /rank?tool=…; Home scrolls. Shots are in `phase1/shots/r3/`.
- **2026-12-10, Phase 1 Revision 2:** the old app's placement: 5-place bar with the Phoenix "Quiz", Home = header + greeting + Stories + Explore 2×2 grid, subject and Colleges pages, Battles, Mission, and Me as a screen. Shots are in `phase1/shots/r2/`.
- **2026-12-10, Phase 1 (foundation + Home look):**
  - moved the old app into the reference folder, with nothing deleted
  - lean app and server
  - two glass themes and design tokens
  - glass kit, line icons, backgrounds, Geist type, motion with Reduce Motion and the Smooth Mode base
  - SVG logo and wordmark
  - exam chooser and exam switch
  - Home: greeting, soon Stories row, Rapid Fire and Rank cards
  - glass tab bar, soon tabs, Me (Look and Exam)
  - offline fallback, 340-wide fit, no-old-app guard
  - owner screenshots
  - full details in `phase1/report.md`

## Revision 4 (Dec 2026)
- Phoenix key inverted per theme; wings flap and rim arc turns. Pauses under reduced motion, Smooth Mode, background, or a covered bar.
- Instagram-style gradient story boundaries that turn slowly.
- Royal red text in dark (large #F2445C ≥3:1, small #FF889D ≥4.5:1), royal blue text in light (#2341B0); no pure black or white text. WCAG large/small split: min 3.07 large / 4.83 small in dark, 6.55 / 4.91 in light.
- Tester iterations 6–7 passed. Screenshots are in `shots/r4/`.

## Gate
**The owner must pass Home (JRN-47) before any other screen's UI goes ahead.** Screenshots are in `/app/memory/product/phase1/shots/`.

## Backlog
- **P0:** owner pass on Home. Then Phase 2: copy content (JEE and NEET cards, chapter lists, Rank files) from the reference into our own database, with checksums.
- **P1:** Phase 3 (phone + PIN accounts, guest merge, sign-in pop-up). Phase 4 (Rapid Fire arena and Solo Sprint).
- **P2:** Phases 5–30, per overview.md.

## Phase 2 (10 Dec 2026): content copy + syllabus backbone + Stories row
- 23,761 Rapid Fire cards copied unchanged into Mongo (`content_cards`), idempotent (`python -m content_build.copy_content`). 100% linked to backbone chapters; 0 brand mentions.
- REQ-117b: JEE Physics/Chemistry cards are shared to NEET (NEET serves 13,126 = 3,342 own + 9,784 shared). The 4,261 duplicate NEET questions are stored but not served.
- Rank files (identical sha256), Rapid Fire tables and art are copied.
- Syllabus backbone (NTA JEE Main 2027, NMC NEET UG 2026, NCERT rationalised): JEE 75 chapters, NEET 82 (Botany/Zoology), with stable ids and 1,005 subtopics.
- `/api/content/syllabus`, `/chapters/{id}` and `/report`: ETag/304, gzip, p95 ≤ 193 ms, syllabus ≤ 19 KB gzipped.
- Stories row: JEE 6 / NEET 8 subject-and-class rings, scrolling sideways. Tester iteration 8 passed.
- Next: Phase 3 (accounts, guest mode, sign-in pop-up). AI content waits until the end; no Universal Key.

## Phase 3 (10 Dec 2026): accounts, guest mode, sign-in pop-up
- Phone + 4-digit PIN accounts (bcrypt), recovery-code reset (XXXX-XXXX, shown once), Change PIN, New recovery code, Sign out, Delete account.
- Atomic limits: 5 wrong tries per number per 15 min, 30 per IP. Sessions are sha256-hashed bearer tokens, and a dead session quietly turns back into a guest.
- The guest → account merge happens once per guest id (a registry); the account's exam is saved.
- The Save-your-progress pop-up component and hook are ready; they get wired in Phase 13.
- TEST accounts are in test_credentials.md (seed: `python3 -m features.accounts.seed_test`). Tester iterations 9–10 passed.


## Phase 4 (10 Dec 2026): Subject feature + Wit Cards (+ Phase 3 Revision 2, pocket 4a)
- 4a: client IP = ingress hop only (X-Real-IP or right-most X-Forwarded-For).
- Revision 2: recovery codes off (code dormant); simple Forgot PIN (number + new PIN twice); no recovery screens in flows; Me without "New recovery code".
- witcard.v1 import + checker (CLI), LaTeX→SVG at import, vector diagram spec; chapter cards API (ETag/gzip), counts, favourites, seen, merge plug-in.
- Screens: Subject (Class tabs, Botany/Zoology), Chapter, Deck (swipe, first unseen, chips, star), Favourites; offline cache of opened chapters.
- 40 hand-written sample cards; /app/content_kit with 157 per-chapter prompts.
- Tests: pytest 53 passed; testing agent iterations 11–12 all fixed. Report: memory/product/phase4/report.md.
- Next: owner fills chapters via the content kit; Q-31 Plan (payload) is the one quality goal not reached.

## Phase 13 (10 Dec 2026): Rapid Fire core + glass interaction kit
- /api/rf: catalog, deal 30/50/100, complete (server key, idempotent), offline rounds, history, review, repeat, phone bank parts, merge plug-in.
- Arena (own bar: Home, Trophy, Arena Phoenix, Gang, Store), picker, sprint (20 s ring, auto-advance 1000/2400 ms), result, Battles history + swipe, chapter "Rapid Fire this chapter", guest sign-in pop-up, softened sfx.
- src/kit: shared glass interaction kit (CTA/Done morph, skeleton, star bounce, badge, step track, breath, toggle, slider, stepper, search, chips, plan picker, PIN boxes, swipe row). Retrofit: PIN boxes, stars, skeletons, toast.
- Tests: test_phase13.py 9 passed; testing agent iterations 13–15. Report: memory/product/phase13/report.md.
- Next: Phase 14 (XP, coins, gems, reward panel).

## Phase 14 (10 Dec 2026): rewards + modes + celebrations
- XP/levels/coins/5 diamonds/IST streak + freeze/badges, pay once; reward panel + level-up; guest merge.
- Weak Topic Sprint, Revision cards, Practice Rival (bot + rubber band, forfeit); in Battles.
- Phoenix flight, combo meter, cheer squad (own modest art), still under Reduce Motion, silent with Sound off.
- Content fix: answer-revealing formulas hidden until answered (2781 cards). Report: memory/product/phase14/report.md.


## Phase 15 (Dec 2026): live multiplayer
Quick Match with a practice rival fill-in; WebSocket with polling fallback; server-timed matches; anti-cheat; tie-break by time; forfeit; payouts once per player per match; Friend Codes and the Friends page (Gang tab); code duels; 5-seat match rooms with a banner and Badla. Report: memory/product/phase15/report.md. Next: Phase 16 (watching matches and the live strip).


## Phase 16 (Dec 2026): watching + Gangs & Gang Wars
Live strip; spectator duo/list/team layouts; circle-only watching (max 100); gangs with emblems, invite links and leader rules; Gang Wars with best-N scoring and W/L/T. Report: memory/product/phase16/report.md.

## Phase 18 (Dec 2026): Knockout Cups, Cup Night, crown, Cheer Squad levels
- Open/Friends cups 4/8/16, Cup Night daily 8 pm IST (server tick, QA clock), crown everywhere, Trophy Cabinet card, 4 Cheer Squad levels (diamond buy once). See memory/product/phase18/report.md.
- Next: push reminders for Cup Night (later phase), all-time cup board, leagues.

## Phase 19 (Dec 2026): All India Rapid (daily run) + Misfires
- Daily 45-card deck per exam (JEE PCM / NEET PCB), one server-timed try, pay once, live board (top 100 + own place, separate test board), arena card with 5 looks + daily popup, result / board / Misfires / Wit Cards share card, QA day clock. See memory/product/phase19/report.md.

## Phase 20 — Store, Diamond Vault, Diamond Rush, daily quests, looks, player profiles (Dec 2026)
- Backend `features/store/` (store.py, look.py): catalog/prices from the reference shop.py; 18 original avatars (Owl Scholar and Professor Nova replace the IP-based ones), served lazily from backend/static/avatars; buy/equip/unequip; once-only claims in rf_claims; Vault; Rush (5 chests) and 3 quests per IST day (daily QA clock); player profiles (404 for blocked users, no phone numbers or codes); name change (24-character cap, Phase 16 filter).
- Equipped looks appear in duel seats, the entry show, friends, rooms, gangs, cup seats, the daily board and watch.
- Frontend: Store tab (src/store/StoreTab.tsx), code-drawn frames and entry effects (src/store/Look.tsx), Rush/quests on the arena home (src/store/DailyRewards.tsx), /rapid/vault, /rapid/player/[pid], and "Change name" in Me.
- Tests: tests/test_phase20.py, tests/test_phase20_t1_public.py, measure_phase20.py; testing iterations 33 and 34.
- Next: Phase 21 moves Rush and quests to the Trophy Room.

## Phase 21 — Trophy Room, Friends League, Gang War legends, Champions Wall, crown share (Dec 2026)
- Backend `features/trophy/trophy.py` covers the All India XP board per exam (separate test board), the weekly Friends League with a once-only podium prize, Gang War legends (bots excluded) and the Champions Wall (test champions are kept to test phones). `rewards.award` now counts exam XP and weekly totals. The daily QA clock gained `monday`.
- Frontend: the Trophy tab is now the Trophy Room with Ranks, Rewards and My matches (`src/trophy/*`). Diamond Rush and the quests moved into Rewards. The Champions Wall is on the arena home. The crown share card (`src/cup/CrownShare.tsx`) opens from the crown celebration and the Trophy Cabinet.
- Fixes: the profile line reads "{title} · Level N"; Store state is shared across screens, so the arena tint changes at once.

## Phase 22 — Rank shell (inverted theme), Meri details, JEE Main Rank World, Percentile chart (Dec 2026)
- Backend `features/rank/` holds `jee_main.py` (the reference maths ported line for line, reading our own `data/rank/jee_main_2026.json.gz`) and `router.py` (`/api/rank/*`, `/api/profile/rank-details` with newest-save-wins and the guest→account merge).
- Frontend: Rank tab (`app/(tabs)/rank.tsx`), shown inverted against Home via PrefsProvider. `src/rank/*` holds DetailsBar and the form, RankWorld with MetalCard, paper rows, notes and PercentileChart, and RankShare.
- Deploy: content bundle and first-start fill (`features/content/bootstrap.py`, `/api/health/content`). App id is now com.witcards.app.

## Phase 23 — Rapid Fire = the reference look exactly, pocket A (Dec 2026)
- Reference arena UI ported as is into `frontend/src/jl/` (tokens, Figtree/RobotoMono, Art, Glitter, TopStrip, illustrated ArenaBar, LobbyTab with every section in order, ScopeSheet, WeakSheet, SoundSettings, DailyPopup), thin adapters onto /api/rf, NEET (PCB tile/tabs).
- New read-only GET /api/rf/badla; big arena scenes lazy from /api/rf/art/arena; 16 original avatars restored (owl/nova replace copied characters); NEET PHY CHEM BIO tile; microphone permission removed.
- Measures in `product/phase23/report.md` (Q-152 541 ms, Q-153 ≤2 slow frames, Q-154 989 KB). Parity list `product/phase23/parity.md`.
- Next: pocket B (Phase 24, play screens), pocket C (Phase 25, Trophy/Gang/Store/cups/profiles/squads, squad art mapping).

## Phase 24 — Rapid Fire play screens in the reference look, pocket B (Dec 2026)
- Ported: Solo/weak/revision/repeat/rival card screen + summary, live duel (ArenaWait, VS EntryShow, MatchResult), new Play Friends challenge screen, room, watch, All India, challenge banner, cheer squad, level-up. Logic and rules unchanged.
- REQ-600 Badla scope sheet fixed; REQ-610 no bare "Session not found" (saved result or kept round).
- Measures in product/phase24/report.md (start 1273 ms, tap 93 ms, art 989 KB; smoothness not met in dev preview).

- 2026-12-20 Phase 71 (speed/security/launch hygiene): PIN lock doubling, guest cap/IP, RF integrity (online+offline), 1 MB body cap, Terms/Privacy/Delete public pages (DRAFT legal), Night reminder (local), /design-lab dev-flag gate, client_ip fix. Report: memory/product/phase71/report.md

## 21 Dec 2026 - Match W3 / Phase 92 (content factory v1 + 29 JEE Physics chapters) - DONE (dev-preview only)
- 996 verified Match sets across all 29 JEE Physics chapters; bucket match-jee-phy $20.97 / $21 (cap). Avg coverage 44.2% (declared deviation -> W8-W10).
- Quality layers: q0 correctness in the Pro verifier, writer-named traps, verified trimmed Q↔A stems, glyph whitelist, notation canon
  (dots, denominators, chapter symbols, °), no "_", question blanks, soft hyphens (pyphen) - 0 tiles below 12px at 340/430.
- Pilot q0 pass (match-q0-pilot $0.40/$0.60); pilot 71/76.
- Multi-chapter sessions (chapter_ids 1-5, merged pool, cross-chapter ambiguity exclusions, ceiling = min) with goldens + 4,000/4,000 parity; /catalog features.multi_chapter.
- Ops fixes: bundle checksum writer (files_ok true), fixed per-phase countgate baseline with explained/unexplained drops, gold.py hidden_reason, 139 reasonless hidden cards backfilled, stale tests -> baseline invariants.
- Next: W4 Chemistry factory run (root decision), coverage repair for the remaining chapters, fit-queue rewrites (11 queued).

## Phase 102 (S1) - speed & stability - Dec 2026
- Home art via server-derived webp (`/api/art/v1`, immutable cache, original URLs as fallback): cold images 3.8 MB -> 0.43 MB, Home art painted 16.1 s -> 8.8 s (6x CPU, Fast 4G); scroll 55.5 fps, 0 long frames.
- Colleges: 60 s server cache + single-flight, pre-gzipped bodies, ETag/304; route code prefetched on web. Backend at 0.25 CPU/100 students: p95 5.6 s -> 0.39 s, 45 errors -> 0.
- Stability: per-route error boundary + Retry, offline banner, client-error telemetry, capped slow log, loop-lag probe, owner CLI `python -m features.telemetry`.
- Fixed: Gang War board pile-up; stories bundle manifest lost `resync: hash` (importer now preserves it); false "Soon" flash on Stories rings.
- Open: cold TTI ~5.4 s (JS parse), loop-lag max 705 ms, RF card pool in memory, memory soak / Play readiness not run. Details: memory/product/phase102/perf_after.md

## Phase 104 - Formula, Dream target, ∞ Match bubble, glass subject tabs - 24 Dec 2026 (preview only)
- Formula row (Class 11/12 story rings) above Important on every subject screen; ⭐ Formula bubble first on Home → new /formula screen (JEE 6 / NEET 8 rings, error card + Retry).
- Dream College empty bubble = 3D arrow-in-target art; JEE Home: one rotating ∞ Match bubble replaces the three portal rings (UI-thread / CSS-compositor spin, still under reduced motion / low-end).
- Match setup: coloured glass subject tabs with per-tab counts, choices kept across tabs, deep links; Play caps at 5 chapters with a note.
- JEE Match portal ON in preview (portal CLI); NEET off. Numbers and art derivation: memory/product/phase104/evidence.md.
- Next: owner review of shots → independent e2e of 102+103+104 → Phase 105 (butter smooth everywhere) → Deploy.

## Phase 105 (S2) - butter smooth everywhere - 25 Dec 2026 (preview only)
- Measured on the production web export (before vs after: `memory/product/phase105/audit_*.json`, `perf_after.md`).
- **Web animation loops moved to compositor CSS keyframes, on plain Views.** These are the Quiz orb, the Important tab ray, the Rank dial, the Story glow and the Glass sheen. Home idle main thread went from 2.3 s to 0.23–0.32 s per 4 s. Native is unchanged.
- **Taps paint first.** The tab bar, Rank cards and profile navigate after the press frame. Rank tools and Quiz lists mount after the first frame (`src/kit/AfterPaint.tsx`). Hidden tabs freeze. INP p95 went from 408 to 192 ms.
- **Low-end tier.** A web `deviceMemory ≤ 2` or `≤ 4 cores` hint starts Smooth Mode level 2: no blur and fewer loops, same layout.
- **Backend.**
  - FastAPI's lazy route build now happens before serving (`_warm_routes`). Loop lag went from 406–420 to 88–109 ms.
  - Logging goes through a QueueListener.
  - `gc.freeze` runs at startup.
  - Portal flags are memoised for 5 s.
  - First-screen endpoint p95 is 79–88 ms (100 students, 0.25 CPU, 5 min, 0 errors).
- Pixel compares are identical. Goldens are 86/86. Match, Stories and Phase 102 suites are green.
- **Missed:** Colleges fling blanks and FPS (next: FlashList), cold and warm start of 5.2 s / 3.7 s (next: split the 2.4 MB common bundle), long tasks of 300–425 ms, the RF arena at 47 fps, and Story viewer cold open.

## Phase 105 part 2 - 25 Dec 2026 (preview only)
- **Colleges:** 0 blanks over 8 flings at 4× CPU and 57 fps. The old "flashes" were the meter's probe resting on the 8 px gap between rows; the list code is unchanged.
- **RF arena loops on the web** now run as Reanimated CSS keyframes (`src/jl/webLoop.ts`). Idle JS style writes went from about 4,400 to 147 per 4 s. Native is unchanged.
- **Story viewer** warms on press-in and on idle. It opens in 0.5–1.2 s at 6× CPU.
- **Hidden web tabs** use `content-visibility: hidden`. Home's Rank cards mount after Home's first frame.
- **INP p95** went from 192 to 152 ms.
- **Still missed:** cold start 4.8 s and warm start 3.7–3.9 s (strict meter), long tasks of 370–560 ms on first screen mounts, and the Colleges open after a Home return (2.7 s). The bundle stays 3.5 MB, because the shared `__common` chunk needs a `metro.config.js` change.
- Independent test `e1_test_reports/iteration_129.json`: all passed.

## Phase 106 (2026-12-25): Speed Score push
- Speed meter: `src/perf/meter.ts` sends beacons to `POST /api/perf/v1/beacon` (perf_beacons, 30-day TTL); the `/perf-lab` dev page reads `GET /api/perf/v1/sessions` (404 in production).
- The preview now serves production JS (`start` = `expo start --no-dev --minify`). Also: syllabus/card memory cache, PressScale no longer subscribes to route changes, Android has no live blur, native stack transitions take 220 ms.
- Lab Speed Score: preview 30→54, export 61→64. The ≥80 must is NOT met. See `memory/product/phase106/perf.md`.
- Backlog: native FlashList and loop pausing, a cheaper navigation mount, and the Quiz arena scroll.
- Phase 106 part 2 (2026-12-26): splash ≤ 240 ms cold / skipped warm; fonts preloaded and registered via FontFace; start work deferred; web service worker for hashed bundles; lazy MDI on the web; tree-shaking flags on the export; per-tab fixed theme; layout-free gradients on the web; loops pause while scrolling. Export 64→75 and preview 54→57; the ≥ 80 must is NOT met (S7 jank, cold parse). See `phase106/perf.md`.
- Phase 106 part 3 (2026-12-26): idle pre-mount of Home's next screens (web), StackTheme, loops pause by class, background loads wait for a calm page, Quiz sync after paint. Export 74→75 (best 78) and preview 56; the ≥ 80 must is NOT met. S7 and S4 are the blockers (perf.md part 3).

- 2026-12-26: Phase 107 (launch safety net: backup drill, parity, dev-route lock, owner speed read + /owner-speed, beacon rate limit, /api/health/deep, smoke scripts, rollback + Hinglish deploy checklist, crash counts) and Phase 108 (Colleges names only, COLLEGE_PHOTOS flag, index v=2) done. Evidence: memory/product/phase107|108/evidence.md

- 2026-12-26: Phase 109 (scope freeze: error/empty states with Retry, Draft banner removed, NEET Match Soon, Delete account purges personal data, public legal URLs, version+support, Android double-back, input font scaling, P108 nits, Object Storage backup) and Phase 110 (content quality gate: validators, health report, quarantine r110-1, safe fixes, verified-first RF, $100 budget ledger + guard) done. Evidence: memory/product/phase109|110/evidence.md

- 2026-12-26: Phase 111/112 NEET state quota: schema + API /api/rank/neet/state, per-state flags; Maharashtra ON (official CAP R1 list, 38,372 rows, 20/20), 8 states OFF with reasons; State picker + State quota section in NEET Rank, college page rows, Compare row. Evidence: memory/product/phase111|112/evidence.md

## 27 Dec 2026 · P116 + P117 (built, $0)
- P116: full backend suite triaged to green (sequential and parallel), Play Store kit (phase116/play.md), store graphics (/app/store-screenshots/v1), targetSdk 36 / 16 KB pages, web SEO (meta/OG/robots/sitemap), RF count-up shows the final credited value, scope-sheet tabs scroll the active one into view.
- P117: no account-exists leak in forgot-PIN, sign-up probe cap, IDOR sweep from openapi.json, production lockdown + own-origin CORS + security headers, write rate/body limits, WS forged-player tests, bundle/log secret scan, dependency audit (oauthlib 4.0.1), deletion sweep with tombstoned shared seats.
- Earmarked $21.63 for P124 (42 NEET Physics/Chemistry RF chapters from verified Wit Cards).

## 2026-12-28 · P130 / P130b / P131 (NEET state quota)
- P130b: owner's research ranges imported as `andaza` (740 cells, fidelity 0); official wins per cell; every andaza value chipped "Andaza · official nahi" + tier + sites; Rajasthan ON from its board site (260 rows, full-row 0); no state blank.
- P130: Delhi ON (MCC DU/IP/CW, SHA-256 = official URLs, full-row 0); one rank-type engine (AIR / KEAM / TN merit); profile → state category table; ETag/304; marks→AIR table (official Kerala-list points first); names-only pages for all 439 served state-row colleges (0 silent unmatched, 16 fuzzy reviewed).
- P131: "Meri chances" screen (/rank-neet-chances): MCC AIQ + state in one Safe/Possible/Reach list by one rule, rounds per college, filters/sort, Sources + Domicile cards, offline copy, rank-band share card.
- Next: phase132 docs from root.

## 30 Dec 2026
- P133c (speed): granular chunks re-measured with the SW and dropped again (56 vs 61); Quiz lobby + Settings render the fold first (Quiz arena −27…−31 %); SW trickle-precaches the whole route-chunk graph after 30 s idle and prunes old builds' chunks; All India / Cup Night clocks no longer re-render their cards. Lab score 60/61 vs 58/59 same hour; Musts (70, 1.5 s repeat, 10/12 ≤ 600 ms) not met — levers need root decision. Evidence: memory/product/phase133c/evidence.md.
- Stories: persistent hide-list (story_hide; ring + card id + text hash) — ring rebuilds re-hide unless the source text changed and a fact check cleared it; the 10 re-shown slides checked vs source + NCERT and accepted.
- P134b closed: $39.29 / $40 Emergent; 275 live P134b sets (386 NEET total), 25 playable chapters, portal NEET OFF, release mr-6c318a43c42e, integrity118 + bundlecheck ALL EQUAL. Evidence: memory/product/phase134b/evidence.md.
- Root 30 Dec: NEET 2-tile sets accepted; composer prefers 3+ tile sets on NEET when a full deck exists (JEE unchanged). All 111 P134 sets quarantined ("p134 shorthand, superseded by p134b"): NEET Match = 275 live P134b sets, 20 playable (Chem 10, Phy 7, Zoo 3). mr-a81888eecb7d, integrity + bundlecheck ALL EQUAL, suite 2272 passed. Web speed closed at ~60 (Home is 364 nodes itself; the rest are premounted screens).
- Root 30 Dec #2: iteration_140 failed 3/40 → full manual review of 275 P134b sets (53 quarantined, 10 trimmed) + 81 reviewed sibling conflict pairs (NEET only): 222 live, 13 playable (Chem 7, Phy 5, Zoo 1). mr-01a425778dd0, integrity + bundlecheck ALL EQUAL, suite 2270 passed.

## 31 Dec 2026 · P137 / P138 / P136 (preview only)
- P137 Android crash, CONFIRMED from the owner's Fold7 bug report: the Match level slider's onFinalize worklet called a plain fn (`frac`) on the UI runtime. Fixed. The worklet guard was widened and runs in pytest; there is a headless 20× level-change test; native board pan; minify/shrink OFF; fold configChanges plugin; crash Details/Copy plus a last-crash card; owner crash list; versionCode 2; dev-only /crash-lab.
- P138: one ChapterChooser (Wit Cards single-pick, Match multi). Wit Cards asks for a chapter first and has Chapter|Cards tabs, a chapter strip, Continue and per-chapter saved positions. Match has a red "Select chapter" button and an opaque dock.
- P136 NEET Match round 3 (Emergent key only, $38.88/$40): 621 live sets, 55/82 chapters playable (Botany 17, Zoology 14, Chemistry 17, Physics 7). Full $0 manual review of 399 sets; 156 sibling pairs. The NEET portal stays OFF until the independent 40-set review passes.
- Next: root's 40-set review → NEET portal ON in preview; Physics top-up (about $20–25); the owner's Android build to confirm the crash fix and native drag on the Fold7.
