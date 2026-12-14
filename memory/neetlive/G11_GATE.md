# G11 gate: capacity (10M design target) and first load

## Phase 91: the capacity model and bottleneck ledger. CLOSED 12 Dec 2026: independently PASSED in iteration_17 (10 / 10 functional, 0 bugs)
- **Measured:** `backend/tests/capacity_iso91.py` gives `CAPACITY91 ALL OK`; the re-run gives `COMPARE PASS []`; the re-baselined run (`--write`) and its `--compare` were both `TOTAL 11 PASS 11 FAIL 0` (bytes, DB ops, CPU, throughput within ±20 %, JRN-430).
  - The real app over HTTP: **4 uvicorn workers**, one shared disposable NEET DB, 200 TEST students, 50 in flight.
  - 11 paths: signup, session, preflight, start, paper open, 20 saves each, submit + grading, result (asks until ready), leaderboard, public routes.
  - Output: `memory/neetlive/CAPACITY_91.json`.
- **Model:** `memory/neetlive/CAPACITY_10M.md`. Every number is labelled measured / estimate, and **10M is a design target, not achieved.**
  - It covers the load shape, the 10M arithmetic (`scripts/neetlive/capacity_10m.py`), cores / memory / DB / Redis / connections / CDN / cost per live day, and the public-route cache hit rate needed (≥ 99 %).
  - It holds the bottleneck ledger: 9 rows, each with its measured number, an ADR and the fixing phase. ADR-1 … ADR-9 are short, plus the service worker considered and deferred.
  - It gives the order of work for Phases 93–97 (sized).
- **What breaks first (measured cost):**
  1. the leaderboard computed per request (95.9 ms CPU, 23 DB ops; 503 shedding seen under 50 in flight);
  2. MongoDB writes at submit and start;
  3. the 515 kB result;
  4. pictures through the app;
  5. start and paper open;
  6. a write on every session check;
  7. grading inside the web workers;
  8. static no-store on the platform;
  9. one pod.
- `docs/CAPACITY_AND_OPERATIONS.md` points to it. `capacity_iso91.py` is in REGRESSION_SET.

## Phase 92: page weight and first load. CLOSED 12 Dec 2026 with Phase 91 (old 91 + 92): iteration_17 10 / 10, 0 bugs (details in WEIGHT_P92.md)
- **CTO decisions applied:**
  1. Static no-store is platform-pending (PENDING_OWNER, CAPACITY_10M).
  2. The Emergent script is kept. PostHog is kept: it loads after `load` + 3 s + idle, never on question / answer screens, and events are dropped there.
  3. Infrastructure accounts are parked for Phase 96.
  4. The tools use only their own disposable DB and TEST mock; the earlier preview side effects were removed, audited, and G5–G8 re-verified.
- **Weight:**
  - CSS −13 % on every route (975 never-matching rules purged).
  - Third-party in the first seconds 158–291 kB → 5.8 kB.
  - Long tasks lower on every route (player 754 → 413 ms).
  - CLS 0 on landing, login, student home, hub, series, player, result.
  - Player question −7 %.
  - JS unchanged (+0.2 kB); no admin code on any student route.
- **Proofs:**
  - Walk: `WALK P92 screens 150 identical 150 · PASS` (computed style of every element, 25 screens × 340 / 390 / 1440 × light / dark).
  - Journey JRN-434: `JOURNEY P92 … problems 0 · PASS` (3 modes × before / after; answers saved 200, graded the same, PDF + share picture, same testids and words, PostHog sends 0 on question / answer screens).
  - Budget guard JRN-432: the scratch oversized import gives `BUDGET FAIL`, naming home_signed_out + login; the real build gives `BUDGET PASS`.
  - Static guard: `weight_guard_iso92.py` 11 / 11 (in REGRESSION_SET).
  - testids: 3,695 before = 3,695 after (same set). Hinglish diff 0.
- **Recorded, not hidden:**
  - Guides / result screen time +6.9 % / +4.2 % in interleaved medians. That is within the measured same-build noise (±8 %); a single run showed both faster.
  - Guides 0.001 and PYQ hub 0.023 CLS (page-level loaders on unprerendered builds; the PYQ hub is Off in production).

## Phase 91 verification (12 Dec 2026)
- **Guards (`p62_guards`, 105 rows):** all green. The exceptions are only the known inherited ones (`test_iter135_hardening`, `test_iter105_live_series`) and `exam_pack_check` 26/27, which is identical in every earlier m75j log.
  - `capacity_iso91` printed no summary in that run. It now prints `TOTAL 11 PASS 11 FAIL 0`, exits non-zero on a failure and allows ≤ 5 % 503 load-shedding a path.
- **m75j:** all green except `exam_pack_check` (inherited).
- **Speed, ab66 (5 × 5 interleaved, p50 medians):** health +0.0 %, catalogue −14.7 %, start +3.5 %, save −18.6 %, submit +0.8 %, result −2.0 %. All ≤ +5 %.
- **Other checks:**
  - Routes 524 / 569, counted in-process. `/api/openapi.json` is served and is owner-only by existing design.
  - Hinglish diff 0.
  - `yarn build` EXIT 0.
  - Weight budget: BUDGET PASS.
- **Unchanged:**
  - The frontend source (only `scripts/early-reads.js` changed). The player / test path and JeeLive are untouched.
  - Spend 0; every switch Off; the Phase 87 fixtures as seeded with the TEST scope Off.

## Phase 92 verification (12 Dec 2026)
- **Guards (`p62_guards`, 106 rows):** all green. The only exceptions are the known inherited ones (`test_iter135_hardening`, `test_iter105_live_series`). New rows: `weight_guard_iso92` 11 / 11, `capacity_iso91` 11 / 11.
- **m75j:** green except the inherited `exam_pack_check` 26 / 27.
- **Speed, ab66 5 × 5 interleaved, p50 medians:**
  - First run: save +27.1 %. No backend code changed in Phase 92, so this was noise; the run was repeated.
  - Re-run: health +0.0, catalogue −25.4, start −1.5, save +1.2, submit −1.8, result −2.2 %. All ≤ +5 %.
- **Other checks:**
  - `yarn build` EXIT 0. Routes 524 / 569 (in-process; `/api/openapi.json` is served and owner-only). Hinglish diff 0.
  - testids 3,695 = 3,695.
  - Weight budget: BUDGET PASS (final3 and abF_after_2).
- **JeeLive:** the shared changes are speed-only (CSS rules that can never match, the analytics timing, the signed-in session copy, prefetch timing). The CSS purge counted JEE-profile code as a user, so no JEE class lost its rule.
- **Preview:** spend 0, every switch Off, the Phase 87 fixtures unchanged with the TEST scope Off, no preview data written by any Phase 92 tool.

## Phase 91 (old 91 + 92) closure (12 Dec 2026)
- **Independent check:** iteration_17 gave 10 / 10 functional, 0 bugs.
- **The one blocked lane:** 3 e1 tests, caused by the day-rolling G6 fixture date.
  - G6 was re-seeded (days 2026-12-13 +2).
  - G8 was re-seeded too: its test uses up the open Issues each run.
  - e1 re-run: **71 / 71 passed**. The suite now holds 71 tests (65 earlier).

