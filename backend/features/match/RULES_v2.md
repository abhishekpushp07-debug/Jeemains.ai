# Match rules v2.0.0: timed rounds

Owner decision, 21 Dec (phase 94c). Rules 1.0.x sessions still replay byte-identically under their own versions (tuning 4/5). Rules 2.0.0 is tuning 6.

**Rules 3.0.0 (phase 140) is tuning 7:** the clock is a flat `300` seconds at every level (time-out mechanic unchanged: −1 life, +15 s); the wall (ice) is at 40 %: per-move ice every 5 moves (was 2), thaw 10/12/19 moves (was 26/31/48, ICE_SCALE still applied), opening ice to 6 tiles (was 14) with thaw 4 (was 10), trap frost 1 move (was 3). Scoring is unchanged (trap −20, time bonus 2/s). New rounds play 3.0.0; finished rounds, their replays and in-flight duels keep 2.0.0 / tuning 6.

## Round

- **Deck.** A round is one finite deck, chosen by the server: `deck_set_ids` is the anchor cap (3 at L1-30, 4 at L31-70, 5 at L71-100). The deck holds those sets and their verified facts nearest the level: up to 5 per set at L1-30 and up to 4 per set from L31. A **deck fact budget** then caps the total at `floor(0.08 × (29 + L))` facts. It trims one fact at a time from the set with the most facts (ties: lowest set_id), never below a set's minimum (2, or 1 for a question). The trimmed fact is a seeded pick (seed ^ 0x5bd1e995), so over the rotation every verified fact is dealt. No other set joins mid-round.
- **Board.** The board is the 1.0.x engine (5×5, lives 5, swipes, merges, ice, traps from L31) at tuning 6, dealt from the deck only.
- **Opening deal.** Every deck anchor is seated first. The only exception is a look-alike or identical-text clash, which waits as in 1.0.x. Then deck facts are dealt until 16 tiles are on the board. Ice (thaw 10, safe seats only) then tops the board up to 14 tiles, and ice counts toward this. A round therefore opens 56–64% full. Anything left in the deck spawns per move, as before. No orphan can be dealt, because a fact is only dealt with its anchor on the board.
- **Clock.** The limit is `29 + L` seconds. A **time-out** happens each time the elapsed time reaches the current limit (`>=`). Each time-out costs −1 life and adds +15 s to the limit. 0 lives (from time-outs or a full board) fails the round.
- **Clear → +1 level** (max 100). **Fail → the level is unchanged.**
- **Undo (Z).** Once per round. It reverts the last board-changing swipe, provided that swipe hit no trap, caused no rescue or life loss, and no time-out has fired since. Otherwise Z is a no-op that is not consumed.
- **Hint (H).** Once per round, for −10. It shows the lowest-index unfrozen fact tile whose anchor is on the board. If no such tile exists, H is a no-op that is not consumed.
- **Stars** (on clear only):
  - ★★★: no life lost and time left ≥ 50% of the base limit.
  - ★★: at most 1 life lost.
  - ★: any other clear.
- **Time bonus.** +2 per whole second left at the clearing move.
- **Score.** Engine score − 10 if the hint was used, + the time bonus. It is never below 0 before the bonus.
- **Best.** Per player and chapter, updated on clear: the best score, the most stars and the highest level.

## Move log (`RoundLog`)

```
{ rules_version: "2.0.0", config: RoundConfig, moves: "ULDRZH…", ms: [int…], tail_ms: int, timeouts: [int…] }
```

- `moves` uses the letters U D L R (swipe), Z (undo) and H (hint), one letter per entry.
- `ms[i]` is the time since the previous entry. The first entry counts from the round start. Each delta must be an integer ≥ 80.
- `tail_ms` is the time from the last entry to the round's end.
- `timeouts` lists, for each time-out, the index of the entry it fired BEFORE. Time-outs during the tail use the index `moves.length`.
- Order within an entry: the clock first (time-outs crossed during `ms[i]`), then the entry itself. No entry may follow the round's end.

## Server checks (`bad_timer`, 422)

- Every delta is an integer ≥ 80 ms.
- The total elapsed time is ≤ the final limit (the base plus 15 s per time-out).
- The client's `timeouts` equal the recomputed crossings exactly.
- The wall clock since the round started is ≥ Σms + tail − 2 s.

## Rotation (server)

The rotation is deterministic from (player, chapter, level, round_no) and the player's seen history. `round_no` counts the player's 2.0.0 rounds for that chapter key. The candidates are the sets of the level window, at the highest level the content can deal. The deck takes `cap` of them in this order:

1. Due failures: sets of a failed round come back at `round_no ≥ failed + 2`, so within 3 rounds. Oldest failure first.
2. Unseen sets.
3. The least recently seen sets.

Ties are broken by a hash of (player, chapter, level, round_no, set_id). The seed is a hash of (player, chapter, level, round_no).

## Tuning 6 (sim targets; re-tuned 21 Dec)

Tuning 6 is the tuning-5 bands without the escalation ice, because the clock bounds a round. It adds the deck rules and the opening deal above. Band ice:

| band | every | thaw (× the 1.3 deck scale) |
|---|---|---|
| L1-30 | 2 | 26 |
| L31-70 | 2 | 31 |
| L71-100 | 2 | 48 |

**Sim player.** The W1 routing greedy (`features/match/sim.py`). It scores each swipe on completions, merges, traps, rescues, the facts' distance to their anchors and free cells, with a seeded tie-break. It swipes every **1.5 s ± 0.4 s** (the honest model) and idles 40 s once in 1 of 7 rounds. The 2.0.0 static-score greedy oscillated in place: all of its fails were 5 time-outs with 0 rescues. It is kept below as a comparison.

**Setup.** Frozen fixtures (phy, chem, 2- and 5-chapter), 200 seeds × 3 levels per band = 2,400 rounds per band. Invariants are checked after every step. The median is the elapsed time of *cleared* rounds as a share of the base limit.

| band | clear rate (target) | median cleared length | 2.0 s/swipe: clear, median | static greedy 1.5 s: clear, median |
|---|---|---|---|---|
| L1-30 | 0.85 (85%) | 0.52 | 0.78, 0.64 | 0.57, 0.64 |
| L31-70 | 0.62 (65%) | 0.61 | 0.54, 0.65 | 0.33, 0.60 |
| L71-100 | 0.44 (45%) | 0.52 | 0.38, 0.52 | 0.19, 0.37 |

Other results:
- 0 unfinished rounds and 0 invariant failures (orphans, cap, ambiguity, move-less), in every run.
- The opening fill is 0.56–0.60.
- The median deck is 6 / 8 / 10 facts by band. Real content averages 2.4 facts per set, so the budget usually trims to about 2 per set.
- The ice near these values is step-like: L31-70 at thaw 30 jumps to 0.83. The chosen values were confirmed on held-out seeds 101–200.

## Tests

- `golden_rules_v2.json` (re-recorded for the re-tune): 86 vectors in 8 categories (3★/2★/1★ clears, fail by lives, time-out, undo ok, hint ok, trap), exact on TS and Python.
- `--parity-gen-v2 200`: 800 random rounds, 800/800 identical TS↔Python.
- `--tune-v2 N` / `--sweep-v2 N probes.json` (`V2_POLICY`, `V2_SWIPE`): the tuning runs above.
- The 1.0.x goldens are unchanged.
