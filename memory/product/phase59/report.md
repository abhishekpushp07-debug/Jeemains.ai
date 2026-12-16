# Phase 59 report: Wit Cards v2: Inshorts-style cards, Tinder swipe, Important, Power sheet

Status: DONE (16 Dec 2026). Independent tests: iteration_76 (2 medium + minors, all fixed) and iteration_77 retest (all pass). Requirement: `requirement.md` (REQ-1241..1251, Q-559..564), journeys `journeys.md` (JRN-707..715).

## Milestone 1: layout (REQ-1241, REQ-1248) — done
- `src/witcards/CardFace.tsx` (new): the card is 50 % figure / 50 % text. Figure = code-drawn diagram (formula under it), else the formula, else a subject-hue placeholder (rings + spark), never empty. v2 `figure.url` (Phase 60) is drawn when present, with its credit.
- Text half: subtopic eyebrow + n/N, title (≤ 2 lines), core (≤ 4 lines). Nothing scrolls.
- `src/witcards/fit.ts` (new): picks the title size (24 → 22 → 20) and core size (16 → 15 → 14) so they fit; the core keeps **whole sentences** that fit in 4 lines and the rest goes to the Power sheet as **More** (the Power balloon shows a dot). Nothing is cut with an ellipsis (no card needed the clause fallback).
- Diagram labels drawn near the plate edge were clipped (e.g. "not accurate" on wc-chem11-sbc-09, v1 data): `Diagram` got an optional `pad` (wider/taller viewBox); only the new card uses it.
- Q-561 fit harness `proof/fit59.py` (run through the browser tool): all 40 cards × 340×720 / 390×844 × light / navy(dark) = 160 checks: figure share 49–52 %, figure not empty, title ≤ 2 / core ≤ 4 lines and not clipped, no scroll box, figure content and its labels inside the figure, card and the 4 buttons on screen, not over the card, ≥ 44 pt with labels, buttons not overlapping.
  - Run 4 (before the label fix): 156 / 160 pass, 4 = 2 diagram labels at 340 (F on A, (a+b)/2). Fixed with the vertical pad.
  - After iteration_76 ("about 100 px empty under the text"): bigger sizes allowed (title up to 26, core up to 18), the height
    left under the title is used (still ≤ 4 lines), and title + core sit centred in the text half. One try with a tighter
    width estimate (0.49 em) cut 6 / 160 and was reverted to 0.52 / 0.56 em.
  - **Final: 160 / 160 pass (0 overflow, 0 clipped).** Cores continued in More: 25 / 40 cards at 340 wide, 6 / 40 at 390.

## Milestone 2: swipe deck (REQ-1242..1244, REQ-1249) — done
- `src/witcards/Deck.tsx` (new), replaces the FlatList pager in `app/cards/[id].tsx`. RIGHT = NEXT, LEFT = PREVIOUS. Throw past 30 % of the width or a flick (800 px/s) → flies out with rotation up to ±12° (180 ms); the card behind rises from 0.94; short → spring back; first / last card → rubber-band (0.25×). Reanimated + Gesture Handler (UI thread), haptic tick on native (`tapFeedback`), round ← → balloons plus ArrowLeft / ArrowRight on web.
- Mounted: previous, current, next only (stable keys, the role is a style, so the next card keeps its instance when it becomes the top card); while a card flies out only it and the new top are mounted. Figures (v2 `figure.url`) prefetch 2 ahead with expo-image.
- n / N in the header + a thin progress line; subtopic chips unchanged (36 pt chip inside a 44 pt target); the deck still opens at the first unseen card; seen after 2 s unchanged.
- Q-560 (`proof/perf59.py`, production web export `/tmp/web59`, 4× CPU, 360×740, touch, 30 swipes), final: settle (release → old card's flight over and the new card centred) p50 233.5 ms, p95 252 ms, max 253 ms (Must ≤ 350 ✓; Plan ≤ 250: p50 ✓, p95 2 ms over); release → n/N p50 45.5 ms; dropped frames per swipe p95 1, max 1 (Must ≤ 2 ✓, Plan 0 ✗). First version: settle p50 319 ms and dropped p95 3 (failed Must) → fixed by stable keys, committing at release, a separate flying layer and mounting new neighbours after landing.
- Short-drag spring: no wobble (overshoot clamped; iteration_77 saw ±6 px before).
- Q-563: JS heap after GC 11.27 → 11.87 MB after 100 swipes = +0.6 MB (Must ≤ 10, Plan ≤ 5 ✓); 3 cards mounted after.
- Preview checks: start 1/10; left at first stays (rubber-band); short right springs back; right → 2, right → 3, left → 2; → button 3, ← button 2; last card right stays.

## Milestone 3: Important (REQ-1245, REQ-1246) — done
- ⭐ Important balloon (glossy pill, white highlight fading out, soft hue glow when on, small pop on save, no pop with Reduce Motion): role switch with aria-checked (iteration_76 bug 2: "togglebutton" is no web role; fixed). Uses the existing `fav_cards` / `toggleCard` (guest-first, merge-safe, synced); no new storage.
- Important section: a row on the subject sheet (`SubjectScreen`, "Important · Saved cards, one swipe at a time") → `/cards/important?subject=…`, the same viewer over the subject's saved cards; un-starring removes the card at once and keeps the place (iteration_76 bug 1: the deck did not follow the marks; fixed, the normal deck's place does not move on a star); empty state.
- Q-562 (browser): guest, offline, marked cards 1–5 of Laws of Motion (local marks hold all 5); online; signed in as TEST test-9 whose account already had lom-01 + int-03 → account has 6 unique (lom-01..05 + int-03): 0 lost, 0 duplicated; Important viewer shows 5 Physics cards. Helper `proof/marks59.py`.

