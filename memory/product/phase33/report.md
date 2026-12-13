# Phase 33 report: JEELIVE Sync (backend only, command line)

## What was built
- **Read-only sync, run on demand from the command line.** There is no route, the app never calls GitHub, and nothing changed outside `features/sync/`, `data/sync/` and tests.
  ```
  cd /app/backend
  python -m features.sync.jeelive --dry-run [--source github | zip PATH | dir PATH] [--deep]
  python -m features.sync.jeelive --apply   [--source …]
  ```
- **`features/sync/sources.py`: three read-only sources behind the same three calls** (commit/label, listing → git blob SHAs, read a file).
  - **`github`** (REQ-830), built and unit-tested against a fake GitHub:
    - Requests go to `api.github.com` over HTTPS and are GET only. The only POST is the Emergent access-token call.
    - Headers: `Accept: application/vnd.github+json`, `X-GitHub-Api-Version: 2022-11-28` and a User-Agent. Downloads use the git blobs API with the raw accept header, so the 1 MB limit doesn't apply.
    - It waits on rate limits, retries 5xx, and gets a fresh token once on a 401.
    - At most 1 request per 100 ms.
    - The token is kept in memory only, never logged or written.
    - Listings are per prefix: branch → `git/trees/<commit>:<prefix>?recursive=1`. A truncated listing stops the run rather than guessing.
    - Files are cached by SHA in `data/sync/cache/` (git-ignored), so an interrupted run resumes without downloading again.
  - **`dir PATH` / `zip PATH`** (your decision): the three folders may sit at any depth; the shallowest root is detected.
- **`features/sync/jeelive.py`: one diff, report and apply path for every source.**
  - A file is read only when its blob SHA differs from `data/sync/state.json` (the last applied listing). `--deep`, or having no state yet, reads every card file and compares every card with our database field by field.
  - Classifies each card as new / changed (with the list of changed fields) / unchanged / removed, per exam → subject → chapter.
  - Rank files are compared by blob SHA against `data/rank`.
  - Unknown exam, subject or chapter, a card without an id, and bad JSON are all **flagged, never guessed**.
  - The report is saved as `data/sync/reports/<UTC>-dry-run|apply.md` plus `.json`.
- **Apply follows the Phase 2 rules** and reuses `content_build.copy_content`'s `link` / `neet_twin` / `question_key` / `BRAND`:
  - Ids are kept, and the old brand becomes "Wit Cards" in card text (recorded in `wc.brand_fixed`).
  - Chapters map through RF_LINK onto our syllabus backbone. JEE Physics and Chemistry are shared with NEET as in Phase 2.
  - A new card asking the same question as a stored one is kept but not served.
  - **Out of play** (`wc.served:false`, with `wc.held`): an unmapped chapter, or a held / pending / rejected review status.
  - Changed cards update in place, with the old fields pushed to `wc.history`.
  - Removed cards get `wc.served:false` and `wc.removed`, and **are never deleted**. Only `content_cards` is ever written, so player data is never touched.
  - Rank files are staged into `data/rank/` only on a new checksum, with the old copy kept in `data/rank/_previous/<file>.<oldsha>`. A new exam's file is staged, not wired. `data/bundle/files.json` is updated.
  - On any card write, `content_cards.jsonl.gz` and its manifest entry (count + sha256) are refreshed.
  - One line is added to `data/sync/history.jsonl`, with the served counts.
- `GITHUB_CONNECTION_ID` is now in `backend/.env`.

## Today's real run: the frozen 10 Dec snapshot (`--source dir`) against our database
| Run | Files read | Requests | Result |
|---|---|---|---|
| dry-run `--deep` | 226 of 226 card files, every card compared field by field | 3 listings + 226 reads | **0 new · 0 changed · 23761 unchanged · 0 removed · 0 flagged**, Rank 9/9 unchanged |
| apply | same | same | no card writes, bundle untouched (md5 of manifest, cards file and files.json identical), `state.json` written, history line |
| dry-run, second time | **0** | **3 listings only** | "Nothing new" (Q-303 ✓) |

