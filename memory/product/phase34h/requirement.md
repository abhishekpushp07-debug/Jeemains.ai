# Phase 34h: Story Streak Flame · Water Glass for Battles and Me

Owner picked both (12 Dec 2026). Builds on 34e (Water Glass on study screens), 34f (Chapter Stories, seen sync) and 34c tokens (`src/tint/*`, `theme.ts` `water`).

## Pocket 1: Story Streak Flame
- **What counts:** a day counts when the student sees **at least 5 new Wit Cards in Chapter Stories** (cards seen for the first time; the existing 2-s seen rule). Day boundary is **IST midnight**. Server-side, from the existing Wit Cards seen sync (account; guest on device, merged once on sign-up: the merged streak takes the longer current run, never adds the two).
- **Separate from Rapid Fire's streak** (that one stays as it is); this one is called **"Story streak"**.
- **Where it shows:** a small, gentle flame pill at the start of every chapter story rail: a soft flame + "4 din". Today done = warm glowing flame (ember → gold); today not yet done = calm outlined flame and the hint "Aaj 5 cards = streak safe" (2 of 5 progress as tiny dots). Tapping the pill opens a small water-glass sheet: current streak, best streak, last 7 days as 7 small dots, and one line of encouragement. No guilt messages, no push notifications.
- **Moments:** when today's 5th new card is seen inside the viewer, a tiny flame chip rises for 1.5 s ("Streak 5 din 🔥") over the black viewer, without blocking reading. Milestones 3 / 7 / 15 / 30 / 50 / 100 give the flame a slightly richer glow (static change, no fireworks). A missed day resets to 0 quietly; best streak is kept.
- **Motion:** the lit flame flickers very gently (UI thread or CSS, paused in background); still under Reduce Motion / Smooth Mode.
- **API:** `GET /api/witcards/streak/me` → `{current, best, today_count, today_done, last7[]}`; updated from the seen sync (no extra request per card). Tests: IST day edges, 5-card threshold, reset after a missed day, guest merge, idempotent re-sync.

## Pocket 2: Water Glass for Battles and Me
- **Battles** (the Wit Cards Battles tab, not Rapid Fire's JEELIVE screens) and **Me** (profile card, Look, settings rows, account actions) adopt the 34e language: a water-glass header sheet (JEE water-teal, NEET pink-teal), a pearl-aqua page with the faint champagne-yellow hint, water-glass cards with luminous rims, the exam tint on the active chips and switches. Navy: same structure, white text, tints as glows and rims.
- Layout, data and behaviour unchanged; only surfaces and colours. The Me → Look picker stays System / Light / Dark.
- Untouched: Home, Rapid Fire (`src/jl/**`), Rank, Colleges, Stories viewers, study screens from 34e.

## Quality
- Q-350 Owner look: side-by-sides for Battles and Me (JEE + NEET, light + navy, 390 + 340); flame pill states (none / today pending / today done / milestone).
- Q-351 Contrast fails 0; nothing cut at 340. Q-352 Isolation: Home / Rapid Fire / Rank / Colleges 0 px; earlier tests pass. Q-353 Speed within +1 % on Battles, Me and chapter page; size ≤ +12 KB.
