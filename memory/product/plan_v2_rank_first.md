# Plan v2 (28 Dec 2026): 12 phases × 25 pockets, Rank first

Owner (28 Dec, before sleeping): "Plan 12 phases with 25 pockets each. If needed, plan more phases. Build rank first then all, dont stop." He uploaded 2 Claude research PDFs about NEET UG 2025 state quota (stored in phase125/owner_uploads/). The standing order and the diamond rules from launch_plan.md apply unchanged.

This plan **replaces the order of launch_plan.md P121–P136** (those items are folded in below). It runs after Phase 120b (Battles + Replay, Mission card, guest trial), which is in progress.

## Root's ruling on the owner's two research PDFs
- `claude_official_sources_closing_rank.pdf` lists **58 official URLs** (phase125/official_urls.txt) across Kerala, Bihar, Maharashtra, Gujarat, Tamil Nadu, Karnataka, MP, UP, WB, plus NTA/s3waas. **These are the gold.** We download, hash, parse and verify them ourselves.
- `claude_closing_rank_ranges_11_states.pdf` is mostly built from aggregator sites (neetwallah, sartha, Shiksha, Collegedunia, mentorbox, PW…). It uses tiers T3–T6 and **estimated ranges**, plus a "state rank × 11–14.5 → AIR" conversion. **None of those numbers are shown to students.** They may be used **only as a silent cross-check** that flags our parsed official values for review when they differ a lot.
- Ranks are shown **exactly as the source prints them**: AIR, state merit rank, or KEAM rank. We never convert one into another. The only exception is an exact lookup taken from an official list that prints both values for every candidate (no interpolation).
- The marks → AIR lookup uses only **official 2025 pairs**, shown as "official points", never as a fitted curve.

## Budget
$0 AI for the Rank phases. Code parsing only. Kannada/Tamil PDF help may use up to $3 of the reserve, logged. P124 keeps its buckets ($38.63). NEET Match content must stay within whatever is left under the $100 cap (about $6). Anything beyond the cap is not spent. The portal stays OFF until coverage is enough.

---

## P125 · R1: Official file intake and register
1. Load official_urls.txt (58) plus any official URLs found in the owner PDFs' text.
2. Classify each one: state, round, doc type (cut-off / allotment / seat matrix / bulletin / rank list), course and year.
3. Fetch it directly from the pod.
4. Fetch it via the server-side crawl/search tools (a different network).
5. Fetch it via a Wayback capture of the exact official URL.
6. Record each file's URL, capture time, bytes, pages and SHA-256.
7. Store the originals privately in Object Storage (`state-quota-2025/<STATE>/`); keep only manifests in the repo.
8. Check the year inside the PDF text (2025 cycle); reject 2024/2026 with a reason.
9. Check the domain is official; reject anything else.
10. Detect the language (English/Kannada/Tamil/Hindi) and the table structure per file.
11. Detect the rank type printed (AIR / state merit / KEAM / marks / percentile).
12. Mark candidate-wise lists (names present) as aggregate-only: never store names or roll numbers.
13. Build the register `phase125/register.json` (one row per file).
14. Write the Hinglish `phase125/register.md` table per state: found / blocked / missing.
15. Write a gap list per state: what's still missing, with the exact title to look for.
16. Seed the cross-check hints from the aggregator PDF (internal only, never served).
17. Pin the parser toolchain (pdfplumber + a second reader for the spot-checks).
18. Add a memory cap and niced execution for big PDFs (the P111/P118 lessons).
19. Make the restart-safe checkpointing of downloads back up to Object Storage.
20. Run a privacy scan on stored derivatives: 0 names or roll numbers.
21. Write the ingest doc for future owner uploads.
22. Use the ledger for any LLM help ($3 cap).
23. Write the tests for register integrity.
24. Write evidence.md.
25. Run the independent test (register + storage).