**No drift.** The 2862 second-bank copies (NEET Biology in both banks) are skipped as in Phase 2: first seen wins.

| Exam | Subject | Chapters | New | Changed | Unchanged | Removed |
|---|---|---|---|---|---|---|
| BITSAT | English | 19 | 0 | 0 | 1416 | 0 |
| BITSAT | Logical Reasoning | 12 | 0 | 0 | 912 | 0 |
| JEE | Chemistry | 23 | 0 | 0 | 4492 | 0 |
| JEE | Mathematics | 26 | 0 | 0 | 4046 | 0 |
| JEE | Physics | 30 | 0 | 0 | 5292 | 0 |
| NEET | Biology | 32 | 0 | 0 | 2898 | 0 |
| NEET | Chemistry | 23 | 0 | 0 | 2095 | 0 |
| NEET | Physics | 29 | 0 | 0 | 2610 | 0 |

The chapter columns count source chapter names. The full per-chapter tables are in `data/sync/reports/2026-12-12T211305Z-dry-run.md`.

**Rank data:** all 9 files are unchanged, by blob SHA:

| File | Blob SHA |
|---|---|
| bitsat_cutoffs.json | 99452ee4447c |
| comedk_2026.json | 9cb08328a795 |
| fonts/FreeSans.ttf | 7c09d284907d |
| fonts/FreeSansBold.ttf | 50d68ca52d36 |
| jee_adv_2026.json.gz | 194ce11de5d9 |
| jee_main_2025_close.json.gz | 01db48972dcc |
| jee_main_2026.json.gz | 6b4da791dd9e |
| jee_main_2026_seat_matrix.json | 5902eda69441 |
| wbjee_2026.json.gz | 30129939c41c |

**Served after apply:** JEE 13830, NEET 13126, BITSAT 2328. `/api/health/content` is ok and `/api/openapi.json` returns 200.

**GitHub (`--source github`): blocked.** It stops with "GitHub access-token refused: HTTP 403 forbidden: use a personal universal key". This is the platform key issue; nothing else in the code needs to change.
- Because GitHub blob SHAs are git blob SHAs, the GitHub listing compares directly with today's `state.json`.
- Root verified that the App branch's sampled SHAs equal the snapshot. So once the token works, the first GitHub run should read only files that differ from the snapshot.

## Fixtures (scratch database `<DB_NAME>_sync_scratch` only, dropped after; `tests/test_phase33_sync.py`, 8 tests)
- **Setup:**
  - The cards of `physics__alternating-current.json` (179) and `chemistry__biomolecules.json` (230) are copied into the scratch DB.
  - v1 is those files rebuilt, plus a Rank file. A v1 apply gives 0 changes and writes the state.
  - In v2, the AC file loses 2 cards, has 3 edited (an explanation, a prompt with the old brand, an answer) and gains 3 new cards, one with `pilot_review_pending`.
  - v2 also adds a new file with 2 cards, one in the unknown chapter "Quantum Gravity", changes `comedk_2026.json` and adds `neet_2026.json`.
- **Dry run (dir and zip, the zip root nested two folders deep):**
  - Exactly those 5 new, 3 changed and 2 removed. The unknown chapter is the only flagged item.
  - unchanged = 174 + 230. The biomolecules file is not read, because its SHA is unchanged.
  - Rank: one changed, one "new (staged, not wired)". The scratch DB is byte-identical after the dry run.
- **Apply:**
  - **5 added, 3 updated, 2 hidden.** The total is +5 and nothing is deleted.
  - Each updated card has a "changed" history entry with the old fields. Each hidden card has `served:false` + `removed`.
  - The branded prompt now reads "Wit Cards check: …".
  - Out of play: the unknown-chapter card (`chapter_id:null`, held "unmapped chapter") and the pending card. The other 3 new cards are served.
  - The chapter still has ≥ 10 served cards for Rapid Fire's pool query.
  - Rank: the old COMEDK file is kept in `_previous`, the new one is in place, and the NEET file is staged.
  - Bundle: the count equals the lines in the file, and the manifest sha256 matches.
  - History line: 5 / 3 / 2. Only `content_cards` exists in the scratch DB.
