# Match rules v0 (Phase 90, W1)

The engine lives in `frontend/src/match/engine/`: pure TypeScript with zero dependencies. Its state is
f(rules v0, seed, content, moves). Constants marked (est.) get tuned in W2, where v0 is frozen as v1.

## Board and tiles
- **Board:** R×C cells, default 4×4, row-major.
- **ANCHOR:** a formula, concept or question. It shows a liquid level k/n, where n is the number of facts drawn for this game.
- **FACT:** a bead that belongs to exactly one anchor (its set).
- **FROST:** a fact bead hit by a trap. It can't move or merge for 3 counted moves (est.), then thaws.

## A move (REQ-9002..9009)
1. Every line in the swipe direction is processed from the wall side, nearest tile first (2048 order). Frost beads are walls, so a line splits into segments around them.
2. Each tile slides as far as it can. When it reaches the tile ahead of it:
   - a FACT of the anchor ahead merges into it;
   - an ANCHOR reaching its own fact absorbs it, then keeps flowing through every further own fact ahead of it (chain);
   - one anchor can absorb several facts in one move, which is a combo of k;
   - anything else stops adjacent and emits a `bump`, unless it's a trap (below).
3. **Trap (REQ-9040/9041):** only at level 30 and above. A fact that names this anchor as its `trap.anchor_set_id`, and is pushed into contact with it, turns to FROST for 3 counted moves. It emits `trap` with the correction, scores −20 (the score never drops below 0), and emits `thaw` later.
4. **Completion (REQ-9007):** an anchor that has absorbed all n of its drawn facts is removed and emits `complete`.
   - Score = splash[n+1] × (1 + 0.5 × (combo − 1)) × (1 + L/100), rounded.
   - splash values: 2 → 10, 3 → 30, 4 → 60, 5 → 100, 6 → 150 (est.).
   - A question anchor with its one answer is a splash of 2.
5. A move that changes nothing is a `noop`: no spawn and no move counted (REQ-9009). Otherwise the move counts, and every frost bead frozen before this move thaws one step.
6. Then exactly 1 tile spawns in a random empty cell, if any content can be placed (REQ-9008).

## Spawning is always solvable (REQ-9010..9012)
- A fact spawns only while its anchor is on the board. Anchors leave only by completing, so a fact is never orphaned.
- **Anchor cap by level:** 2 at L1–30, 3 at L31–70, 4 at L71–100 (est.). The first deal places the anchors and as many facts as the cap.
- A new anchor never joins while an active set shares its `lookalike_key` or any fact text (case- and space-insensitive). A fact never spawns while a fact of another set with the same text is on the board.
- **The choice:** if an anchor slot is free and facts are waiting, an anchor spawns with 30% chance (est.). Otherwise a waiting fact spawns (uniform, seeded), or an anchor if no fact can.

## Content selection (REQ-9015, 9016, 9039)
- **Window at level L:** [L−20, L+10], with a floor of L−25 that is never crossed.
- **Widening:** if fewer than cap × 3 sets are eligible, the window widens upward in +10 steps, then down to the floor, and the summary reports it.
- **A set is eligible** if its level is in the window and it can draw at least 2 facts (a question needs 1).
- **Draw:** up to 5 facts from the pool, inside the window, nearest to L first (ties: lower level, then id). If the window is thin, any fact at or above the floor.

## Game over and summary (REQ-9013)
- The game is `over: "full"` when the board is full and no direction changes it, or `over: "cleared"` when nothing is left to place.
- The summary lists:
  - score, moves, level and window;
  - completed sets (anchor, facts, combo, points);
  - unfinished sets (absorbed and missing facts);
  - traps (fact, the anchor hit, where it belongs, and the correction).

## Determinism (REQ-9014)
- **RNG:** mulberry32, with its uint32 state stored in the session.
- **Ordering:** sorted pools and stable event ordering.
- **No ambient inputs:** no clock and no Math.random.
- **Tests:** `node scripts/match-test.mjs [content.json …]` runs the unit rules, 20 golden vectors (`test/golden.json`, rewritten with `--record`), 1,000 replay pairs and 1,000 random games per content file. Every step checks: no orphan facts, no spawn on a full board, the cap, no ambiguity, and no tile below the floor.

## Tuning (pressure) — v1 (root, 20 Dec) · `engine.ts` `TUNING`
One versioned table, deterministic (seeded RNG only). A session records `tv`; `tv` absent = v0, which replays byte-identically
(v0 goldens: `test/golden.json`; v1 goldens: `test/golden_v1.json`).

