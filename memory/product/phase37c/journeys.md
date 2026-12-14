# Phase 37c — Journeys

- id: JRN-495
  steps: Fresh install, never sign in. In one session: pick JEE, read a Home Story and a Chapter Story, star a Wit Card, play a sprint, a duel with a guest friend, open a cup, the store and trophies, use Rank World / Cut off / Target / Compare / PDF / Dream, set a Colleges Dream, open Battles history. Switch to NEET and repeat a story and a sprint.
  expected: Every step works. No sign-in block, no 401 message, 0 page errors. Network calls go only to allow-listed hosts.

- id: JRN-496
  steps: As an eligible guest, add 2 colleges in Rank's College Compare tool.
  expected: The invitation can show (it counts as a Colleges Compare).

- id: JRN-497
  steps: As an eligible guest with no favourites, star a chapter.
  expected: The invitation can show (it counts as the first favourite).

- id: JRN-498
  steps: Guest goes offline. Play 2 sprints, read Stories, star a card, open Rank World. Come back online.
  expected: Offline, each works or shows its existing offline message. Online, the server record has the 2 sprint results/coins, the seen state, the favourite and the streak, each once.

- id: JRN-499
  steps: Send the same offline sync batch twice (e.g. a flaky reconnect).
  expected: Coins, xp and streak are counted once.

- id: JRN-500
  steps: After JRN-498, sign up.
  expected: All guest progress, including the offline progress, is on the account once.

- id: JRN-501
  steps: Open a sheet on a touch viewport and swipe the grabber down.
  expected: The sheet closes.
