# Phase 78 · Matched II: upload, 50 mocks, settings, real papers, NEET paper day, the matching pipeline (covers old Phases 78–80) · G8 part 2 of 3

Phase version: phase-78
Context: `../overview.md` › "Lean re-plan" and "Witcircle model"; checklist: `../plan/G08_G09_G10.md` › Phases 78, 79 and 80. Use their pocket lists pocket by pocket. FULL DEPTH.

What Phase 75 delivered:
- NEET is the home pack (Yaad database), JEE packs are refused, and "Single paper" replaces shift wording.
- Cards from every section, MCQ only.
- `matched_neet_iso75` 84 / 84 (retiring `matched_iso246`), `exam_neet_iso75` 25 / 25, `yaad_neet_iso75` 22 / 22, `yaad_padhai_neet_iso75` 38 / 38.
- Crash resume with no double spend, and a plain low-balance stop.
- "AI apne aap padhe" Off on NeetLive.
- Independent test iteration 408, 0 issues. Routes are 501 / 545.
- Open item: G8-MATCHED-WORDS. Lowercase "shift" and "AITS" labels remain on the Matched tabs, and they're converted in THIS phase.

## Overall goal
1. **Upload, 50 Mocks and Settings:**
   - Source A, Source B, Engine Pack, the Question Atlas PDF and the Tag Cards PDF, each with its limit and "Rakhi gayi / Nayi file".
   - "Dry runs aur imports" with "Lagao".
   - 50 Mocks map onto the NEET series' mocks.
   - Bar default 60%. Aim 108 of 180 per mock. Lowering 10 at a time, never below 20%.
   - **No pair's % ever changes (asserted).**
   - Mock cards (pairs of 180), the Excel report, and Settings (bar, aim, minimum, daily AI calls), with switches Off.
   - The big workbook upload measured, and a bad workbook refused with plain reasons.
2. **Real papers and the NEET paper day:**
   - ONE NEET paper instead of shifts.
   - Real papers arrive by themselves when a Master paper goes Live / Scheduled / Off.
   - "2025 aur 2026 ke PYQ: hamara database".
   - "Ek paper padho (trial)": price first, stubbed in tests, and stops after 3 bad answers.
   - "January din" becomes **"NEET paper din"**: the before-the-day checks, the day's four steps, a read-only screen, live counts, and a memory-based paper first with NTA's version later (two versions).
   - Write a plain timeline of the NEET day for the owner.
3. **The matching pipeline:**
   - Code routes ≤ 40 cards, then an AI shortlist ≤ 15, then two independent AI checks (stubbed).
   - **The server grades the pair, never the AI:** four-part grades (Same question, Twin, Mirror, Close variant).
   - Jaanch: highest % first, with filters (including "Bina jodi wale real sawaal"), "60% se upar sab pass", "Hatao" never counted, and "Khud jodo".
   - Issues: kinds and states, "Sahi hai", "Vivaad", "Theek ho gaya". Model disagreement goes to Issues.
   - A 10-question TEST paper end to end with the stubbed AI.
   - Pipeline time per question measured, and the **cost estimate per real paper** written for the owner.

## Money and safety (non-negotiable)
- Every AI step is stubbed in tests, with the spend counter at 0.
- No real AI call on the preview. All Matched automatic switches stay Off.
- Models are exactly as the code names them. Price is shown before any owner press. The 3-bad stop applies. Every press is audited.

## Words (closes G8-MATCHED-WORDS for these tabs)
- No "shift", "January din", "AITS" (use "All India series" / "series" on NeetLive), "JEE" or numerical wording on the NeetLive Matched screens.
- The owner's Hinglish labels stay byte-identical. Where a label is a JEE fact rather than owner Hinglish, it gets a NeetLive-only string (JeeLive unchanged), as in Phase 63.
- Also make the Yaad reader label clearer (two named readers) with a plain-words note, if that's small.

## Process rules
- Use the existing JeeLive suites on NEET data (twins) wherever possible: matched_store, matched_pack, matched_sources, matched_intake, attempt_papers, bank_match, bank_pick, matched_grade, matched_review.
- Split into three parts, each with a clean save point and gate note:
  - **78a:** upload, 50 mocks and settings.
  - **78b:** real papers and the NEET paper day.
  - **78c:** the pipeline, walks, guards, and the independent test.
- **NEW RULE (from the 75a incident):** never run `git checkout`, `git restore`, `git stash` or `git reset` on any file. The tree holds uncommitted owner work. To revert your own edit, re-edit the file or use a copy you saved first.
- Witcircle contract notes go in `APP_CONTRACT_NOTES.md`. The real NEET 2027 paper (May) goes in `PENDING_OWNER.md`.
- Same rules as before: guards via `p62_guards.sh`, routes ≥ 501 / 545 with none removed, speed ≤ +5% (interleaved), Hinglish labels unchanged, the preview compiling at every step, TEST data only.

## Functional requirements
- REQ-399 [always] Upload, 50 Mocks and Settings shall work for NEET (180-question pairs, bar 60%, aim 108, lowering rule), and no pair's % shall ever change.
- REQ-400 [always] Real papers shall use ONE NEET paper that arrives automatically from Master. "NEET paper din" shall replace "January din", with its checks, steps, read-only screen and two versions.
- REQ-401 [always] The matching pipeline shall route, shortlist, double-check (stubbed) and let the server grade, with the four-part grades, Jaanch, Issues and "Khud jodo" working.
- REQ-402 [always] Every AI step shall be stubbed with zero spend, price-first and 3-bad-stopped, with all automatic switches Off.
- REQ-403 [always] No shift / January / AITS / JEE / numerical words on the NeetLive Matched screens. Hinglish unchanged.
- REQ-404 [always] Pipeline time per question and the cost per real paper shall be recorded, and the NEET day timeline written.
- REQ-405 [always] Twins, walks and guards green. Routes ≥ 501 / 545. Speed ≤ +5%.

## Journeys
- id: JRN-375
  steps: As owner on an isolated DB, upload TEST Source A / Source B / Engine Pack / Atlas / Tag Cards (one bad workbook); dry run; Lagao; open 50 Mocks and Settings; lower the bar 3 times.
  expected: Limits are shown. The bad workbook is refused with plain reasons. The mocks map to the NEET series (pairs of 180, aim 108). Lowering goes 10 at a time and never below 20%. No pair's % changed. The big upload is timed.
- id: JRN-376
  steps: Make a Master TEST paper Live, then Off; open Real papers and "NEET paper din"; run "Ek paper padho (trial)" (stub).
  expected: It arrives as the ONE NEET paper. The read-only day screen shows the checks and the four steps, with the two versions supported. Price first, and the stub spends 0. No "shift" or "January" words.
- id: JRN-377
  steps: Run the 10-question TEST paper through the pipeline (stub); open Jaanch with filters, use "Khud jodo" and "Hatao"; open Issues and resolve one of each state.
  expected: ≤ 40 routed and ≤ 15 shortlisted. The server grades with the four-part grades. Hatao is never counted. Disagreement lands in Issues. Time per question recorded.
- id: JRN-378
  steps: Walk Upload, 50 Mocks, Settings, Real papers, NEET paper din, Jaanch and Issues at laptop and 390 px, light and dark.
  expected: Clean, with no banned words and no console errors.
- id: JRN-379
  steps: Read the cost estimate and the NEET day timeline; check the spend counter; run the twins and guards; count routes; run the speed comparison.
  expected: Written. Spend 0. Green. Routes ≥ 501 / 545. Speed ≤ +5%.
