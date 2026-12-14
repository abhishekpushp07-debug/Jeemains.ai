# Phase 16: Watching live matches + Gangs and Gang Wars

Version: phase-16. Combines the planned Phases 16 and 17 (F-15, F-16). Watching and gangs share the "circle" (friends + gang mates) and the Gang War watch layout, so building them together is cheaper and safer. Builds on Phase 15 (`phase15/report.md`). Product rules: `../overview.md`.

Source of truth: JEELIVE reference `backend/duels.py` (`circle_of`, `can_watch`, `spectate`, `/duels/live`, `/duels/{did}/watch`, MAX_WATCHERS), `backend/gangs.py`, `backend/rooms.py` (`battle_sides`, `rival_gang_id`), `backend/social.py:147` (best-N team scoring), `backend/leagues.py` (gang record only), `frontend/src/rapid/LiveStrip.tsx`, `frontend/app/rapid/watch/[did].tsx`, `frontend/app/rapid/gang/new.tsx`, `gang/[gid].tsx`. Copy rules and copy text; reinterpret visuals in Wit Cards glass + `src/kit/`. All share text says **Wit Cards**.

Placement: the arena's Gang tab becomes **Gang & Friends** (Friends from Phase 15 plus My gangs). Cheer Squad levels (cup wins) come with Cups. Gang War all-time board comes with Leagues (Phase 21).

## Functional requirements

### Watching
- REQ-340 [state] While a friend or gang mate is in a live match, the system shall show "Live now (N)" in the arena with up to 8 cards ("LIVE"/"STARTING", score "a–b" or "NP", "A vs B" or "Gang1 vs Gang2", "{label} · Watch"), refreshed every 8 s.
- REQ-341 [state] While nobody in the circle is playing, the system shall hide the strip.
- REQ-342 [event] When the student taps a live card, the system shall open Spectator mode ("Live match" / "Gang War"), refreshed every 1.5 s, with "Starts in {n}s" or "LIVE NOW", each player's score, "{answered}/{total} cards", streak, last 8 answers as right/wrong dots, and the watcher count.
- REQ-343 [always] The system shall never send cards to watchers, and shall show "You are watching. Questions stay hidden so nobody can help from outside."
- REQ-344 [unwanted] If the student is not a player, friend of a human player, or gang mate, then the system shall refuse with "This match is not open to watch.".
- REQ-345 [unwanted] If 100 people already watch, then the system shall show "100 people are already watching this match. Try again in a moment.".
- REQ-346 [event] When the match finishes, the system shall show "{name} wins!" / "It's a tie!" / "{team} win the war!" / "The gangs are level" and stop refreshing.
- REQ-347 [always] The system shall exclude blocked players (either direction) from the circle.

### Gangs
- REQ-350 [event] When the student creates a gang ("Name and emblem"), the system shall save a name of 2–20 characters, one of 8 emblems (lion, eagle, thunder, crown, shield, dragon, wolf, rocket), the kind "Gang · friends" (max 20) or "Batch · class" (max 200), and make them leader.
- REQ-351 [unwanted] If the name is out of range, then the system shall show "Gang names are 2 to 20 characters.".
- REQ-352 [unwanted] If the name fails the profanity check (symbols stripped, look-alike digits mapped), then the system shall show "Please pick a different gang name.".
- REQ-353 [unwanted] If the student is already in 10 gangs, then the system shall show "You're already in 10 gangs. Leave one to start another.".
- REQ-354 [event] When a member adds friends, the system shall add them directly, skipping with "Not in your friends" / "Gang is full" / "Already in 10 gangs".
- REQ-355 [event] When someone opens a gang invite link or code, the system shall join them (batch: anyone; gang: must be a friend of a member).
- REQ-356 [unwanted] If a gang joiner is not a friend of any member, then the system shall show "Become friends with a member first: enter their Friend Code in Gang & Friends.".
- REQ-357 [unwanted] If the link is stale, full or the leader blocked them, then the system shall show "This invite link no longer works. Ask for a new one." / "This gang is full." / "You can't join this gang.".
- REQ-358 [event] When the leader leaves, the system shall make the longest-standing member leader, or close the gang if empty.
- REQ-359 [unwanted] If a non-leader edits, removes members or closes the gang, then the system shall show "Only the gang leader can do this.".
- REQ-360 [event] When the student opens a gang, the system shall show members (you first, then online), the W/L/T record, the top-10 members board, "Gang code {id} · rivals use it to find you", and "Last gang matches" (empty: "No gang match yet. Challenge the gang and start the rivalry!").
- REQ-361 [event] When a member reports a gang, the system shall store the report for the owner page.

### Gang Wars
- REQ-365 [event] When a member searches a rival gang by name or code and taps "CHALLENGE GANG", the system shall open a team room of up to 5 a side on the chosen scope; rivals need not be friends.
- REQ-366 [unwanted] If the rival gang is missing or empty, then the system shall show "Gang not found." / "That gang has nobody to battle yet.".
- REQ-367 [always] The system shall score each side by its best N scores, N = smaller side's size ("best {counted} of {players} count").
- REQ-368 [event] When a Gang War finishes, the system shall update both gangs' W/L/T once and pay every player once by Phase 14 rules.

## Quality requirements
```
Q-90  Tag: Privacy (someone else saw my stuff)
      Scale: watch/live responses that include cards or reach outsiders/blocked players; gang detail leaking invite code to non-members
      Meter: API probes, 20 cases
      Must: 0   Plan: 0
Q-91  Tag: Watch.Freshness
      Scale: seconds from a player's answer to the watcher's screen (median)
      Meter: 2 players + 1 watcher, 20 answers
      Must: 3   Plan: 1.5
Q-92  Tag: GangWar.Correctness (trust)
      Scale: wrong team winners, wrong best-N totals, double record updates or payouts
      Meter: 15 scripted wars incl. 3v5, 1v1, ties, forfeits
      Must: 0   Plan: 0
Q-93  Tag: Gang.Rules
      Scale: limit breaches (21st member, 201st batch member, 11th gang, leader-only actions by members)
      Meter: API probes
      Must: 0   Plan: 0
Q-94  Tag: Server.Load
      Scale: p95 ms of /watch with 100 watchers polling every 1.5 s
      Meter: load script, 60 s
      Must: 500   Plan: 150
Q-95  Tag: Layout/look
      Scale: cut or overlapping text on live strip, spectator duo/list/team layouts, gang create, gang page, gang search at 390×844 and 340×720, both themes
      Meter: automated + visual
      Must: 0   Plan: 0
```
