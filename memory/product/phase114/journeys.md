# Phase 114 journeys · Supabase first, Emergent safety net

- id: JRN-647
  steps: On the preview (Test bucket), the owner uploads a TEST-only file, opens it, then deletes the TEST content.
  expected: Its reference is `sb://<Test bucket>/…`. It opens. After the delete it is gone from Supabase. The Storage pill says "Storage: Supabase" with the bucket and counts.
- id: JRN-648
  steps: Open a file that was saved before this phase (Emergent reference) on the preview.
  expected: It opens exactly as before.
- id: JRN-649
  steps: In an isolated run, make the stand-in Supabase go down, answer 500, hang, then reject the key. Upload a file each time.
  expected: Every upload succeeds into Emergent under STORAGE_ROOT and opens. The user sees no error or wait. The Storage card counts the fallback.
- id: JRN-650
  steps: Start the real backend with SUPABASE_URL missing, then with no key, then with no bucket, then with a JeeLive bucket name.
  expected: It starts every time on Emergent storage. The Storage card names the missing or wrong setting. Nothing is written to a JeeLive bucket.
- id: JRN-651
  steps: Start with only SUPABASE_SECRET_KEY set, then with only SUPABASE_SERVICE_ROLE_KEY set, against a bucket that does not exist.
  expected: Both use Supabase. The bucket is created as private.
- id: JRN-652
  steps: Scan the built frontend, API responses (including the owner's Storage card) and logs for the key value.
  expected: 0 hits.
- id: JRN-653
  steps: Run the JeeLive-profile storage suites and the full regression (guards, e1_tests, smoke104, site_flags_real, build).
  expected: All green. JeeLive unchanged.
