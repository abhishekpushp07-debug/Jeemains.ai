# Phase 15: Quick Match, friend duels, friend codes, match rooms, bots

Version: phase-15. Builds on Phases 13–14 (`phase13/report.md`, `phase14/report.md`). Product rules: `../overview.md` (F-14).

**Goal:** students play live 1-vs-1 and group matches. Quick Match pairs with a stranger or a practice rival, friends add each other by Friend Code, duel by code, and challenge up to 4 friends to a 3-minute match room. Paid with the Phase 14 reward rules.

Source of truth for rules and copy: JEELIVE reference `backend/duels.py`, `rooms.py`, `social.py`, `shop.py` (rival_profile, RIVAL_NAMES), `frontend/app/rapid/duel.tsx`, `src/rapid/MatchResult.tsx`, `MatchParts.tsx`, `FriendCodeBox.tsx`, `ChallengeBanner.tsx`, `ArenaWait.tsx`, `GangTab.tsx`, `social.ts`. Copy rules, reinterpret visuals in Wit Cards glass + `src/kit/` (radar sweep for "Finding a rival…", swipe actions, glass toasts). Brand in all share copy is **Wit Cards**, never JEELIVE.

Placement: the arena's "Gang" tab opens a **Friends** page in this phase (Friend Code, friends list, add, challenge, duel). Gangs and squads come in Phase 17; watching matches in Phase 16.

## Functional requirements

### Quick Match
- REQ-290 [event] When the student taps Quick Match, the system shall pair them with the oldest waiting Quick Match of the same exam, scope and card count created in the last 120 s whose host was seen in the last 6 s.
- REQ-291 [unwanted] If no match is waiting, then the system shall create a waiting match showing "Finding a rival…" and "A practice rival steps in if nobody is free." with a radar sweep.
- REQ-292 [state] While nobody has joined after 5–7 s, the system shall seat a practice rival (Phase 14 bot rules, name/avatar from a Wit Cards rival name list).
- REQ-293 [unwanted] If the server is busy, then the system shall show "The arena is packed!" and "Getting you a seat in {n} s…" and retry.
- REQ-294 [always] The system shall start both players on the same server-timed `start_at` after a short entry show, with `ends_at = start_at + cards × 22 s + 30 s`.
- REQ-295 [state] While a match is live, the system shall show each opponent's score within 1 s by a live connection, falling back to polling every 2.5–3.5 s.
- REQ-296 [always] The system shall measure answer time on the server, capped at 21 s.
- REQ-297 [unwanted] If an answer is out of order, then the system shall reject it with "Answer cards in order.".
- REQ-298 [unwanted] If an answer arrives after the match closed, then the system shall reject it with "This duel is not accepting answers.".
- REQ-299 [always] The system shall withhold answers, explanations and formulas from match cards until the match finishes.

### Results
- REQ-300 [always] The system shall decide human matches by score, then lower total time ("Equal score. The faster player takes it."), then "IT'S A TIE".
- REQ-301 [unwanted] If a player leaves ("Leave the match?" → "Leave match"), then the system shall mark them as the loser with no diamonds, show the opponent "{name} left. Finish your cards to take the win!", and show "{name} left the match." on the result.
- REQ-302 [event] When the student finishes before the opponent, the system shall show "Waiting for {name} to finish…".
- REQ-303 [event] When a match finishes, the system shall pay every player once by the Phase 14 rules (win needs ≥ 5 correct), even players who never return.
- REQ-304 [event] When a match finishes, the system shall show "VICTORY" / "IT'S A TIE" / "GOOD FIGHT", the opponent row, "Review N missed cards", and list the match in Battles.