## Milestone 4: Power sheet (REQ-1247) — done
- `src/witcards/PowerSheet.tsx` (new): glass bottom sheet with More (the rest of a long core), Exam shortcut (green), Insight (sky), Example (amber, v2), Trap (coral); closes by ✕, Done, backdrop tap or swipe down (> 80 pt or a flick). Solid surface under the glass (the card no longer shows through), More = book icon, room for the bands.

## Format v2 (REQ-1250) — done
- `features/witcards/importer.py`: `check_figure` (key pattern, kind free | ai | diagram, no unknown fields, https source, free needs credit + licence + source, AI needs credit), `example` ≤ 220 and in the PYQ-statistics rule, `card_format()` → witcard.v2 only when a card has a figure or example; the CLI accepts both formats. Payload shape for v1 unchanged.
- `tests/test_phase59_witcards_v2.py` 4 tests + `tests/test_phase4.py`: 10 passed.

## Q-564 a11y
- perf59.py: 14 viewer controls (back, 9 chips, prev, Important, Power, next) + Power sheet (✕, Done) + the Important row (294×56, labelled): **0** under 44 pt or unlabeled. The chips were 36 pt targets (failed) → now a 44 pt target around the 36 pt chip.

## Regression (JRN-714, preview)
- 17 routes (Home, Rank, Quiz, Battles, Mission, Rapid daily, Colleges list / IIT Bombay / story / AIIMS, Chapter, Chapter story, Subject, Favourites, Cards, Important, Me): 0 page errors. No code outside Wit Cards touched (Rank, Rapid Fire, Colleges, Stories, Home layout, JEELIVE / Witcircle sync unchanged).

## Checks
- tsc 0, eslint 0 (Wit Cards files).
- Backend suite at nice (tests + e1_tests): 1167 passed, 5 failed, 135 skipped (25 min, run while the tester was also signing in). Re-run of the 5: 4 pass; `e1_tests/test_tscheck_p19_daily.py::test_midnight_zz` fails or passes by its random 2020 date (1 fail, 1 pass in 2 more runs; old daily docs from earlier runs share cards). Rapid Fire code is untouched; pre-existing flake, not Phase 59.
- Q-559 (owner's look score) is the owner's to give on his phone (JRN-715).

## Results
| Q | Must / Plan | Result |
|---|---|---|
| Q-559 look | ≥ 85 / ≥ 95 (owner) | pending the owner |
| Q-560 swipe | ≤ 2 dropped, ≤ 350 ms / 0, ≤ 250 ms | 1 dropped p95, settle p50 233.5 / p95 252 ms: Must ✓, Plan ✗ (1 frame, 2 ms) |
| Q-561 fit | 0 / 0 | 0 of 160 |
| Q-562 marks | 0 / 0 | 0 lost, 0 duplicated (5 offline + 2 on account, 1 shared → 6) |
| Q-563 memory | ≤ 10 / ≤ 5 MB | +0.6 MB |
| Q-564 a11y | 0 / 0 | 0 |

## Notes for Phase 60
- v2 `figure.url` is not served yet: the importer accepts and checks `figure`, but resolving `key` → a storage URL belongs to the figure engine. CardFace draws `figure.url` when present and prefetches 2 ahead.
- Haptics fire only on native (Expo Go / builds); web preview shows none by design.
