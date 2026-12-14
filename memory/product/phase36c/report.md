# Phase 36c — Beautification sweep (remaining plain spots)

Looks only. Words, labels, testIDs, flows, behaviour and APIs are unchanged. Water Glass tokens are reused; the only
token added is the sheet's dim (`water.scrim`). Home, the 36a/36a2 disc, cards and rings, Rapid Fire and Rank are not
touched. Nothing committed.

## REQ-835 Inventory (before shots: left two columns of every sheet in `shots/ba_*.jpg`)
| Family | Surface | Where | Before |
|---|---|---|---|
| Auth | Sign in, Create account, PIN boxes + wrong-PIN error, Forgot PIN (and Change PIN / New code / Recovery / Delete account, which share the same shell) | `app/entry.tsx`, `app/forgot-pin.tsx`, `src/account/ui.tsx`, `src/kit/PinBoxes.tsx` | inner wash, loose fields, flat error line, sapphire PIN focus |
| Exam chooser | JEE / NEET choice | `app/choose.tsx` | two identical plain glass cards |
| Mission | Tab placeholder | `app/(tabs)/mission.tsx`, `src/soon/SoonScreen.tsx` | plain glass card, medallion art |
| Sheets | Story streak sheet; Colleges Type / State / Exam sheet | `src/chapterstories/Flame.tsx`, `src/colleges/CollegesHome.tsx` | two different styles (deep water card; flat surface) |
| Toast | Wit Cards note (chapter "Soon", Battles notes, account notes) | `src/note/Note.tsx` | plain glass pill |
| Empty | Favourites (none saved), Colleges search with no result, Battles with no sprints | `app/favourites/[subject].tsx`, `CollegesHome.tsx`, `app/(tabs)/battles.tsx` | words only / medallion |
| Error | Subject offline, deck offline, Colleges load error + Retry, College page error + Retry | `SubjectScreen.tsx`, `app/cards/[id].tsx`, `CollegesHome.tsx`, `CollegePage.tsx` | bare text (+ chip) |
| Loading | Subject, chapter, deck, Battles, Colleges list, College page | `src/witcards/Page.tsx` (Loading), `battles.tsx`, Colleges | uniform bars, or a bare spinner (Colleges) |

Out of scope and unchanged: Rapid Fire / Rank sheets and popups (Crown, Daily, Store, the Rapid post-game prompt that
37b replaces) and the Rapid toast. Rank Boards / My Matches keep their own skeletons.

## What changed, pocket by pocket (after shots: right two columns of every sheet)
- **Auth**:
  - Pearl-aqua page (Royal Navy in navy) with the form on one water-glass panel and a luminous hairline rim.
  - Glass fields whose focused rim glows in the exam's water hue; the PIN boxes' focused box glows in the same hue.
  - The wrong-PIN message is in the shared glass error style.
  - Sheets: `ba_signin`, `ba_signup`, `ba_pinerror`, `ba_forgot`; NEET in `neet_after.jpg`.
- **Exam chooser**:
  - JEE is a pale teal water-glass card, NEET a baby-pink into light-teal one, both on the pearl-aqua page.
  - Navy gets the same tints as faint glows with white text. Sheet: `ba_chooser`.
- **Mission**: the Water Glass page and card, with a new vector illustration (target + orbit + glint). Same words, no
  new actions. Sheet: `ba_mission`.
- **Sheets**: one `GlassSheet` (`src/kit/WaterKit.tsx`).
  - A frosted panel in the water hue with a soft rim and a grabber.
  - Closes by swiping down on the grabber, by tapping outside, or by the sheet's own buttons.
  - Used by the streak sheet and the Colleges filter sheet. Sheets: `ba_streaksheet`, `ba_collegesheet`.
- **Toast**: the note is a water-glass pill whose mark is in the hue, on Wit Cards screens only; Rapid keeps its own.
  Sheet: `ba_toast`.
- **Empty states**: code-only SVG art (favourites star card, search lens, battles bolt) above the existing words.
  Sheets: `ba_favempty`, `ba_collegesempty`, `ba_battlesempty`.
- **Errors**: one `GlassError` panel with a soft info mark and the existing words; the existing Retry (same label,
  testID, action) is now a glass pill. Sheets: `ba_suberror`, `ba_collegeserror`.
- **Loaders**: `GlassSkeleton`, shaped like what's coming:
  - chapter rows (subject), a ring rail plus subtopic rows (chapter), a Wit Card (deck);
  - battle rows, college rows with thumbnails, a college hero plus lines.
  - The light sweep runs as CSS on web and on the UI thread on native, and is still under Reduce Motion and Smooth Mode.
  - Sheets: `ba_subload`, `ba_chapload`, `ba_collegesload`.
- **Spacing**: paddings and gaps are multiples of 4 (12/16/20/24).
- **Colleges title**: its line height went from 38 to 41, so the big title's glyphs are no longer clipped. This cut
  existed before 36c.

## Proof
- **Q-354 Contrast:** 0 failures across 988 texts on the swept surfaces (JEE + NEET, light + navy, 340 + 390).
  - The first pass found the existing Colleges Retry chip at 3.93:1; it is now the glass pill in deep ink.
  - The before shots had 3 failures (the deep streak sheet ×2, the Retry chip).
- **Q-355 Clipping:** 0 cut texts at 340×720 and 390×844 (JEE + NEET, light + navy). See `w340_after.jpg`.
- **Q-357 Bundle:** JS +11.2 KB for 36c (plan ≤ 15).
- **Q-358 Frames** (CPU 4×, 3 runs, base vs 36c): entry, chooser, favourites and Home all p95 17 ms with 0 frames > 50 ms.
  - Mission was p95 17 ms, with one frame > 50 ms in 1 of 5 runs. The base build does the same (1 of 5), so it is
    measurement noise and nothing was added.
- **Q-359 Flows** (browser e2e on the production build), all pass:
  - sign-up lands on Home;
  - a wrong PIN shows "Wrong mobile number or PIN";
  - Forgot PIN shows "Your new PIN is set." and sign-in with the new PIN reaches Home;
  - the exam switches NEET → JEE;
  - the streak sheet closes by tapping outside, by swiping and by OK;
  - the toast leaves by itself after 2.8 s;
  - the Colleges sheet closes on pick, by tapping outside and by swiping;
  - Colleges error → Retry loads the list.
- **Skeletons:** 20 sweep animations `running` with motion on, 0 under Reduce Motion.
- **Isolation:** Rank and Rapid Revision are 0 px different from the pre-36c build, light and navy. The Quiz hub differs
  only in its live countdown.
- **Q-360 (real Android):** left for the owner's device pass. The Android JS bundle builds.
- **Backend suite:** see below.
- **Backend suite:** 361 / 361 passed (run alone). Android JS bundle builds. Preview restarted; `/api/openapi.json` 200.