### Friends and Friend Codes
- REQ-310 [always] The system shall give every player an 8-character Friend Code from `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, shown as "XXXX XXXX".
- REQ-311 [event] When the student enters a friend's code, the system shall preview the owner then make both friends at once.
- REQ-312 [unwanted] If the code is the student's own, then the system shall show "That's your own code! Share it with a friend.".
- REQ-313 [unwanted] If the code does not exist, then the system shall show an error without adding anyone (interpreted).
- REQ-314 [event] When the student taps Copy or WhatsApp share, the system shall share "Add me on Wit Cards Rapid Fire and let's see who is faster! My Friend Code: {code} …" (interpreted: brand changed).
- REQ-315 [always] The system shall list friends online first (online = seen in last 60 s), max 500 friends.
- REQ-316 [state] While the friends list is empty, the system shall show "No friends yet. Send your Friend Code on WhatsApp, or enter a friend's code above."
- REQ-317 [event] When a friend is removed or blocked, the system shall drop them from the list and refuse their duels.
- REQ-318 [state] While the student is a guest, the system shall require "Save your progress" sign-in before Friend Codes, duels and rooms (interpreted).

### Friend duel by code
- REQ-320 [event] When the student creates a friend duel, the system shall show a 6-character code (A–Z without O, I, plus 2–9) valid 30 minutes, with "Start now" to call a practice rival.
- REQ-321 [event] When a friend joins with the code, the system shall start the duel for both.
- REQ-322 [unwanted] If the code is invalid, used or expired, then the system shall show "This code is invalid, already used, or expired.".
- REQ-323 [unwanted] If the joiner is not a friend, then the system shall show "Duel codes are only for friends. Add this player with their Friend Code first.".
- REQ-324 [unwanted] If the exams differ, then the system shall show "This is a {exam} duel. Switch your arena exam to join.".

### Match rooms (challenges)
- REQ-330 [event] When the student challenges up to 4 friends, the system shall open a room of up to 5 seats lasting 180 s.
- REQ-331 [event] When a challenge arrives, the system shall show the banner "{name} challenged you", "{joined}/{seats} joined · {clock} left", "Decline" and "ACCEPT", checked at least every 8 s.
- REQ-332 [event] When the single invitee accepts, the host taps START, all seats fill, or 180 s pass with someone joined, the system shall start the room.
- REQ-333 [unwanted] If nobody joins in 180 s, then the system shall mark the room "expired" (or "declined" if all declined).
- REQ-334 [event] When a room finishes, the system shall rank players, showing "{n}th of {N} · {score} correct".
- REQ-335 [event] When the student taps rematch ("Badla") on a friend's result, the system shall open a room with the same players.
- REQ-336 [unwanted] If a rematch target is not a friend, then the system shall show "Rematches are for friends. Add this player with their Friend Code first.".

## Quality requirements
```
Q-80  Tag: Match.Fairness (trust)
      Scale: wrong winners, double payouts or accepted tampered/late/out-of-order answers
      Meter: 30 scripted 2-player and 5-player matches via API incl. ties, forfeits, tampering
      Must: 0   Plan: 0
Q-81  Tag: Match.LiveSync
      Scale: ms from opponent's answer to score shown on the other phone (median)
      Meter: 2 browser sessions, 20 answers
      Must: 2000   Plan: 600
Q-82  Tag: Match.Recovery (lost my stuff)
      Scale: matches lost or unpaid after the live connection drops mid-match
      Meter: kill socket 5× mid-match, then reconnect
      Must: 0   Plan: 0
Q-83  Tag: Match.StartSync
      Scale: ms difference between the two players' first-card appearance
      Meter: 2 browser sessions, 10 matches
      Must: 1000   Plan: 300
Q-84  Tag: Privacy (someone else saw my stuff)
      Scale: non-friends able to join a code duel, room or rematch; cards' answers visible before finish
      Meter: API probes
      Must: 0   Plan: 0
Q-85  Tag: Quick Match wait
      Scale: seconds from tap to match start when no human is free
      Meter: 10 tries
      Must: 12   Plan: 8
Q-86  Tag: Layout/look
      Scale: cut or overlapping text on Friends, waiting, match, room banner, result at 390×844 and 340×720, both themes; refined glass look
      Meter: automated + visual
      Must: 0   Plan: 0
```
