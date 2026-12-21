# Phase 94c: Match rounds 2.0 (timed levels) + the owner's "pyara" look

Version: phase-94c. This builds on 94b (game UI v4.2, squares and circles) and rules 1.0.1 (engine, API and server replay). The owner's references are in `phase94b/ref/`: `owner_ref_pink_L9.webp`, `owner_ref_pink_L17.webp` and `owner_ref_colourful.webp`.

## Owner decisions (21 Dec 2026)
- **Each level is a short timed round.** The time limit is **29 + L seconds**: L1 is 30 s, L17 is 46 s and L100 is 129 s.
- **Time running out** costs **1 life** and gives **+15 s**. The round fails only when all lives are gone.
- **Clearing a round** moves the chapter up **+1 level**. Failing leaves the level unchanged.
- **Look:**
  - **NEET:** the exact baby-pink world from the references: background water droplets and bubbles, faint flowing wave lines, a pink frosted board, glossy candy tiles, hearts, a big score, round TIME and MOVES badges, a "tiles left" bar with stars, and hint, undo and help buttons.
  - **JEE:** the same in every detail, except the pink is replaced by **very light teal**.
  - Everything else stays the same in both.
- **Motion:** "butter": soft, continuous, flowing tile movement, with no jank and nothing abrupt.

## Rules 2.0.0 (backend builder: engine TS + Python port + API)
- **Deck per round:**
  - Each round deals a finite deck of the anchor cap for its band: 3 anchors at L1–30, 4 at L31–70, 5 at L71–100. It also deals all of those anchors' verified facts, up to 5 each.
  - No other sets join mid-round.
  - The round is cleared when every dealt set is complete.
  - "Tiles left" means the deck's facts that are not yet absorbed.
- **Set rotation:**
  - The server picks the deck from the level window. It prefers sets this player hasn't seen in this chapter, then the least recently seen ones.
  - A set the player failed in their last round may return within the next 3 rounds (learning reinforcement).
  - Selection is deterministic from (player, chapter, level, round count), so replay stays exact.
- **Timer:**
  - The client logs per-move elapsed milliseconds.
  - A time-out is an event at a move index; it costs −1 life and adds 15 s.
  - The server verifies:
    - the deltas are monotonic, with each delta ≥ 80 ms;
    - total elapsed ≤ limit plus extensions;
    - every time-out happens exactly when the accumulated time crosses the current limit;
    - the server wall-clock between start and finish ≥ the summed time − 2 s.
- **Lives:** 5. A stuck board costs a life with a rescue, as in 1.0.1. A time-out costs a life and gives +15 s. Losing all 5 fails the round.
- **Ice and pressure** are re-tuned for rounds. Sim targets with the greedy player:
  - **Clear rate:** about 85% at L1–30, about 65% at L31–70 and about 45% at L71–100.
  - **Median round length:** about 40–70% of the time limit.
  - **Hard limits:** 0 frozen boards, 0 orphan tiles.
- **Undo:**
  - 1 free undo per round, which reverts the last move. Logged as `Z`.
  - It can't undo a trap or a life loss.
- **Hint:**
  - 1 per round. It makes one correct fact and its anchor glow. Logged as `H`.
  - Cost: −10 score. The score never drops below 0, so a hint used at score 0 leaves it at 0. Owner approved the UI on 21 Dec 2026 ("UI pass").
- **Stars, on clear:**
  - ★★★: no life lost and ≥ 50% of the time left.
  - ★★: cleared with ≤ 1 life lost.
  - ★: any other clear.
- **Score:** absorb, completion, combo and trap scoring as in 1.0.1, plus a time bonus on clear of +2 per whole second left.
- **Best:** the server stores the per-player, per-chapter best score.
- **Level update:** +1 on clear, 0 on fail, clamped to 1..100. Above a chapter's content ceiling, the highest valid window is dealt (as in 1.0.1).
- **Versioning:**
  - The rules version is 2.0.0.
  - 1.0.0 and 1.0.1 logs still replay byte-identically.
  - Goldens and TS↔Python parity hold for 2.0.0.
  - `RULES_v2.md` is served by `/rules?version=2.0.0`.
