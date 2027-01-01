# Phase 144 journeys

- id: JRN-14401
  steps: Open Daily share and Crown share; read the caption.
  expected: It ends with a real https link (the Play listing or production), never "the website".

- id: JRN-14402
  steps: Build release (the Android export without __DEV__); look for the crash-lab, perf-lab and owner-speed routes and the perf beacon.
  expected: The routes redirect away or aren't registered in release native, and the beacon code never runs in release native (shown by code gating + tests).

- id: JRN-14403
  steps: Signed in as test-1, open a leaderboard, tap "…" on another player, Report → Abusive name.
  expected: "Report bhej di". The report is stored and the owner API lists it. Reporting the same player again is refused politely.

- id: JRN-14404
  steps: Signed in as test-1, block player test-2, then view the leaderboard and friends; test-2 tries to challenge test-1 to a duel.
  expected: test-1 sees "Blocked player" instead of test-2's name, and test-2's challenge, friend request or gang invite to test-1 is refused.

- id: JRN-14405
  steps: Me → Blocked players → Unblock test-2.
  expected: test-2's name shows again and challenges work.

- id: JRN-14406
  steps: As a guest, tap "…" → Report.
  expected: Asked to sign in.

- id: JRN-14407
  steps: Set the display name to a blocklisted word.
  expected: Refused with a friendly message.
