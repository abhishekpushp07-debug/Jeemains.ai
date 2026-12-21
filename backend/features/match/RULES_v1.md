# Match rules v1.0.1

`rules_version: 1.0.1` = engine tuning 5, the default for new sessions. Version 1.0.0 (tuning 4, the W1 close) still replays exactly. Rules are frozen per version: any rule change bumps the semver, and every recorded game carries its version.

## Changelog
- **1.0.1** (21 Dec 2026, root W2 batch 1):
  - (a) No trap below L31. This matches the W1 decision that trap pairs are seated from L31; 1.0.0 let a fact's designated trap fire at exactly L30.
  - (b) A fact frosted by a trap during a slide is not absorbed later in that same slide. Frost means it can't move or merge, so the student never sees a correction and a splash for one bead.
- **1.0.0:** tuning v4, as accepted at the W1 close. The TS engine (`frontend/src/match/engine/`) and the Python port (`backend/features/match/engine/`) implement exactly this document. The goldens and the parity harness prove they agree.

## 1. Session config (the only input besides moves)
`{rules_version, tuning (1.0.0 → 4, 1.0.1 → 5), rows: 5, cols: 5, lives: 5, seed, level 1–100, chapter_id, content_hash}`
- **seed:** a uint32, chosen by the server for API sessions.
- **content_hash:** pins the exact set content the game was dealt from.

State = f(config, content, moves). The engine uses no other input: no clock, no device RNG.

## 2. Board and tiles
- The board is R×C, default 5×5, row-major cells.
- **Anchor:** a formula, concept or question. It absorbs only its own drawn facts.
- **Fact:** one source-grounded bead.
- **Frost:** a fact frozen by a trap. It is a wall for 3 changed moves, then thaws.
- **Ice:** a contentless droplet. It is a wall that never moves, merges or matches. It carries a thaw countdown and melts at 0.

## 3. A move
- **Directions:** up, down, left or right.
- **Walls:** frost and ice split each line into segments. In each segment, tiles slide toward the wall, nearest the wall first (2048 order).
- **Merge:** a fact meeting its own anchor merges, whichever tile moves.
  - An anchor moving into its facts absorbs them in a chain (a multi-absorb combo).
  - Merge precedence: (a) the anchor ahead absorbs the fact behind it; (b) else the fact ahead is absorbed by the anchor behind it, which then keeps flowing through every own fact ahead of it.
  - A bead frosted earlier in the same slide is never absorbed (1.0.1). Frost from earlier moves is always a wall.
- **Trap:** from L31 on (1.0.0: from L30), a fact meeting its designated look-alike anchor (fact `trap`, or the same `trap_key`) turns to frost (3 moves) and costs 20 points. Any other contact is a bump, with no effect.
- **No-op:** a swipe that changes nothing is a no-op. There's no spawn, no move count and no thaw.
- **Changed move, in this order:**
  1. moves +1;
  2. frost and ice that were on the board count down one step;
  3. full anchors complete;
  4. spawns;
  5. ice and escalation;
  6. the stuck check.

## 4. Completion and score
- **Completion:** an anchor that has absorbed all its drawn facts (n ≤ 5) completes and leaves the board.
- **Points:** `round(splash[n+1] × (1 + 0.5 × (combo − 1)) × (1 + L/100))`, with splash = [0, 0, 10, 30, 60, 100, 150]. `combo` is the number of facts absorbed in the completing move.
- **Traps:** each costs 20. The score never goes below 0. There is no streak multiplier in v1.

## 5. Content window and caps
- **Window:** [L − 20, L + 10], with floor L − 25. If fewer than cap × 3 sets are eligible, it widens upward by 10s first, then downward by 5s, never below the floor.
- **Facts drawn:** up to 5 per set, nearest to L (ties: lower level, then fact id). A set needs at least 2 facts, or 1 for a question.
- **Anchor cap:** 3 (L ≤ 30), 4 (L ≤ 70), 5 (L > 70), using the level whose content is actually dealt.
- **Content ceiling:** the highest level whose window can deal a full cap. A chosen level above it deals the ceiling's window, while spawn, ice and escalation pressure follow the chosen level.