- **API:** `POST /sessions` returns `time_limit_s`, `deck_set_ids`, `round_no` and `best`. `finish` returns `stars`, `cleared`, `next_level`, `best` and the verified score.

## UI v5 (Expo specialist)
- **Theme:**
  - The exam theme drives the world: NEET is baby pink (`#FCE4EE` → `#F8C8DC` family) and JEE is light teal (`#E3F7F5` → `#BDEBE6` family).
  - Accents per theme: NEET berry/magenta; JEE deep teal/cyan.
  - The 9-colour tile palette is unchanged.
- **Background:**
  - A soft vertical gradient, faint flowing wave lines, and 10–16 translucent bubble droplets of varied size with specular highlights.
  - It is static or very slowly drifting. It is cheap to draw, with no per-frame JS.
- **HUD top row:**
  - "LEVEL n" with 5 glossy hearts below it (a lost heart is hollow or dim).
  - Centre: a small-caps "SCORE" label, a huge bold score number in the theme's deep accent, and "BEST n" below it.
  - Right: round glossy badges. TIME shows seconds with a ring depleting in purple; MOVES uses the magenta ring (deep teal in JEE).
- **HUD second row:**
  - A glossy round hint button with a bulb icon.
  - "n tiles left", with a gradient progress bar on a soft track and 3 stars (grey until earned) at its right end.
  - Undo (↺) and help (?) as white glass circles.
- **Board:**
  - A large rounded frosted container in the theme tint, with a white rim and a soft drop shadow.
  - 5×5 inset rounded-square cells, slightly darker than the container.
  - Tiles are as in v4.2: anchors are circles, facts are rounded squares, with glossy candy shading, a white symbol at top-left and specular speckles at top-right.
  - The anchor's fill count shows as a **gold pill badge** at top-right (×k, as in the reference).
- **Status line under the board:** an icon in a white glass circle, plus a small-caps title (TILE MOVED, MATCHED!, TRAP, LIFE LOST, +15s) and a one-line tip.
  - At L ≤ 20 the tip reads "Bring matching colours side to side".
  - At L ≥ 21 the tip reads "Match each fact to its formula".
- **Timer behaviour:**
  - The ring and seconds count down.
  - In the last 5 s the badge pulses softly.
  - On a time-out, a heart drains and a "+15s" bubble floats into the TIME badge.
  - The timer pauses while paused or on the help overlay, and when the app is in the background.
- **End of round:**
  - Cleared: a bubble burst, the stars fill one by one, then "Next level" (primary) and "Replay".
  - Failed: hearts are empty, "Try again" is offered, and the learned sets are still shown.
- **Motion ("butter"):**
  - Slides use spring physics (critically damped, no overshoot on slides) on the UI thread, with consistent velocity across distances.
  - Absorb: the fact flows and shrinks into its anchor with a soft squash-and-stretch and a ripple in the anchor's colour.
  - New tiles spawn with a gentle pop-in.
  - Nothing blocks input. Swipes queue at most 1 ahead.
  - Target: 0 dropped frames over 30 swipes on a 20+ tile board (Must ≤ 2), production build.
  - Reduce Motion: fades only.
- **Kept from earlier phases:** colour rules (hint colours at L ≤ 20, decoration only at L ≥ 21), the learned strip and peek, the trap toast, the ice crystal, vector arrows, the 12 px floor, the 340–430 widths plus tablet, the production gate, and the testIDs (plus `match-hud-time`, `match-hint`, `match-undo`, `match-help`, `match-stars`, `match-tiles-left`).

## Acceptance
These are the journeys in `phase94c/journeys.md`.
