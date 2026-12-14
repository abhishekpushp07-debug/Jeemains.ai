# Phase 99 journeys · Witcircle readiness

- id: JRN-499
  steps: Read the app-door parity table; call a sample of the doors as a NEET TEST student on a disposable DB.
  expected: Every JeeLive app door is listed with a NeetLive status. The sampled doors return NEET shapes (4 subjects, 720, A–D).
- id: JRN-500
  steps: Pull with the sandbox key.
  expected: Only the TEST sandbox data comes back. No real paper.
- id: JRN-501
  steps: Add a second key; pull with both; retire the old one.
  expected: Both work during the overlap. After retirement, the old key gets 401 and the new one works.
- id: JRN-502
  steps: On a disposable DB with 100k result rows, pull with restarts mid-page and while new rows arrive.
  expected: No skipped or repeated record. The stand-in copy matches the source with 0 mismatches.
- id: JRN-503
  steps: The puller floods the feed.
  expected: 429 with Retry-After. On resume, no data is lost.
- id: JRN-504
  steps: Delete a TEST student who has results; pull the delta.
  expected: A tombstone for their pseudonym and nothing after it.
- id: JRN-505
  steps: The stand-in replies with extra fields, missing optional fields, then a missing required field; run 1,000 rank calls / min with faults.
  expected: Extras are ignored, optional fields defaulted, and the missing required field gives the calm "try again". 0 sign-outs, 0 5xx.
- id: JRN-506
  steps: The owner opens the Witcircle card on preview; a student calls it.
  expected: Feed health, lag and cursor are shown ("not connected" on preview), and no key value. The student gets 403.
- id: JRN-507
  steps: On preview, call every feed / relay door with no key; check that changed pings are Off.
  expected: 503 off / calm shells as before. No pings are sent.
- id: JRN-508
  steps: Privacy scan; read the handover v2 and connect-day checklist; JeeLive app doors on JeeLive; full journey; guards; speed; build.
  expected: 0 personal data. The docs are complete and plain. JeeLive is unchanged. Green except the inherited suites. Speed ≤ +5%.
