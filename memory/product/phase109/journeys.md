# Phase 109 journeys: launch scope freeze

superseded: none.

- id: JRN-10901
  steps: Crawl every reachable route on JEE and NEET with the API failing, then with empty data.
  expected: Every screen shows either the glass error card with Retry or an empty state. None is blank, and nothing spins past 8 s.

- id: JRN-10902
  steps: Go offline, open Home, Wit Cards Physics and Colleges, then come back online.
  expected: An offline banner shows and the cached screens work. Back online, the banner hides and the data refreshes.

- id: JRN-10903
  steps: Tap English, LR and (on NEET) Match.
  expected: Each shows "Soon" and a friendly note, with no broken screen.

- id: JRN-10904
  steps: Create a guest, set a PIN, play a round, then Me → Delete account → confirm with the PIN.
  expected: The account and its personal data are gone, the app is signed out, and logging in with the old PIN fails.

- id: JRN-10905
  steps: Open the privacy, terms and delete-account pages logged out (direct URLs) and from Me.
  expected: All three open without login and read correctly.

- id: JRN-10906
  steps: Open Me.
  expected: It shows the app version and the support contact.

- id: JRN-10907
  steps: On Android (or with a back-key emulation), press Back from a sheet, a subject screen, a Match round, and Home.
  expected: The sheet closes, then the screen goes back. A Match round asks before leaving. Home asks before exit, or exits per the platform pattern.

- id: JRN-10908
  steps: Set the largest font scale, then open Home, the subject screen, Colleges, Match setup, Rank and Me.
  expected: No text is clipped or overlapping.

- id: JRN-10909
  steps: Choose a long-named dream college, open Colleges search, the Top cards and Compare.
  expected: The Dream label fits, the placeholder is readable, the Top cards are balanced, and all tap targets are ≥ 44 px.

- id: JRN-10910
  steps: Check the object storage backup entry.
  expected: The latest backup is stored privately, and the runbook explains how to restore it into a scratch DB.

- id: JRN-10911
  steps: Pixel-compare Home, Physics, Match, Rank and Quiz against the baseline, and run the goldens.
  expected: Changes only where a requirement asks, and goldens 86/86.
