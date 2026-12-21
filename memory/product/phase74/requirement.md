# Phase 74: Supabase file storage, step 1 (research cache + daily backups)

Version: phase-74. Delivers F-51. Product context: [overview](../overview.md) (Integrations → Supabase row).

## Goal
Move the bulky, re-readable files off the nearly full /app disk into the owner's Supabase Pro project, and start a verified daily backup, **without changing anything a student sees** and **without deleting any local copy** yet.

## Owner decisions (20 Dec 2026)
- Supabase is the primary **file** storage. The database stays MongoDB.
- Buckets: public `witcards-media`, private `research-cache`, private `backups`.
- Student pictures move later (Phase 74b), only after this phase is proven.
- Order: copy → verify → read from Supabase with the local copy as fallback → local copies deleted **only after 7 days of clean running plus the owner's OK**.
- Keys: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`. These are backend env from Secrets only. Test and Live are filled, and Secrets shows mode "shared".

## Facts measured 20 Dec (for sizing)
- /app disk is 9.8 GB with 812 MB free. MongoDB (/data/db), /root and /var/log share the disk.
- `wc_harvest`: `kind=fetch` holds 113,230 docs (≈ 4.6 GB raw `value` text) and `kind=ai` holds 47,744 docs (≈ 77 MB, paid replies). The collection is ≈ 1.6 GB on disk.
- `backend/data/colleges/research_cache` is 679 MB.
- /var/log has 4 rotated `mongodb.out.log.N` files, about 51 MB each.

## Functional requirements
Buckets
- REQ-7401 [always] The system shall have a bucket `witcards-media` with public read set to on.
- REQ-7402 [always] The system shall have a bucket `research-cache` with public read set to off.
- REQ-7403 [always] The system shall have a bucket `backups` with public read set to off.
- REQ-7404 [always] The system shall limit `witcards-media` uploads to image types (webp, png, jpeg, svg) of at most 5 MB each (interpreted).
- REQ-7405 [unwanted] If a request without the service-role key tries to read an object in `research-cache`, then the system shall refuse it.
- REQ-7406 [unwanted] If a request without the service-role key tries to read an object in `backups`, then the system shall refuse it.
- REQ-7407 [unwanted] If a request without the service-role key tries to write to any bucket, then the system shall refuse it.
- REQ-7408 [always] The system shall keep `witcards-media` free of student pictures in this phase.

Research cache
- REQ-7409 [event] When the migration runs, the system shall copy every `wc_harvest` `kind=fetch` page to `research-cache` as a gzip object.
- REQ-7410 [always] The system shall record, for each copied page, its object path and SHA-256 in MongoDB.
- REQ-7411 [event] When a copy is uploaded, the system shall verify its SHA-256 against the source.
- REQ-7412 [unwanted] If a copy's SHA-256 does not match, then the system shall re-upload that object.
- REQ-7413 [event] When the migration runs again, the system shall skip objects that are already verified (idempotent, resumable).
- REQ-7414 [event] When the migration runs, the system shall copy every file under `backend/data/colleges/research_cache` to `research-cache` under `colleges/`, verified by SHA-256.
- REQ-7415 [event] When the pipeline looks up a saved page, the system shall read it from `research-cache` first.
- REQ-7416 [unwanted] If `research-cache` is unreachable, then the system shall use the local copy.
- REQ-7417 [unwanted] If both the Supabase copy and the local copy are missing, then the system shall re-fetch the page the existing way, with no paid model call.
- REQ-7418 [unwanted] If Supabase errors during a lane, then the system shall log a warning without crashing the lane.
- REQ-7419 [always] The system shall keep the paid-reply cache (`kind=ai`) in MongoDB (interpreted: small and hot; it is backed up daily).
- REQ-7420 [always] The system shall leave every local copy in place (Mongo `value` fields and research_cache files) until the owner approves deletion.

- REQ-7438 [event] When the pipeline saves a new page after the read path is proven, the system shall store its text only in `research-cache`, keeping just the index row (url, object path, SHA-256, licence/author spans) in MongoDB (interpreted: stops disk growth).
- REQ-7439 [unwanted] If uploading a new page to `research-cache` fails, then the system shall keep that page's text locally and retry the upload later.
- REQ-7440 [event] When the owner approves deleting local copies, the system shall run MongoDB `compact` on `wc_harvest`, with content lanes paused, so the freed space returns to the disk (interpreted: MongoDB does not give deleted space back on its own).

Daily backups
- REQ-7421 [event] When the daily backup time (03:00 IST) arrives, the system shall export every MongoDB collection except the saved-page text to `backups` as gzip files in its own dated folder (interpreted).
- REQ-7422 [always] The system shall write backups under an environment prefix (`preview/` or `production/`), so one environment never overwrites the other.
- REQ-7423 [event] When a backup finishes, the system shall write a manifest with each collection's document count and the SHA-256 of each file.
- REQ-7424 [unwanted] If a backup fails, then the system shall retry up to 3 times one hour apart.
- REQ-7425 [unwanted] If all 3 retries fail, then the system shall raise the existing lane alert with the text "Backup failed".
- REQ-7426 [always] The system shall keep the latest 14 daily backups plus 8 weekly ones and remove older backups (estimate).
- REQ-7427 [event] When a restore drill is run, the system shall restore a backup into a scratch database, compare counts with the manifest, then drop the scratch database.
- REQ-7428 [event] When the backup or migration starts, the system shall also copy `phase62/ckpt_archive_20261219.tar.gz` and the completed lane checkpoints to `backups/archive/`, verified by SHA-256.
- REQ-7429 [always] The system shall run the backup through the app's own export code (no `mongodump` dependency), so it also works on the deployed server (interpreted).

Disk and logs
- REQ-7430 [event] When this phase starts, the system shall delete the rotated `/var/log/mongodb.out.log.1`–`.4` files.
- REQ-7431 [always] The system shall keep rotated Mongo logs to at most 2 files of at most 50 MB each.
- REQ-7432 [always] The system shall keep the 400 MB pause and 800 MB resume disk guard.

Secrets and safety
- REQ-7433 [always] The system shall read `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` only from backend environment variables.
- REQ-7434 [unwanted] If a key is missing, then the system shall skip Supabase work with the log line "Supabase not configured", leaving the app running.
- REQ-7435 [always] The system shall keep both key values out of logs, API responses, the Expo bundle, git-tracked files and test reports.
- REQ-7436 [always] The system shall leave every student-facing behaviour unchanged (pictures, Chapter Stories, Important deck, Rapid Fire, Rank, Colleges, stars, saved state, Liquid Glass UI).
- REQ-7437 [always] The system shall run uploads at a bounded concurrency (at most 8) while the content lanes keep running (interpreted).

## Quality requirements
```
Q-7401 Tag: Data.Integrity (it lost my stuff)
       Scale: % of migrated objects whose Supabase SHA-256 equals the source
       Meter: full manifest comparison script, 1 run over all objects
       Must: 100%
       Plan: 100%
