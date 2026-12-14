# Phase 37b — Gentle sign-in invitations

## What it is
- **One sheet:** the shared 36c glass sheet titled "Apni progress safe karo".
  - One short line: "Sign in karo to tumhare cards, streak, Dream aur Rapid Fire sab safe rahenge, naye phone pe bhi."
  - Two buttons: "Sign in / Sign up" and "Abhi nahi".
  - It never blocks anything: swipe it down, tap outside or press "Abhi nahi". Signed-in players never see it (the
    host renders nothing).
- **Value moments** (`inviteMoment(kind)`):
  - a Rapid Fire game done: the solo session result once its celebrations finish, a duel result, the All India result;
  - the first Wit Card favourite;
  - a Dream college set;
  - a Story-streak milestone reached (the day turns safe on a 3/7/15/30/50/100 run);
  - a Rank result saved in Meri details;
  - a Colleges Compare made (a 2nd college added).
- **Never mid-anything:** screens that are running something call `useInviteBusy`. These are the Rapid Fire session
  until its result is free, duels, rooms and cup matches until finished, the Home Stories viewer and the Chapter Stories
  viewer. A moment raised meanwhile waits, then shows on the close / result screen. A cup match goes straight back to
  the cup (no invitation).
- **Sign in from the sheet:** opens the existing entry screen. Success comes back to the same screen with the 37a
  merge done. Cancel or failure comes back with nothing lost and counts as a soft close (not "Abhi nahi").
- **Motion:** with Reduce Motion or Smooth Mode the sheet appears without the slide or fade (GlassSheet:
  `animationType` none, no `SlideInDown`). There is no glow.

## The caps — one pure module (`src/account/invite/rule.ts`)
- `blocked(state, now, {signedIn, busy})` returns why not, or null.
- `opened`, `shown`, `closed` and `newer` produce the next state. There is no clock, storage or React inside, so the
  clock is injectable.
- Rules:
  - Days are IST calendar days.
  - At most 2 per day. The default is 1; a 2nd only after the 1st was closed softly, at least 4 h later.
  - Always at least 4 h apart, across midnight too.
  - Never in the first 2 minutes of the very first session.
  - "Abhi nahi" means nothing more that day.
  - After 3 "Abhi nahi" in a row it shows once every 3 IST days, until a soft close resets the run.
- **Counters:** kept on the device (`witcards.invite`, working offline) and mirrored to `PUT/GET /api/rf/invite`
  (`features/accounts/invite.py`). The mirror keeps only those fields; extra fields get 422. The copy that has seen
  more wins. It is carried through the 37a merge exactly once. No analytics or tracking.

## Removed: the old prompt
`src/account/SaveProgressPrompt.tsx`, `src/account/promptRule.ts` (with its test, the "skip 3 games" rule) and
`src/jl/rapid/GuestDoor.tsx` (`GuestNudge`, `StudentsOnly`) are deleted. Their uses in `app/rapid/session.tsx`,
`app/rapid/duel.tsx`, `MatchResult.tsx` and `DailyParts.tsx` now raise moments instead. A search of `app/` and `src/`
finds no other sign-in prompt. Me's own "Sign in" row stays: it is the door a player opens on purpose, not a prompt.

## Proof
- **Fake-clock tests** (`node --experimental-strip-types src/account/invite/rule.test.ts`): 10 passed. They cover:
  - the first-session 2 minutes, signed-in, and busy;
  - "Abhi nahi" ends the IST day;
  - a soft-close 2nd after 4 h, and never a 3rd;
  - a 2nd blocked after an open / "Abhi nahi" 1st;
  - the 4 h gap across midnight;
  - a **12-day run**: 3 × "Abhi nahi" → day 5 → day 8, then a soft close brings back up to 2 a day;
  - offline persistence, the mirror's newer-wins and merge-once, and the IST boundary.
- **Backend** `tests/test_phase37b.py`, run twice, 3/3 both times: newer copy wins, private per player, extra fields
  422, merge into the account exactly once, and a signed-in player can read its mirror.
- **Preview e2e** (fake clock at 10:00 IST):
  - after "Abhi nahi", +5 h the same day shows no sheet;
  - the next day it shows;
  - "Sign in / Sign up" opens `/entry`, and back returns to Home with the sheet closed and counted soft;
  - a newly signed-up player gets no sheet on a moment.
- **Contrast:** 0 failures over 32 sheet texts (JEE / NEET, light / navy, 390 / 340). 0 clipped texts.
- **Shots:** `shots/invite_light_390.png`, `invite_navy_390.png`, `invite_light_340.png`, `invite_navy_340.png`, and
  all four together in `shots/invite_sheet_all.jpg`.
- **Test controls** (preview only, off in production builds): documented in `/app/memory/test_credentials.md`.
- Nothing committed.
- **Full backend suite:** 375 / 375 passed, run alone. `/api/openapi.json` 200. Preview restarted.
