# Phase 137 journeys: Android crash fix (Fold7)

superseded: none.

- id: JRN-13701
  steps: On the Fold7, install the new release build and open Match, Wit Cards and Rapid Fire one after another. Tap through a full round in each.
  expected: No screen closes the app and no error screen shows.

- id: JRN-13702
  steps: While inside Rapid Fire, fold and unfold the phone 5 times.
  expected: The app stays on the same screen, the layout fits each screen size, and nothing crashes.

- id: JRN-13703
  steps: Use the app for 10 minutes across all tabs, then leave it in the background for 5 minutes and come back.
  expected: It resumes without a crash. A restart at most reloads to Home, with no error.

- id: JRN-13704
  steps: Force a test JS error on a screen (dev-only trigger).
  expected: The error screen shows Retry, Go to Home and a "Details" toggle with the error name, message, stack lines, app version and screen. Copy puts the details on the clipboard.

- id: JRN-13705
  steps: Force a fatal test error that closes the app (dev-only), then reopen it.
  expected: A one-time "The app closed last time" card shows the details with Copy. It does not show again on the next open.

- id: JRN-13706
  steps: Open the owner page after forcing test errors.
  expected: The "App crashes" list shows them newest first, grouped by message with counts, plus app version, device model and route. Non-owners get refused.

- id: JRN-13707
  steps: Send a crash report whose message contains a phone number, a 4-digit PIN-like value and a token.
  expected: The stored report has them masked. No user name or account id is stored. Sending more than the rate limit from one device gets refused, with no 500.

- id: JRN-13708
  steps: Open the web app (preview) on Home, Match, Wit Cards and Rapid Fire in light and dark mode.
  expected: It looks and behaves the same as before.

- id: JRN-13710
  steps: On the Android app, in Match, change the level many times in a row (up, down, quickly, including levels with few or no sets), and start a round after each change.
  expected: No crash and no error screen. Each level either starts a valid board or shows a clear "Coming soon / not enough sets" message. Owner (31 Dec): "Match feature me level badalne par sabse zyada crash ho raha."

- id: JRN-13709
  steps: On the Android app (Fold7, folded and unfolded), start a JEE Match round and drag each tile onto its anchor, including one wrong drop.
  expected: Each tile follows the finger smoothly. A right drop pairs and stays, a wrong drop returns the tile, and the round finishes with the correct score. Nothing freezes, and the same round still works on web.
