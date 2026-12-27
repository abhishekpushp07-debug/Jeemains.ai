# Phase 107 journeys: launch safety net

superseded: none.

- id: JRN-10701
  steps: Run the backup, then restore it into a scratch database and compare the per-collection counts.
  expected: Every collection count matches, the scratch DB is dropped afterwards, and the live preview DB is untouched.

- id: JRN-10702
  steps: Build the production web export, serve it, and open /perf-lab, /design-lab, /match-lab and /face-lab, plus the dev APIs.
  expected: Each returns 404 or redirects home. On the preview, /perf-lab still works.

- id: JRN-10703
  steps: Call the owner speed-read endpoint without a token, with a wrong token, and with the admin token.
  expected: 404, 404, then 200 with sessions grouped by device and surface, with S1–S8 and the Speed Score and no personal data.

- id: JRN-10704
  steps: Send a beacon from the production web origin (CORS) and from a native-like client, then 100 beacons quickly from one device.
  expected: The first two are accepted. The burst is rate-limited without errors on the client.

- id: JRN-10705
  steps: Call /api/health/deep on the preview.
  expected: 200 with DB ok, storage ok, the content release id, portal JEE true / NEET false, lanes off for production, the version, and no secrets.

- id: JRN-10706
  steps: Run the API smoke and the UI smoke scripts against the preview URL.
  expected: Both pass end to end, and each prints a short pass/fail table.

- id: JRN-10707
  steps: Throw a test error inside a screen (dev hook only), then open the admin error digest.
  expected: The crash is counted (screen and error name), with no personal data.

- id: JRN-10708
  steps: Use Home, Formula, Match, Colleges and RF as a student on the preview.
  expected: Everything looks and works exactly as before, and the goldens stay 86/86.
