# Phase 99 journeys: JEE content QA

- id: JRN-9901
  steps: Run the $0 gates over all published JEE sets, then open health.md.
  expected:
    - Every subject shows counts of flags by reason: lint, near-duplicate, cross-anchor ambiguity, worked example, question-sourced, student report.
    - Each flag links to its set id.

- id: JRN-9902
  steps: Run the 150-set strong-audit pilot.
  expected:
    - Cost per set, verdict mix and agreement with the $0 gates are recorded.
    - The scale plan for each subject fits inside the $9 audit bucket, or the rest is queued with an exact count.

- id: JRN-9903
  steps: Take a set where one fact fails q2 (it belongs to another anchor) and run the fix.
  expected:
    - The fact is rewritten from its source card to fit its own anchor, or retired.
    - The change is listed with old and new text, the reason and the snapshot id.
    - Rollback restores the original.

- id: JRN-9904
  steps: Take a 2-fact set where one fact fails q0 and no grounded rewrite passes.
  expected:
    - The whole set is retired.
    - Its source Wit Card stays visible in Wit Cards.

- id: JRN-9905
  steps: Run coverage repair on Maths Statistics, then Probability, and so on, until the $5 bucket ends.
  expected:
    - Each repaired chapter's coverage rises, toward ≥ 40%.
    - Only sets passing every gate and the strong audit are published.
    - Spend stops at the bucket.

- id: JRN-9906
  steps: Call `GET /api/match/v1/stats/levels?exam=JEE` on the preview with seeded rounds (some bands under 20, some over).
  expected:
    - Only bands with ≥ 20 verified rounds appear, each with rounds, clear rate, median elapsed, timeouts per round and star mix.
    - No user ids or names appear.
    - The response is cached.

- id: JRN-9907
  steps: Take a blind sample of 200 tiles from the fixed content and have a second check judge them.
  expected:
    - At most 1% are wrong.
    - At most 2% of sets have a fact that could fairly merge into another anchor of the same deck.

- id: JRN-9908
  steps: Play a solo round, a duel, a Revise round and a cup on the preview after the fixes.
  expected:
    - Everything plays as before: the same rules and scoring, golden vectors unchanged.
    - Retired sets are never dealt.
    - Open card still works for every row.

- id: JRN-9909
  steps: Export the new Match release bundle and run the production dry run (b) and (c).
  expected:
    - The bundle changes only the fixed and retired sets plus the new coverage sets.
    - A restart applies 0 changes.