## P126 · R2: Bihar (all rounds) + Kerala (Phases 1–3)
1. Bihar: R1+R2 combined opening/closing rank (UGMAC25_SOCRANK).
2. Bihar: R2 allotment (UGMAC25_SALT) for its counts.
3. Bihar: revised R3 (REV_UGMAC25_TOCRANK).
4. Bihar: stray round (UGMAC25_SVR_OCRANK).
5. Bihar parse (AIR + UR/category ranks as printed).
6. Bihar validation (monotonic across rounds; college ids).
7. Bihar 20/20 spot-check per round.
8. Bihar merge with the existing R1 (no regressions).
9. Kerala: Phase 1 final last-rank table.
10. Kerala: Phase 2 final.
11. Kerala: Phase 3 final (03/11/2025).
12. Kerala: the provisional versions recorded but not served (final wins).
13. Kerala parse (KEAM state medical rank; Govt + Self-financing; categories as printed).
14. Kerala validation.
15. Kerala 20/20 per phase.
16. Kerala rank label "KEAM rank (state)", never AIR.
17. Kerala: the KEAM medical rank list (mbbsranklist.pdf). Check whether it prints NEET AIR next to the KEAM rank for every row, to allow an exact lookup.
18. If it does, build the exact AIR→KEAM-rank lookup (nearest printed row, shown as "official list"); if not, students enter their KEAM rank.
19. College matching (MCC + our ids) for BR and KL.
20. Domicile text (official) for KL.
21. API rows per round.
22. Release flags BR (all rounds) and KL ON after 20/20.
23. Tests.
24. evidence.md.
25. Independent test.

## P127 · R3: Maharashtra (R2, R3, stray) + Gujarat (R1–R6)
1. MH: the R2 selection list (dmer / s3waas 2025/09).
2. MH: R3 (s3waas 2025/11).
3. MH: stray/institutional rounds, if official.
4. MH: the merit list GRP-A (state merit) recorded.
5. MH parse per round (AIR as printed; seat-type codes and legend).
6. MH validation across rounds.
7. MH 20/20 per round.
8. MH college matching via MCC (raise beyond 25 matched).
9. GJ: the official 2025 archive page (medadmgujarat.org/ug/Archive_MD_2025.aspx).
10. GJ: R5 last merit (mopwise).
11. GJ: R6 last merit.
12. GJ: final institute-wise admission (31-12-2025).
13. GJ: R1–R4 last-merit files from the archive page.
14. GJ parse (state merit number as printed; categories; Govt/GMERS/SFI as printed).
15. GJ validation.
16. GJ 20/20 per round.
17. GJ rank label "Gujarat merit no. (state)".
18. GJ college matching.
19. Domicile text for GJ.
20. API rows.
21. Release flags.
22. Speed check (lazy per state).
23. Tests.
24. evidence.md.
25. Independent test.

## P128 · R4: Tamil Nadu + Karnataka
1. TN: the GQ rank list (25-07-2025 news PDFs).
2. TN: R1 allotment (18-08-2025).
3. TN: R2 (24-09-2025 set).
4. TN: R3 / stray (03-11 and 17-11-2025).
5. TN: fetch via crawl or Wayback (robots blocks the pod).
6. TN parse (state rank + NEET marks as printed; categories OC/BC/BCM/MBC/SC/SCA/ST).
7. TN validation.
8. TN 20/20 per round.
9. TN rank label "TN merit rank (state)". If the rank list prints AIR for every row, do the exact lookup as in R2-17/18.
10. TN 7.5 % government-school reservation shown as printed (separate rows).
11. TN college matching.
12. KA: the UGNEET 2025 allotment (court-final 08-12-2025, Kannada).
13. KA: the UGCET 2025 PROF_CODE files (check whether they are the medical stream, or record them as not relevant).
14. KA: the KEA official cut-off PDF, if it can be found (title "UGNEET-2025 cut-off ranks").
15. KA parse, Kannada headers mapped by a reviewed table (LLM only if needed, $3 cap).
16. KA validation.
17. KA 20/20 per round.
18. KA rank label as printed (AIR or KEA rank).
19. KA college matching.
20. Domicile texts for TN and KA.
21. API rows.
22. Release flags.
23. Tests.
24. evidence.md.
25. Independent test.

