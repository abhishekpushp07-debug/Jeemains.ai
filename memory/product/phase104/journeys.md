# Phase 104 journeys: Formula, Dream target, ∞ Match and glass subject tabs

superseded: [JRN-9501, JRN-9502, JRN-9402]
- JRN-9501 (JEE Home shows three subject Match portals) is replaced by JRN-10408.
- JRN-9502 (tapping the Physics portal opens setup with Physics) is replaced by JRN-10410.
- JRN-9402 (two subjects' chapter lists visible at once) is replaced by JRN-10411 (one tab's chapters at a time, choices kept across tabs).

All journeys run with the **JEE Match portal ON in preview**, as in production, unless stated.

- id: JRN-10401
  steps: Open Home on JEE, then tap the Physics tile.
  expected:
    - The Physics Wit Cards screen shows a "Formula" heading and a row with two rings (Physics bubble art, "Class 11" and "Class 12") directly above the Important tab.
    - Important, the Class switch and the chapters work as before.

- id: JRN-10402
  steps: Tap "Class 11" in the Physics Formula row, read 2 slides, then close.
  expected:
    - The existing story viewer opens with the Physics Class 11 formula slides, and the formula images render (or fall back to text).
    - After closing, the ring shows as seen if it was finished, the same rule as before.

- id: JRN-10403
  steps: Repeat for Chemistry and Maths on JEE. On NEET, do it for Physics and Chemistry, then for Biology on both Botany and Zoology.
  expected: Each subject screen shows its own Class 11 and Class 12 rings, and each opens the right ring.

- id: JRN-10404
  steps: Open Home on JEE, then switch the exam to NEET and open Home.
  expected:
    - JEE row, left to right: ⭐ "Formula", "+ Dream College" (3D arrow-in-target art), ∞ "Match", then English and LR with "Soon". The Physics, Chemistry and Maths Match rings are not on Home.
    - NEET row: ⭐ "Formula", "+ Dream College" (target art), then the 8 NEET story rings exactly as before. There is no ∞ Match bubble.
    - The Formula and Match bubbles show crisp art (no white box, no stretch), in light and dark.

- id: JRN-10405
  steps: Tap the Home ⭐ Formula bubble on JEE, open two rings, and press Back. Repeat on NEET.
  expected:
    - A Formula screen opens, listing all 6 JEE rings grouped by subject (Physics, Chemistry, Maths, each Class 11 and Class 12) with seen state.
    - Each ring opens its story, and Back returns to Home.
    - On NEET it lists all 8 NEET rings (Physics, Chemistry, Botany, Zoology).

- id: JRN-10406
  steps: Open English and LR (Soon). Then open a subject while the story rings request fails (simulated error), and open the Formula screen while it fails.
  expected:
    - No Formula row appears for English or LR.
    - On a subject screen the Formula row is hidden and the chapters still work.
    - The Formula screen shows the glass error card with "Retry"; Retry loads the rings once the API is back.

- id: JRN-10407
  steps: Cold-open the Physics subject at 6× CPU / Fast 4G, 3 runs.
  expected: The open time is within 50 ms of before, and the chapters paint without waiting for the Formula row.

- id: JRN-10408
  steps: Open Home on JEE, watch the ∞ Match bubble for 10 seconds, then scroll Home. Then open another screen and come back.
  expected:
    - The infinity turns slowly and smoothly inside the glass circle; the sphere and the "MATCH" pill stay still.
    - Home scrolls at ≥ 55 FPS at 4× CPU with the spin running, with no long frame caused by it.
    - While another screen is open, the spin is paused; it resumes on return.
    - Any level/New badge on the bubble does not cover the "MATCH" pill.

- id: JRN-10409
  steps: Turn on reduced motion (or emulate the low-end tier), then open Home on JEE.
  expected: The ∞ Match bubble shows the still art with no motion, and everything else is unchanged.

- id: JRN-10410
  steps: Tap the ∞ Match bubble on JEE Home.
  expected:
    - Match setup opens within 2 s cold (6× CPU) with the subjects shown as large glass tabs: Physics (blue→teal), Chemistry (pink→orange), Maths (violet→lime).
    - The Physics tab is active and its chapters show grouped Class 11 / Class 12, ready to select.
    - Pick one chapter, tap Play: a round starts and ends with results, as before.

- id: JRN-10411
  steps: In Match setup, pick 2 Physics chapters, tap the Chemistry tab, pick 1 chapter, use "Select all" then "Clear" on Chemistry, pick 1 Chemistry chapter again, and go back to the Physics tab.
  expected:
    - Each tab press shows that subject's chapters in ≤ 200 ms (6× CPU).
    - The Physics tab shows "2" and the Chemistry tab shows "1"; the count line reads "3 of N chapters".
    - "Select all"/"Clear" change only the active tab's chapters.
    - The 2 Physics chapters are still checked; Play plays all 3 chosen chapters.

- id: JRN-10412
  steps: Open /match?subject=chemistry&chapter=jee-chem-11-redox-reactions, then /match?subject=maths.
  expected: The first opens on the Chemistry tab with that chapter checked; the second opens on the Maths tab. Coming-soon chapters show as before.

- id: JRN-10413
  steps: Start a Match round, reload the page mid-round, and return to Home.
  expected: The Home "Resume round" prompt still appears and restores the round, as before the ∞ bubble.

- id: JRN-10414
  steps: Block the Match API, then open Home on JEE with the portal cached on, and tap the ∞ bubble.
  expected: The bubble shows the calm grey resting look, a tap shows "Match is resting — try again soon", and Home doesn't crash.

- id: JRN-10415
  steps: On JEE and NEET Home, with no dream college chosen, look at the Dream bubble. Choose a dream college in Colleges and come back.
  expected: The empty Dream bubble shows the 3D arrow-in-target art; after choosing, it shows the college photo and "Mera Dream".

- id: JRN-10416
  steps: Call /api/match/v1/catalog on preview.
  expected: The portal reads JEE true, NEET false. Production's portal.json file is unchanged in the repo.

- id: JRN-10417
  steps: Use the Important deck, Rapid Fire solo, Rank, Colleges, stars and the NEET Stories rings on Home.
  expected: Everything works as before.
