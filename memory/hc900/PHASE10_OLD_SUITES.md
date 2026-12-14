# Plan12 Phase 10: honest regression of the old failing suites (5 Dec 2026)

## The 9 suites with the "20 old lines"
All pass now. Each line was read against today's code.

| Suite | Old fails | Cause | Now |
|---|---|---|---|
| media_cdn_iso198 | 1 (2/3: the paper never built, so the rest never ran) | Fixture MCQs had 2 options; today an MCQ needs 4, so it was held. After submit the review pictures are open for the picture pilot (`PICTURE_PILOT_PHONES` default `*` = everyone). | 33/33 |
| media_warm_iso217 | 1 | Same review-pictures rule (it calls media_cdn) | 36/36 |
| get_ready_iso188 | 1 (+1 hidden behind it) | 4-option fixture, review pictures rule | 47/47 |
| get_ready_iso189 | 1 | Already passing today | 15/15 |
| publish_fail_iso211 | 1 | A single failed crop is now retried, so the test failed once and then stayed failing | 5/5 |
| master_jee_series_iso181 | 7 | The series runs 9 Dec 2026 – 27 Jan 2027 (50 days); the test used 1 / 5 Dec | 17/17 |
| book_publishing_iso170 | 1 | Already passing today | 105/105 |
| book_publishing_rules_iso170 | 4 | Already passing today | 41/41 |
| book_scale_iso171 | 3 | An upload names its exam and type, which needs `structure.seed()`; the upload screen moved to `components/master/uploadBook.js` | 6/6 |

### REAL BUG found and fixed (backend/tejas/book_publish.py)
- What went wrong: when one picture save failed for good, the `finally` removed the "x / y pictures saved" record, but the
  other saves were still running and wrote it back. Master kept showing "publishing 1/21" after a failed publish.
- Fix: the other saves end first, then the record is removed. On success nothing changes.
- Checks: publish_fail_iso211 5/5, publish_progress_iso217 5/5, book_publishing 105/105, rules 41/41.

## iteration 135–137 pytest group (101 tests: 63 pass, 38 fail): rules moved on, no data bug found. NOT rewritten
- Login / phone limiter "first upsert duplicate key":
  - The phone case now answers 422 (the payload changed).
  - In the login race where another request wrote first, today's code answers 503 + Retry-After instead of trying once more.
    The client retries, so this is an edge case, not data loss.
  - Login is never touched in this plan. P2 finding for the owner.
- Status header contract: more fields today (additive).
- Assets: the picture pilot (everyone) uses the new renderer, and the test patches the old `tejas_core.crop_png`, so its fake
  PDF bytes reach the real renderer and give 500. Not a bug for real files.
- Series history / satellite "embargoed":
  - Today's rule (attempts.py): a live exam shows the score at once; answers, solutions and ranks wait.
  - The tests still expect the score hidden too.
  - Checked: history shows only the summary, no answers.
- iteration 137 window matrix (18) and exam navigation: the fixture exam is not "shown", so 404 "This exam is not available".
- Drain quantum: the job lane claims 18, the test expects 16.
- Decision: these cover the same doors as today's isolated suites (attempt_iso264, choice, series, account walks), all passing.
  Rewriting 38 checks is its own pocket; listed in ROADMAP.

## test_ai_pause.py: RETIRED (test file only)
- It reads and writes the REAL preview database and calls the preview URL, which breaks memory/test_credentials.md.
- Its baseline guard stopped it before any test ran (16 errors in 2.85 s). Checked read-only: 0 TEST_PAUSE records in the
  preview DB.
- It now skips at module level with the reason.

Runners: `tests/runners/p10_old.sh` (first run, logs `/root/p2/p10_*.log`), `tests/runners/p10_again.sh` (after the fixes, logs
`/root/p2/p10b_*.log`).
