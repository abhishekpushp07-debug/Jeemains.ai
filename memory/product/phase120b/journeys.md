# Phase 120b journeys

superseded: [JRN-10903 (Mission part)]
- The Mission "Soon" note is replaced by the Mission screen (JRN-12005).
- The Phase 36/37 "sign-in invitations only at value moments" rule is replaced for guests by the 10-minute trial (JRN-12008…12011).

- id: JRN-12001
  steps: As a student with a finished RF sprint, an RF duel and 2 Match rounds, open Battles.
  expected: All four show, newest first, each with its game, mode, chapters, score and time ago. The filter chips All / Rapid Fire / Match filter correctly.

- id: JRN-12002
  steps: Tap Replay on the RF sprint, then on a Match round.
  expected:
    - The RF replay starts with the same cards in the same order.
    - The Match replay starts with the same chapters, level and set.
    - The original history rows are unchanged after playing.

- id: JRN-12003
  steps: Tap Review on the RF sprint and on a Match round, and use "Galat wale dobara" on the sprint.
  expected:
    - The RF review shows as before.
    - The Match review shows the score, stars, time and the set's pairs.
    - "Galat wale dobara" starts only the missed cards.

- id: JRN-12004
  steps: Open Battles with 50 RF + 50 Match rows at 4× CPU, and as a fresh student with none.
  expected: It opens in ≤ 600 ms. The fresh student sees the empty state with "Quiz kholo" and "Match kholo".

- id: JRN-12005
  steps: Open the Mission tab in light and dark, on phone and fold widths.
  expected:
    - The title "Mission" shows with Profile and Settings buttons at the top-right.
    - The founder's request card shows the exact copy and an elegant signature, with nothing clipped.

- id: JRN-12006
  steps: Tap "Doston ko bhejo", then "Rating do" (with and without a store URL configured).
  expected: The share sheet opens with the message and link. "Rating do" opens the store when configured and is hidden when not.

- id: JRN-12007
  steps: Tap Settings from Mission, Rank, Quiz and Battles. Toggle Match sounds, the night reminder and the theme, and open Privacy, Terms and Delete account.
  expected: Each toggle works and persists, and each link opens. Profile opens Me from every tab.

- id: JRN-12008
  steps: As a brand-new guest, use Home, Wit Cards, an RF round and Match for a total of 10 minutes, restarting the app once in between.
  expected: Everything works without sign-in. At 10 minutes of active use (± 15 s, across the restart), the "Free account banao" gate appears.

- id: JRN-12009
  steps: Reach 10 minutes in the middle of an RF round.
  expected: The round finishes normally, and the gate appears right after the results.

- id: JRN-12010
  steps: At the gate, create an account (number + PIN).
  expected: The gate closes, all guest progress (seen cards, RF history, Match rounds, coins) is still there, and no gate appears again.

- id: JRN-12011
  steps: At the gate, open Privacy, Terms and Forgot PIN, and sign in to an existing account. Then set GUEST_TRIAL_MINUTES=0 on the server and reopen as a fresh guest.
  expected: Those pages work from the gate and sign-in works. With 0, no gate appears.

- id: JRN-12012
  steps: Play a Match round, an RF round and open a Formula story as a signed-in student.
  expected: Everything works as before, with no gate. Goldens 86/86.
