# Phase 34h report: Story Streak Flame · Water Glass for Battles and Me

## Pocket 1: Story streak
- **Rule:** a day counts once the student sees **5 new Wit Cards inside Chapter Stories**.
  - "New" means seen for the first time, under the 2-s rule.
  - Days run on **IST**.
  - It is separate from Rapid Fire's streak and is called "Story streak".
- **Backend** (`features/witcards/streak.py`, collection `witcard_streak`):
  - **Feed:** the existing seen sync. `POST /api/me/seen` now takes `story: true`. Only ids the account had not seen before count, so a re-sync or a repeated post counts nothing. The reply carries the streak, so there is no extra request per card.
  - **Read:** `GET /api/witcards/streak/me` returns current, best, today_count / today_done, goal 5, and the last 7 days.
  - **Missed day:** the run ends quietly (current 0) and best is kept.
- **Guests:** the day counts stay on the phone (`witcards.story_days`). On sign-up or sign-in they go into the existing merge (`story_days`, checked: real past dates only, no future days). The **longer current run wins** and the two are never added; best keeps the better of the two.
- **Flame pill** (`src/chapterstories/Flame.tsx`), first on every chapter story rail:
  - **Today done:** a warm ember → gold flame on a soft amber pill, showing "N din". It flickers very gently: UI thread on native, CSS on the web, paused in the background, still under Reduce Motion / Smooth Mode.
  - **Milestones** (3 / 7 / 15 / 30 / 50 / 100): a slightly richer static glow and a gold rim.
  - **Not yet:** a calm outlined flame, "N din", 5 tiny progress dots and "Aaj 5 cards = streak safe".
- **Streak sheet:** tapping the pill opens a water-glass sheet with the current run, best, today's count, the last 7 days as dots, and one line of encouragement.
- **Viewer chip:** when today's 5th new card is seen inside the story, a tiny "Streak N din" chip with a flame rises for 1.5 s (no rise under Reduce Motion). It never blocks reading.
- **No guilt, no notifications.**
- **Tests** (`tests/test_phase34h_streak.py`, 6 tests):
  - IST day edges: 23:59:59 and 00:00 IST, and New Year.
  - The 5-card threshold.
  - Run counting, the quiet reset and the kept best.
  - Merge: the longer run wins, never the sum.
  - Live API: 401 without a session, 4 → 5 cards, a card seen outside the stories not counting, an idempotent re-sync, and the guest merge (a future day ignored).

## Pocket 2: Water Glass for Battles and Me
- **What changed (surfaces only):**
  - Both screens now use the inside Water Glass page: pearl-aqua with the champagne-yellow hint.
  - The header is on a water sheet (JEE water-teal, NEET pink-teal, white text in navy).
    - Battles: the title.
    - Me: the back button and the title.
  - The cards are water glass in the exam's water hue.
  - Me's Look and Exam switches use the exam's water tint.
- **Unchanged:** layout, data and behaviour. Rapid Fire's JEELIVE screens are untouched.

## Proof
- **Shots** (`shots/`):
  - **Battles and Me side-by-sides:** `sbs_battles_*` and `sbs_me_*`, before | after for JEE and NEET in light and navy, at 390 and 340.
  - **Flame states:** `flame_states_light_390.png` and `flame_states_navy_340.png` (none, pending, done, milestone).
  - **Streak sheet:** `sheet_*` (pending and milestone).
  - **Viewer chip:** `viewer_streak_chip.png`.
- **Viewer chip, live** (production build): a guest starting at 4 / 5 today with a 2-day run.
  - The chip "Streak 3 din" appears 2.29 s after the story opens (the 2-s seen rule) and is gone 1.5 s later.
  - The pill then turns to `milestone` with "3 din".
- **Contrast:** 0 fails.
  - Battles and Me: 240 visible texts across 16 views.
  - Chapter page and story viewer: 604 texts across 4 runs.
  - The 40 hidden swipe-action labels under the Battles rows ("Repeat"…) are excluded as covered. They are the same before and after.
- **Layout at 340 and 390:** 0 cut texts on Battles, Me, the chapter page with the flame pill, and every story card.
- **Isolation** (production builds before and after, Reduce Motion, 390 and 340, light and dark):
  - Home, Rank, Colleges, Rapid Fire revision, the 34e subject and Favourites pages, the Home Stories viewer and Mission are all 0 px on a clean run.
  - Repeat runs showed occasional blur noise on the dark Home tiles and 1-level single pixels on the subject sheet. These change from run to run and are 0 on the next run.
  - The Home Stories viewer also shows its time-filled bar.
- **Speed** (production builds, CPU 4×, 6 alternating rounds × 7 warm visits each):

  | Screen | Before | After | Change |
  |---|---|---|---|
  | Battles | 74.2 ms | 72.9 ms | −1.7 % |
  | Me | 92.4 ms | 92.1 ms | −0.4 % |
  | Chapter page | 209.6 ms | 205.8 ms | −1.8 % |

  All are within +1 %. Round-to-round noise is about ±10 % on the chapter page.
  - **Earlier run:** before the streak sheet was made to mount only when opened, a first measurement read +1.5 % / +3.1 % / +5.3 %.
- **Size:** the bundle is **+11.1 KB** (3,994,332 → 4,005,713 B), within the +12 KB limit.
- **TypeScript:** clean. The new streak tests pass (6 / 6).
- **Not committed:** nothing is committed.
- **Backend suite** (run alone): **361 / 361 passed** (355 + the 6 new streak tests) in 11 min 16 s.