## 6. Spawning (seeded mulberry32, uint32 state)
- **Opening deal:** cap × 2 tiles, anchors first.
- **Spawns per changed move:** L1–30 = 1; L31–70 = 1, 2, 1, 2, …; L71–100 = 2. A free anchor slot is filled first.
- **Facts:** spawned only while their anchor is on the board, never twice, and never with a text identical to one already on the board.
- **Look-alikes:** sets sharing a `lookalike_key` never sit together, except as a verified trap pair (the same `trap_key`). From L31 a waiting trap partner is seated first.
- **Placement:** from L31, a fact lands in the empty cell farthest from its own anchor.

## 7. Ice (derived; no per-chapter constants)
- **Base cadence:** one ice every `every` changed moves, by band: L1–30 every 2 (thaw base 32), L31–70 every 3 (42), L71–100 every 1 (20).
- **Thaw per game:** `round(base × clamp((cap × 3 / window_sets)^0.5, 0.85, 1.3))`.
- **Seating:** ice is never seated where it would leave the board with no legal move. The one exception is the late ramp in §8.

## 8. Escalation and the length bound
- **Stalling:** after 40 changed moves with no merge or completion, +1 ice every move (safe seat).
- **Late ramp:** from changed move 660, +1 ice every 4 → 3 → 2 → 1 moves (one step per 40 moves). This ice may wall the board in, and the stuck check follows at once.
- **Bound:** every game ends by a clear or by lives within 1,000 changed moves (an invariant; observed maximum 748).

## 9. Stuck, rescue, game over
- **Stuck:** no direction changes the board, full or not.
- **Rescue:** a stuck board with lives left costs 1 life and evaporates at least 5 tiles: oldest facts first (they return to the pool), then oldest ice, then oldest anchors with all their facts. It never leaves an orphan. If the board still can't move, the oldest ice melts, then legal tiles spawn, until a move exists.
- **Game over:** 5 lives. Game over comes at the 6th stuck board.
- **Cleared:** no content left on the board. Leftover ice never keeps a finished game alive.

## 10. Move log and replay
- **Log format:** `{rules_version, config, moves: "ULDR…", n}`. One letter per swipe, including no-ops.
- **Replay:** it is exact, under the log's own version. An unknown version is refused with `rules_version_mismatch`, and so is a session finished with a log of another version.
- **Older versions:** rules v1 makes no change to the v0–v3 tunings, which replay from their frozen vectors.

## Multi-chapter sessions (W5b, 21 Dec) - rules unchanged (1.0.1)
`POST /api/match/v1/sessions` takes `chapter_id` (one chapter, config unchanged) or `chapter_ids` (1-5). For 2+ chapters the config adds
`chapter_ids` (sorted; `chapter_id` = the first) and `excluded_set_ids`, and `content_hash` is the combined hash of the sorted
(chapter, pack hash) pairs plus the exclusions. Content = `mergeContent(packs, excluded_set_ids)` (TS) / `merge_content` (Python):
the chapters' pack sets concatenated in sorted chapter order, minus the excluded ids. Packs stay per chapter.
- Exclusions: the $0 ambiguity detector across chapters (one anchor key / fact key per anchor - lint.akey / lint.fkey); walking the
  merged pool in that order, a set sharing a key with a kept set of another chapter is left out. The server computes them; the client
  only applies the list from the config.
- Content ceiling = the lowest chosen chapter's: the server clamps the config `level` to it (`requested_level` echoes the ask); the
  engine's own `min(level, ceiling(content))` then lands on it. Deal logic is unchanged, so the rules version stays 1.0.1.
- Pinned by `golden_multi_1_0_1.json` (136 vectors, 2- and 5-chapter configs from the frozen `repro_multi.json`) and TS <-> Python parity.
