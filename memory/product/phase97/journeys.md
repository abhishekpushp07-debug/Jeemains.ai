# Phase 97 journeys · sign-in, session, public

- id: JRN-478
  steps: A TEST student signs up, signs in with phone + PIN, and opens Home; the owner signs in; on preview at 390 / 1440.
  expected: Same screens, words and testids as before.
- id: JRN-479
  steps: Measure session-check DB ops and CPU per authenticated request (warm), before vs after.
  expected: After ≤ before. Warm DB ops 0, or the measured value is recorded.
- id: JRN-480
  steps: A student signs out everywhere; the owner deletes another TEST student; both keep calling with old sessions on 4 workers.
  expected: Rejected within 30 s on every worker.
- id: JRN-481
  steps: Wrong PIN for one phone, repeatedly.
  expected: Locked by the existing rule and words. Guesses per hour ≤ today.
- id: JRN-482
  steps: 300 TEST students sign in from one address within 5 minutes with correct PINs; a single address floods sign-in with random phones.
  expected: All 300 sign in. The flood gets calm 429s, and others are unaffected.
- id: JRN-483
  steps: Owner sign-in with a wrong password repeatedly; read the audit.
  expected: Rate-limited with calm copy. Every attempt is audited, with no password stored.
- id: JRN-484
  steps: Fetch the public catalogue, hubs, series days and guides; scan them.
  expected: A public cache header with a safe max-age (check in-pod). No personal fields.
- id: JRN-485
  steps: GET /api/health and /health; CORS from an evil origin; inspect the cookie flags.
  expected: Both 200 and cheap. The evil origin is refused. Cookies are Secure, HttpOnly, SameSite.
- id: JRN-486
  steps: Load at 5,000 session checks / s and 500 sign-ins / min (disposable DB, 4 workers); repeat with the shared cache down.
  expected: No 5xx. p95 ≤ before. Works with the cache down.
- id: JRN-487
  steps: Witcircle / app auth door compatibility; e1 run; the 6000000933 fixture after e1 and after 4 hours.
  expected: Byte-compatible. e1 passes. The fixture is still in progress.
- id: JRN-488
  steps: Read the security self-review; run guards, Phase 93–96 suites, speed and yarn build.
  expected: Every finding is fixed or recorded. Green except the inherited suites. Speed ≤ +5%. Spend 0.
