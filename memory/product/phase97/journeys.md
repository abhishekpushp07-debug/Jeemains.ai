# Phase 97 journeys: Match rewards and group play

- id: JRN-9701
  steps: Clear a solo Match round with 2 stars after playing for more than 20 s.
  expected: The result shows the payout from the calibrated table (e.g. "+40 XP · +4 coins"). The profile's XP and coins rise by exactly that much. RF All India XP and RF weekly XP do not change.

- id: JRN-9702
  steps: Finish a round in under 20 s, or with fewer than 6 board-changing moves.
  expected: The result shows "+0 XP · too short", and the profile is unchanged.

- id: JRN-9703
  steps: Win a live duel against a human; lose one; win one against the practice rival.
  expected: Each seat is paid once per its row: a human win pays played + win, a loss pays played only, and a rival win pays the smaller rival row. The result screens show the amounts.

- id: JRN-9704
  steps: Settle the same duel or round many times at once (concurrent requests, a reload on the result).
  expected: The payout happens exactly once.

- id: JRN-9705
  steps: Farm in one IST day: 6 duels with the same friend, 11 practice-rival duels, and solo clears until 1,500 XP.
  expected:
    - The 6th duel with the same friend pays "+0 · same rival limit".
    - The 11th rival duel pays "+0 · practice limit".
    - XP stops at the daily cap, with "daily cap" shown.
    - The next IST day pays again.

- id: JRN-9706
  steps: Clear 3 rounds in a row (solo or duel), then 5 in a row; fail one; clear 3 again.
  expected:
    - A red diamond is paid at 3 and a blue one at 5.
    - The failed round resets the run.
    - A new red diamond comes at the next 3 clears.
    - A forfeit pays no diamond.

- id: JRN-9707
  steps: Reset the PIN, then play a verified Match round within 24 h.
  expected: The round pays 0 with the reward-hold reason, the same as RF's hold.

- id: JRN-9708
  steps: The host creates a Match room, invites 4 friends (one of them blocked by a seated player), and taps Start with 3 joined. The host fills one seat with a practice rival.
  expected:
    - The blocked friend's invite fails with "Can't invite this player".
    - Everyone plays the same round, and each sees a live strip for every other player.
    - Results rank the players by cleared > score > stars > time and pay places.

- id: JRN-9709
  steps: Gang A challenges Gang B to a Match Gang War with 3 v 4 members.
  expected:
    - Both sides play one identical round.
    - The winner is decided by mean verified score.
    - Members are paid per the table.
    - The Match gang record updates; the RF gang W/L is unchanged.

- id: JRN-9710
  steps: Join an open Match cup of 4 with one other human; leave in the semi-final on a second run.
  expected:
    - Rivals fill the empty seats, and the bracket runs to a champion with RF-style breaks.
    - The champion gets RF-formula coins and gems once.
    - Leaving advances the opponent.

- id: JRN-9711
  steps: Use the QA clock to reach 20:30 IST, seat 3 JEE students, then reach 21:00.
  expected:
    - The doors open at 20:30 with a reminder at 20:55.
    - The draw makes groups of up to 16, and round 1 starts within 30 s of 21:00.
    - No NEET Match Cup Night runs while the NEET flag is off.
    - RF Cup Night at 20:00 runs as before.

- id: JRN-9712
  steps: Open the Match Friends League this week, then open it after the week boundary.
  expected:
    - Friends are ranked by this week's Match XP, then wins.
    - After the boundary, last week's top 3 can claim 150, 100 and 50 coins once; a second claim is refused.
    - Fewer than 3 active players shows the empty state.

- id: JRN-9713
  steps: Open the Match All India board for JEE.
  expected: The top 100 by Match XP is shown, with your own rank shown even outside the top 100. Test players are not on it.

- id: JRN-9714
  steps: Play an RF solo round, an RF duel, an RF room, an RF gang war and an RF cup; open the RF All India board and the RF Friends League.
  expected: All payouts, boards, W/L and streak match the before snapshot rules. Nothing Match did shows up on RF boards.

- id: JRN-9715
  steps: On a production-like build with the JEE portal flag off, try any Match reward or group route.
  expected: Nothing pays; routes return not_available, and RF is unaffected.
