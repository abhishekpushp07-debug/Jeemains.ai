# Phase 138 evidence: Wit Cards chapter chooser + strip, Match "Select chapter"

## What "Wit Cards viewer" is in code
The owner's screenshot (Chemistry · Class 12 / The d- and f-Block Elements · 17/40, "Is chapter ka Rapid Fire", "Open card",
"Agla chapter") is the story-ring viewer `/stories/[id]` (src/stories/Viewer.tsx). A ring is one subject and class with 40
slides across its chapters (d-and-f block starts at slide 17, so the screenshot was its first card). Chapter-specific opens
(chapter page, Rapid Fire results, Open card) go to `/chapter-stories/[id]`, which already opens one chapter and is unchanged.

## Built
- One chooser: `src/kit/ChapterChooser.tsx`. It has subject sub-tabs (one horizontal row, 56 pt, chips 36 pt, flexShrink 0) and a
  virtualised SectionList with Class 11 / Class 12 sections. A chapter with nothing yet is greyed "Soon" and disabled. Wit Cards
  uses it single-pick; Match uses it `multi`. `ChooserSheet` puts it in an opaque panel over a dim backdrop, in 150 ms.
- Wit Cards (`src/stories/chooser.tsx`, `ChapterStrip.tsx`):
  - opened without a chapter, `/stories/[id]` shows the chooser first ("Chapter chuno"), on the ring's subject;
  - `?chapter=<id>` skips it;
  - rows show "n cards · read/n";
  - "Continue: <chapter> · pos/n" is the last slide in front (saved on the phone in `witcards.stories.last.v1`);
  - a pick opens the chapter's first unread slide (its first slide once all are read).
- Viewer:
  - "Chapter" | "Cards" tabs under the name; Chapter opens the sheet, and the slide timer holds while it is open;
  - a horizontal strip shows the current subject's playable chapters across Class 11 and 12; the current one is highlighted and centred;
  - changing the subject in the sheet updates the strip;
  - a pick or a strip tap puts that ring in front at once (no cube turn across the rings between) at that slide;
  - "Agla chapter" moves the highlight;
  - the header now counts within the chapter (`Electrochemistry · 1/4`, was ring-wide `17/40`) so it matches the bars, the chooser and Continue.
- Data comes only from the phone: the cached syllabus and the cached ring slides, loaded in the background. There is no new endpoint and no blocking call.
- Match:
  - tapping a subject card opens the chooser on that subject;
  - a red "Select chapter" button (`selectRed`, the same in light and dark, white on #D3263A 5.0:1) shows "N chapters chosen · names";
  - "Pick a chapter to play" opens the chooser;
  - the chooser has the subject tabs with per-tab counts, "N of 75 chapters", Select all / Clear for the active tab, the level badges, and "Done · N chapters chosen";
  - the inline list left the first screen, so the dock can't cover it. The dock has an opaque `surface` base under its glass, so nothing shows through;
  - Quick Match, Challenge a friend, Join with code, practice rival, Gang War, Cups, Boards, Recent rounds and levels are untouched.

## Checked (web production build, 360×780)
- JRN-13801/02: the chooser opens first with Chemistry selected → d-and-f block → "The d- and f-Block Elements · 1/3".
- JRN-13804/05: Chapter tab → sheet → Physics → Current Electricity → "Physics · Class 12 | Current Electricity · 1/3". The strip lists Physics.
- JRN-13806/07: a strip tap goes to Semiconductor Electronics · 1/2. A Class 11 chip gives Motion in a Plane, then Agla chapter gives Laws of Motion, with the highlight moving.
- JRN-13813/14: the subject card opens the chooser on Chemistry. Choosing chapters shows "1 chapter chosen · Units and Measurement" and the Play button becomes "Play 1 chapter".
- tsc 0 errors. The worklet check passes (491 files). The new code adds no new lint errors (StoryPage's React Compiler notes were already there).

## Tester iteration_136 and the fixes
- HIGH, fixed: opened straight into `/stories/[id]` (reload, deep link, cold start), the screen never loaded the read state, so every chapter showed 0/n and new reads weren't saved. The screen now calls `useStoriesRead()` (the same sync Home and Formula use).
- MEDIUM, fixed: at 700 wide the strip didn't centre the current chip. Web's onLayout misses a chip that only moved, so its stored x was stale. The x is now summed from the chip widths. Checked at 700: the chip centre is at 347/350 after a deep link and at 396 after Agla chapter. At 360 the last chip clamps to the end.
- Saved position: each chapter now reopens at the slide last in front in it (`witcards.stories.pos.v1`), else its first unread.
- Touch targets: the Chapter/Cards tabs are 36 tall plus padding and a 4 pt hitSlop, so 44. The strip chips stay 36 (the chip rule) with a 4 pt hitSlop. Select all / Clear already had a 6 pt hitSlop.
- Not changed, already like this before Phase 138: Open card / Agla chapter are as wide as their text; the Match dock is tall at 360 and "Boards" wraps.
- The tester added `backend/tests/test_phase138_telemetry.py` (fatal + route accepted; the owner list is 404 without the token).