## P129 · R5: Rajasthan, West Bengal, Madhya Pradesh, Uttar Pradesh, Punjab
1. RJ: R1–R5 allotment lists via Wayback (rajugneet2025.in is dead).
2. RJ parse (AIR + state merit + percentile as printed).
3. RJ validation + 20/20.
4. WB: the WBMCC 2025 archive page, R1–R3 allotment PDFs.
5. WB parse (AIR).
6. WB validation + 20/20.
7. MP: the DME final result (FR_V001_29) plus earlier rounds from the 2025 folder.
8. MP parse (AIR + marks as printed).
9. MP validation + 20/20.
10. UP: upneet.gov.in results (oncampusresultUG), the round PDFs via crawl or Wayback.
11. UP parse (if obtained).
12. UP validation + 20/20.
13. PB: bfuhs.ac.in 2025 MBBS/BDS round results via crawl or Wayback.
14. PB parse (if obtained).
15. PB validation + 20/20.
16. College matching for all five.
17. Domicile texts.
18. Any state not obtainable stays OFF, with the exact missing-document note.
19. API rows.
20. Release flags.
21. Data size (gz per state ≤ 60 KB).
22. Speed check.
23. Tests.
24. evidence.md.
25. Independent test.

## P130 · R6: Delhi + rank-type engine
0. (Root, after P126) Names-only medical college catalog for every state-quota college (BR matched 0/29, KL 3/60), from official MCC/NMC names, so college pages show state rows. No logos.
1. Delhi from the MCC DU/IP/CW quota rows (stash `p120a-states-paused`).
2. Delhi 20/20 (already passed once; re-run).
3. Delhi label "MCC · DU / GGSIPU quota · AIR".
4. Rank-type model per state: `AIR | STATE_MERIT | KEAM | MARKS`.
5. Student inputs: AIR (from the profile) plus an optional state merit rank per state (remembered).
6. Exact official lookups only (from R2/R4), shown with "official list" proof.
7. A state needs a state rank and has none: show the "Apna state merit rank daalo" prompt.
8. Never convert ranks; a test enforces it.
9. Marks: show the official 2025 marks↔AIR points table (from the Bihar/MP/RJ lists and the NTA release), with no fitted curve.
10. Category mapping per state into the student's category (shown as the state's own names).
11. Quota mapping (Govt / Private-Govt / Management / NRI / Minority / GMERS…).
12. Course filters (MBBS/BDS).
13. Round model (R1, R2, R3/mop-up, stray), with the last round shown as the "final".
14. "Not published" handling per round.
15. Source line per row (body, document, date, archived or not).
16. API v2 `/api/rank/neet/state` (backward compatible).
17. Meta endpoint lists the 12 states with flags and rank types.
18. Caching + ETags.
19. Payload ≤ 60 KB gz per state view.
20. Unit tests for the engine.
21. Contract tests.
22. Old-client compatibility.
23. Tests.
24. evidence.md.
25. Independent test.

## P131 · R7: NEET Rank UX for 12 states
1. A 12-state picker (+ Other), searchable and remembered.
2. Rank input sheet: AIR, plus the state rank when needed.
3. "Meri chances": MCC + the chosen state together, safe / possible / reach bands from closing ranks (exact rule, shown).
4. A rounds view per college (R1 → final).
5. Filters: Govt/Private, MBBS/BDS, quota.
6. Sort: closing rank, fees (where official), city.
7. Medical college page: state rows for all rounds.
8. Compare: state rows.
9. Sources card per state.
10. Domicile card per state.
11. Empty and "not published" states.
12. Offline cache of the last state viewed.
13. Light/dark.
14. Fold/tablet.
15. Large font.
16. Accessibility labels.
17. Speed: state open ≤ 400 ms at 4×.
18. Smooth scroll for long lists (fixed layout).
19. Names-only colleges (P108 rule).
20. Share "Meri chances" card (no personal data).
21. Copy check (Hinglish).
22. Pixel compare outside NEET Rank = 0.
23. Tests.
24. evidence.md.
25. Independent test.

## P132 · R8: Rank QA, release and Deploy point
1. Re-run 20/20 for every state and round.
2. Cross-check against the aggregator hints (internal): list differences > 15 % for review.
3. Review every flagged difference against the official file.
4. Consistency: closing ≥ opening; later rounds monotonic where expected.
5. Category totals vs the seat matrices.
6. Spot-check MCC unchanged.
7. Spot-check JEE Rank unchanged.
8. Re-export the Deploy bundle (state files).
9. integrity/bundlecheck: ALL EQUAL.
10. Full suite green.
11. Independent tester full Rank regression.
12. Production-mode dev-gate check.
13. Speed Score unchanged.
14. Owner message: "Deploy dabao".
15. Post-deploy production smoke for Rank.
16. Post-deploy edge checks.
17. Release notes (Hinglish).
18. Owner how-to: upload more official files later.
19. Gap list for the states still OFF.
20. Backup.
21. Ledger.
22. Rollback note.
23. Tests.
24. evidence.md.
25. Root report.

