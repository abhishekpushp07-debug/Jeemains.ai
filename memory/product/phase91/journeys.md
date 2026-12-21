# Phase 91 journeys: Match engine v1 + API v1

- id: JRN-9101
  steps: Open GET /api/match/v1/rules.
  expected: Returns rules version "1.0.0", plus the rules text covering 5×5, 5 lives, stuck = no legal move, rescue ≥5 (facts → ice → anchors), ice thaw, escalation, the 1,000-move bound, traps from L31, caps 3/4/5 and the content ceiling.

- id: JRN-9102
  steps: Run the golden-vector suite in the TS engine and the Python engine.
  expected: At least 100 vectors; 100% pass in both. Older v0–v4 vectors still replay byte-identically.

- id: JRN-9103
  steps: Run the parity harness, 10,000 random games per pilot chapter.
  expected: 0 differences between the TS and Python final states, scores and event logs.

- id: JRN-9104
  steps: Replay a recorded move log with a different rules version.
  expected: Refused with error code rules_version_mismatch; nothing is stored.

- id: JRN-9105
  steps: Run 1,000-game sims per chapter × band × policy in the Python engine.
  expected: 0 orphans, 0 spawns on a full board, 0 cap violations, 0 ambiguity, 0 frozen games, 0 games over 1,000 changed moves, 0 rescues clearing fewer than 5.

- id: JRN-9106
  steps: Read the schema v0 → v1 migration report.
  expected: Every v0 set is either migrated or listed as rejected with a reason; counts reconcile exactly (Laws of Motion 26, Chemical Bonding 37 card sets plus Q↔A). Each v1 set has a non-empty why and learned_line.

- id: JRN-9107
  steps: Import a batch containing a set with a broken tile, an unverified fact, a foreign ID prefix and a dead source card id.
  expected: Each bad set is rejected with its own reason; the good sets import.

- id: JRN-9108
  steps: Import a batch that would cut a chapter's set count by over 20% with no reason.
  expected: The import stops with a countgate alert; live sets are unchanged.

- id: JRN-9109
  steps: Call GET /api/match/v1/catalog.
  expected: JEE → Physics, Chemistry (Maths may list 0 sets) → chapters with set counts; Laws of Motion content_ceiling 70, Chemical Bonding 90.

- id: JRN-9110
  steps: Call GET /api/match/v1/sets?chapter=jee-phy-11-laws-of-motion&level_min=30&level_max=60, then follow the cursor; repeat with If-None-Match.
  expected: Only sets in range; the cursor reaches the end with no duplicates; the repeat returns 304 with no body.

- id: JRN-9111
  steps: Call GET /api/match/v1/packs/{chapter} for both pilot chapters and for an unknown chapter.
  expected: A gzip pack with a version hash that changes only when content changes; the unknown chapter gets 404 unknown_chapter.

- id: JRN-9112
  steps: Call GET /api/match/v1/schema.
  expected: A JSON schema that validates every live v1 set.

- id: JRN-9113
  steps: As a guest, start a session for Laws of Motion at level 40, play it in the engine, then finish it with the move log.
  expected: Start returns a session id, seed, config and dealt set ids. Finish stores the server-replayed score, sets completed, traps and lives used, and the score equals the client engine's.

- id: JRN-9114
  steps: Finish a session with an inflated score in the summary.
  expected: The server stores the replayed score, not the inflated one, and flags the session client_mismatch.

- id: JRN-9115
  steps: Finish the same session again; finish another player's session; finish a session older than 24 h.
  expected: Rejected with already_finished, forbidden and expired.

- id: JRN-9116
  steps: After finishing sessions, check the player's XP, rank, streak and rewards.
  expected: Unchanged.

- id: JRN-9117
  steps: Open /api/openapi.json.
  expected: Every Match v1 route appears under the match-v1 tag with examples.

- id: JRN-9118
  steps: Open /match-lab on the preview and play a game.
  expected: The lab still loads content and plays as before (the pilot endpoint or v1 routes), with no console errors.

- id: JRN-9119
  steps: Use Home Stories rings, a Chapter Story, the Important deck, Rapid Fire, Rank and Colleges.
  expected: All behave exactly as before; Match is not visible to students.
