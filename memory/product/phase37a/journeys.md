# Phase 37a — Journeys

All are done as a **fresh guest** (new device, never signed in) unless stated. No screen in these journeys may show "Sign in to continue", an empty screen or a 401 message.

- id: JRN-465
  steps: Install fresh, pick JEE, open Rapid Fire and play a solo sprint, then revision, weak topic and practice rival.
  expected: Each one plays to its result screen as a guest.

- id: JRN-466
  steps: As guest A, create a code duel and a room; as guest B on another device, join with the code and play.
  expected: Both guests play to a result. Each sees the other as "Guest · XXXX" (or their display name).

- id: JRN-467
  steps: Guest A sends a friend request to guest B; B accepts.
  expected: Both see each other in Friends with guest handles.

- id: JRN-468
  steps: Guest creates a gang, guest B joins it, then they enter a gang war; B leaves the gang.
  expected: All steps work. The gang lists members by guest handle.

- id: JRN-469
  steps: Guest opens cups, Cup Night and the All India run and plays one.
  expected: Each plays. The guest shows on the leaderboard by guest handle.

- id: JRN-470
  steps: Guest opens the store and buys an item with earned coins, then opens their profile and trophies.
  expected: The purchase completes, and the profile and trophies show for the guest.

- id: JRN-471
  steps: Guest uses Rank World, Cut off, Target marks, College World and Compare, downloads a PDF, shares, and sets a Dream.
  expected: All work. The PDF downloads and the Dream is saved.

- id: JRN-472
  steps: Guest sets a Colleges Dream, makes a Colleges Compare, favourites a Wit Card, reads Home and Chapter Stories, and opens Battles history.
  expected: Dream shows on Home's first ring, Compare opens, the favourite is listed, seen rings go grey, both streaks count and history lists the games.

- id: JRN-473
  steps: As guest, open Me and try to change PIN and to restore progress.
  expected: These two show the existing sign-in route (account-only). Everything else in Me works.

- id: JRN-474
  steps: Guest sets a display name with an unsafe word.
  expected: It is rejected with the same message accounts get.

- id: JRN-475
  steps: After JRN-465..472, the guest signs up with phone + PIN. Repeat the sign-up call (retry).
  expected: Friends, gang, trophies, coins, store items, leaderboard entries, Rank details, Dreams, favourites, seen, streaks and history are all on the account once. Coins are not doubled and nothing is lost.

- id: JRN-476
  steps: The guest is in gang X; the account they sign in to is already in gang Y.
  expected: Sign-in succeeds and the account stays in gang Y. No error is shown.

- id: JRN-477
  steps: Guest B calls guest A's private APIs (Rank details, favourites, Dreams) with B's token.
  expected: B gets only B's data. A's data is never returned.

- id: JRN-478
  steps: One guest sends friend requests / room joins / gang invites faster than the account limit allows.
  expected: The extra ones are refused with the same limit message accounts get.

- id: JRN-479
  steps: A signed-in account uses Rapid Fire, Rank, Colleges and Stories, and signs out and back in.
  expected: Everything works as before 37a.
