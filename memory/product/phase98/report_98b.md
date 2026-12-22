# Phase 98b UI report: Match learning depth (frontend only)

## Screens and states (shots in phase98/shots/*.webp)
- **Revise (REQ-9806..9808).**
  - The setup dock shows "Revise · N sets due" from GET /learning/due for the chosen chapters. It starts loading when setup mounts, with a skeleton in place until it answers. When due_count is 0 it shows the disabled "Nothing to revise — nice!".
  - A tap opens /match/play?revise=1, which starts the v2 session with `revise:true` on the first round only. A 409 nothing_due shows the same copy.
  - Results show a "Revise round" tag.
  - Shots: `setup_revise_none`, `setup_revise_due`, `revise_round_play`, `revise_results_tag`.
- **Review links (REQ-9809/9810).**
  - Every NOT FINISHED and TRAPS row has "Open card", resolved with the existing batched /cards call and CardChooser. A TRAPS row opens the card of the set the fact belongs to (`session.traps[i].set`).
  - An unresolved card shows "Card unavailable", never a dead button. Back returns to results, which stay on the stack.
  - Shots: `open_card_from_unfinished`, `traps_story_rows`, `open_card_from_trap`, `results_not_finished`.
- **Star to Important (REQ-9811).** LEARNED, NOT FINISHED and TRAPS rows have a star that adds or removes the set's live source card ids through `useMarks().toggleCard` (fav_cards). It is filled when all the cards are already in the deck, and tapping again removes them. Shots: `results_star_on`, `witcards_important_deck`.
- **Learned card (REQ-9812).**
  - A compact, solid card sits at the board's top edge for 1.8 s, showing the anchor, the why line and "From: <card title>".
  - It uses pointerEvents="none", as a prop and also as a style on web. Rapid completions queue one at a time with a 220 ms gap, with a "+N more" note. With Reduce Motion it uses fades only.
  - Shot: `learned_card`.
- **Nudge (REQ-9813).** On L1–10, after 8 s with no swipe, one pulsing chevron points to a direction that, in the client engine (`move()` previews), merges a fact into its anchor; otherwise it points to any move that changes the board, and never to a trap. It shows once per round, isn't logged, doesn't use the hint and clears on the next swipe. Shot: `nudge_L3`.
- **Report (REQ-9814..9816).**
  - In the Hold view, after a long press a "Report “<tile>”" chip appears for 4 s below the board, outside the board's touch area. Tapping it queues the report and shows "Report saved — we'll ask you after the round". The sheet opens on the results screen.
  - **Why queueing:** it is the safer option. Nothing covers the board or takes touches, and the round can't be paused or altered.
  - Every results row has a Report button. The sheet has 5 reasons, a note with a 0/200 counter, and the server's message shown exactly as sent.
  - Shots: `hold_view`, `hold_report_chip`, `hold_report_saved`, `report_sent`, `report_duplicate`.
- **TRAPS coverage.** Live content on the preview has no seatable traps (Force trap: "No trap in this pack" at L35 and L60; no `fact_pool.trap` in match_v1_sets). TRAPS rows were therefore covered on a **mocked** dev-only story, /match/lab-traps (DEV_ROUTES and __DEV__ only). It runs the real Results screen and row kit on the chapter's real pack.

## Verification (preview, tscheck-p98u-* guests; all their match_* rows deleted; QA clock set back to `off` after each use)
- tsc clean, ESLint clean (`src/match`, `app/match`), `match-test.mjs` ALL PASS.
- **Revise:** an L5 round left 3 sets unfinished, then `qa_clock +1d`. Setup showed "Revise · 3 sets due" and the Revise round was verified with the "Revise round" tag. Then `qa_clock off`. Before that, "Nothing to revise — nice!" was shown disabled.
- **Setup timing:** from page navigation to the revise label took 1.7–2.7 s, including the app boot. The due API itself is about 80 ms (98a).
- **Open card:**
  - NOT FINISHED row: opened `/chapter-stories/jee-phy-11-laws-of-motion?card=wc-phy11-lom-v3-059`, and back returned to results.
  - TRAPS (mocked): opened `?card=wc-phy11-lom-03`, and back returned to results.
  - One unfinished set showed "Card unavailable" (see gaps).
