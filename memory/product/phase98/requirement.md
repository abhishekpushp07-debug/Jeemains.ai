# Phase 98 (Match W9): Learning depth

Version: phase-98. Builds on phases 95–97: solo timed rounds, server replay, the results screen (LEARNED / NOT FINISHED / TRAPS), the Peek sheet, the long-press Hold view, one hint per round, Coach, and "Open card" to the source Wit Card.

Product, personas and Match rules are in [overview](../overview.md).

## Goal
Every round should teach, not just score. This phase does four things:
- The student can open the source Wit Card for anything they missed or got wrong.
- Sets a student struggles with come back for revision on a schedule.
- A student can report a wrong or unclear tile.
- Content the class keeps reporting is paused, so it stops being served, until it has been reviewed.

## Decisions (CTO, 22 Dec 2026)
- **Server truth.**
  - Per-fact outcomes (trapped / left unfinished / merged right) are computed from the server replay of the verified log, never from client claims.
  - They are stored per player in `match_fact_stats` and `match_set_srs`.
  - Unverified rounds teach nothing to the scheduler.
- **Revision schedule.** It uses Leitner boxes per set, with box intervals of 1 / 3 / 7 / 16 / 35 days (IST dates).
  - A set enters box 1, due tomorrow, when the student traps one of its facts or leaves it unfinished in a verified round.
  - Completing the set with no trap in a later verified round moves it up one box.
  - A trap or an unfinished result moves it back to box 1.
  - Completing it out of box 5 graduates the set, so it leaves the queue.
  - (interpreted: a standard Leitner scheme)
- **Revise round.** A "Revise" entry in Match setup shows the due count ("Revise · 12 sets due").
  - Starting it plays a normal Rules 2.0.0 round at the student's level for those chapters.
  - The server deck is built from due sets first, oldest due first, topped up from the normal window.
  - Everything else is unchanged: rules, replay verification, rewards and caps.
  - A config field `revise: true` is pinned in the session.
- **Review links.** Every NOT FINISHED and TRAPS row on the results screen gets "Open card", using the existing `/cards` route and chooser. A TRAPS row opens the card of the set the fact actually belongs to.
- **Add to Important.** Each LEARNED, NOT FINISHED and TRAPS row gets a star. It adds the set's source card to the student's existing Wit Cards Important deck (marks `fav_cards`, account-synced). This uses the existing star list, unchanged, and needs no new deck.
- **Learned moment.** When a set completes, a small "Learned" card shows over the board edge for 1.8 s: the anchor, the why line and the source card title.
  - It never blocks a swipe and never pauses the clock. Tapping it opens the Peek after the round, not during it.
- **Low-level nudge.**
  - On levels 1–10 only: after 8 s with no swipe, one gentle pulse highlights a direction that makes progress. It is free and at most once per round.
  - It is not the paid hint and is not logged as a move.
  - The engine replay is unaffected: it is UI only, from client-side engine state.
- **Report a tile.**
  - From the long-press Hold view and from any results row: "Report".
  - Reasons: "Wrong fact", "Matched to the wrong formula", "Typo or symbol problem", "Unclear", "Other", plus an optional note of up to 200 characters.
  - Stored in `match_reports`.
  - One report per player per tile. At most 20 reports a day per player.
  - The confirmation reads: "Thanks — we'll check this tile."
  - **Auto-pause.** When 3 distinct real players report the same tile, its set is paused from all new decks (`match_paused_sets`) until reviewed. Reports from test players never count.
  - **Owner review CLI** (no admin UI in W9): `python -m features.match.reports list|show|resolve <set> keep|retire`. "keep" un-pauses; "retire" retires the set through the existing importer path. Fixing a tile goes through the existing grounded regate flow.
- No LLM spend in this phase ($0). The W10 audit will use the reports.

## Functional requirements
- REQ-9801 [event] When a verified round is finished, the system shall store per-fact outcomes (merged / trapped / unfinished) for that player from the server replay.
- REQ-9802 [unwanted] If a round is not verified, then the system shall store no outcomes for it.
- REQ-9803 [event] When a verified round traps a fact of a set or leaves the set unfinished, the system shall put that set in revision box 1, due the next IST day.
- REQ-9804 [event] When a verified round completes a due set with no trap, the system shall move the set up one box (1/3/7/16/35 days).
- REQ-9805 [event] When a set in box 5 is completed with no trap, the system shall graduate it out of the revision queue.
- REQ-9806 [state] While a student has due sets for the chosen chapters, Match setup shall show "Revise · N sets due".
- REQ-9807 [event] When the student starts a Revise round, the system shall deal due sets first (oldest due first), topped up from the normal window.
- REQ-9808 [unwanted] If no sets are due, then the Revise entry shall read "Nothing to revise — nice!" and be disabled.
- REQ-9809 [always] Every NOT FINISHED and TRAPS row on the results screen shall offer "Open card" for the set's source card.
- REQ-9810 [unwanted] If a source card can't be resolved, then that row shall show "Card unavailable" instead of a dead button.
- REQ-9811 [event] When the student taps the star on a results row, the system shall add the source card to their Important deck.
- REQ-9812 [event] When a set completes during play, the system shall show the "Learned" card for 1.8 s without blocking input.
- REQ-9813 [optional] Where the level is 1–10, the system shall pulse one progressing direction after 8 s idle, at most once per round.
- REQ-9814 [event] When a student submits a tile report, the system shall store it and show "Thanks — we'll check this tile."
- REQ-9815 [unwanted] If the student has already reported that tile, then the system shall show "You already reported this tile".
- REQ-9816 [unwanted] If the student has sent 20 reports today, then the system shall refuse with "Report limit reached for today".
- REQ-9817 [event] When 3 distinct real players have reported the same tile, the system shall pause its set from new decks.
- REQ-9818 [event] When the owner resolves a paused set as keep, the system shall return it to decks.
- REQ-9819 [event] When the owner resolves a paused set as retire, the system shall retire it through the importer path.
- REQ-9820 [always] Rapid Fire, solo Match scoring, rewards, duels and group play shall behave exactly as in phase 97.
- REQ-9821 [always] New routes shall be documented under `match-v1-learning` in OpenAPI.

## Quality
```
Q-9801 Tag: Truth.Outcomes     Scale: outcome rows that differ from server replay     Meter: tester replays 30 verified rounds and diffs them       Must: 0   Plan: 0
Q-9802 Tag: Schedule.Correct   Scale: box/due mismatches against the Leitner rule     Meter: unit sims over 60 IST days, 200 sets                   Must: 0   Plan: 0
Q-9803 Tag: Play.NoBlock       Scale: swipes dropped while the Learned card shows     Meter: browser, 20 completions                                Must: 0   Plan: 0
Q-9804 Tag: Review.Links       Scale: results rows with a working Open card           Meter: tester over 10 rounds with traps/unfinished            Must: 100%   Plan: 100%
Q-9805 Tag: Reports.Abuse      Scale: sets paused by fewer than 3 real reporters      Meter: scripted spam from 1 player plus test players          Must: 0   Plan: 0
Q-9806 Tag: Speed.Revise       Scale: ms to show the due count on setup               Meter: browser p95 over 10 loads                              Must: ≤ 800   Plan: ≤ 300
```
