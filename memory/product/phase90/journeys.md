# Phase 90 journeys: Match POC

All game journeys run on the preview build with dev routes on (`/match-lab`).

- id: JRN-9001
  steps: Open /match-lab, choose Laws of Motion, level 10, seed 1, and start.
  expected: A 5×5 board of droplet glass tiles appears with 3 anchor tiles (formula/concept, visibly the "big" droplets) and a few fact tiles, plus a HUD showing score 0, level 10, moves 0 and 5 lives.

- id: JRN-9002
  steps: Swipe in a direction that brings a fact into its own anchor.
  expected: All tiles slide smoothly, the fact flows into the anchor with a droplet-merge, the anchor's liquid level rises (e.g. 1/3), and one new tile appears.

- id: JRN-9003
  steps: Line up two facts of the same anchor and swipe so both reach it in one move.
  expected: Both are absorbed in that move, and a combo is shown and scored.

- id: JRN-9004
  steps: Fill an anchor with all its facts.
  expected: A light water-ripple splash clears the anchor, the score jumps, and a "learned" toast shows the anchor with all its facts for about 1.6 s. Tapping dismisses it, and you can keep swiping while it shows.

- id: JRN-9005
  steps: Swipe a fact into a different anchor (or into another fact).
  expected: The tile stops next to it with a small wobble, nothing merges and no score is given.

- id: JRN-9005a
  steps: At level 60, push a fact into its designated look-alike trap anchor (the debug overlay marks traps).
  expected: The fact frosts over, can't move or merge for 3 moves, and a correction toast says where it really belongs and why. The score drops a little. At level 20 the same contact is just a harmless bump.

- id: JRN-9005b
  steps: Start the same chapter at level 10, then at level 70, and compare the facts shown for the same anchor.
  expected: Level 10 shows the basic facts (e.g. a unit or the vector form). Level 70 shows deeper facts for the same anchor (e.g. conditions, special cases), with no basics.

- id: JRN-9005c
  steps: Play until a question anchor appears.
  expected: Its one answer bead merges into it with a small "splash of 2", and the learned toast shows the question and answer.

- id: JRN-9006
  steps: Swipe in a direction where nothing can move.
  expected: Nothing happens: no new tile, and the move count doesn't change.

- id: JRN-9007
  steps: Keep playing badly until the board is full with no merge possible.
  expected: One of the 5 life droplets dims, at least 5 tiles evaporate (oldest facts first, and never a fact left without its anchor), and the cleared sets briefly show their correct pairings. The game continues.

- id: JRN-9007a
  steps: Keep getting stuck until all 5 lives are gone.
  expected: Only the 6th stuck board ends the game. The results panel shows the final score, completed sets (each anchor with its facts), unfinished sets and the 5 lives used.

- id: JRN-9008
  steps: Start Laws of Motion at level 60.
  expected: 4 anchors are active at once, and none of the tiles shown is levelled below 35 (the lab's debug overlay shows each tile's level).

- id: JRN-9009
  steps: Start Chemical Bonding and Molecular Structure at level 20.
  expected: The anchors are formulas or concepts (e.g. "VSEPR", "Bond order = ½(Nb − Na)"), the facts are their shapes, angles, examples or conditions, and it plays the same way.

- id: JRN-9010
  steps: Play 30 swipes with merges on the production web build at 390×844 with a performance trace.
  expected: Slides and merges look smooth, with at most 2 dropped frames.

- id: JRN-9011
  steps: Turn on Reduce Motion and play.
  expected: Tiles jump to place and fade without slide or ripple motion, and the game still works.

- id: JRN-9012
  steps: Run the headless engine checks: the golden vectors, 1,000 replay pairs and 1,000 random games per pilot chapter.
  expected: Every replay matches exactly, there are 0 orphan facts, and no move ever spawns a tile on a full board.

- id: JRN-9013
  steps: Call GET /api/match/v1/pilot/sets?chapter=jee-phy-11-laws-of-motion.
  expected: The pilot sets come back read-only. Each has an anchor, 2–5 facts, levels, the learned line, source card ids that resolve to live cards, and source quotes.

- id: JRN-9014
  steps: Run the fit script over every pilot tile, at 340 and 430 wide.
  expected: 0 overflows; every tile fits in 4 lines at 12 px or larger.

- id: JRN-9014a
  steps: On a short phone viewport (360×640), start a game, then swipe up and down on the board and scroll the page outside it.
  expected: Swipes on the board always move tiles and never scroll the page. Dragging outside the board scrolls to the HUD, the learned panel and the results. Long-pressing a tile shows its full text.

- id: JRN-9015
  steps: Review a 30-set sample sheet (15 per chapter) against the source cards.
  expected: Every fact is correct and stated in its source card, every tile reads clearly, and no fact could fit another anchor in the same game.

- id: JRN-9016
  steps: Open the production web build and try /match-lab.
  expected: The route isn't reachable, and Home (Stories rings), Chapter Stories, the Important deck, Rapid Fire, Rank and Colleges behave exactly as before.

- id: JRN-9017
  steps: Check the wc_spend ledger for the match-pilot bucket.
  expected: The total is $1.50 or less, and the pilot report shows sets per chapter, cost per accepted set, rejection reasons and the level spread.