- **Second run:** listings only (3), 0 files read, "Nothing new".
- **Also tested:**
  - The fake-GitHub test: GET only to api.github.com, with the UA and API-version headers. A no-change run makes 4 calls (branch + 3 listings) and downloads 0 files. The `GitHub` class code has no put / patch / delete, and its one POST is the Emergent token call.
  - A token refusal gives a clear error.
  - The real deep snapshot dry-run finds no drift.
  - A real Rapid Fire round starts (30 cards).

## Quality
- **Q-300 (no GitHub writes, no JEELIVE hosts):** 0 ✓. GET only, and the code contains no write methods.
- **Q-301 (wrong classifications):** 0 on today's run and on the fixtures ✓.
- **Q-302 (apply on fixtures):** 0 deleted cards, history kept, player data untouched, the Rapid Fire pool intact ✓.
- **Q-303 (files downloaded on a no-change run):** 0, listings only ✓.
- **Q-304 (failing earlier tests):** 0 ✓ (suite below).

## For you / open points
1. **The production database won't get changed or hidden cards from the bundle.** `features/content/bootstrap.py` only inserts missing documents, and only when the count is below the manifest's. So a production database that already has data gets new cards on the next deploy, but not edits or hides.
   - `bootstrap.py` is outside this pocket, so I didn't change it.
   - Suggested fix: bootstrap re-applies bundle documents whose `wc.synced.at` or `wc.removed.at` is newer than the stored copy's.
2. **Review status.** As you asked, a held / pending / rejected status keeps a new or changed card out of play. But **3342 NEET cards already in play since Phase 2** carry a pending status and are untouched: 3324 `pilot_review_pending` and 18 `original_schematic_owner_review_pending`. Should they follow the same rule? That's the owner's call (F-33).
3. Rank files staged over an existing one take effect when Rank next loads them (a backend restart, if it caches them). A new exam's file is never wired.

## Suite
Backend suite, run alone: **332 passed, 0 failed** (324 earlier + 8 new Phase 33 tests), 12 min 3 s. No changes to app.json, the symlink, requirements or deploy config; no git writes; no app screens.

## Follow-up (root's decisions, accepted Phase 33)
1. **Bootstrap re-applies synced cards** (`features/content/bootstrap.py`, `resync`).
   - When the bundle's content_cards manifest entry has a `sync_mark` (written by the sync's bundle refresh), every bundle card whose `max(wc.synced.at, wc.removed.at)` is newer than the stored copy's is replaced, or inserted if missing.
   - Only `content_cards` is touched, never user data. It is idempotent: a second run replaces 0.
   - Today's bundle has no `sync_mark`, so a deploy behaves exactly as before. Health is ok after a restart.
   - Test: a database filled with the original copies gets exactly the 13 synced cards, all equal to the applied copies, and the second run gives 0.
2. **"Serve what the source serves, hold what it holds."**
   - A review status alone (e.g. `pilot_review_pending`) no longer holds a card back; only a *rejected* status does. The 3342 pending NEET cards stay in play.
   - The sync now lists and reads `backend/wc_neet_held.json` (`{"cards":[{"id",…}]}`) from github (contents API, SHA only), zip or dir.
   - Listed cards are kept but not served, with `wc.held` = "on the source hold list", and get a history entry. A card is released when it leaves the list; it is served again only if nothing else holds it.
   - A listed id we don't have is flagged. The file is re-read only when its SHA changes or new cards arrive.
   - It isn't in the 10 Dec snapshot, so today nothing is held or released. The real deep dry-run is still 0 new / 0 changed / 0 flagged.
   - Tests: 2 held, 1 unknown flagged, then 1 released; and a pending new card is served.
3. `tests/test_phase33_sync.py` now has 10 tests, all passing.
