# Phase 98 R1: production release (Match JEE + all Wit Cards), $0

**Owner steps:** press **Deploy**. Nothing else: no secrets, no commands, no settings.

Once it's live, the owner (or root) can check `https://<app>/api/health/content`. It should show `mode: "production"`, `status: "ok"`, `match_release.status: "ok"` and `match_release.portal.flags: {"JEE": true, "NEET": false}`.

**Rollback:**
- **Flag only:** edit `backend/data/match_release/portal.json` to `{"JEE": false, "NEET": false}` and Deploy. On start the loader sets JEE off and logs it to `match_flags_log`. The Match routes, rewards and Cup Night stop; everything else is unchanged.
- **Everything:** the platform Rollback to the checkpoint before R1, then Deploy. Content that was already loaded stays (insert / replace only), and that is harmless.

## What R1 adds

### 1. Match JEE release (Match part)
`features/match/release.py` writes `backend/data/match_release/`:
- `manifest.json`: release `mr-5d1743ea1f21`, sha256 of each file.
- `chapters.jsonl.gz`: 75 JEE chapters.
- `packs.jsonl.gz`: the 75 current packs.
- `sets.jsonl.gz`: 4,442 sets, 4,360 of them published.
- `portal.json`.

Dealable: Physics 29, Chemistry 21, Maths 25. Only JEE is exported, so NEET stays invisible. NEET is also forced off unless portal.json says `"allow_neet": true` (W18).

On a production start, in the background:
- **Packs:** insert-only by content_hash, so old packs stay for replays.
- **Sets and chapters:** replaced only when the bundle line's sha differs from the one last applied (ledger `match_release_state`). A chapter is never pointed at a pack the database doesn't hold.
- **Portal:** `portal.json` goes into the `match_flags` portal doc. Every change is logged to `match_flags_log` (by "release mr-…: data/match_release/portal.json"). The catalog ETag already includes the flag.
- **Never touched:** nothing is deleted, and no player collection is read or written.

**Production detection:** the existing `features/colleges/mode.py` (a non-localhost MONGO_URL means production; `COLLEGES_MODE` overrides it, and is used only for the scratch dry runs). On the preview the loader returns "skipped (preview)" and the portal CLI stays in charge.

**Re-export after content changes:** `cd /app/backend && python -m features.match.release export`, then `... release check`.

### 2. Wit Cards, Stories and takedowns (content part, outside Match, approved by root)
`content_build/export_bundle.py --only witcards,story_rings,webimg_block` re-exported just these three collections and merged them into `data/bundle/manifest.json`. content_cards (with its sync mark), content_tables, content_meta and colleges are byte-identical (sha checked before and after).