| band | spawn per changed move | anchor-first | fact placement | look-alikes |
|---|---|---|---|---|
| L1–30 | 1 | yes (board holds `cap` = 3 anchors when content allows) | random empty cell | never together |
| L31–59 | 1, 2, 1, 2 … | yes (cap 4) | farthest empty cell from its own anchor | never together |
| L60–70 | 1, 2, 1, 2 … | yes (cap 4) | farthest | seated together deliberately; a fact pushed into a look-alike anchor = trap |
| L71–100 | 2 | yes (cap 5) | farthest | as L60–70 |

- v0 = 1 spawn, anchor at 30% chance when facts wait, random placement, look-alikes never together.
- Unchanged invariants: no orphan facts, never a spawn on a full board, never two identical tile texts, rescue leaves ≥ 5 free
  cells (oldest facts first), game over only on a stuck board at 0 lives (the 6th).
- A look-alike trap's correction is the fact's reviewed correction when that anchor is its designated look-alike, else
  "Belongs to ⟨own anchor⟩, not ⟨look-alike⟩."
- Lab only: `forceStuck(session, content)` fills the board with legal spawns and takes the real stuck branch.
- Structural ceiling: a board can only stick when all R×C cells are full. The most tiles a window can hold at once is the
  sum over its `cap` largest sets of (1 + drawn facts). With pilot content (2.6 facts/set) that is ~11 (cap 3) / ~14 (cap 4),
  below 25, so rescues cannot occur on 5×5 with this content (see phase90/match_tune_5x5.json).

## Tuning v2 — ice + trap pairs (owner decisions A + B, 20 Dec) · `TUNING[2]`, default for new games
| band | spawn | anchor-first | placement | trap pairs seated | ice (every k changed moves, thaw N) |
|---|---|---|---|---|---|
| L1–30 | 1 | yes | random | no | 1 per 2 moves, thaw 34 |
| L31–70 | 1,2,1,2… | yes | farthest | yes (from L31) | 1 per 2 moves, thaw 34 |
| L71–100 | 2 | yes | farthest | yes | 1 per 2 moves, thaw 34 |

- **Ice droplet:** contentless and text-free. It is a wall: never moves, never merges, never matches, cannot be a trap. It thaws after N changed moves (countdown ring; melt = fade + shrink, Reduce Motion = fade only) and counts toward a stuck board. A rescue clears the oldest facts first, then ice, then anchors with their facts. Ice never creates an orphan, because it is not content.
- **Trap pairs (tv2):** `trap_key` marks a verified confusable-but-distinct pair, seated together from L31. A fact pushed into the paired anchor is a trap (frost 3, −20, correction). `lookalike_key` alone always keeps sets apart, at every level; it also links ambiguous near-duplicates. tv1 used `lookalike_key` for both roles and is kept only for its frozen replays.
- Values were tuned in sim with the greedy policy on pilot content (`phase90/match_tune_v2.json`). Replays: v0 `golden.json`, v1 `golden_v1.json`, v2 `golden_v2.json`.

## Tuning v4 — derived ice + escalation (root 21 Dec, W1 close) · `TUNING[4]`, default for new games
v0–v3 are frozen and replayed from `golden.json` … `golden_v3.json`; v4 is replayed from `golden_v4.json`, which includes the iteration_114 seed-5 Chemistry repro.
- **Derived ice, one formula, no per-chapter constants:** `thaw = round(band.thaw × clamp((cap × 3 / windowSets)^0.5, 0.85, 1.3))`. Band thaws are 32 / 42 / 20 for L1–30 / L31–70 / L71–100, with ice spawning every 2 / 3 / 1 moves. A window at its target size (cap × 3 sets) gets the band's ice, a thinner window gets longer-lived ice and a richer one gets less. Each game stores its value in `session.iceThaw`, which the lab's debug label shows.
- **Escalation, which bounds game length:**
  - **Stalling:** after 40 changed moves with no merge or completion, +1 ice every move. It still uses tv3's safe seating, so it never walls the board in.
  - **Long game:** from changed move 660, +1 ice every 4, then 3, 2 and 1 moves, one step per 40 moves. This ice MAY seat a move-less board, but the stuck check runs straight after, so the result is a rescue or game over, never a freeze.
  - **Invariant:** every game ends by a clear or by lives within M = 1,000 changed moves, checked by `--tune` and the sims. Observed maximum: 748.
- **Content ceiling:** when the chosen level is above the chapter's ceiling, the anchor cap follows the window actually dealt (`capFor(ceiling)`), while spawn and ice pressure follow the chosen level. `session.ceiling` records it, and the lab shows "anchors ≤ N · content ceiling L… (pressure L…)".
