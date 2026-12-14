# Phase 27: Rank in JEELIVE's exact look — re-port of the Phase 22 Rank screens

Version: phase-27. Owner (Dec 2026): "Rank bhi exactly JEE app jaisa hi banana hai, no changes in size of rank, everything. I think woh kuch zyada hi achha bana hai." Product rules: `../overview.md` UI/UX Rules → "Rank = JEELIVE's look exactly" (supersedes "Rank inverted against Home"). Builds on Phase 22 (`phase22/report.md`): its maths, account sync and journeys stay; only the look is re-ported.

Source of truth (copy, don't reinterpret): JEELIVE reference `frontend/app/(tabs)/rank.tsx`, `frontend/src/rank/**` (`ToolGrid.tsx`, `ProfileBar.tsx`, `profile.ts`, profile form, `RankPredictor.tsx`, `PercentileChart.tsx`, `MetalCard.tsx`, `ResultCard.tsx`, `controls.tsx`, `share.ts`), `src/shareCard.ts`, `rankColors` and the fonts / tokens it uses in `src/theme.ts`, plus pictures `/app/jeelive_reference/tests/out_t1_200/look_rank_340.jpg`, `look_rank_390.jpg`, `look_rank_884.jpg`, `tab_rank_340.jpg`, `rank_rank_340.jpg`, `result_rank_340.jpg`, `rank_chart_340.jpg`, and `rank_cutoff_340.jpg` / `rank_target_340.jpg` / `rank_college_340.jpg` / `rank_compare_340.jpg` / `rank_dream_340.jpg` for the tiles' look.

## Functional requirements
- REQ-670 [always] The system shall draw the Rank tab with JEELIVE's own Rank UI code: same sizes, spacing, fonts, colours (`rankColors`), cards, metal result card, controls, motion and status-bar style, identical in light and every dark depth.
- REQ-671 [always] The system shall stop flipping the theme for `/rank` paths (the Phase 22 inversion in `PrefsProvider`), since JEELIVE's Rank is one fixed look.
- REQ-672 [always] The system shall keep Phase 22's tested maths (`/api/rank/...`), Meri details validation, account sync, guest merge, deep links `/rank?tool=world|cutoff|target`, percentile chart rules and share-card wording, wired to JEELIVE's components through thin adapters.
- REQ-673 [always] The system shall show "Wit Cards" where JEELIVE shows its own name, and no "JEELIVE" anywhere.
- REQ-674 [state] While a tile's tool is not built yet (CUT OFF, TARGET MARKS, COLLEGE WORLD, COLLEGE COMPARE, DREAM COLLEGE), the system shall keep JEELIVE's tile look and open a "Jald aa raha hai" state drawn in JEELIVE's Rank style.
- REQ-675 [state] While the student is on NEET, the system shall show "NEET Rank World jald aa raha hai — MCC aur har state ke saath" in JEELIVE's Rank style.
- REQ-676 [always] The system shall keep Meri details' BITSAT / COMEDK sections and other exam switches hidden until Phase 30 (old Phase 25), as in Phase 22.

## Quality requirements
```
Q-190 Tag: Look.Parity (owner trust)
      Scale: unexplained visible differences vs JEELIVE pictures (look_rank_*, tab_rank, rank_rank, result_rank, rank_chart) at 340 / 390 — sizes, spacing, fonts, colours, cards
      Meter: side-by-side shots, both app themes + each dark depth
      Must: 0   Plan: 0
Q-191 Tag: Accuracy unchanged
      Scale: differences vs reference rank_predictor.py for 1,000 random inputs (Phase 22 test)
      Meter: backend test
      Must: 0   Plan: 0
Q-192 Tag: Speed
      Scale: Rank tab first content; Predict → card (median of 10)
      Meter: production web export timing
      Must: 1200 / 800 ms   Plan: 500 / 250 ms
Q-193 Tag: Isolation
      Scale: changes outside the Rank tab (Home, Rapid Fire, subjects, Me, depths), failing earlier tests
      Meter: before/after shots + backend suite alone
      Must: 0   Plan: 0
Q-194 Tag: Layout
      Scale: cut or overlapping text on Rank shell, Meri details, Rank World, paper rows, chart, share at 390×844 and 340×720
      Meter: automated + visual
      Must: 0   Plan: 0
```
