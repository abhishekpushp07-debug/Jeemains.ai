# G5 "The student core" — gate record (Phases 43, 46, 54), Dec 2026

| Phase | What | Independent test |
|---|---|---|
| Phase 43 | Accounts and public pages: sign-up / sign-in / sign-out, PIN change and Forgot PIN, account delete (optional fixed-list reason), restore, no-JS public pages, 44 px header / footer targets | iteration_401 |
| Phase 46 | The student journey on NEET: latest key version the default score everywhere (original one tap away), subject maximums after a dropped question, A–D right after Next, reliable iPad walk, soft untagged-paper and Dream / invite reads, 44 px info targets, "PYQ Papers" heading, share picture on neetlive.ai | iteration_402, retest iteration_403 |
| Phase 54 | C1 Compare (with a friend + cohort) on the latest key; C2 My Tests opens on Completed when nothing is in progress; C3 the NeetLive iOS walk without the JeeLive-only checks; one proof run; preview fixtures; APP_START | see NEETLIVE_GATES.md › Phase 54 |

## Phase 54 corrections
- C1 · `tejas/cohorts.py`: the cohort read defaults to the latest key (`score_version='latest'`), asking for another version says "This comparison uses the latest key, the same as rank and the leaderboard"; a key correction re-scores the attempt's own cohort row (`record(..., replace=True)`). Compare with a friend (`/api/competitions/{id}/compare/{key}`) reads the analysis and class rows on the latest key. Test: `key_latest_iso46` C1 × 3 (you 356 / friend 396 on the latest key; cohort row 356; the original asked by name is refused with the latest-key reason). The one-time celebration stays on the original (accepted).
- C2 · `features/Profile.js`: with no `tab` in the address, `counts.progress` 0 and at least one completed, My Tests switches to `tab=completed`. Tab order (Completed · In progress · Saved) and labels unchanged. Walk: `p54_final_walk.py` (opens on Completed for the done-only student, on In progress for the busy one, order checked, 8 / 8 sizes × themes).
- C3 · `tests/ui_ios_journeys.py`: on a NEET site (exam-site.json profile) the AITS page, the Rapid Fire button check and the High Chance visit are skipped; the free mock page is `/neet-ug/free-mock-tests`; the landing waits for the NeetLive header. The iPad tap checks stay. JRN-340: 3 runs × TOTAL 66 PASS 66 FAIL 0 (WebKit 27.2: iPhone 15, iPhone SE, iPad, Mac Safari).
- Speed follow-up (small, results only): `GET /api/attempts/{id}/results` reads its score versions once and picks the latest from that list (was two reads), result p50 back to −2.1 %.

## Proof run (Phase 54)
- G3 check `g3_proof_iso32` 18 / 18 · `g4_proof_iso42` 259 / 259 · `g5_accounts_iso43` 117 / 117 · `g5_journey_iso46` 60 / 60 (now with the 3 C1 checks) · `key_latest_iso46` 22 / 22.
- Final walk `scripts/neetlive/p54_final_walk.py` on the preview: 340 / 390 / iPad 768 / laptop 1440 × light + dark, 64 screens, `P54 FINAL WALK screens 64 OK 0` (no JeeLive word, no sideways scroll, no page error; latest key by default and "Original score" one tap away; My Tests default tab). Pictures in `p54_eye/`.
- Guards `scripts/neetlive/p54_guards.sh`: 81 suites, all green except the old red `matched_iso246` (missing pack.zip fixture, red since Phase 37).
- Routes 495 / 538 · signed-out openapi 401 · production build 0 · Hinglish diff 0 (1288 + 1004 labels kept).
- Speed interleaved A/B ×5 vs the pre-39 tree (median of p50): health 0.0 / catalogue −18.3 / start 0.0 / save +4.9 / submit +1.4 / result −2.1 %.

## Preview fixtures (TEST only)
`scripts/neetlive/seed_preview_g5.py` — "TEST NEET G5 corrected mock (fixture)" with key corrections; TEST student 6000000933 and "TEST G5 Student" each with one completed corrected attempt and one in progress; "TEST G5 Student Done" with nothing in progress. Listed in test_credentials.md › "Phase 54 G5 fixtures".

## Open (not blocking G5)
PENDING_OWNER.md (real papers, production domain / storage, series dates). Landing page weight → Phase 91. Mobile app may start: APP_START.md.

## Phase 54 follow-up (root decisions after iteration 404)
- My Tests pills (`mytests-look.css`): closed tabs are quiet (card colour, thin line, muted words); the open tab is the only filled one, royal blue with white words and its count in a white pill. In progress keeps its live orange only as a small ring on its count badge when closed. Labels and order unchanged.
- Correction box (`Results.js`): the key note is shown once; the English helper line now says "The score shown uses the latest answer key. “Original score” is one tap away." (original view: "This is your original score, as submitted. The latest answer key is one tap away."; data-testid score-version-help). Owner Hinglish notes untouched.
- No tab flash (`Profile.js`): with no tab in the address no tab is shown open and the list shows "Opening your tests…" until the first counts arrive; a student with nothing in progress goes straight to Completed.
- Proof: p54_final_walk (340 / 390 / iPad / laptop × light + dark) 64 screens OK 0 with new checks — the open pill is rgb(35, 80, 217), no closed pill filled blue or orange, a MutationObserver sees no open In progress tab and no empty list before Completed, the key note once, the helper line on latest and original. g5_journey 60 / 60; guards 81 suites green except the old matched_iso246; build 0; Hinglish diff 0; speed A/B ×5: health 0.0 / catalogue −18.9 / start +1.4 / save −2.2 / submit +1.9 / result −1.2 %. Fixtures unchanged (6000000933 364 / 360, 9000054054 364 / 356, 9000054055 nothing in progress).
