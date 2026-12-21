# Phase 90: Match POC (portable engine, droplet board feel test, content pilot)

Version: phase-90. Delivers the first slice of F-55, F-57 and F-58. Product context: [overview](../overview.md) (Features F-55–F-58, Match roadmap).

## Goal
Prove the two risky parts before building the full game:
1. Does the match-merge 2048 game feel fun, smooth and light on a phone?
2. Can we cut our verified cards into tile-sized formula ↔ fact sets that are correct, grounded and levelled, at an acceptable cost?

Nothing a student sees today changes in this phase. The game lives only at a preview-only dev route.

## Owner's intent (20 Dec 2026, paraphrased)
- Every story becomes a 2048-style tile game. Tiles carry a formula or a very small question, and other tiles carry the matching facts.
- Merge up to 5 facts into one formula, "a blast of 6".
- Simple and very light: water droplets, iPhone-style glass tiles, no 3D blasts. **The content matters most:** students should learn formulas and facts easily, in a fun way.
- Subject → chapters (one, several or all) → a level from 1 to 100. Someone starting at 60 shouldn't get basic facts, and the last level per chapter is remembered.
- Build it so the concept AND the content can be transferred as an API and a standalone game.
- The CTO decides everything else.

## CTO decisions
- **Name:** Match. The owner renamed it from "Wit Drop" on 20 Dec 2026. The code namespace is `match` (src/match, backend features/match, /api/match/v1, collections `match_*`). The master design is /app/memory/product/witdrop/PLAN.md (the path keeps the old codename).
- **Fact pools (PLAN §1.4):** each anchor holds a pool of up to 10 levelled facts. A game draws ≤5 of them from the level window, so the same anchor teaches deeper facts at higher levels.
- **Traps (PLAN §1.3):** a fact may name one look-alike "trap" anchor plus a correction, mined from the card's own `trap` field. Pushing the fact into its trap anchor turns it to FROST for 3 moves (estimate) and shows the correction. No traps below level 30. Ordinary non-matching contact stays a harmless bump.
- **Question pairs:** a question anchor (tile-sized, from served Rapid Fire questions) with one answer bead, a "splash of 2". The pilot uses 10 per chapter.
- **Rules v0:**
  - **Board:** 5×5 (owner, 20 Dec 2026: "4×4 is less"). The engine keeps R×C configurable. The board runs nearly edge to edge, and tiles may be portrait up to 1:1.5.
  - **Move:** a swipe slides every tile as far as it can (2048 physics).
  - **Merging:** a FACT tile merges only into its own ANCHOR tile, whichever of the two moves. One anchor may absorb several facts in one move (a combo).
  - **Completion:** an anchor that has absorbed all its facts (2–5) completes. A "splash" (light 2D water ripple) removes it and adds to the score, and a short "learned" toast shows the anchor and its facts without blocking play.
  - **No merge:** a fact meeting another fact, another anchor, or a wrong anchor stops adjacent with a gentle bump.
  - **Spawning:** after each move that changed the board, 1 tile spawns.
  - **Game over:** each game has **5 lives** (owner, 20 Dec 2026). A stuck board (full, no merge possible) costs one life and triggers a rescue that clears cells. The game ends only when a stuck board happens with 0 lives left.
- **Spawning must be solvable:** never spawn a fact whose anchor isn't on the board.
- **Active anchors by level:** 2 at levels 1–30, 3 at 31–70, 4 at 71–100 (estimate, tuned later).
- **Level window:** at level L, the content used is levelled within [L−20, L+10] (estimate). Below L−25 is never used.
- **Engine portability:** a pure TypeScript module with zero React/RN/Expo imports. It's deterministic: state = f(seed, content, moves). It lives in its own folder so it can be lifted out as a package later. Python parity comes in Phase 91.
- **Pilot chapters (both JEE, since JEE ships first):** JEE Physics "Laws of Motion" (`jee-phy-11-laws-of-motion`, 104 live cards, 92 with a formula, formula-heavy) and JEE Chemistry "Chemical Bonding and Molecular Structure" (`jee-chem-11-chemical-bonding-and-molecular-structure`, 166 live cards, 80 with a formula, a fact + formula mix).
- **Pilot budget:** a new approval bucket `match-pilot`, cap $1.50, inside the $500 global cap, with the usual canary, guards and preview-only gate. Model: the pipeline's existing draft model (Gemini 3 Flash) and a strong verifier (Gemini 3.1 Pro), as in the content lanes.

