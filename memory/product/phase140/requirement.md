# Phase 140: Match game: round time 300 s, the "wall" 60 % less, in every mode

Version: phase-140 (31 Dec 2026). Owner: "Tiles game mein time 300 second karo, and wall ko pure game mein 60 % kam karo."

Reading (interpreted):
- "Tiles game" = Match, the tile-pairing game.
- The round time becomes 300 seconds.
- "Wall" is the game's wall mechanic. Its size or pressure is cut by 60 %, so it becomes 40 % of today's value.
- "Pure game mein" = every Match mode, JEE and NEET: solo, practice rival, Quick Match, duels, Challenge a friend, Gang War, Cups, Boards and the daily rounds.
- The builder must first report what the wall is today and the exact numbers, so the change is applied to the right thing.

## Functional requirements
- REQ-14001 [always] Before changing anything, the system shall report today's round time, what the "wall" is, and every number that drives it, per mode.
- REQ-14002 [always] The system shall set the Match round time to 300 seconds in every mode, on server and client. The clock the student sees shows 5:00 at start.
- REQ-14003 [always] The system shall cut the wall by 60 % in every mode: each value that sets the wall's size, speed or pressure becomes 40 % of today's. If the wall has several numbers, the builder reports how the 60 % was applied (interpreted).
- REQ-14004 [always] The system shall store a rules version on every new round, so rounds under the old and new rules can be told apart.
- REQ-14005 [always] Saved replays and finished rounds shall keep the rules they were played with.
- REQ-14006 [always] Head-to-head modes (duels, Challenge a friend, Gang War, Cups) shall give both sides the same rules. A round started under the old rules finishes under the old rules.
- REQ-14007 [where] Where a leaderboard or Boards ranking mixes rounds, the system shall report whether old and new scores remain fair to compare. If not, it shall start the new rules with a fresh board period or show the rules version (interpreted).
- REQ-14008 [always] The system shall update the golden vectors on purpose for the new numbers, with a written diff of the old and new values. All other scoring stays the same.
- REQ-14009 [always] The system shall keep the look, the motion, the Phase 137 crash fixes and the Phase 138 chapter chooser unchanged.
- REQ-14010 [always] (owner, 31 Dec, after seeing the score mix) The time bonus shall never exceed the points earned from correct pairs in that round: time_bonus = min(2 × leftover seconds, pair points). A round with no pair points gets no time bonus. Applies to rules 3.0.0 / tv7, which has not been published yet.
- REQ-14011 [always] (owner, 31 Dec) The game stays easy. The 300 s clock and the 60 % smaller wall are kept as they are.

## Quality requirements
```
Q-14001  Tag: Rules.Applied
         Scale: Match modes where the round time ≠ 300 s or the wall ≠ 40 % of today's values
         Meter: backend tests per mode + one browser round
         Must: 0
         Plan: 0
Q-14002  Tag: Rules.Integrity
         Scale: replays or finished rounds whose result changes after the rule update
         Meter: replay test on stored rounds
         Must: 0
         Plan: 0
```
