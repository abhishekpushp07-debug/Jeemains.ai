# Phase 27: Rank in JEELIVE's exact look — report

The Rank tab is now drawn by JEELIVE's own Rank UI code, copied into `src/jl/rank/` and wired through thin adapters to the tested Phase 22 maths (`/api/rank/estimate`, `/percentile`, `/chart`) and to Meri details (`src/rank/details.ts`).
- Phase 22's maths, validation messages, account sync and guest merge are unchanged, and so are the deep links `/rank?tool=world|cutoff|target`, the chart rule (a row tap opens Rank World for that percentile) and the share-card wording.
- Rank is one fixed black look in light and in every depth.
- I made no backend changes, no git writes, used no Universal Key, and the app never says "JEELIVE".

## What was ported (copied unchanged unless noted)
| JEELIVE file | Ours | Notes |
|---|---|---|
| `src/rank/ToolGrid.tsx` | `src/jl/rank/ToolGrid.tsx` | Only the test ids differ: they keep Phase 22's names (`rank-tile-world`, `rank-tile-cutoff`, …). |
| `src/rank/JewelFace.tsx`, `Diamond.tsx`, `MetalCard.tsx`, `controls.tsx`, `accent.tsx` | same names | MetalCard's brand text reads `WIT CARDS`. The summary line in `controls` may run to 4 lines instead of 2, so it isn't cut at 340 (JEELIVE's own 340 picture cuts it with "…"). |
| `src/analysis/Shine.tsx`, `DotRim.tsx` | `src/jl/analysis/` | unchanged |
| `src/components/design.tsx` (Pill, DSheet) | `src/jl/components/design.tsx` | only these two pieces |
| `src/rank/tones.ts` | `src/jl/rank/tones.ts` | LEVEL, CATEGORY_LABEL, SERIF |
| `src/rank/ProfileBar.tsx` + profile form | `src/jl/rank/ProfileBar.tsx` | JEE only (REQ-676), on our details store, sync and messages. Pink bar, dark form, toggles and the state picker come from JEELIVE. At width < 360 the bar line is 11.5 pt, matching JEELIVE's 340 picture, so it fits its 3 lines. |
| `src/rank/RankPredictor.tsx` (JEE card) + `PercentileChart.tsx` | `src/jl/rank/RankWorld.tsx` | JEELIVE's form, collapsed summary, metal Rank Card, under-card buttons, paper-type rows, notes and chart rows. Our exam switch stays hidden. JEELIVE's own **"My marks / Percentile chart"** switch from its college tool sits in its place, so the Phase 22 chart is still one tap away. |
| `share.ts` / `shareCard.ts` look | `src/jl/rank/RankShare.tsx` | Phase 22's 4:5 card, caption and "Message only" are kept, drawn as the metal card inside JEELIVE's dark sheet, with its WhatsApp pill. |
| `app/(tabs)/rank.tsx` | `app/(tabs)/rank.tsx` (rewritten) | JEELIVE's shell: rule title, serif title, details, grid, open-tool pane, notes, status bar style `light`. Five tiles open "Jald aa raha hai" inside a form in that tool's own colour, using JEELIVE's own form titles ("Kiska cut off dekhna hai?", "Aapki details", "Your score", "Colleges compare", "Kitne marks door?"). NEET shows its line in a Rank World form. |
| `PrefsProvider` | — | The `/rank` inversion is removed (REQ-671). On `/rank` the app chrome (tab bar, sheets) always uses classic dark over the fixed black page. |

The old Phase 22 views `src/rank/DetailsBar.tsx`, `RankWorld.tsx` and `RankShare.tsx` were deleted; nothing else used them. `src/rank/api.ts`, `details.ts` and `rankTools.ts` (the maths/sync adapters, also used by Home's Rank cards) are unchanged.

## Measurements
| Q | Result | Must / Plan |
|---|---|---|
| **Q-190 Look.Parity** | **0 unexplained.** I compared side by side against `look_rank_340/390`, `tab_rank_340`, `rank_rank_340`, `rank_chart_340` and the five tile shots, in light + navy + maroon + graphite at 340 and 390. Light and all 3 depths are pixel-identical: at most **0.03 %** of pixels differ, and only in the moving tile glints. The explained differences are listed below. | 0 |
| **Q-191 Accuracy** | **0 differences.** `test_phase22_accuracy.py` (1,000 random inputs vs `rank_predictor.py`) passes in the suite. The UI shows the same numbers (187 Normal General → CRL 10,980; Tough row → 7,671; 97 percentile from the chart) and the Phase 22 rank checks pass. | 0 |
| **Q-192 Speed** | Production export, median of 10: **Rank first content 172 ms** (max 213; Phase 26 Rank was 116 ms). **Predict → card 220 ms** (max 324). | 1200 / 800 — plan 500 / 250 ✓ |
| **Q-193 Isolation** | **0.** Home, subject, chapter, card, Battles, Mission, Me, Me → Look, Rapid Fire and the vault in light + 3 depths at 390 show **0.00 %** difference against the Phase 26 final shots. Battles shows 0.04–0.11 %, which is new match data in its list, not look. I ran 34 of the earlier browser checks (rank, home, look/depth, chooser, 340, Phase 26). Pass/fail is **identical to the Phase 26 build** (`/tmp/wx26b`) run through the same harness, so there are 0 new failures. The 15 checks that fail on both builds are older Phase 14–25 checks waiting for ids that were renamed or removed in the Rapid Fire redesign (e.g. `rf-sound-toggle`, `gang-start`). Backend suite run alone: **270 passed** (10:48). | 0 |
| **Q-194 Layout** | **0** cut, overlapping or off-edge text across 112 Rank shots (14 states × 340/390 × 4 looks), automated, and I reviewed every frame. | 0 |

### Explained differences vs the JEELIVE pictures
1. Eyebrow: `WIT CARDS · RANK` instead of `JEELIVE.AI · RANK` (REQ-673). The metal card brand is `WIT CARDS`.
2. Subline: "JEE Main 2026 ka data · NTA ke 15,38,468 candidates" (our Phase 22 data). JEELIVE's line lists counselling sources we don't have.
3. The exam switch (JEE Main / COMEDK / JEE Adv / WBJEE) is hidden (REQ-676). JEELIVE's own "My marks / Percentile chart" switch stands in its place.
4. The five unbuilt tools show "Jald aa raha hai" in their form instead of JEELIVE's working forms (REQ-674). Tile badges show NEW, the same as in JEELIVE's own pictures.
5. The bottom tab bar is Wit Cards' own app chrome (Home / Rank / Quiz / Battles / Mission), fixed dark on Rank. JEELIVE's tab bar is its app's chrome, and isolation keeps ours as it is.
6. The details-bar line at 340 is 11.5 pt and the summary allows 4 lines, so nothing cuts. JEELIVE's own 340 picture cuts the summary.
7. `result_rank_340` is JEELIVE's mock-test result screen (`ResultCard`, opened from a test result). Wit Cards has no mock tests, so nothing maps to it, and it wasn't ported.

## Earlier check updated
The **`rf-start-sprint-lom`** check now accepts the counter's two forms: "Card 1 of 30" at 390+ and "1 / 30" below 360. So do the other 16 Rapid Fire checks that read `rf-session-count`. The 3 Phase 22 rank checks (the NEET one needed no change) follow the JEELIVE flow:
- After Save, the form closes and the "Save ho gaya" line shows on the pink bar. Remove is reached by reopening the bar.
- The eyebrow is uppercase.
- The card serial reads "/ 15,38,468" instead of "of …".
- After Predict, the form collapses to its summary, which is tapped to edit.
- The chart opens from `rw-mode-chart`.

All 4 rank checks and `rf-start-sprint-lom` pass.

## Shots: `shots/`
- `after/<state>_{340,390}_{light,dark-navy,dark-maroon,dark-graphite}.jpg`: 112 shots.
  - States: shell, details_form, world_form, world_card, world_levels, world_obc (OBC-NCL + PwD), chart, share, soon_cutoff, soon_target, soon_college, soon_compare, soon_dream, neet.
- `sheets/sbs_*.jpg`: ours | JEELIVE for shell 340/390, tab, world card, chart and each of the five tiles.
- `sheets/looks_<state>_<w>.jpg`: light | navy | maroon | graphite, showing the fixed look.
- `iso_after/`: Home, subjects, Me, Rapid Fire and vault after Phase 27. They are compared with `../phase26/shots/after/`, which serves as the before set.
- `ref/`: the JEELIVE reference pictures used.