- **Star:** filled star, then tapping again removed it. `witcards.marks` had fav_cards ["wc-phy11-lom-v3-059"], and /cards/important showed "1 / 1 · Physics 1 saved" with that card.
- **Learned card during fast swipes:**
  - Run 1: 13 cards seen, 31 swipes over the card, 31 recognised, **0 dropped**.
  - Run 2 (solid card): 11 cards, 29 swipes, 29 recognised, 0 dropped.
  - Earlier failures fixed along the way:
    - The first build dropped 2 of 6 swipes over the card. Adding style-level pointer-events fixed it.
    - The first completion moved the board up 44 pt, because the LearnedStrip chip row grew to 100 pt. The strip is now a fixed 38 pt row.
    - A ScrollView `justifyContent` crash was fixed.
- **Nudge:** at L3 it appeared about 8 s after start (`match-nudge-up`), cleared on the swipe (moves 0→1), and did not show a second time. At L11 there was no nudge after 10.5 s.
- **Report:**
  - From the Hold view: queued, no sheet during the round, and the clock kept running (30 s → 26 s). The sheet on results sent "Thanks — we'll check this tile.".
  - From a results row: "Thanks — we'll check this tile.", then the duplicate got "You already reported this tile".
  - The counter showed "24 / 200".
- **Checks:**
  - p95-regression-core: PASS.
  - p97-solo-reward-line: PASS twice ("+40 XP" / "Too short"). One earlier run failed its `+N XP` match while another browser smoke was running in parallel.

## Backend / content gaps (not fixed)
1. Some sets' `source_card_ids` don't resolve through POST /cards, for example the "Action-reaction forces act on __" set in jee-phy-11-laws-of-motion. Its row shows "Card unavailable" and has no star.
2. No live traps can be reached on the preview for this chapter (Force trap: "No trap in this pack" at L35 and L60, and no seeded `fact_pool.trap`). TRAPS rows could not be smoke-tested on real rounds, only on the mocked story.

## Files
- **New:**
  - `src/match/state/learning.ts`
  - `src/match/ui/game/Learning.tsx`
  - `src/match/ui/game/rowKit.ts`
  - `src/match/ui/game/TrapsStory.tsx` (dev)
  - `src/match/ui/setup/ReviseEntry.tsx`
  - `app/match/lab-traps.tsx` (dev)
- **Changed:**
  - `src/match/state/api.ts`: `startRound2` revise, `post` exported, Started2.
  - `src/match/ui/game/useMatchGame.ts`: revise, `Result.traps` / `revise`.
  - `GameBoard.tsx`: HoldT with set and fact.
  - `Overlays.tsx`: LearnedList `actions`; fixed-height strip.
  - `Results.tsx`: row kit, Revise tag.
  - `PlayScreen.tsx`: revise param, row kit, report queue, nudge, learned card, dev seams `__matchSwipes` / `__matchNudge`.
  - `src/match/ui/setup/MatchSetup.tsx`: ReviseEntry.
- **Not changed:** `src/witcards/data.tsx` (MarksProvider) is only called, never edited.
- **Tools:** `phase98/tools/p98.mjs` (modes: learn / hold / unfin / revise / swipes / l11 / story), `phase98/tools/clean98.py`.

## Follow-up 98v: question-sourced sets (mq-…, no source_card_ids)
- These sets now show "Open chapter", which goes to `/chapter-stories/[id]` with `{id: chapter_id}` and no card param; back returns to results. This applies to LEARNED, NOT FINISHED and TRAPS rows and the Peek button.
- There is no star on those rows.
- On the Learned card, "From:" becomes the chapter title, or the line is left out.
- "Card unavailable" now appears only when card ids are present but don't resolve. Card-sourced sets are unchanged.
- **Files:**
  - `ui/game/rowKit.ts`: `chapterOnly`, `chapterRoute`, `rc.chapter`, open.
  - `ui/game/Learning.tsx`: RowActions "Open chapter"; LearnedCard `chapterOf`.
  - `ui/game/Overlays.tsx`: LearnedList `isChapter`; Peek `cardLabel`.
  - `ui/game/PlayScreen.tsx`
  - `ui/game/Results.tsx`
  - `ui/game/TrapsStory.tsx`
- **Preview** (tscheck-p98v guests, cleaned): an L5 round found a learned mq set ("Action-reaction forces act on __") and an unfinished one (mq-fab643dc…, "Static friction is a __ force."). Both showed "Open chapter" with no star and no "Card unavailable". Open chapter went to /chapter-stories/jee-phy-11-laws-of-motion, and back returned to results. The card-sourced row kept Open card and the star. Shots: `mq_row_open_chapter`, `mq_chapter_stories`.
- tsc and ESLint clean, `match-test.mjs` ALL PASS, p95-regression-core PASS.