Q-7402 Tag: Data.Recoverability
       Scale: % of collections whose restored count equals the manifest count
       Meter: restore drill into a scratch DB, 1 run
       Must: 100%
       Plan: 100%
Q-7403 Tag: Security.Secrets (someone else saw my stuff)
       Scale: occurrences of either key value in logs, bundle, git-tracked files, API responses, reports
       Meter: grep -c with the value from env (count only, never printed), 1 run each
       Must: 0
       Plan: 0
Q-7404 Tag: Security.Buckets
       Scale: private objects readable without the service-role key
       Meter: anonymous GET of 20 random private objects
       Must: 0
       Plan: 0
Q-7405 Tag: Performance.CacheRead (it's slow, pipeline only)
       Scale: p95 ms to read one saved page from research-cache
       Meter: 200 random reads, timed
       Must: 1500 (estimate)
       Plan: 600 (estimate)
Q-7406 Tag: Reliability.NoStudentImpact (it's broken)
       Scale: failing regression journeys from phases 63, 66, 71 and 73a
       Meter: e2e_tester regression subset
       Must: 0
       Plan: 0
Q-7407 Tag: Cost.Spend
       Scale: model dollars spent by this phase
       Meter: wc_spend ledger delta
       Must: 0
       Plan: 0
Q-7408 Tag: Disk.Relief
       Scale: MB of free /app disk gained right now (logs only; the big gain waits for the owner's deletion OK)
       Meter: df before/after
       Must: 150
       Plan: 200
```
