# Phase 30 report: the other Rank exams (JEE Advanced, WBJEE, COMEDK, BITSAT) (12 Dec 2026)

Ported from the reference's own code. We run our own `/api/rank/...` endpoints on our own data, with Wit Cards branding and estimate wording. Only Rank files changed.

## Housekeeping (done first)
- **`p27b-maroon-only`:** retired (files removed). It is replaced by `p29b-old-saved-value`, which passes.
- **`rf-layout-340-both-themes`:** now closes the daily All-India popup first. Its old flow no longer existed (the old scope sheet IDs and old play screen), so it now follows today's arena: start → choose all → play → answer → finish → result → missed review → Battles, measured in light and dark. It passes 3 runs out of 3.

## What was ported

**Backend** (`backend/features/rank/`):
- **New modules, copied unchanged:** `bitsat.py`, `comedk.py` and `x_seats.py`, from the reference's `rank_bitsat`, `rank_comedk` and `rank_seats` (adv / wb). Only the first docstring line and the data path changed.
- **`jee_cutoff.py`:** each function that had the exam branches is the reference function again, checked function by function against `rank_cutoff` + `rank_tools`. Those are `CutoffIn`, `cutoff`, `_options`, `colleges`, `CompareItem`, `_compare_one`, `CollegeRef` and `_college_one`. Added: the reference's COMEDK / BITSAT cut-off branches and `target_comedk` / `target_bitsat`.
- **`jee_pdf.py`:** the reference COMEDK / BITSAT / target PDFs and the saved PDFs for those exams. The only difference from the reference is branding: font names, the `WitCards-…pdf` file name, and the PDF author "Wit Cards" with the estimate wording as its subject.
- **`jee_main.estimate`:** gains the reference's `exam: "comedk"` branch. The JEE path is untouched.
- **`router.py`:** adds the reference routes:
  - `/rank/bitsat`, `/rank/comedk`, `/rank/comedk/college`
  - `/rank/target/{comedk,bitsat}`
  - `/rank/pdf/{comedk,bitsat,target/comedk,target/bitsat}`
  - `/rank/x/{adv|wb}/{meta,estimate,predict,college,branch,compare}` (the reference's X CUT OFF / TARGET reuse these)
  - In `/rank/meta`: the reference's `comedk` block and BITSAT source.
- **Data:** the four data files were already in `data/rank` and the content bundle, with checksums (md5 equal to the reference).

**Frontend** (`frontend/src/jl/rank/`):
- **Copied with only import paths changed:** `xApi.ts`, `XParts.tsx`, `XTools.tsx`, `XLists.tsx`, `Comedk.tsx`, `ComedkSheet.tsx` and `Bitsat.tsx`.
- **Back to reference behaviour** (the "Jald aa raha hai" branches removed): `Cutoff.tsx`, `TargetMarks.tsx`, `Compare.tsx`, `CompareColleges.tsx`, `CollegeBranches.tsx`, `api.ts`, `share.ts`, `shortlist.ts`, `tones.ts` and `profile.ts` (the reference's COMEDK / BITSAT score rules and saved-form keys).
- **Rank World:** gains the reference predictor's exam switch: JEE Main, COMEDK, JEE Adv, WBJEE. BITSAT is not offered there in the reference.
  - `RankWorldComedk.tsx` is the reference's COMEDK form and card.
  - JEE Adv and WBJEE use the reference `XRank`.
  - "Is score se colleges dekho" opens COLLEGE WORLD on that exam; COMEDK carries the marks across.
- **COLLEGE WORLD:** the reference's five-exam switch. Each exam has its own pane, kept mounted like the reference's `examPane`.

**Each tool now offers** (where the reference offers it):

| Tool | Exams |
|---|---|
| Rank World | JEE Main · COMEDK · JEE Adv · WBJEE |
| COLLEGE WORLD | JEE Main · BITSAT · COMEDK · JEE Adv · WBJEE |
| CUT OFF | all five |
| TARGET MARKS | all five |
| COMPARE | colleges (JEE Main / COMEDK / BITSAT), branches, Adv · WBJEE |

## Proof

### Q-250 Accuracy: 0 differences
`tests/test_phase30_accuracy.py` imports the reference modules inside the test only and runs 500 random inputs per exam:
- **JEE Advanced and WBJEE:** estimate / predict / college / branch / compare, plus meta.
- **COMEDK:** estimate / predict / college / target / cut-off / compare / colleges compare, plus meta and options.
- **BITSAT:** predict / cut-off / compare / colleges compare, plus options and target.

All return **0 differences**. Valid inputs dominate, for example 100 out of 100 adv/wb predictions answered and 70–82 % of them listed colleges. The same test checks that every new PDF route answers 200, with the `WitCards-` file name, "Wit Cards" as author and the estimate wording.

### Q-251 Look
- **Side-by-sides** against the reference handoff pictures, in `shots/sbs/`:
  - Rank World COMEDK
  - COLLEGE WORLD BITSAT card and programs
  - COLLEGE WORLD COMEDK card and colleges
  - CUT OFF BITSAT and COMEDK
- **JEE Adv / WBJEE:** there are no reference pictures, so the code is the reference's own.
- **Every journey screen** at 390 and 340 is in `shots/390/` and `shots/340/`.
- **Explained differences:**
  1. **Brand:** "WIT CARDS" instead of the reference's mark, everywhere.
  2. **Nothing-cut rule** (the reference would cut text at 340). Extra lines were allowed only where a non-JEE-Main text was cut:
     - college card name: up to 4 lines;
     - COMEDK target course: 4;
     - BITSAT target: the program sits under its campus tag;
     - JEE Adv / WBJEE seat cards and rows: 3;
     - card badge: 2, right-aligned, because "WIT CARDS" is longer than the reference mark;
     - non-JEE list heads, COMEDK round labels and college pickers: 2;
     - compare list: 3 / 2;
     - compare search hint: 2.
  3. **No "Dream college" button on COMEDK / BITSAT cards,** and Dream's BITSAT / COMEDK tabs stay "Jald aa raha hai". The reason is under "Needs a decision" below.
  4. **No COMEDK / BITSAT prefill from Meri details.** The reference's details form has COMEDK and BITSAT fields; Wit Cards' Meri details (Phase 22) has JEE Main only. Each tool starts from its own saved form, like the reference does after the first use.

### Q-252 Speed
Production web export, from exam switch / input to the result on screen, median of 10, at 390:

| Step | n | median ms | max ms |
|---|---|---|---|
| world_comedk | 10 | 389 | 488 |
| world_adv | 10 | 348 | 445 |
| world_wb | 10 | 387 | 434 |
| world_wb_to_colleges | 10 | 252 | 338 |
| college_wb_sheet | 10 | 316 | 335 |
| world_jee_unchanged | 10 | 502 | 508 |
| college_bitsat | 10 | 465 | 551 |
| college_comedk | 10 | 448 | 503 |
| college_adv | 10 | 350 | 451 |
| cutoff_comedk | 10 | 322 | 335 |
| cutoff_bitsat | 10 | 235 | 307 |
| cutoff_adv | 10 | 406 | 422 |
| target_bitsat | 10 | 162 | 217 |
| target_comedk | 10 | 414 | 435 |
| target_wb | 10 | 377 | 382 |
| compare_colleges_comedk | 10 | 943 | 953 |
| compare_x | 10 | 234 | 237 |

- Every median is within the 1200 ms Must, and all but one are within the 500 ms Plan.
- **COLLEGE COMPARE with COMEDK** is the slowest at a 943 ms median (over the 500 ms Plan). It waits for both colleges' branch lists before the table shows.

### Q-253 Lightness: +64.9 KB (Must ≤ 100 KB met, Plan ≤ 50 KB not met)
- **Size:** the web JS goes from 3,781,320 to 3,847,805 bytes. The added code is the seven ported files.
- **No exam data ships in the app (REQ-775):** every list and number comes from `/api/rank/...`.

### Q-254 Isolation
- **Code:** only Rank files changed — `frontend/src/jl/rank/*`, `frontend/app/(tabs)/rank.tsx`, `backend/features/rank/*` and the Rank tests.
- **Old app guard:** 0 hits. tsc 0, eslint 0.
- **JEE Main unchanged,** compared with a production export of git HEAD (before Phase 30), at 390 and 340:
  - **Identical pixels:** COLLEGE WORLD, CUT OFF, TARGET MARKS, the JEE CUT OFF result list and NEET "Jald aa raha hai".
  - **JEE CUT OFF list layout:** element by element, 361 of 361 identical at both sizes. Its one 340 pixel difference is only where the page had scrolled at the moment of the shot.
  - **Rank World JEE:** every element and text is identical relative to its container (32 / 56 of 32 / 56, form and result). The whole block sits lower, under the new exam switch.
  - **Dream:** only the tile sparkle animation differs.
  - **Compare:** the empty-state hint is the reference's copy again, now that COMEDK / BITSAT exist: "JEE Main · COMEDK · BITSAT, koi bhi college".
- **Backend suite (run alone): 291 passed** (286 + the 5 new Phase 30 tests). Three of my own Phase 28 / 29 tests asserted "other exams wait" and were updated to the ported behaviour:
  - an unknown COMEDK college → 404;
  - `/colleges` → jee + comedk + bitsat;
  - a COMEDK college compare → 200.
- **Browser checks:**
  - **Pass:** all Rank and Dream checks and `p29b-old-saved-value`.
  - **Out of date** (they expect "Jald aa raha hai" where the exam now works): `p27-rank-fixed-look-tiles` (`tm-soon-comedk`), `p29-home-unchanged-soon-340` (`tm-soon-bitsat`) and `p28-placeholders-layout-340`, which has been out of date since Phase 29. Not changed; yours to retire or update.

### Q-255 Layout: 0
- Journeys at 390×844 and 340×720 covered every exam in every tool, plus the JEE Adv / WBJEE college sheet.
- They found 0 cut text (clamped or ellipsis), 0 horizontal overflow and 0 page errors.

## Root's decisions (CTO), done

### 1. Dream for COMEDK and BITSAT
- **Scores** (root's rule):
  - Each Rank World COMEDK answer is a saved COMEDK score.
  - Each COLLEGE WORLD BITSAT "show" is a saved BITSAT score.
  - Each counts only once a dream of that exam is set.
- **Unlock rule:** each dream unlocks once, the same as JEE Main, with the reference's DreamCheer and share card.
- **Wording:** chart labels say estimate: "Rank World COMEDK marks (estimate)" and "COLLEGE WORLD BITSAT score (estimate)".
- **Backend** (`dream.py`):
  - `/rank/dream/score` takes an optional `exam` and checks each exam's range (COMEDK 0–180, BITSAT −130–390).
  - COMEDK and BITSAT points live in their own lists (`mocks_comedk`, `mocks_bitsat`, at most 30 each). JEE Main's `mocks` list, its point ids and its 30-point cap work exactly as before; `GET /rank/dream` returns all points with their exam.
  - The guest merge carries every list once.
- **Frontend:**
  - The Dream buttons on COMEDK and BITSAT cards are the reference's (`useDreamToggle` + the reference `comedkDream` / `bitsatDream` need).
  - DreamPanel shows the reference meter for all three exams; its "Dream jodo" opens COLLEGE WORLD on that exam.
  - A cheer host runs per exam.
  - The JEE Main meter, cheer and texts are unchanged.
- **One display rule (nothing cut):** the cheer banner's one-line name plate belongs to Rapid Fire and must not change. So a long COMEDK / BITSAT name shows its initials there ("R V College of Engineering" → "RVCE"); the full name is in the row just below. JEE Main shows the name as before.

### 2. Meri details: COMEDK and BITSAT fields (optional)
- **Fields:** the reference form's exam switch (JEE Main / BITSAT / COMEDK) and its fields: COMEDK marks / rank and BITSAT score, with the reference's ranges and messages.
- **Backend** (`/profile/rank-details`):
  - The `comedk` / `bitsat` parts are optional.
  - Old saved details answer exactly as before: `{"jee": …, "at": …}`, with no new keys until they're saved.
  - A save from an older phone, which doesn't send the new parts, keeps them; an older phone's "Meri details hatao" removes them too.
  - Bad numbers get a 422.
  - The guest merge carries the new parts.
  - The JEE Main fields, values and the Phase 22 sync are unchanged.
- **Prefill** (the reference's `saveProfile` step):
  - CUT OFF's COMEDK / BITSAT score;
  - COLLEGE WORLD's COMEDK form and BITSAT score;
  - Rank World COMEDK's box, when empty.
  - An edit inside a tool never changes Meri details (checked in the browser: COMEDK 95 typed in COLLEGE WORLD, Meri details still says 110).

### 3. Out-of-date checks: updated
- **`p27-rank-fixed-look-tiles`:** COMEDK target shows its college picker, with no "soon"; the "Rank World kholo" step now opens Rank World with its exam switch.
- **`p29-home-unchanged-soon-340`:** every other exam's TARGET MARKS and the BITSAT / COMEDK Dream meters work, with no "soon"; overflow is checked for each.
- **`p28-placeholders-layout-340`:** TARGET MARKS, COMPARE and DREAM open their forms. It keeps the "soon" that is still true: NEET's Rank says "jald aa raha hai", checked at 340.
- **Result:** all three pass.

### Proof
- **Backend tests:** `tests/test_phase30_decisions.py` has 7 tests, all passing:
  - per-exam points named estimate;
  - COMEDK / BITSAT unlock once each, with JEE Main untouched;
  - score ranges, and no point without a dream;
  - points merge once on sign-up;
  - details optional and kept / cleared;
  - details checked;
  - details merge.
- **Accuracy:** the Phase 28, 29 and 30 accuracy tests are still at 0 differences.
- **Browser** (journey `dec.js`, at 390×844 and 340×720): Meri details COMEDK + BITSAT save → bar line → BITSAT / COMEDK / CUT OFF prefill → tool edit keeps details → COMEDK Dream from a card → Rank World COMEDK 178 unlocks it → 179 doesn't again → BITSAT Dream from a card → BITSAT 389 unlocks it. All steps pass, with no cut text and no page errors. Shots are in `shots/decisions/`.
- **Phase 30 tool journeys again** at 390 and 340: all pass, nothing cut.
- **Rank and Dream browser checks:** all pass.
- **Backend suite, run alone: 298 passed.** One more of my Phase 29 tests asserted "a COMEDK dream → 422"; it now asserts that an exam the reference Dream doesn't offer (adv) is 422, since root's decision allows COMEDK dreams. Before that edit, one run also failed two Rapid Fire timing tests (`test_quick_pairing_scope`, `test_fairness_ten_days_two_exams`). Both pass when run alone and in the clean full run.

No git writes. app.json, the symlink, requirements and deploy config are untouched.