## Content set (pilot schema v0)
`{set_id, chapter_id, subject, exam[], kind (formula|concept|process|structure|question|value), anchor: {text, level, why ≤140 chars}, fact_pool: [{fact_id, text, level, level_reason, type (unit|dimension|symbol|condition|consequence|example|value|site|product|cause|answer|other), trap?: {anchor_set_id, correction ≤100 chars}, source_quote}] (2–10; a game uses ≤5), lookalike_key?, source_card_ids[], source_quotes[], status:"pilot"}`

- REQ-9039 [event] When a game starts at level L, the engine shall draw each anchor's facts (at most 5) from its fact pool within the level window, so higher levels show deeper facts for the same anchor.
- REQ-9040 [event] When a fact moves into its designated trap anchor, the engine shall turn it to FROST (immovable, unmergeable) for 3 moves (estimate), emit a trap event with the correction, and apply −20 score (estimate).
- REQ-9041 [state] While the level is below 30, the engine shall use no trap data.
- REQ-9042 [event] When the pilot runs, the system shall also build 10 question ↔ answer pairs per pilot chapter from served Rapid Fire questions linked to that chapter, shortened to tile size, verified against the question's own answer and explanation.

## Functional requirements
Engine (pure TS, `src/match/engine/`)
- REQ-9001 [always] The engine shall represent a board of R×C cells (default 5×5, configurable) holding anchor and fact tiles, using no React, React Native or Expo import.
- REQ-9002 [event] When a move (up, down, left or right) is applied, the engine shall slide every tile as far as it can in that direction, in 2048 order (the nearest tile to the wall moves first).
- REQ-9003 [event] When a fact tile slides into the cell beside its own anchor in the move direction, the engine shall merge it into that anchor and increase the anchor's absorbed count.
- REQ-9004 [event] When an anchor slides into the cell beside one of its own facts in the move direction, the engine shall merge that fact into the anchor.
- REQ-9005 [event] When one move brings several of an anchor's facts into it, the engine shall absorb all of them in that move and record a combo of that size.
- REQ-9006 [unwanted] If a tile meets a non-matching tile, then the engine shall stop it adjacent without merging and mark a bump event for the UI.
- REQ-9007 [event] When an anchor has absorbed all its facts, the engine shall remove it, emit a completion event with the set and combo, and add score = 10 × (facts + 1) × combo multiplier (estimate).
- REQ-9008 [event] When a move changes the board, the engine shall spawn exactly 1 tile in a random empty cell using the seeded RNG.
- REQ-9009 [unwanted] If a move changes nothing, then the engine shall spawn no tile and count no move.
- REQ-9010 [always] The engine shall spawn a fact only while its anchor is on the board.
- REQ-9011 [always] The engine shall keep the number of active anchors within the level's cap: 3 at levels 1–30, 4 at 31–70, 5 at 71–100 on 5×5 (estimate).
- REQ-9012 [always] The engine shall never place two facts that read identically, or that could fit two anchors on the board at once (interpreted: uses each set's `lookalike_key` and exact-text checks).
- REQ-9013 [event] When the board is full and no move can merge while lives remain, the engine shall remove one life and run a rescue that clears at least 5 cells (estimate). The rescue takes the oldest facts first. If it clears an anchor, it clears that anchor's facts too, so no orphan is ever left. It emits a rescue event listing the cleared sets, and their rating outcome counts as unfinished.
- REQ-9013a [always] The engine shall start every game with 5 lives and not refill them during the game (v0).
- REQ-9013b [event] When the board is full and no move can merge with 0 lives left, the engine shall end the game with final score, completed sets, unfinished sets and lives used.
- REQ-9013c [always] The engine's rescue shall be deterministic (same seed + moves → same cleared cells).
- REQ-9014 [always] The engine shall be deterministic: the same seed, content and move list produce byte-identical state and events.
- REQ-9015 [always] The engine shall choose content for level L only from sets and facts levelled within [L−20, L+10], never below L−25 (estimate).
- REQ-9016 [unwanted] If the level window holds too few sets, then the engine shall widen it upward first and report the widening in the session summary.

Content pilot
- REQ-9017 [event] When the pilot runs, the system shall build sets for the 2 pilot chapters only from their live, non-hidden Wit Cards (and their own text fields), recording source card ids and source quotes.
- REQ-9018 [always] The system shall accept a fact only if a strong verifier confirms it is stated in or strictly entailed by its source card text and is correct.
- REQ-9019 [always] The system shall accept tile text only if it fits a 5×5 tile at 340 wide and at 430 wide in at most 4 lines at ≥12 px, measured with the app's own font metrics. Tiles may be portrait up to 1:1.5 (owner, 20 Dec: content and fun come before fitting one screen). Tile text should be short and punchy (about ≤28 characters), with the full wording in the long-press peek.
- REQ-9019a [always] The lab page shall scroll vertically outside the board (HUD, learned panel, results) and the board may extend past the first screen on short phones.
- REQ-9019b [always] Swipes that start on the board shall always be game moves and shall never scroll the page.
- REQ-9019c [event] When the student long-presses a tile, the lab shall show a peek with the tile's full text, so tile text can stay short.
- REQ-9020 [always] The system shall give each set and each fact a level 1–100 with a one-line reason, from signals: class 11 vs 12, Asked-in PYQ, Beyond NCERT, fact subtlety and the model's judgement (interpreted).
- REQ-9021 [always] The system shall reject sets where any fact could belong to another set in the same chapter, or mark them with a shared `lookalike_key` (interpreted).
- REQ-9022 [always] The system shall run the existing number gate, text gate and dedup on pilot sets.
- REQ-9023 [always] The system shall store pilot sets in a new `match_sets` collection with `status:"pilot"`, touching no existing collection.
- REQ-9024 [always] The system shall serve pilot sets read-only at `GET /api/match/v1/pilot/sets?chapter=<id>`, listed in /api/openapi.json.
- REQ-9025 [always] The system shall keep pilot spend ≤ $1.50 and write a pilot report: sets made, facts per set, rejection reasons, cost per accepted set, level spread.

Lab board (preview only)
- REQ-9026 [always] The system shall expose a lab route `/match-lab` only when `EXPO_PUBLIC_DEV_ROUTES=1`, unreachable in production builds (same pattern as `/design-lab`).
- REQ-9027 [always] The lab shall offer chapter (the 2 pilots), level (1–100) and seed choice, then a board.
- REQ-9028 [always] The lab shall render tiles as light water-droplet glass: subject tint, gradient + specular highlight, no per-tile blur view, no 3D.
- REQ-9029 [always] The lab shall show each anchor's absorbed progress as a liquid level rising inside it (k of n).
- REQ-9030 [event] When the student swipes, the lab shall animate the slide in ≤120 ms (estimate).
- REQ-9031 [event] When a merge happens, the lab shall show a droplet-coalesce animation of ≤220 ms.
- REQ-9032 [event] When an anchor completes, the lab shall show a light 2D ripple splash of ≤450 ms and the "learned" toast for about 1.6 s, dismissable by tap, without blocking moves.
- REQ-9033 [event] When a bump happens, the lab shall show a ≤150 ms wobble.
- REQ-9034 [state] While Reduce Motion is on, the lab shall replace motion with instant moves and fades.
- REQ-9035 [always] The lab shall show a HUD: score, level, moves, completed count and 5 life droplets.
- REQ-9035a [event] When a life is lost, the lab shall dim one life droplet, show a light "evaporate" fade on the cleared tiles (≤400 ms), and flash the cleared sets' correct pairings for about 1.5 s without blocking play.
- REQ-9036 [event] When the game ends, the lab shall show a results panel: score, completed sets (anchor + facts) and unfinished sets.
- REQ-9037 [always] The system shall leave Home, Stories rings, Chapter Stories, the Important deck, Rapid Fire, Rank, Colleges and every existing route and testID unchanged.
- REQ-9038 [always] The system shall add no new runtime library (reanimated 4.7.1 and gesture-handler 3.3.0 are already present).

## Quality requirements
```
Q-9001 Tag: Engine.Determinism
       Scale: mismatches between two replays of the same seed + moves
       Meter: 20 golden vectors + 1,000 random replay pairs, headless
       Must: 0
       Plan: 0
Q-9002 Tag: Engine.Solvability (it's broken)
       Scale: orphan facts (a fact on the board whose anchor isn't on the board) across 1,000 headless random games per pilot chapter
       Meter: simulation script
       Must: 0
       Plan: 0
Q-9003 Tag: Content.Correctness (it lost my trust)
       Scale: wrong or ungrounded facts in a 30-set manual sample (15 per chapter) checked against source cards
       Meter: orchestrator review of the sample sheet
       Must: 0
       Plan: 0
Q-9004 Tag: Content.Fit
       Scale: tiles overflowing 4 lines at 12 px in their tile (up to 1:1.5 portrait, 5×5) at 340 or 430 wide
       Meter: fit script over all pilot tiles
       Must: 0
       Plan: 0
Q-9005 Tag: Content.Yield
       Scale: accepted sets per chapter
       Meter: pilot report
       Must: ≥ 25 per chapter (estimate)
       Plan: ≥ 40
Q-9006 Tag: Cost.PerSet
       Scale: $ per accepted set
       Meter: wc_spend ledger, match-pilot bucket
       Must: ≤ 0.02 (estimate)
       Plan: ≤ 0.008
Q-9007 Tag: Feel.Smoothness (it's slow)
       Scale: dropped frames during 30 swipes with merges, production web build 390×844
       Meter: performance trace, 3 runs
       Must: ≤ 2 per 30 swipes
       Plan: 0
Q-9008 Tag: Feel.Fun (subjective, owner's key ask)
       Scale: orchestrator play-test of 3 games per chapter; would a student play again?
       Meter: written feel notes + screenshots
       Must: the rules are clear in 30 seconds without a tutorial at level 1
       Plan: "one more game" pull
Q-9009 Tag: Weight
       Scale: KB added to the app bundle by the engine + lab (excluding content)
       Meter: bundle diff
       Must: ≤ 120 KB (estimate)
       Plan: ≤ 60 KB
```

## Decision log: game pressure (20 Dec 2026)
The real-content sims showed that a 5×5 board can never fill from active-set facts alone. The tile ceiling is about 11–16, so lives never mattered. The orchestrator decided as follows:
- **A. Ice droplets (built, $0):** frosted blocker droplets with no text. They are seeded and spawned per level band and thaw after N moves. They take up cells, so the board can get stuck. They never merge, never carry content and never create an orphan. They are tuned in sim to the band targets: L10–30 greedy rescue in 10–30% of games, game over under 5%; L31–70 rescue 40–70%, game over 10–25%; L71–100 game over 30–50%.
- **B. Look-alike seating from L31 (built, $0)**, so traps actually fire.
- **C. Paid high-level content: bucket `match-pilot3`, cap $1.50.** It adds verified L60–100 sets and look-alike pairs above L35 for the two pilot chapters, under the same verified-only gate.
- **D. Board size by band:** rejected; it is not enough on its own.
- **Result:** match-pilot3 spent $0.8447 and is now closed. Chemistry gained 8 sets at L60–90; Physics gained only 1 at L71+, because its advanced source material is limited.
- **Physics above L70 (decided):** the picker gets no cap. Above a chapter's content ceiling, the game deals that chapter's highest valid window, while pressure still follows the chosen level. The API exposes `content_ceiling`. Advanced Physics source cards are deferred to the later JEE content phases.
- **Traps (decided):** the ≥50% target is retired for now. Traps fire only where a fair, verified pair exists.
- **Stuck rule (fix):** a board is stuck when no direction changes anything, not just when it is full. Ice must never cause a freeze with no moves.

- 21 Dec (root, W1 close): tuning v4 adds derived per-chapter ice (one formula from window size, no chapter constants), escalation with a "game ends within 1,000 changed moves" invariant, a lab why line on learned-panel rows, and a debug label showing the effective cap and content ceiling. $0. Evidence: `w1_close_tv4.md`.
