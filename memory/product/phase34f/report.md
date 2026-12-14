# Phase 34f report: Chapter Stories (final model) · Phase 34g: Phoenix comes alive

## 34f: what was built
- **Story rail on the chapter page** (`src/chapterstories/Rail.tsx`), at the top above "Start Wit Cards".
  - One ring per **topic that has Wit Cards**. Topics without cards are left off the rail and stay "Soon" in the topic list below.
  - The ring's thumb is the topic's first card's diagram or formula, or else a water-glass monogram with the topic number. The short topic name sits below (up to 3 lines).
  - The ring is the exam's water gradient while unseen (JEE teal → peach, NEET pink → teal) and turns grey once all its cards are seen. It updates live.
  - The rail opens at the first ring with unseen cards.
  - "Start Wit Cards" opens the story at the first unseen card. A topic row opens that topic's story.
- **Story viewer** (`src/chapterstories/ChapterViewer.tsx`, route `/chapter-stories/[id]?sub=&card=`, a transparent modal like the Home stories). It reuses the 34b engine from `src/stories/Viewer.tsx`, now exported: `Face` (cube faces, with a new `fade` mode), `useSheetMotion` (entrance and pull-down), `SPRING` and `BACKDROP`.
  - **Background:** true black (`#000`) in both app themes, with a faint exam glow at the top edge only (JEE peach, NEET blush).
  - **Card face:** `WitCardView` in a new `bare` mode inside the story palette.
    - White title, body and formulas.
    - Section bands as calm dark-glass bands with their colour markers.
    - Diagrams on a soft pearl plate, drawn in the light palette.
    - The star on each card works as before.
  - **Top:** one thin segment per card of the topic (done or current = white, upcoming = faint). There is no filling animation and no timer. Below the segments: the topic name, the chapter name, and "Card i / n · Topic k / m". The pause/play button and X are always visible.
  - **Navigation:**
    - Tap right = next card, tap left = previous.
    - After the topic's last card, the next tap (or the 60 s) cube-turns to the next topic.
    - Swipe left/right = next/previous topic. Swipe down or X = close, back to the chapter page with the rail where it was.
    - A long card scrolls inside its face, with a soft fade and a "Scroll" hint.
  - **Timing:** each card moves on after 60 s, with nothing shown on screen. The pause button, a hold, or the Space key on the web pauses it. Scrolling a long card resets it to the full 60 s.
  - **Small joys:**
    - A "Topic done ✓ k / m" chip appears during the turn to the next topic (k = topics fully seen).
    - After the last topic comes the finish card on black: "Chapter complete · 10 / 10 seen", a soft pearl shimmer, a light confetti burst, "Is chapter ka Rapid Fire" (a Solo Sprint on this chapter) and "Agla chapter" (opens the next chapter's page).
  - **Seen:** a card counts as seen after 2 s, through the existing Wit Cards seen sync (account plus guest merge).
  - **Reduce Motion:** the faces cross-fade instead of turning on the cube; no confetti, no shimmer; pause and timing are unchanged.
- **Favourites** still use the deck view (`/cards/[id]`), unchanged.

## 34g: the Phoenix disc
All changes are in `src/objects/Phoenix.tsx`; only the disc changed.
- **Wings:** a real flap. Each beat is 1.7 s: a lift to about 22°, a downstroke past rest, then a settle, with a 1.2 pt body bob.
- **Rim:** a fire boundary (ember red → gold → rose, with a soft glow) that turns once every 6 s.
- **No per-frame JS:**
  - On native, Reanimated runs both animations on the UI thread.
  - On the web, they are CSS keyframe animations.
- **Pausing:** both pause when the app goes to the background or the bar is covered. The CSS play state was checked to switch running → paused → running on `visibilitychange`.
- **Reduce Motion / Smooth Mode:** the exact old still look (wings at rest, the plain rim light).

## Proof
- **Recordings** (`shots/flow_{JEE,NEET}_{light,dark}.gif`): rail → story → next card → cube turn to the next topic → "Topic done" → finish with confetti → back to the rail. There is also a contact sheet for each (`shots/sheet_*.jpg`). The Phoenix recordings are in `../phase34g/shots/phoenix_{light,dark}.gif` with strips beside them.
- **Timing check** (Playwright with a fake clock, production build):
  - The card is still in front at 58 s and moves on at 61 s.
  - Paused for 90 s, it stays put (the button then reads "Play"). After pressing play, it moves on at 61 s.
  - Scrolling at 50 s resets the clock: 15 s later the card hasn't moved, and it moves on 62 s after the scroll.
  - Holding for 70 s keeps it put; it moves on 61 s after release.
- **Speed** (production export, CPU 4×, 12 opens and 36 next taps):
  - Ring tap → first card: median **171 ms**, within the 250 ms limit. The first open of a session takes about 175 ms; reopening takes about 96 ms. The 150 ms plan target is not met on a first open.
  - Next card: median **50 ms**, within the 80 ms limit and at the 50 ms plan target.
- **Size:** the JS bundle is **+27.9 KB** against 34e (3,966,207 → 3,994,332 B).
  - The Phoenix accounts for +3.1 KB.
  - Chapter Stories accounts for about **+24.8 KB, over the +20 KB budget.** About 16.8 KB is the viewer module; the rest is the rail (3.4 KB), the route (3.1 KB), the data helpers, and the chapter page and theme additions.
  - Possible cuts: the scroll hint, the shimmer or the confetti. I haven't made them without approval.
- **Layout at 340 and 390:** 0 cut texts across 96 views (chapter page, every card of both chapters, and the finish card, for JEE and NEET in light and dark).
- **Contrast:** 0 fails across 1,196 text elements, including every story card on black.
- **Isolation** (production builds, Reduce Motion, 390 and 340, light and dark):
  - **0 px:** Rank, Colleges, Rapid Fire revision, Me, Battles and Mission.
  - **Home:** 0 px at 390 light and dark and 340 light. At 340 dark, one run showed 47 px of blur edge on the tiles; reruns gave 0 px twice.
  - **Rapid Fire lobby:** it differs only by its live countdown and glow, as in 34e.
  - **Home Stories viewer** (after the engine refactor): it differs only in the time-filled progress bar and 1 px of anti-aliasing.
  - **Home with motion on:** the only change to Home's code is the disc. Home's frame cost when scrolling at CPU 4×: 0 frames over 50 ms before and after (4 runs each, p95 17 ms).
- **TypeScript:** clean.
- **Lint:** 9 errors, all from the React Compiler rule on Reanimated `.value` writes. The shipped 34b `Viewer` and `StoryPage` show the same error type.
- **Backend:** no backend code changed. The full-suite result is below.
- **Not committed:** nothing is committed.
- **Backend suite** (run alone, no backend code changed): 354 of 355 passed. The failure was `test_phase15_public::test_quick_pairing_scope`: it got another queued player's match id, a timing collision in the shared quick-pairing queue. The whole file (7 tests) then passed 3 times in a row on its own.
