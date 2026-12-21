# Phase 91 · Match W2: engine v1, content schema v1, API v1 (21 Dec 2026). $0, nothing student-visible

Spend: $0 (no model calls). Parent `match` stays at $3.8503 / $100.
Untouched: specialist paths (`app/match/*`, `src/match/ui/setup/*`, `src/match/state/levels.ts`), Stories, and existing features.
`/api/match/v1/pilot/sets` is unchanged (tag `match`).

## Pockets
1. **Rules:** `backend/features/match/RULES_v1.md` defines **1.0.1**, the default, and keeps the changelog for 1.0.0 (tuning 4, W1 close). 1.0.1 is tuning 5:
   - (a) no trap below L31; 1.0.0's code allowed L30, though 300 random L30 Chemistry games produced 0 traps under either version;
   - (b) a fact frosted in a slide is not absorbed later in that same slide.
2. **Config and move log:** `src/match/engine/v1.ts` and `backend/features/match/engine/v1.py`.
   - Config: `{rules_version, tuning, rows, cols, lives, seed, level, chapter_id, content_hash}`.
   - Log: `{rules_version, config, moves: "ULDR…", n}`, replayed exactly under the log's own version.
   - Errors: `rules_version_mismatch`, `bad_config`, `bad_moves`.
3. **Goldens:** `golden_rules_v1.json` (1.0.0) and `golden_rules_v1_0_1.json` (1.0.1), 136 vectors each in 18 categories, on frozen content copies.
   - The 8 trap_then_absorb games appear in both files. All 8 end in a different state under 1.0.1.
   - The v0–v4 tuning vectors are kept (102).
4. **Python port:** `backend/features/match/engine/core.py`, verified with `features/match/parity.py`.
   - Goldens: 102 + 136 + 136 = 374 of 374.
   - Parity: 10,000 random games per chapter, TS vs Python, comparing state, events and summary SHA-256.
     - Rules 1.0.0: 20,000 of 20,000, after the `at`-key-omission fix.
     - Rules 1.0.1: 20,000 of 20,000.
   - Python sims (`features/match/sim.py`), 1,000 games per chapter × band × policy, rules 1.0.0: 0 violations in all 12 cells. The check covers orphans, cap, ambiguity, frozen boards, games over 1,000 moves, rescues under 5 and spawns on a full board. Rules 1.0.1 results are below.
5. **Schema v1** (`set_schema_v1.json`) and migration (`importer.migrate`, `phase91/migration_report.json`): 76 of 76 v0 sets migrated, 0 rejected, reconciles = true, 0 empty why.
   - Laws of Motion: 26 card sets + 3 Q↔A, content ceiling 70.
   - Chemical Bonding: 37 card sets + 10 Q↔A, content ceiling 90.
   - Collections: `match_v1_sets`, `match_v1_chapters`, `match_v1_packs` (immutable snapshots by content hash), `match_sessions`, `match_import_log`, `match_migrations`.
6. **Importer** (`features/match/importer.py`):
   - Gates: schema, ID ownership, tile fit, lint (label_tile waived for questions), verified-only, live source, dedup (in-set by full text). Root accepted both gate decisions.
   - Countgate: a cut of more than 20% with no reason writes nothing and logs a `countgate_alert`.
7. **Content routes** (tag `match-v1`): `GET /catalog`, `/sets?chapter&level_min&level_max&kind&limit&cursor`, `/packs/{chapter}` (gzip), `/schema`, `/rules`.
   - ETag and If-None-Match → 304 on catalog, sets and packs.
   - Errors use `{"error": {"code", "message"}}`.
8. **Sessions:** `POST /sessions` and `POST /sessions/{id}/finish`.
   - Start picks a server seed, pins the config to the content hash, and returns the dealt and opening set ids.
   - Finish replays the log in Python against the pinned pack snapshot and stores the verified result.
   - Flags: `client_mismatch` (with the mismatching fields) and `not_over`.
   - Error codes: `unauthorized` 401, `forbidden` 403, `not_found` 404, `already_finished` 409 (also on a race), `rules_version_mismatch` 409, `expired` 410 (24 h), `config_mismatch` 422, `bad_moves` 422.
   - Identity goes only through `identity.player()` → opaque `mp_…` ids.
9. **Tests:** `tests/test_match_phase91.py`, 11 tests on `<DB_NAME>_pytest`. With the 20 Phase 90 tests, 31 pass. They cover:
   - goldens and version refusal;
   - no trap below L31;
   - migration reconciliation and schema checks;
   - importer rejections (tile, unverified, foreign prefix, dead source) and countgate;
   - the API and ETag;
   - sessions: tamper, other player, rules mismatch, config tamper, expired and unauthorized;
   - no side effects: every other collection is unchanged;
   - OpenAPI tags and examples;
   - the module boundary: the runtime imports only features.match, plus accounts in identity.py; only server.py includes Match, once; the W1 builders are offline only; the engine has no UI imports.

## Speed (Q-9103 / Q-9104)
| Measure | Median | p95 | Max |
|---|---|---|---|
| Catalog (preview URL) | 78 ms | 103 ms | 297 ms |
| Sets (preview URL) | 79 ms | 98 ms | — |
| Replay of a 1,500-swipe log (in process) | 90 ms | 107 ms | 116 ms |
| Finish through the preview, 1,563-swipe game | 0.24 s | — | — |

## Python sims, rules 1.0.0 (greedy, 1,000 games per cell)
| Chapter | Band | Rescue | Game over | Length median / p95 / max | Violations |
|---|---|---|---|---|---|
| Physics | L10–30 | 15.7% | 0.2% | 171 / 340 / 692 | 0 |
| Physics | L31–70 | 55.7% | 26.7% | 358 / 692 / 744 | 0 |
| Physics | L71–100 | 26.9% | 12.7% | 242 / 684 / 696 | 0 |
| Chemistry | L10–30 | 16.8% | 0.2% | 267 / 393 / 688 | 0 |
| Chemistry | L31–70 | 66.8% | 22.9% | 391 / 684 / 723 | 0 |
| Chemistry | L71–100 | 69.4% | 51.5% | 325 / 684 / 696 | 0 |

The random cells (in `pysim_rules_1_0_0/`) also show 0 violations.

## Ops this pocket
- **Lanes:** the 5 lanes were restarted, confirmed their queues complete, and exited 0.
- **Disk:** /app free went from 588 to 1,492 MB after clearing /root/.cache.
- **vrepass:** left running; 6 chapters are queued behind the jeefill lanes.
- **Data checks:** exact Mongo counts are intact against the 21:30 backup (642,892 → 663,991 documents), and countgate shows 107 chapters with 11,168 live cards.
