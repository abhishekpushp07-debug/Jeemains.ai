# Phase 91 (Match W2): engine v1, content schema v1, API v1

Phase version: phase-91 (Match W2 of 30). Map: `/app/memory/product/witdrop/PLAN.md` §2, §3, §6 and §9 W2. Product context: `/app/memory/product/overview.md`. Builds on the W1 results in `/app/memory/product/phase90/` (requirement.md decision log, w1_close_tv4.md).

## Goal
- Freeze the rules learned in W1 as **Match rules v1**.
- Prove that a Python engine replays every game exactly like the TS engine.
- Move content to **schema v1**, behind gated importing.
- Ship a read-only, versioned **API v1** that can score a game server-side.

Nothing is student-visible yet. No rewards, no rank and no paid model calls.

## Decisions carried in from W1 (binding)
- The board is 5×5 with 5 lives. Anchor caps are 3/4/5 by band; the cap follows the content window actually dealt, and pressure follows the chosen level.
- **Stuck** means no direction changes the board, full or not. A rescue costs one life and clears at least 5 tiles in this order: facts, then ice, then anchors. It never leaves an orphan. Game over comes on the 6th stuck board.
- **Ice droplets:**
  - They are contentless walls with thaw countdowns.
  - Ice thaw is derived from band constants × the window-density formula, with no per-chapter constants.
  - Ice is never seated where it would leave the board with no legal move.
  - Escalation after 40 moves without progress, plus the late ramp from move 660, guarantees every game ends within 1,000 changed moves.
- **Look-alikes:** `lookalike_key` always keeps sets apart. Trap pairs use `trap_key` and are seated from L31. Traps exist only where a fair, verified pair exists.
- **Content ceiling:** above a chapter's ceiling the game deals that chapter's highest valid window, and `content_ceiling` is exposed.
- **Explanations:** every set has a non-empty `why`, plus a `learned_line`.
- **Tuning versions:** v0–v4 replays stay byte-identical. v4 becomes rules v1.

## Functional requirements
- REQ-9101 [always] The system shall publish `RULES.md` v1.0.0 describing every rule above, plus scoring, frost and spawn, with a semver number.
- REQ-9102 [always] The TS engine shall expose one session-config object (rules version, board size, lives, seed, level, chapter selection, tuning version), and that object shall be the only input besides moves.
- REQ-9103 [always] The engine shall record each game as a compact move log that replays to the identical final state.
- REQ-9104 [unwanted] If a move log is replayed under a different rules version than it was recorded with, then the system shall refuse the replay with error code `rules_version_mismatch`.
- REQ-9105 [always] The system shall ship at least 100 golden vectors covering slide order, merge precedence, multi-absorb, completion, bump, frost/thaw, trap, ice seat/thaw, stuck/rescue, escalation, game over, the ceiling and cleared-with-ice.
- REQ-9106 [always] A Python engine port in `backend/features/match/engine/` shall reproduce every golden vector exactly.
- REQ-9107 [always] A parity harness shall replay 10,000 random games per pilot chapter in both engines, and the final states shall be identical.
- REQ-9108 [always] Content shall be stored in schema v1 (PLAN §3, plus `trap_key`, `learned_line`, `why`, `content_ceiling` per chapter, `version`, `status`), migrated from v0 with every v0 set accounted for.
- REQ-9109 [unwanted] If an imported set fails schema, tile fit, lint, verified-only, ID-ownership prefix, live-source-id or dedup gates, then the importer shall reject that set and log the reason.
- REQ-9110 [unwanted] If an import would drop a chapter's live set count by more than 20% without an explicit reason, then the importer shall stop and raise a countgate alert.
- REQ-9111 [always] `GET /api/match/v1/catalog` shall list exams → subjects → chapters with set counts and `content_ceiling`.
- REQ-9112 [always] `GET /api/match/v1/sets` shall filter by chapter, level range and kind, and shall paginate with a cursor and an ETag.
- REQ-9113 [event] When a client sends a matching `If-None-Match`, the system shall answer 304 with no body.
- REQ-9114 [always] `GET /api/match/v1/packs/{chapter}` shall return a gzip pack of a chapter's published sets with a version hash.
- REQ-9115 [unwanted] If a chapter id is unknown, then the API shall answer 404 with code `unknown_chapter`.
- REQ-9116 [always] `GET /api/match/v1/schema` and `GET /api/match/v1/rules` shall return the content JSON schema and the rules v1 document with its version.
- REQ-9117 [event] When a player starts a session (`POST /api/match/v1/sessions`), the system shall return a session id, a server-chosen seed, the session config and the dealt set ids.
- REQ-9118 [event] When a player finishes a session (`POST /api/match/v1/sessions/{id}/finish` with the move log), the system shall replay it server-side and store the verified score, sets completed, traps and lives used.
- REQ-9119 [unwanted] If a submitted score or summary differs from the server replay, then the system shall store the replayed values and flag the session `client_mismatch`.
- REQ-9120 [unwanted] If a session is finished twice, expired (over 24 h), or finished by a different player, then the system shall reject it with codes `already_finished`, `expired` or `forbidden`.
- REQ-9121 [always] Sessions shall grant no rewards, XP or rank changes in this phase.
- REQ-9122 [always] Identity shall come through one adapter (`player()`), which maps the app's existing user or guest to a Match player id, so the module can be lifted out.
- REQ-9123 [always] The Match backend shall live only under `backend/features/match/` with its own `match_*` collections, through one include in server.py.
- REQ-9124 [always] `/api/openapi.json` shall document every Match v1 route under a `match-v1` tag, with examples.
- REQ-9125 [always] The existing `/api/match/v1/pilot/sets` endpoint shall keep working for the lab until the lab moves to v1 routes.

## Quality requirements
```
Q-9101 Tag: Engine.Parity
       Scale: % of golden vectors + random replays with identical TS/Python final state
       Meter: parity harness, 100+ vectors + 10,000 random games per chapter
       Must: 100%
       Plan: 100%
Q-9102 Tag: Engine.Invariants
       Scale: violations (orphan, spawn on full, cap, ambiguity, frozen, unended >1,000 moves, rescue <5)
       Meter: 1,000-game sims per chapter × band × policy, in both engines
       Must: 0
       Plan: 0
Q-9103 Tag: API.Speed
       Scale: p95 ms for catalog / sets page / pack on the preview
       Meter: 50 sequential calls each
       Must: ≤ 400 ms (estimate)
       Plan: ≤ 150 ms
Q-9104 Tag: API.Replay
       Scale: p95 ms for sessions/finish with a 1,000-move log
       Meter: 50 calls
       Must: ≤ 1,500 ms (estimate)
       Plan: ≤ 500 ms
Q-9105 Tag: Security.Integrity
       Scale: forged scores accepted as verified
       Meter: tester submits tampered summaries, other-player and replayed finishes
       Must: 0
       Plan: 0
Q-9106 Tag: Data.Loss
       Scale: v0 sets lost in migration (neither migrated nor logged rejected)
       Meter: migration report count reconciliation
       Must: 0
       Plan: 0
Q-9107 Tag: Regression
       Scale: existing features broken (Home Stories rings, Chapter Stories, Important deck, Rapid Fire, Rank, Colleges, stars)
       Meter: tester regression checks
       Must: 0
       Plan: 0
Q-9108 Tag: Cost
       Scale: $ of model spend in this phase
       Meter: wc_spend ledger, match buckets
       Must: $0
       Plan: $0
```
