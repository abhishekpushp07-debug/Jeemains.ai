# Phase 106 journeys · owner sign-in follows the saved values

- id: JRN-580
  steps: On a disposable NeetLive DB with no owner, start the backend with ADMIN_EMAIL=A / ADMIN_PASSWORD=P1, then sign in at /owner-login with A + P1.
  expected: The owner is created and the sign-in works, exactly as today.
- id: JRN-581
  steps: Same DB, signed in as A. Restart with ADMIN_PASSWORD=P2 (same email), then try A + P1 and A + P2.
  expected: The old session has ended (≤ 20 s). A + P1 is refused with the usual wrong-login answer, and A + P2 works.
- id: JRN-582
  steps: Restart again with the same A + P2.
  expected: Nothing changes and no session is ended.
- id: JRN-583
  steps: Restart with ADMIN_EMAIL=B / ADMIN_PASSWORD=P3, then try A + P2 and B + P3.
  expected: A's sessions have ended and A + P2 is refused with the same wrong-login answer. B + P3 works. Account A and everything it created still exist. Students, papers and results are unchanged (counts + hashes).
- id: JRN-584
  steps: Restart with ADMIN_EMAIL=A / ADMIN_PASSWORD=P4.
  expected: A is turned back on with P4. B is turned off.
- id: JRN-585
  steps: Check the logs after all of the above.
  expected: No password, hash or full email appears.
- id: JRN-586
  steps: Run the same restart sequence with the JeeLive profile.
  expected: The behaviour is exactly as before this phase (seed only when missing).
- id: JRN-587
  steps: On the preview, sign in as preview-owner@neetlive.ai with its current password. Then run guards, e1_tests and smoke104.
  expected: The sign-in works and everything stays green.