## P124 · C1: Content perfection (already specced in phase124/)
NEET RF gap for the 42 chapters (from verified Wit Cards only, $21.63), BITSAT verification ($10), and the Stories/Formula check ($7). 25 pockets as in its requirement: calibrate → generate/verify → quarantine → release → bundle → test.

## P133 · S1: Phone speed (real APK readings) + lighter glass + route split
1. Read the owner's APK sessions (after his new Android build).
2. Rank the worst metrics per surface.
3. Native cold start (root providers, fonts).
4. Native screen open (pre-mount on native, by device class).
5. Native jank in transitions (S7).
6. FlashList on native lists.
7. Pause decorations on native scroll.
8. Image decode sizes.
9. The low-end tier from real devices.
10–18. Lighter glass screens: flatten layers on Home, Subject, Colleges, Match setup, Quiz arena, Rank, Me, Stories and Formula (one pocket each).
19. Web route split (the P113b deferral): initial JS ≤ 560 KB br.
20. Re-score lab + phone.
21. Pixel and look review.
22. Suites.
23. Tests.
24. evidence.md.
25. Independent test.

## P133c · S1b (deferred option C, root 29 Dec): web route split, done right
P133a measured Expo SDK 58 granular chunking (`experiments.chunking.mode = "granular"`, web only; Android bundle the same except
the embedded config string) plus web-only root shims. Production exports, 4x CPU:
- JS before Home paints 699 -> 509 KB br (Must 560 met), Home paint 5.74 -> 5.31 s (fresh cache, 9 Mbps / 150 ms);
- but Speed Score (p106, same hour) 75 -> 72: S1 3324 -> 3639, S2 1343 -> 1722, S4 929 -> 985, S6 201 -> 243, because 48 scripts
  load before Home instead of 6 (per-request + per-script cost on the lab's HTTP/1.1 server outweighs the bytes);
- tap -> paint: Rank -25 %, Subject -6 %, Quiz -6 %, but Me +7 %, Stories +10 %, Match setup (deep link) +12 %, Meri chances (deep link) +20 %.
Reverted (root chose B). To do it right: merge Home's shared chunks into a few files (server-side serializer step or a custom
chunk grouping), keep the idle route prefetch (src/boot/roots.web.tsx pattern), and measure on HTTP/2 as well as the HTTP/1.1 lab.
Musts as P133a: Q-13301 <= 560 KB br, Speed Score not lower, no screen slower, no visible change.

## P134 · N1: NEET Match content (portal stays OFF)
1. A NEET subject/chapter map for Match (Physics, Chemistry, Botany, Zoology).
2. A fact pool from verified NEET Wit Cards only.
3. Tile cutting by code rules (no LLM).
4. Golden rules for NEET (no rule change; same engine).
5. Set packing by level.
6. Code validators (length, duplicates, ambiguity heuristics).
7. Calibrated cheap checker on a sample, within the remaining cap.
8. Quarantine the failures.
9. Coverage report per chapter.
10. Coming-soon chapters.
11–20. Per-subject batches and outcomes (Physics, Chemistry, Botany, Zoology, then the remainder).
21. Release (portal OFF).
22. Ledger.
23. Tests.
24. evidence.md.
25. Independent test.

## P135 · N2: NEET Match live + growth + retention
1. NEET glass tabs (Physics, Chemistry, Botany, Zoology).
2. ∞ Match on NEET Home (replaces "Match · Soon").
3. NEET portal ON in preview, only if coverage ≥ 60 % of chapters.
4. Duels and groups for NEET.
5. Rewards parity.
6. NEET Match QA.
7. Speed.
8. Share card: "Formula of the day".
9. Share card: "Dream College" (name + target rank).
10. Share card: RF score.
11. Server-rendered, small, no personal data.
12. Streak (opt-in) on Mission.
13. Daily goal.
14. Weekly progress card.
15. Exam countdown (official dates only).
16. Gentle opt-in reminders (existing night reminder extended), with quiet hours.
17. No permission prompt until opt-in.
18. A "students online now" count (from health/beacons, rounded).
19. Copy check.
20. Light/dark.
21. Speed.
22. Suites.
23. Tests.
24. evidence.md.
25. Independent test + Deploy point.
