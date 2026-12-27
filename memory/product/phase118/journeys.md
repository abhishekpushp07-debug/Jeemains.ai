# Phase 118 journeys: scale, reliability and PIN-reset safety

superseded: none.

- id: JRN-11801
  steps: Run the 1k, 5k and 10k load stages with the launch-day mix.
  expected: At 10k, p95 ≤ 300 ms and errors ≤ 0.1 %. There are no slow queries over 100 ms, and the report is in evidence.

- id: JRN-11802
  steps: Push past capacity.
  expected: Fast 503s with Retry-After. No hangs, and the server recovers when load drops.

- id: JRN-11803
  steps: Stop Mongo for 60 s while using the app, then start it again.
  expected: Home, Wit Cards and Colleges work from cache, Match shows resting, and other screens show error cards with Retry. Everything recovers on its own.

- id: JRN-11804
  steps: Run the production backup job, then restore it into a scratch DB.
  expected: The backup is in Object Storage with 7-day retention, the counts match, and the scratch DB is dropped.

- id: JRN-11805
  steps: As student A, sign in on device 1. On device 2, use Forgot PIN for A's number. Then open device 1 and try to delete the account from device 2.
  expected:
    - Device 1 is still signed in and shows the "Your PIN was changed…" notice, and A can set a new PIN there right away.
    - Deletion from device 2 is blocked for 7 days.
    - Rewards are on the 24 h hold.

- id: JRN-11806
  steps: Run the 2 h soak.
  expected: Flat memory and 0 errors.
