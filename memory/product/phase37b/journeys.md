# Phase 37b — Journeys

All of these use a guest unless stated. A fake clock (IST) is allowed in tests.

superseded: any earlier journey that asserted the old after-game prompt or "Not now skips 3 games" (Phase 16/18-era SaveProgressPrompt / GuestNudge journeys) is retired by JRN-494.

- id: JRN-480
  steps: Fresh install. Play a Rapid Fire sprint that finishes within 2 minutes of first opening the app.
  expected: No invitation appears.

- id: JRN-481
  steps: Same guest, more than 2 minutes in. Finish another sprint.
  expected: The result screen shows, then the glass sheet "Apni progress safe karo" with "Sign in / Sign up" and "Abhi nahi".

- id: JRN-482
  steps: Finish 3 more sprints, set a Dream and make a Compare on the same day.
  expected: No further invitation that day (default 1/day).

- id: JRN-483
  steps: Day 2. The sheet shows after a value moment; the guest swipes it away (not "Abhi nahi"). 4+ hours later, another value moment happens.
  expected: A second invitation may show. A third never shows that day.

- id: JRN-484
  steps: Day 3. An invitation shows; within 4 hours another value moment happens.
  expected: No invitation within 4 hours of the last one.

- id: JRN-485
  steps: Day 4. Tap "Abhi nahi", then do more value moments that day.
  expected: Nothing more that day.

- id: JRN-486
  steps: Tap "Abhi nahi" on 3 invitations in a row (on different days), then keep doing value moments daily.
  expected: From then on, at most 1 invitation every 3 days.

- id: JRN-487
  steps: Start a sprint, a duel, a Home Story and a Chapter Story; trigger value moments while they run (e.g. Story-streak milestone mid-story).
  expected: The sheet never appears mid-game or mid-story; at most it appears on the result / close.

- id: JRN-488
  steps: Each value moment in turn, on separate eligible days: first favourite, Dream set, Story-streak milestone, Rank result saved to Meri details, Colleges Compare made, Rapid Fire game completed.
  expected: Each one can trigger the invitation.

- id: JRN-489
  steps: From the invitation tap "Sign in / Sign up", create an account.
  expected: The guest returns to the same screen, signed in. All guest progress is there once (coins not doubled). No invitation ever appears again.

- id: JRN-490
  steps: From the invitation tap "Sign in / Sign up", then go back / cancel.
  expected: The guest is back where they were with nothing lost. No error.

- id: JRN-491
  steps: Turn the network off, do value moments across a simulated day boundary, then turn it on.
  expected: The cap works offline. The counters reach the server when back online.

- id: JRN-492
  steps: As a signed-in account, do every value moment.
  expected: No invitation ever.

- id: JRN-493
  steps: View the sheet at 340x720 and 390x844, JEE/NEET, light/navy, with Reduce Motion on and off.
  expected: Glass sheet, 0 cut text, 0 contrast failures. No animation under Reduce Motion.

- id: JRN-494
  steps: As a guest, finish 5 sprints in a row on an eligible day; also search the app for the old prompt.
  expected: The old after-game prompt / "skip 3 games" never shows. Only the new invitation (at most once) appears.
