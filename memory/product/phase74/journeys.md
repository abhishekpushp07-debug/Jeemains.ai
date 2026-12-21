# Phase 74 journeys: Supabase file storage, step 1

Mostly backend and owner-side. "Anonymous" means a request with no key or only the public anon role. Never print key values: grep with counts only.

- id: JRN-7401
  steps: List the Supabase buckets with the server key.
  expected: Exactly `witcards-media` (public), `research-cache` (private) and `backups` (private) exist for Wit Cards.

- id: JRN-7402
  steps: Without any key, open the public URL of a small test image uploaded to `witcards-media`, then delete that test image.
  expected: The image downloads (HTTP 200). After deletion the same URL returns not found.

- id: JRN-7403
  steps: Try to upload a 6 MB image and a .txt file to `witcards-media` with the server key.
  expected: Both uploads are refused, so the bucket accepts only images of 5 MB or less (interpreted).

- id: JRN-7404
  steps: Without any key, try to read 10 random objects in `research-cache` and 10 in `backups`.
  expected: All 20 reads are refused (not 200), with no content returned.

- id: JRN-7405
  steps: Without any key, try to upload a file to each of the three buckets.
  expected: All three uploads are refused.

- id: JRN-7406
  steps: After the migration, compare the number of `wc_harvest` `kind=fetch` docs with the number of verified `research-cache/fetch/` objects.
  expected: The counts are equal (about 113,230), and every doc records its object path and SHA-256.

- id: JRN-7407
  steps: Download 200 random saved pages from `research-cache` and hash them.
  expected: All 200 SHA-256 values match the values in MongoDB, and the decompressed text equals the local `value`.

- id: JRN-7408
  steps: Run the migration a second time.
  expected: Zero new uploads, all objects reported as already verified, and no duplicate objects.

- id: JRN-7409
  steps: Compare the files under `backend/data/colleges/research_cache` with `research-cache/colleges/`.
  expected: Same file count, every SHA-256 matches, and the local folder is still present and unchanged.

- id: JRN-7410
  steps: In the isolated test DB, blank a page's local `value`, then ask the pipeline's page lookup for that URL.
  expected: The page text comes back from `research-cache`, with no network re-fetch of the original site and $0 model spend.

- id: JRN-7411
  steps: In a test run, point `SUPABASE_URL` at an unreachable address and ask for a cached page that still has its local copy.
  expected: The local copy is returned, a warning is logged, and nothing crashes.

- id: JRN-7412
  steps: In a test run, ask for a page that is missing both locally and in Supabase.
  expected: The page is re-fetched the existing way, and the wc_spend ledger shows no new paid call.

- id: JRN-7413
  steps: Start the backend in a test run with `SUPABASE_URL` unset.
  expected: The app starts and serves normally, and the log shows "Supabase not configured" once.

- id: JRN-7414
  steps: Trigger the daily backup manually.
  expected: A folder `backups/preview/daily/<YYYY-MM-DD>/` holds one gzip file per collection plus a manifest with counts and SHA-256 values. Saved-page text is not in it, and the `kind=ai` paid replies are.

- id: JRN-7415
  steps: Run the restore drill on that backup.
  expected: Every collection's restored count equals the manifest, the scratch DB is dropped afterwards, and live collections are untouched.

- id: JRN-7416
  steps: In a test run, make the backup upload fail on every attempt.
  expected: Exactly 3 retries one hour apart (shortened in the test), then the lane alert reads "Backup failed".

- id: JRN-7417
  steps: In a test bucket prefix, seed 20 dated daily backups and run the retention step.
  expected: Only the newest 14 daily backups remain, plus the weekly ones within 8 weeks (estimate).

- id: JRN-7418
  steps: Check `backups/archive/` for the checkpoint archive.
  expected: `ckpt_archive_20261219.tar.gz` is present with a matching SHA-256, and the local file is still present.

- id: JRN-7419
  steps: Check /var/log after the phase starts.
  expected: `mongodb.out.log.1`–`.4` are gone, at most 2 rotated Mongo logs remain, and `df` shows at least 150 MB more free than before.

- id: JRN-7420
  steps: Count the key values (from env, count only) in backend and supervisor logs, the Expo web bundle, git-tracked files, /api responses and test reports.
  expected: 0 occurrences of either key.

- id: JRN-7421
  steps: As a student, open a Physics chapter's Stories, tap through 5 cards, open the Important deck, swipe right and left, star a card, and open a college page.
  expected: Everything works as before, card pictures load from the same addresses as before the phase, and the starred card stays starred.

- id: JRN-7422
  steps: Check `witcards-media` after the phase.
  expected: No student pictures in it; it holds at most the deleted test image from JRN-7402.

- id: JRN-7423
  steps: Check local copies after the migration.
  expected: Mongo `kind=fetch` docs still hold their `value`, and the local research_cache folder is still full. Nothing is deleted before the owner's OK.

- id: JRN-7425
  steps: After the read path is live, let the pipeline fetch 20 new pages, then check MongoDB and `research-cache`.
  expected: The 20 pages are in `research-cache` with matching SHA-256. Their MongoDB rows hold only the index fields, no full page text (interpreted).

- id: JRN-7426
  steps: In a test run, make the Supabase upload fail for one new page.
  expected: The page text is kept locally, the pipeline goes on, and a later retry uploads it, after which its local text is cleared.

- id: JRN-7424
  steps: Compare the wc_spend total before and after the phase.
  expected: The model spend delta is $0.