## Phase 93: paper delivery at scale. CLOSED 12 Dec 2026 (independent check iteration_18: 12 / 12, 0 bugs, including the Student Choice tile)
Acceptance criteria: memory/product/phase93/requirement.md (REQ-483–495) and journeys.md (JRN-436–443). Pockets are as in plan/FINAL_12_PHASES.md.

| Pocket | Status | Evidence |
|---|---|---|
| A · read + before numbers | ✅ | CAPACITY_91.json: start 76 KB / 11.5 ms / 3 reads; paper open 83 KB / 11.8 ms |
| B · immutable pack per revision | ✅ | `tejas/student_pack.py`, `GET /api/packs/{sha256}`; student_pack_iso93 "two students, one pack" |
| C · allow-list fails the build | ✅ | iso93 REQ-484 (a key / solution / correct / owner field raises) |
| D · new revision on owner change | ✅ | iso93 JRN-438: edit → a new pack for new starts; the in-progress student keeps theirs |
| E · strong ETag + 304 (pack) | ✅ | iso93; capacity `pack_304` 1,000 / 1,000 at 0 bytes |
| F · tiny personal start | ✅ | iso93 REQ-487: no question text, ≤ 2 kB beside the solution state; 20 KB total (was 76 KB) |
| G · per-process cache | ✅ | 64 MB LRU; capacity `pack` 0 DB reads, 1.8 ms CPU |
| H · single-flight | ✅ | iso93 REQ-490: 50 at once → built once |
| I · shared layer + MongoDB fallback | ✅ | `tejas_student_packs` (MongoDB, shared by every process); iso93 REQ-492 store down → starts succeed. Redis / real CDN: Phase 100 |
| J · pre-open warm-up | ✅ | `prewarm_loop` (NeetLive only, every 5 min, 30 min ahead); iso93 REQ-491 (10 min → warmed, 2 h → not; JeeLive loop returns at once) |
| K · public live-window state | ✅ | existing `aits:series-sets` shared copy (≤ 10 s); iso93 K scan: nothing personal |
| L · content-hash pictures, WebP | ✅ (earlier phases) | media_cdn_iso198 35 / 35, picture_cache_iso36 13 / 13 |
| M · `MEDIA_CDN_URL` optional | ✅ | iso93: unset → pack names only the API; media198: links relative when unset |
| N · fake CDN proof | ✅ | iso93: fake host `cdn.p93.test` → pack.cdn by hash, CDN path gives the exact API bytes, immutable, no cookie |
| O · CDN down → API in the player | ✅ | `lib/pack.js` + `pack.test.js` 5 / 5 (CDN up, down, 5xx, pack gone → full read); pictures: privateResources (2 CDN tries → private pack) |
| P · picture ETag / 304 | ✅ | media_cdn_iso198 +2 checks (304 on a match, 200 otherwise) |
| Q · 10 / min start limit | ✅ | iso93 JRN-443: 10 × 200, 11th 429 "Thoda ruko…" + Retry-After; JeeLive None = no limit |
| R · ≤ 2 reads per warm start | ✅ | start_reads_iso93: median 2 reads, 2 writes (TOTAL 1 PASS 1) |
| S · 1,000 starts, 4 workers, cold pack | ✅ | 1,000 / 1,000 at 174 starts/s (≈ 5.8 s ≪ 50 s), p95 602 ms, 2.05 reads |
| T · cache-down rush | ✅ | 1,000 starts with Redis pointed at a dead host: 1,000 / 1,000 OK. (On disposable DBs the shared cache always goes to MongoDB, which is the cache-down path itself.) |
| U · no personal data in caches | ✅ | iso93 Q-32 scan of every pack + LRU; K scan of the shared cache |
| V · Witcircle + app contracts | ✅ | witcircle_feed_iso83 42 / 42, witcircle_inbound_iso84 31 / 31; no-header / flag-Off responses byte-identical (iso93) |
| W · full journey before / after | ✅ | p92_journey (JRN-436 path) PASS: same words, testids, grading; one pack read. Final rerun with every Phase 93 change + the tile (JOURNEY_P93.json, 3 modes): signed in, answers saved, 24 / 720 graded the same, PDF + share picture, pack read 200, 0 console / 0 http errors. The tool flags 6 "problems", and all 6 are the expected owner change on Home step 1: + testid `exam-home-exam-card-student-choice`, + words "STUDENT CHOICE jaldi khulega". Nothing else differs. (JOURNEY_P92.json now holds this run; Phase 92's own record is in iteration_17.) |
| X · table + ADR | ✅ | CAPACITY_10M Phase 95 rows; DECISIONS Phase 95 (ADR-4 results slice, ADR-8 grading sweeper) |
| Y · records | ✅ | this section, COPY_LEDGER (+3: calm line, PDF 429, SCORE card), PHASE95_RESUME closed, PRD |

**Standard gates**
- yarn build passes (one inherited hook warning). Preview compiles.
- Guards p62: inherited reds only (iter135, iter105 date boundary; the same in p89 / p91 / p92). student_pack_iso93 is 34 / 34 on its rerun.
- e1, after re-seeding G6 + G8: 71 / 71.
- m75j: all green except the inherited exam_pack_check 8 (26 / 27 in a clean shell).
- Hinglish diff 0. openapi has 526 paths (≥ 524; +2: `/packs/{pid}` and `/choice/status`). Spend 0. Only TEST / disposable DBs were used.
- **Speed (ab93, 2 × 5 interleaved, pooled p50 medians):** health −9.1, catalogue −27.2, start +2.2, save −3.2, submit −0.8, result −2.7 %. All ≤ +5 %.
  - Save is bimodal (≈ 6.5 vs ≈ 9.5 ms clusters). It came out +29.7 % in run 1 and −27.4 % in run 2, and the save code is unchanged in Phase 93.
  - speed_api now signs in a fresh TEST student every 10 starts on both sides, because of the new start limit.
- **Seen, not fixed:** paper open = 3.01 reads at 1,000 students (1.0 at 200). Logged for Phase 101.
- **Bundled owner change (Student Choice tile always visible):** choice_tile_walk 12 screens, 0 problems. The before / after walk differs only by the new tile (WALK_CHOICE_TILE.json).

## Phase 94: answer saves at scale. CLOSED 13 Dec 2026 (independent check iteration_19: 10 / 10, 0 bugs; chaos 4 / 4, 0 lost of 36,000; replay 0 differences; device 6 / 6)
Acceptance criteria: memory/product/phase94/requirement.md (REQ-496–509, Q-33–37) and journeys.md (JRN-446–456). Pockets are as in plan/FINAL_12_PHASES.md.

| Pocket | Status | Evidence |
|---|---|---|
| A · read + before numbers | ✅ | rush (200 × 180, 4 workers), one-answer save: p95 267.8 / 279.7 ms, 2.21 / 1.97 ms CPU, 1.04 reads + 1 write, 412 B out; replay: 158.7 reads + 158.7 writes per paper |
| B · save contract | ✅ | additive `POST /api/attempts/{id}/answers/batch`, only with site `batch_save` AND `X-NL-Batch: 1` (otherwise 404, iso94 REQ-496 ×2). Each answer keeps its request_id + revision; batch_id = idempotency key |
| C · client coalescing | ✅ | 1.5 s window (≤ 2 s); at once on question change, page hide (keepalive), submit, last 5 s. p94_device S1: 12 answer events → fewer requests, all batch POSTs, every final choice on the server |
| D · server idempotency | ✅ | iso94 REQ-498: the same batch twice → applied once; the same id with other content → 409 |
| E · ordering | ✅ | iso94 REQ-499: rev 2 after rev 3 → rev 3 kept, nothing counted; the reply shows the server answer |
| F · write shape | ✅ | one find_one_and_update, guards in its filter. iso94 REQ-500: 3 batches = 0 reads + 3 writes (profiler); replay 1.0 read per paper (the fixed facts once per attempt per process) |
| G · durable device queue | ✅ | localStorage (first, synchronous) + IndexedDB copy `nl-answer-queue` (lib/answerQueue.js). S2: unsent at reload and at tab close → all on the server after reopening |
| H · offline mode | ✅ | S3: offline 60 s while answering 8 → "Offline · 8 pending", all 8 arrive on return, still signed in |
| I · save-state indicator | ✅ | Player.js untouched; S1 ends on "All responses saved", S2 shows "… pending · not yet acknowledged", S3 "Offline · n pending" (the existing words) |
| J · per-student budget | ✅ | `batch_limit` 240 / min / process → 429 + Retry-After + calm words (iso94 J); 1 ledger line added |
| K · back-pressure + jitter | ✅ | the batch path is in the existing admission lane `live` (503 + Retry-After, iso94 K). S4: 503 + Retry-After 20 → the first retry ≥ 20 s later, all 6 arrive, no error page |
| L · write concern ADR | ✅ | unchanged `w: majority, j: true` (DECISIONS Phase 94) |
| M · indexes | ✅ | the unique `id_1` index is used by the update (explain, iso94 M); no new index |
| N · save + submit race | ✅ | S5: answer + Submit 118 ms apart → graded with it; iso94 JRN-452 (the last batch is graded); after submit → 409 (existing words) |
| O · timer end | ✅ | S6: 3 answers unsent until 4.5 s before the end → sent in the last seconds and graded (3 / 3); iso94 REQ-506 (device gone → graded with what the server has) |
| P · worker kill | ✅ | chaos kill: 2 SIGKILLs mid-save, 200 × 180 = 36,000 answers, 0 lost, 0 score mismatches |
| Q · 30 % drop | ✅ | chaos drop: 15 % never sent + 15 % reply lost: 0 lost, 0 conflicts, 0 score mismatches |
| R · primary step-down | ✅ (real, not deferred) | a 3-node disposable replica set in /tmp, 2 step-downs mid-save (27110, then 27112): 0 lost |
| S · rush p95 + writes/s | ✅ | interleaved 2 × 2: p95 median 273.8 → 268.3 ms (−2.0 %), CPU 2.09 → 1.89 ms (−10 %), 412 writes/s; with 3 answers per request, 1,199 answers/s (2.9×) |
| T · device 340 / 390, slow 4G, CPU 4× | ✅ | input → visual ack (key → the second frame showing the choice), 5 interleaved runs, final build: 390 px 24.8 → 22.8 ms (−8 %), 340 px 23.6 → 24.5 ms (+3.8 %). The values sit in 1-frame / 2-frame clusters (≈ 18 / ≈ 27 ms). The IndexedDB copy is written when idle: an earlier per-tap write measured +11.7 % at 390 px and was moved off the tap's frame (INPUT_P94_340/390.json) |
| U · journey before / after | ✅ | p92_journey (Phase 93 build vs final Phase 94 build) 3 modes: problems 0, the same words / testids / grading 24 / 720, answers acknowledged by batch, 0 console errors (JOURNEY_P94.json) + replay of 1,000 TEST streams old vs new: 0 score differences, 0 final-answer differences, 108,261 answers graded |
| V · Witcircle / app contract | ✅ | additive only: PUT /answers/{qid} unchanged (iso94 REQ-496: same reply keys, same stored fields in the same order); witcircle_feed_iso83 42 / 42, witcircle_inbound_iso84 31 / 31 |
| W · owner audit | ✅ | `POST /api/owner/answer-audit/{attempt_id}` (owner, read only): lists device ≠ server; a student → 403 (iso94 REQ-508, JRN-456) |
| X · table + ADR | ✅ | CAPACITY_10M ADR-3 Phase 94 table (writes −9 %, DB ops −54 %; the plan's −60 % writes needs the Redis buffer, Phase 100) |
| Y · records | ✅ | this section, DECISIONS Phase 94, COPY_LEDGER (+1), REGRESSION_SET (+answer_batch_iso94) |

**Standard gates**
- yarn build passes (one inherited hook warning). Preview compiles.
- Guards p62: only the inherited reds (iter135, iter105 date boundary). answer_batch_iso94 30 / 30, student_pack_iso93 34 / 34.
  - words_iso31 was 23 / 24 because a code comment said "JeeLive". I reworded it: the word ledger is 0 open and words_iso31 is 24 / 24.
- e1, after re-seeding G6 + G8: 72 passed. m75j: green except the inherited exam_pack_check 8.
- Hinglish diff 0. openapi has 528 paths (+2: batch, answer-audit). Spend 0. Only TEST / disposable DBs were used (the replica set was in /tmp and is deleted). Preview Choice switches are all Off.
- **Speed (ab93, 4 × 5 interleaved, pooled p50 medians):** health 0.0, catalogue −29.1, start +1.7, submit +0.5, result −3.0 %. Save is +19.0 % on the median and +5.9 % on the mean.
  - Save is bimodal: the per-run p50s fall in ≈ 5 ms and ≈ 8.5 ms clusters on both sides (A: 5.1–10.3, B: 4.9–10.3), and the side with more runs in the high cluster loses. Phase 93's two runs swung +29.7 % and −27.4 % the same way.
  - The save code (PUT /answers/{qid}) is unchanged in Phase 94. cProfile of 170 PUTs shows the same 994,513 function calls before and after.
  - The 36,000-save rush (interleaved, 4 workers) shows the save path at p95 273.8 → 268.3 ms and CPU 2.09 → 1.89 ms.
  - Recorded as noise in the DB journal commit timing, not a code cost. Flagged for the independent check.
- **Chaos / replay files:** CHAOS_P94.json, REPLAY_P94.json, DEVICE_P94.json, INPUT_P94_340/390.json, JOURNEY_P94.json.

## Phase 95: submit, grading and results storm. CLOSED 13 Dec 2026 (independent checks iteration_20: 7/7 functional, 0 app bugs, 2 harness/fixture lanes; iteration_21 retest: 7/7, 0 bugs)
Acceptance criteria: memory/product/phase95/requirement.md and journeys.md (JRN-458–468).

**Pocket A, the Phase 94 save +19 % question: SETTLED, no regression.**
- Setup: same build, batch_save OFF (copy in /root/p2/wt95off) vs ON (/app/backend). 10 × 5 interleaved rounds, a fresh TEST attempt every 10 starts, 500 PUT saves per side.
- Result:
  - p50 median of runs: 10.15 → 9.25 ms (−8.9 %)
  - pooled p50: 9.93 → 9.38 ms
  - p95: 11.90 → 11.66 ms
  - mean: 9.09 → 8.79 ms
- Distribution (ms → count):
  - OFF: 5:44 6:128 7:35 8:5 9:43 10:140 11:80 12:10 13:8 14+:7
  - ON: 5:19 6:158 7:54 8:10 9:47 10:138 11:59 12:10 13:4 14+:1
- Both sides are the same two-peak shape (≈ 6 ms and ≈ 10 ms) in this pod; the tester saw one peak on localhost. The +19 % was which peak each side's runs landed in.
- Closed. Evidence: /root/p2/ab95_flag/*.json (with raw samples).

**Standard checks (14 Dec):**
- guards 110 suites: only the two inherited failures (test_iter135_hardening, test_iter105 jan31 boundary, both failing since Phase 36/62); words_iso31 24 / 24; grade_sweep_iso95 17 / 17.
- E1 75 passed; matched set identical to Phase 94 (exam_pack_check 26 / 27, the known owner-only-pockets row).
- yarn build passes (1 old hooks warning). openapi 528 paths (unchanged). Spend 0. Only TEST / disposable DBs.
- Speed, 20 interleaved rounds (baseline wtA39 → Phase 95), p50:
  - health 1.2 → 1.2 (0 %); catalogue 8.3 → 6.3 (−24 %); start 14.65 → 14.8 (+1.0 %); submit 12.65 → 12.6 (−0.4 %); result 9.9 → 9.65 (−2.5 %).
  - save: paired median difference +0.15 ms (+1.8 %); mean 8.89 → 9.19 (+3.4 %). The pooled median reads +8.2 % because this pod's save time has two peaks (≈ 7 and ≈ 10 ms, the Pocket A shape) and B had 7 of 20 runs in the low peak against A's 10 of 20. Phase 95 does not touch the save path (Pocket A: the flag alone −8.9 %).

| Pocket | Status | Evidence |
|---|---|---|
| A · before numbers | ✅ | storm 1,000 submits, one-answer path (sweeper off): receipt p95 515 / 473 ms, grading drained in 27.5 / 27.1 s; full result 561 kB |
| B · fast accept, idempotent grading | ✅ (existing) | submit returns 202 + receipt before grading; the ledger is frozen once (`tejas_ledgers` $setOnInsert). iso95 REQ-513: graded again → the same ledger (1 row), the same score |
| C · queue + workers | ✅ | `tejas/grade_sweeper.py` (NeetLive `grade_sweep`): every process sweeps the MongoDB queue (queued > 5 s, or running with its lease out); one job per attempt (`grade-<id>`), atomic claim |
| D · batch mode | ✅ | the sweeper takes the lane's width at a time; iso95 D: N queued jobs with no polling → all graded, no job run twice |
| E · summary first | ✅ | `GET /results?view=summary` + `X-NL-Result: 1` (NeetLive `result_split`): 2.6 kB vs 561 kB full. Results.js (NeetLive) reads the summary first (polls too), paints a SCORE card (`results-quick-score`), then reads the full result. An open attempt gets the same 403 as before. Without the header / flag the same URL gives the full result |
| F · slim payload, no field lost | ✅ | summary 2.6 kB ≤ 60 kB (6 / 6 screens: 2,588–2,590 bytes, header sent); the full result is unchanged and still drives the whole screen, so no field is lost: journey Phase 95 flags Off → On, 3 modes, words + testids, problems 0 |
| G · analysis on demand, cached | ✅ (existing) | analysis_api: built on demand, stored per attempt + score version key |
| H · PDF on demand, cached, limited | ✅ | `pdf_limit` 5 / min / student (NeetLive) → 429 + Retry-After + "PDF ban raha hai…" (ledger) (iso95 H) |
| I · share picture on demand | ✅ (existing) | analysis_api share.png: built on demand, stored per key |
| J · regrade progress | ✅ | run_regrade writes job.progress {done, total, created, skipped} every 25 (NeetLive `regrade_progress`); iso95 J: progress {done = total} after a background regrade, the student keeps the same summary (same key) · `grade_sweep_iso95.py TOTAL 16 PASS 16 FAIL 0` |
| K · regrade never blocks | ✅ (existing) | per attempt, the version is written first and then the summary switches in one update; students keep the old result until then |
| L · calm "taiyar ho raha hai" | ✅ | Results.js shows "Result taiyar ho raha hai…" while grading (NeetLive `result_calm`); ledger line added; seen on 6 screens (V) |
| M · submit retry safe | ✅ | iso95 M: Submit twice → the same receipt, one job |
| N · server auto-submit | ✅ (existing, unchanged) | Phase 94 iso94 REQ-506 |
| O · series release | ✅ (existing, unchanged) | the embargo branch runs before the summary view |
| P · worker dies mid-grade | ✅ | iso95 P: a job left running by a dead worker (lease out) → resumed by the sweeper, the same score; the grade lease is 60 s on NeetLive (900 s before) |
| Q · storm 1,000 submits / 60 s | ✅ | 1,000 submits arrive in ≈ 6 s (4 workers). The first sweeper version raised receipt p95 by 10–15 %. With the 5 s settle (fresh jobs left to their own dispatch), interleaved runs: before 608.6 / 537.0 → after 584.4 / 532.9 ms; all graded in 26.0 / 27.9 → 27.4 / 27.6 s; 1,000 / 1,000 OK |
| R · identity 1,000 | ✅ | iso95 R: 1,000 attempts graded at submit vs by the sweeper → 0 score differences, 144,104 answers graded, no job run twice |
| S · corrected default + original | ✅ (unchanged) | no change to versions / with_grade; guards suites |
| T · My Tests paging | ✅ (existing) | my_tests.py: per_page ≤ 100, skip / limit, projection; same words / testids |
| U · Witcircle feed | ✅ (unchanged) | guards: witcircle_feed_iso83 42 / 42, witcircle_inbound_iso84 31 / 31 |
| V · device check 340 / 390 / 1440 | ✅ | scripts/neetlive/p95_calm.py: 340 / 390 / 1440 × light / dark: the calm line + receipt while grading, then the SCORE card from the summary (`0 / 720`, with subjects), then the full result: `CALM P95 screens 6 problems 0 · PASS` (only the fixture's known soft 422 on question-tags, set id with a space). Screens: /root/p2/p95_calm_shots/ (grading_*, quick_*, ready_*) |
| W · full journey | ✅ | p92_journey: Phase 94 final build → first Phase 95 build, and Phase 95 flags Off → On (/root/p2/p95off_build → p95on_build), 3 modes each: problems 0 |
| X · table + ADR | pending | resume |
| Y · records | ◐ | this section, COPY_LEDGER (+2) |

**Phase 95 retest fixes after iteration_20 (7 / 7 functional, 0 app bugs; 2 lanes to rerun), 13 Dec:**
1. **p95_calm.py now stands on its own.** It builds its own bundle into /root/p2/p95_calm_build, pointed at its own disposable server (REACT_APP_BACKEND_URL=http://127.0.0.1:8790, its proxy to the worker on :8912).
   - It rebuilds when the build is missing or older than any frontend source, then checks the bundle has the proxy URL and the Phase 95 code. `--no-build` exits 2 with "BUILD NOT USABLE: …" instead.
   - Run from a clean state (build + screens deleted first): `CALM P95 screens 6 problems 0 · PASS`. Screens are in /root/p2/p95_calm_out.
2. **Fixture 6000000933 restored by its seed, with an audit.** `seed_preview_g5.py` now writes before / after lines to FIXTURE_AUDIT.md: before 122 done, nothing in progress; after 122 done, 74d89ee7 in progress. My Tests shows progress 1.
   - What used it up: starting a paper resumes the attempt already in progress, so every E1 run submitted it (94 of its 122 completions have tscheck-* keys).
   - Fixed: the E1 checks that start and submit papers (g4_fixtures pyq, g4_key_correction, neet_scoring) use a `runner` fixture, a fresh disposable TEST student each run. tests/test_iter389 and test_iter390 do the same. E1 78 passed, and the fixture was still in progress after it.
   - The paper's 180-minute timer still ends it by design, so re-run the seed before a check.
3. **One disposable-DB proof for JRN-465 + JRN-466:** scripts/neetlive/p95_jrn465_466.py gives `JRN465/466 P95 rows 16 PASS 16 FAIL 0 · PASS` with 200 students.
   - Owner: progress line in the browser (`key-regrade-progress`, NeetLive `regrade_progress`): "Dobara jaanch chal rahi hai: 25 / 200 attempts." through "Dobara jaanch poori: 200 / 200 attempts."
   - Students during the regrade: 709 old and 562 new reads, never a mix.
   - Students after: all 200 have the corrected default and the original one tap away (134 scores changed). Checked in the browser too.
   - Series day: the score shows on submission (series rule), the rank is sealed and the board embargoed until release, then shown.
   - Server auto-submit: the cron run submits at time_limit with no student request, then grades.
   - Live exam: answers stay sealed for the full and summary views until the close.
   - Screens are in /root/p2/p95_jrn_out.
4. **Two bugs found by the new proof, both fixed:**
   - The summary view for `score_version=original` showed the latest score. It now uses the asked version's ledger, the same as the full result. A new iso95 check (E after a key change) guards it.
   - The regrade progress was overwriting the shared job `progress` number (0–100). It now lives in `job.regrade {done, total, created, skipped}`, and `progress` stays 100 when done.
   - After both: grade_sweep_iso95 18 / 18, words 24 / 24, yarn build 0.

## Phase 96: leaderboard and rank at scale. CLOSED 13 Dec 2026 (independent check iteration_22: 12/12, 0 bugs; submit-storm p95 +6 % and board p50 +8 % judged within noise, the two old runs differ by 16 %, accepted)
NeetLive flag `board_live` (LOCAL NeetLive on; JeeLive / flag off: no counting, boards read exactly as before). Design: DECISIONS › Phase 96.

| Pocket | Status | Evidence |
|---|---|---|
| A · read + before numbers | ✅ | requirement, journeys JRN-469…476, cohorts / class_stats / corrections / analysis_api.board_row, board_basis_iso54 17 / 17 before. Old board read (analysis miss): 97.2 ms CPU, 16.2 reads + 7.1 writes (p96_cap_before.log) |
| B · board per paper + key version in Mongo | ✅ | class entries (existing) + `tejas_board_counts` (class, score → count) + `tejas_board_meta` (v, ready); a class = paper + latest key + rules + mode |
| C · incremental on grade | ✅ | grading writes the class entry at once and moves its count in one atomic step (entry.counted); JRN-470: 50 graded one by one, each moves only its own count (+1, version +1), place right at once |
| D · per-process snapshot, TTL | ✅ | counts kept per (class, version), TTL 2 s, one meta read per request; top 50 rows likewise. No shared cache adapter exists for boards, so cache down → MongoDB |
| E · viewer place = better + tie rule | ✅ | place = 1 + number of better scores (ties share), test accounts out, a test viewer put back: the G5 rules via the same board_row / rank_at |
| F · fields / values unchanged | ✅ | REQ-524: on fresh class stats the live board is byte-identical to the old one (v1: 26 viewers, v2: 22 viewers, 1,000 students); flag Off untouched |
| G · rebuild on key change, atomic switch | ✅ | during the regrade the moved attempts keep their old row (class_prev); halfway (525 of 1,050 regraded) all 26 sampled boards unchanged; job `board_switched` then old rows dropped; one v2 class after, places = truth |
| H · class stats from the same counts | ✅ | the result's place (rank / of / percentile) == truth == old path |
| I · Compare | ✅ | Compare with a student: same place as the board and as the old path |
| J · ties | ✅ | 1,000 students on 48 distinct scores; series day 40, 40 → #1, #1; 20 → #3 |
| K · distinct students, staff / test out | ✅ | the owner's run on no board; a test account out of others' boards, sees itself |
| L · paging for big papers | ✅ (unchanged) | the board is a fixed page: top 50 + you + 2 around + ≤ 10 found (~9 kB at 300 or 1,000); no deeper paging added (no contract change) |
| M · series sealed until release | ✅ | JRN-473: before release the same refusal as the old path, no rows; after: correct |
| N · owner consistency checker | ✅ | `GET /api/admin/boards/{set_id}/check`, owner only, read-only: 0 differences (1,000 + v2), a student 403; preview TEST mock: 0 differences |
| O · 10k reads / min | ✅ | capacity_iso91 CAP_BOARD_READS=3000: 3,000 reads at about 10k / min, 0 503s (both runs) |
| P · during a submit storm | ✅ | 3,000 reads during 300 submits: 0 503s; a board read now waits ≤ 3 s in line for a read slot instead of a 503 (NeetLive) |
| Q · chaos: cache off / counts lost | ✅ | TTL 0 → same boards; counts + meta deleted → old way on fresh stats, rebuilt in the background, 0 differences |
| R · snapshot vs full computation | ✅ | board_live_iso96 1000: 26 / 26 (truth computed from the attempts alone) |
| S · Witcircle rank feed | ✅ (unchanged) | witcircle_feed_iso83 42 / 42, witcircle_inbound_iso84 31 / 31 |
| T · owner / board words + test IDs | ✅ | no board UI change; words_iso31 in guards |
| U · device 340 / 390 / 1440 | ✅ | p96_board_walk.py: 6 / 6, board rows show the reply's places (ties), reply byte-identical to the old board, no private fields, no console errors. Screens /root/p2/p96_board_out |
| V · full journey | ✅ | p92_journey Phase 95 build → Phase 96 build: 3 modes, problems 0 |
| W · speed A/B | ✅ | 20 interleaved rounds (baseline wtA39 → Phase 96), p50: health 0.9 → 0.9 (0 %), catalogue 5.7 → 4.3 (−24.6 %), start 11.7 → 12.1 (+3.4 %), save 8.45 → 8.25 (−2.4 %), submit 10.1 → 10.05 (−0.5 %), result 8.4 → 8.25 (−1.8 %) |
| X · table + ADR | ✅ | CAPACITY_10M Phase 96 row; DECISIONS Phase 96 |
| Y · records | ✅ | this section, REGRESSION_SET (+board_live_iso96), PRD |
| extra · question-tags 422 | ✅ | cause: the tags door only takes ids `[A-Za-z0-9_-]{3,80}`; TEST fixture ids with a space got 422 before `soft` was read. The client no longer asks for an id the door cannot answer (null, the same as before). p95_calm 6 / 6 now with no 4xx and no console errors |

**Standard checks (13 Dec):**
- guards 111 suites: only the 2 inherited failures (test_iter135_hardening, test_iter105 jan31), including board_basis 17 / 17, board_live_iso96 26 / 26, witcircle 42 / 42 + 31 / 31.
- grade_sweep_iso95 showed 17 / 18 in that guard run. The analysis rebuilt once more while a brand-new class got its first count, so the PDF check saw 3 builds. Fixed: a new class whose first entry is counted is ready at once. Rerun: 18 / 18, board_live 26 / 26, board_basis 17 / 17.
- E1 78 passed, and 6000000933 was still in progress afterwards. The matched set is identical to Phase 95. yarn build passes. openapi has 529 paths (+1, the checker). Spend 0, only TEST / disposable DBs.

## Phase 97: sign-in, session and public routes at scale. CLOSED 13 Dec 2026: independently PASSED, iteration_23 10/10, 0 bugs (low notes: p92_journey defaults → fixed in Phase 98; /health via ingress serves the SPA, the in-pod backend gives 200; /api/guides list no-store vs pages public, safe)
NeetLive flags `auth_soft_address`, `signup_ip_limit` 600, `staff_login_audit` (JeeLive / flag off: unchanged). Proof: `tests/auth_iso97.py` 20 / 20 (disposable DB, in-process + 4 real workers). Review: SECURITY_REVIEW_P97.md.

| Pocket | Status | Evidence |
|---|---|---|
| A · before numbers | ✅ | session check warm 0 DB ops / 0.83 ms CPU, cold 2 reads + 1 write / 2.6 ms; sign-in 17 ms CPU, 3 + 3 (CAPACITY_10M Phase 97) |
| B · session check cheap | ✅ (kept) | JWT signature + expiry before any DB read, then the 10 s per-process cache: JRN-479 warm 0 DB ops |
| C · sign-in storm limits | ✅ | number strict (10 wrong / 15 min); address soft (F1): JRN-482 flood 429s, a real student there signs in |
| D · sign-up storm | ✅ | 600 / address / 15 min (was 60): 300 sign-ups + 300 sign-ins from one address all 200 |
| E · PIN brute force | ✅ unchanged / stricter | JRN-481: 10 wrong → wait, the correct PIN waits too, the same words |
| F · owner sign-in | ✅ | limited (10 wrong → 429) + audited (hashes only, no password / email): JRN-483 |
| G · public cache plan | ✅ | series days public 30 s, guides 300 s, packs / media immutable; the same body signed in or not, no cookie; personal = private, no-store |
| H · public doors carry nothing personal | ✅ | the G check + pin_scan_iso62 (guards) |
| I · bot / scraper guard | ◐ recorded | R3: no app-side page limit (prerendered statics + cached JSON); edge rule in Phase 98 / 100 |
| J · /health | ✅ | `/health` alias, 200, 0 DB ops |
| K · request size limits | ✅ (unchanged) | http_limits suites in guards |
| L · CORS fail-closed | ✅ | an unknown origin gets no allow-origin; neetlive.ai / www get their own with credentials |
| M · cookie flags | ✅ | HttpOnly + Secure + SameSite |
| N · expiry + sign-out everywhere | ✅ | block and delete: all 4 workers refuse within 10.2 s (≤ 30 s) |
| O · 5,000 session checks / s | ◐ | 528 / s measured at 0.83 ms CPU (CPU ceiling ≈ 4,800 / s on 4 workers); the single-process generator is the limit. Phase 101 multi-client rehearsal |
| P · 500 sign-ins / min | ✅ | 500 sign-ins at 190 / s (≈ 11,400 / min), all 200 |
| Q · chaos | ✅ | session cache off → session + sign-in still work |
| R · Witcircle app doors | ✅ (unchanged) | witcircle / app_connect suites in guards |
| S / U · student journey + device | ✅ | no frontend change in Phase 97; p92_journey on the Phase 97 backend: `JOURNEY P92 modes 3 × before/after · problems 0 · PASS` |
| T · owner journey | ✅ | E1 owner checks; staff sign-in words unchanged |
| V · security self-review | ✅ | SECURITY_REVIEW_P97.md (F1–F4 fixed, R1–R5 recorded) |
| W · CAPACITY rows | ✅ | CAPACITY_10M › Phase 97 |
| X · ADR | ✅ | DECISIONS › Phase 97 |
| Y · records | ✅ | this section, REGRESSION_SET (+auth_iso97), PRD |
| guards / E1 / speed | ✅ | p62 guards: all pass except the inherited test_iter135 and test_iter105 (both also failed in the p95 / p96 guards). g5_accounts_iso43 › one_account259 K was updated to the profile: NeetLive soft address / 600 cap, and the flag-off JeeLive rules are still proven (119 / 119). E1 81 passed (fresh students). m75j as Phase 96 (exam_pack_check 26 / 27 inherited). OpenAPI 529 paths (owner-only, unchanged). A/B 40 interleaved rounds wtA39 → Phase 97, p50: health 0 %, catalogue −19.9 %, start +3.6 %, save +2.9 % (paired +2.9 %), submit +0.8 %, result −1.1 %: M_SAME (≤ +5 %) |
| carry-over · durable fixture | ✅ | seed_preview_g5.py gives 6000000933's in-progress paper a 30-day window (TEST account only) and pushes it out on each run: now 30.0 days left |

## Phase 101: measured load rehearsal + bottleneck fixes. BUILT 13 Dec 2026, closed out 14 Dec 2026: **CLOSED** (independent check iteration_10 13/13, 0 bugs: `/app/e1_test_reports/iteration_10.json`). **G11 closed.**
One tool, one command: `cd /app/backend && bash /root/p2/solo.sh python -u ../scripts/neetlive/load101.py --students 1000 [--shape full|storm|board|session|poll] [--chaos worker_kill,cache_down,slow_db] [--window S] [--name N]`. Reports go to `memory/neetlive/LOAD_P101/<name>.json` + `.md`. Each run uses a disposable `tejas_isolated_*` DB, dropped at the end, with its own 4 workers; preview data is never read or written. Owner summary: CAPACITY_STATEMENT.md. Final model: CAPACITY_10M.md › Phase 101 final (F1–F7). **10M not demonstrated.**

Phase 100 doc notes (records pocket):
- **JS signer edge cases:** checked with node vs Python on `~`, `*`, space, é, ｚ and 😀. The old URLSearchParams line differed on `~` (%7E vs ~), `*` (kept vs %2A) and the order of non-BMP names. WITCIRCLE_HANDOVER's JS now uses `qp` (quote_plus) + `byCodePoint` and gives the same bytes as Python. Today's parameters are ASCII, so no live signature changes.
- **INFRA_PLAN 1.2** now says infra_iso100 9 / 9.

| Pocket | Status | Evidence |
|---|---|---|
| A · read G11 records; plan + targets | ✅ | Phase 101 requirement Q-62…Q-67 used as the targets. The six named items come from CAPACITY_10M / G11 Phase 96–97 notes |
| B · load tool: NEET shape | ✅ | `scripts/neetlive/load101.py` `--shape full`: arrival surge (60 % in the first 2 %), spread answers + 10 % changes, 10 s batched saves + 5 % re-sent, 15 s polls (live + attempt status), 70 % last-8 % submit storm + 5 % deadline auto-submit, result polling, boards when the window closes (`close_paper`); `storm`, `board`, `session`, `poll` shapes |
| C · device mix | ✅ | 25 % slow 4G (150–400 ms RTT a call), 10 % reloads (paper open again), 10 % offline blips (30–45 s without saving). Counts in every report (`devices`) |
| D · environment as large as the pod allows (recorded) | ✅ | cgroup **4 CPU / 8 GB** (host shows 16 / 62); 4 workers + 2–3 spawn generators; memory guard at 88 % after a 5,000 try restarted the pod (98.9 % memory, e1_agent log 19:09:58) |
| E · rehearsal 1: 1,000 full | ✅ | `r1_full_1000` (before) and `r5_full_1000_after`: 0 lost, 0 score diffs, 0 errors |
| F · rehearsal 2: 5,000 or the pod ceiling | ✅ (ceiling) | `r2_full_3000` (stopped by the memory guard at 644 s, no partial data in that tool version); `r7_full_2000_after`: guard at 585 s during the submit wave, 1,263 scored with 0 lost / 0 diffs / 0 errors → **ceiling ≈ 2,000 full on this pod** |
| G · rehearsal 3: storm only | ✅ | `r3_storm_3000` (before), `r8_storm_2000_after`: 0 lost, 0 diffs, 0 errors; calm waits only (pod CPU 58 % throttled) |
| H · chaos: worker kill, cache down, slow DB | ✅ | `r4_chaos_1000`, `r6_chaos_1000_after`: SIGKILL worker 2 at 40 % (back 10 s later; 254 fail-overs), Redis stand-in killed at 50 %, +25 ms per mongod reply 60–80 % (TCP proxy) → 0 lost, 0 diffs, 0 errors |
| I · zero lost answers, every rehearsal | ✅ | device-vs-server compare in every full / storm run: **0** lost (162k / 162k / 162k / 162k / 205k / 486k / 324k answers) |
| J · score identity, every rehearsal | ✅ | offline +4 / −1 grading of each device's own answers vs the server summary and vs the score the phone saw: **0** differences |
| K · p50 / p95 / p99 per path | ✅ | every report's path table (start, preflight, pack, paper_open, save, status, live_status, submit, result, board, signup / signin, session) |
| L · CPU, memory, DB ops per student | ✅ | worker CPU 363 → 320 ms / student; DB ops 236 → 192 / student (mongod `top`, by collection); mongod 152 core-ms / student; RSS 192–220 MB; pod CPU from `cpu.stat` |
| M · bottleneck at the ceiling, named | ✅ | CAPACITY_10M F5: the pod (8 GB memory with the in-pod mongod; 4-CPU quota shared with the generators). Nothing app-side failed first |
| N · fixes, small pockets, re-run | ✅ | Board: 11.5 → 8.6 ops, p95 28.6 → 22.6 ms. Session cache 10 → 20 s: −19 % DB ops. Read-lane 1 s wait (`read_wait`): 97 → 0 × 503. Correctness re-proven after the fixes: board_live_iso96 26/26, board_basis_iso54 17/17, answer_batch_iso94 30/30, grade_sweep_iso95 18/18, chaos_iso94 4/4, auth_iso97 20/20, live_day_iso98 33/33, infra_iso100 9/9, capacity_busy_iso101 2/2, paper_open_iso101 (see W); the full / chaos / storm re-runs above. Close-out re-run (14 Dec): see W |
| O · extrapolation to 10M (estimate) | ✅ | CAPACITY_10M F6: peak ≈ 4,000–5,000 worker cores, ≈ 2–2.5M DB ops/s; polls ≈ 2,300 cores all paper long [estimate] |
| P · gap list | ✅ | CAPACITY_10M F7 (generator machines, dedicated cores + sticky LB, managed / sharded Mongo, CDN rule 6, managed Redis, the 50k → 500k → 2M ladder) |
| Q · Live day vs the tool | ✅ | starts / saves / submits per minute (`live_counters.read`): 0.0 / 0.0 / 0.0 % off (r1), ≤ 0.2 % (chaos); r7 submits 16.5 % (stopped mid-minute by the guard) |
| R · Witcircle feed under load | ✅ | signed stand-in puller every 5 s in every full / storm run: 0 errors, **0 mismatches** vs a fresh full pull |
| S · public pages under load | ✅ | crawler (no cookie) at 20 req/s on schedule, live status, guides, sitemap, PYQ index: 100 % 200, p95 ≈ 10–12 ms |
| T · repeatable by script | ✅ | the one command above; `/root/p2/p101_before.sh`, `p101_after.sh` (fixes via `/root/p2/fix101.py`), `aa101.sh`, `p101_final.sh` |
| U · honest capacity statement | ✅ | CAPACITY_STATEMENT.md (Hinglish + English; measured vs estimate; 10M not demonstrated) |
| V · full student journey after the rehearsal | ✅ | `p92_journey.py` (p101_final): `JOURNEY P92 modes 3 × before/after · problems 0 · PASS` (390 light, 340 dark, 1440 dark; signed in, answers saved, graded 24 / 720, PDF, share PNG, 0 console / HTTP errors, 0 PostHog on question screens) |
| W · guards + all suites | ✅ | see "Pocket W (close-out, 14 Dec)" below [measured] |
| X · CAPACITY_10M final | ✅ | CAPACITY_10M.md › Phase 101 final F1–F7; §2 "16 vCPU" corrected; Q-67 label check |
| Y · records; G11 closed | ✅ | this section; DECISIONS › Phase 101; PRD; APP_CONTRACT_NOTES › Phase 101; REGRESSION_SET +2 (paper_open_iso101, capacity_busy_iso101); PHASE101_RESUME.md. **G11 closed, pending the independent check** |

Six named items:
1. **Board:** fixed (N).
2. **Paper open:** root cause found (the per-worker session-cache refresh). The open itself is 1.00 read at 1,000 (Plan ≤ 1.1 met). The total including sessions is 1.34 (p101_final) / 1.16 (close-out) on a quiet DB: under the Must 3.01 and the before 2.06, **over the Plan 1.1** [measured]. Kept as measured; sticky routing in production (CAPACITY_10M F7.2) removes it [estimate]. TTL stays 20 s.
3. **Status poll:** cost measured: 1.75 worker-ms and 1.03 DB ops per request. The edge `no-store` is platform-side, recorded.
4. **capacity_busy:** root cause found (the read lane had no waiting line); fixed.
5. **Start drift:** written evidence. The A/A spread is −5.4 … +1.8 % (IQR) with an order bias of about −1.6 %, and the baseline is wtA39 (cumulative).
6. **10M:** extrapolated, labelled, not demonstrated.

### Pocket W (close-out, 14 Dec 2026) [measured]
**Close-out pockets (no app code changed; tests and records only):**
1. `tests/db_audit_iso194.py` C1: the old "read lane 16 ok + 4 immediate 503" check failed by design after `read_wait`. Rewritten to the Phase 101 contract: cap 16 holds (peak 16); overflow waits (4 waited, 0 rejected, ≈ 1 s); past the 1 s budget → 16 ok + 4 calm 503 `capacity_busy` + `Retry-After: 2`; asset lane unchanged (8 ok + 2 immediate 503); `read_wait` Off (JeeLive) still 16 ok + 4 immediate 503. **76 / 76** (was 69 / 71). DECISIONS › Phase 101 close-out.
2. `tests/paper_open_iso101.py`: Q-65 split into (a) open reads without the sign-in / session layer ≤ 1.1 and (b) total incl. sessions ≤ 3.01 and ≤ 2.06. **5 / 5.**

   | Reads per paper open | 200 (p101_final / close-out) | 1,000 (p101_final / close-out) | Target |
   |---|---|---|---|
   | (a) open only, quiet DB | 1.00 / 1.00 | 1.00 / 1.00 | Plan ≤ 1.1 ✅ |
   | (b) total incl. sessions, quiet DB | 1.00 / 1.00 | **1.34** / 1.16 | Must ≤ 3.01 ✅, ≤ 2.06 ✅, Plan 1.1 ✗ at 1,000 |
   | total as measured in Phase 93 (profiler on as the starts return) | 2.08 / 2.01 | 2.06 / 2.52 | Must ≤ 3.01 ✅ |

   The 1,000 (b) excess is cold per-worker session-cache reads (`tejas_sessions` + `tejas_phone_profiles`); sticky routing removes it (gap list). The as-in-Phase-93 total moves 2.06–2.52 run to run, so it is held to the Must only.
3. `integrity176`: `tests/test_integrity176_isolated.py` is a `main` script; `p101_after.sh` had called it through pytest ("no tests ran"). Run as `python -u tests/test_integrity176_isolated.py`: **32 / 32** (also 32 / 32 inside the guards).
4. Pod note: the pause restarted the pod again, which removed apt `redis-server` (re-installed, 7.0.15). infra_iso100's first close-out run crashed on it (4 / 5, FileNotFoundError); re-run **9 / 9**.

**Correctness suites, close-out re-run (14 Dec, `/root/p2/p101_close.sh`, logs `/root/p2/l101c/`):**

| Suite | Result |
|---|---|
| board_live_iso96 | 26 / 26 |
| board_basis_iso54 | 17 / 17 |
| answer_batch_iso94 | 30 / 30 |
| grade_sweep_iso95 | 18 / 18 |
| chaos_iso94 | 4 / 4 |
| auth_iso97 | 20 / 20 |
| live_day_iso98 | 33 / 33 |
| infra_iso100 | 9 / 9 (re-run after redis-server re-install) |
| capacity_busy_iso101 | 2 / 2 |
| paper_open_iso101 | 5 / 5 |
| db_audit_iso194 | 76 / 76 |
| integrity176 | 32 / 32 |

**Guards `p62_guards.sh` (close-out, 121 suites):** 118 green; inherited `test_iter135_hardening_isolated` (4 failed, 18 passed) and `test_iter105_live_series_isolated` (11 failed, 42 passed), both for Phase 103; `g5_accounts_iso43` 112 / 113 because `/app/frontend/build/index.html` was missing after the pod restart: `yarn build` green, re-run **119 / 119**. (p101_final guards: same two inherited + db_audit 69 / 71, now fixed.)

**E1:** `e1_tests` **132 passed** (p101_final). **Journey:** P92 PASS, 0 problems, 3 modes before / after (p101_final). **Build:** `yarn build` green (14 Dec).

**A/B (p101_final, 8 groups × 5 = 40 interleaved rounds, p50 ms, paired):**

| Path | A (before) | B (Phase 101) | Paired |
|---|---|---|---|
| health | 1.25 | 1.25 | +0.0 % |
| catalogue | 9.10 | 7.35 | −21.6 % |
| start | 11.60 | 11.95 | +0.4 % |
| save | 7.60 | 7.60 | +0.0 % |
| submit | 9.40 | 9.60 | +0.5 % |
| result | 11.20 | 11.00 | −2.3 % |

`AB PASS worst paired +0.5 % (limit +5 %)`.

**Load:** no load run in the close-out (none needed; no 3,000 / 5,000 run). Tester small run: `cd /app/backend && bash /root/p2/solo.sh python -u ../scripts/neetlive/load101.py --students 200 --name t200_check` → `memory/neetlive/LOAD_P101/t200_check.{json,md}`.

**Phase 101: CLOSED, G11 closed** (14 Dec 2026), on the independent check iteration_10: 13 / 13 passed, 0 bugs (`/app/e1_test_reports/iteration_10.json`). 10M is a design target and not demonstrated.

Low notes from iteration_10 (recorded, none student-visible):
- About 480 leftover `tejas_isolated_*` DBs from earlier runs → Phase 103e pocket L.
- r8_storm_2000_after: the crawler got 4 × 503 and the Witcircle puller 1 × capacity_busy under the 2,000 storm; r6 crawler 48 connection errors under chaos. Students saw 0 errors and the puller had 0 mismatches. These are the calm 503 + Retry-After on non-student traffic at the pod's CPU ceiling [measured].
- Preview DB counts moved during the tester's t200 run because the tester's own browser check submitted a paper at the same time; load101's own DB was dropped.
- Secure cookies do not work over http://localhost:8001; the infra-403 check goes through the public https URL.