| Collection | Count | File |
|---|---|---|
| witcards | 14,756 (live + hidden; aliases and retired-id rows included) | 17.8 MB gzip |
| story_rings | 42 (identical to the preview; rings are built from live cards by `features/stories/build66.py`, shipped as they are) | |
| webimg_block | 5 (the owner's image takedowns, 4 active, so production never shows a taken-down picture) | |

`features/content/bootstrap.py` treats entries marked `"resync": "hash"`, **on production only**, as follows:
- a document is replaced when its bundle line's sha differs from the last one applied (ledger `content_release_state`);
- a missing one is inserted;
- nothing is ever deleted.

On the preview only the old insert-missing rule runs, so the lanes' newer preview edits are never overwritten. Student collections (accounts, witcard_marks, profiles, rf_*) are never touched.

**Important deck and marks:** `witcard_marks.fav_cards` keep their stored ids. `/api/me/witcards` and `/api/witcards/resolve` map an old id to the live card that lists it in `aliases`. Proven in the dry run: `wc-phy11-lom-01` (one of the 40 old cards, now retired) is served as `wc-phy11-lom-v3-012`.

### 3. Cold start
The server lifespan now starts the bundle fill and then the Match release as one background task. `/api/health` answers at once, and content routes serve whatever is already present. Progress, timings and errors show in `/api/health/content`: status, inserted, resynced_hash, seconds, match_release.

### 4. Backups
`backup74.env_prefix()`:
1. `WITCARDS_ENV` if set.
2. Else "preview" in the preview pod (unchanged).
3. Else "production" when `mode.production()`, so backups write to `backups/production/` with no secret needed.
4. Else "unknown-env".

## Dry run on scratch databases
Script `phase98/dryrun_r1.py`, results in `phase98/dryrun_r1.json`.
- Production mode was set only in a scratch uvicorn's own environment (port 8097, DB `test_database_scratch_r1a` / `_r1b`).
- The scratch server had no Supabase settings, so backups stayed idle.
- The scratch databases were dropped afterwards.
- The real preview reports `mode: preview`, `match_release: skipped (preview)`, 0 resynced.

| | (a) empty DB | (b) old-bundle DB (today's production) | (c) restart of (b) |
|---|---|---|---|
| startup → /api/health 200 | 2.8 s | 3.4 s | 3.1 s |
| /api/health worst latency during the load | 652 ms | 114 ms | 28 ms |
| content fill | 8.8 s | 4.3 s | 2.1 s |
| Match release load | 0.9 s | 0.9 s | 0.3 s |
| witcards / story_rings / webimg_block applied | 14,756 / 42 / 5 | 14,756 / 42 / 5 (the 40 old copies replaced) | **0 / 0 / 0** |
| packs / sets / chapters | 75 / 4,442 / 75 | 75 / 4,442 / 75 | **0 / 0 / 0** |
| portal change logged | JEE on, NEET off | JEE on, NEET off | **none** |
| catalog portal · dealable JEE chapters | JEE on, NEET off · 29 / 21 / 25 (NEET 0) | same | same |
| solo 2.0.0 round start → finish | 200, verified, reward shown | same | same |
| Open card (all 4,053 source card ids of published sets) | 4,053 resolved, 0 missing | same | same |
| Important deck (stars stored on an old id + a live id) | served as the live ids; both in the chapter payload | same | same (stored before the restart) |
| /cups/night | JEE 200, NEET 404 | same | same |
| Rapid Fire profile / quests / trophy board / friends league / history | 200 ×5 | same | same |
| Stories rings (JEE) | 200, 6 rings | same | same |

Counts after each run: witcards 14,756, story_rings 42, webimg_block 5, content_cards 38,577, match chapters 75, packs 75, sets 4,442, colleges 514 (college release).

## Checks
- **Tests:**
  - `tests/test_match_release_r1.py` (isolated DB): 7 passed. Covers files and JEE-only, idempotent load, old packs kept, nothing deleted, player data untouched, a ledger change re-applied, NEET needs allow_neet, the rollback file, production-only, hash-resync semantics, the bundle contents, and the backup env.
  - Match suite: 132 passed.
  - RF phase15 + 20_t1_public + 21 + 22_rank_api: 63 passed.
  - phase33_sync + bundle_syllabus_checksum: 13 passed.
  - phase74 `test_env_prefix` passed. Phase74's Supabase upload tests hang on the network (test 3 never answered in 6 min). This is unrelated to R1; those tests make no use of the changed code path beyond env_prefix.
- **Deployment health check** (deployment agent): status warn, 0 blockers. compilation_passed, backend_port_8001, db_name_from_env, no destructive startup. The advisories are pre-existing: dev packages in requirements.txt, Supabase being optional, the template .gitignore for .env, and the store privacy URL.
- **Sizes:** `data/bundle` 25 MB (witcards 17.8 MB), `data/match_release` 2.9 MB. /app free is 513 MB, above the 400 MB line.
- **Env:** `backend/.env` and `frontend/.env` are unchanged, and no new secret is needed.
- **Production container:** no DEV_ROUTES, no MATCH_DUEL_BOT_WAIT_S, no lanes or watchdogs (see deploy_readiness.md (d)/(f)). The Match Cup Night runs nightly for JEE (CTO: yes, rivals fill the seats).

## Files
- **New:** `features/match/release.py`, `data/match_release/*`, `tests/test_match_release_r1.py`, `memory/product/phase98/dryrun_r1.py`.
- **Changed, Match:** `tests/test_match_phase91.py` (release.py may import features.colleges.mode).
- **Changed, non-Match (approved scope):**
  - `server.py`: background release task; `/api/health/content` adds mode and match_release.
  - `features/content/bootstrap.py`: hash-resync, production only; timings.
  - `content_build/export_bundle.py`: `--only` merge export.
  - `features/storage/backup74.py`: production env.
  - `data/bundle/{witcards,story_rings,webimg_block}.jsonl.gz` and `manifest.json`.
