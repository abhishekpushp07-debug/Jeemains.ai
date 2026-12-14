# Phase 93 journeys · paper delivery at scale

- id: JRN-436
  steps: Two TEST students start the same TEST mock; compare their pack bodies and personal responses.
  expected: The pack bodies are byte-identical, with the same ETag. The personal responses differ and carry only the attempt id, window and own answers.
- id: JRN-437
  steps: Scan every pack built for the TEST papers (before release) and every shared-cache entry.
  expected: No key, solution, correct flag, owner-only field, phone, name or session.
- id: JRN-438
  steps: The owner edits one question's option on a TEST paper; a new student starts; an in-progress student reloads.
  expected: The new start gets the new revision. Behaviour for the in-progress student follows the existing rules unchanged, as documented.
- id: JRN-439
  steps: Re-fetch the pack and a picture with If-None-Match.
  expected: 304 with no body.
- id: JRN-440
  steps: On a disposable DB, set MEDIA_CDN_URL to a fake CDN host, start a paper, then make the fake CDN fail.
  expected: The picture URLs use the CDN host with the content hash. When it fails, the player loads the pictures from the API and every question shows. When unset, the URLs are on the API as before.
- id: JRN-441
  steps: Send 1,000 starts in 50 s on a cold pack (4 workers, disposable DB) with the profiler on.
  expected: The pack is built once (single-flight). DB reads per start ≤ 2 when warm. p95 start ≤ before. 0 lost starts, 0 5xx.
- id: JRN-442
  steps: Make the shared cache unavailable and run starts.
  expected: All starts succeed from MongoDB.
- id: JRN-443
  steps: One student sends 15 starts in a minute while others start normally.
  expected: The extras get 429 with calm copy. The other students are unaffected.
- id: JRN-444
  steps: A TEST series day is about to open.
  expected: Its packs are warm before the open time (shown by the cache state or log).
- id: JRN-445
  steps: Full student journey at 390 / 340 dark / 1440 (Phase 92 journey) and the answer-save / submit suites; the Witcircle feed suite; guards; speed; yarn build.
  expected: Same screens, words, testids and grading. Feed 42/42 and inbound 31/31. Green except the inherited suites. Speed ≤ +5%. Spend 0.
