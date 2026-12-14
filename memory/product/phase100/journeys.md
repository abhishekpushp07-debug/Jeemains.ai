# Phase 100 journeys · infra switch-over paths

- id: JRN-509
  steps: With no infra env set, run the full journey, Phase 93–99 suites and the speed A/B.
  expected: Identical behaviour. Speed ≤ +5%.
- id: JRN-510
  steps: On a disposable DB, point the cache adapter at a Redis stand-in; run 1,000 students; kill the stand-in mid-run.
  expected: The cache is used while it's up. When it dies: 0 student-visible errors, the fallback is shown on the Infra card, and an in-app alert is raised.
- id: JRN-511
  steps: Point the queue adapter at a stand-in queue; grade 1,000; kill it mid-run.
  expected: Grades are identical. Jobs fall back to Mongo and none is lost.
- id: JRN-512
  steps: Read the index review.
  expected: Every hot-path query has explain output showing an index (no collection scans).
- id: JRN-513
  steps: The owner opens Super Admin › Infra on preview; a student calls it.
  expected: Every piece shows "not set / fallback", with no secrets. The student gets 403.
- id: JRN-514
  steps: Read INFRA_PLAN.md and the CDN rule set.
  expected: For every piece: env names, switch-over, roll-back, labelled cost and a plain shopping line. Cache rules plus bot limits for the CDN.
- id: JRN-515
  steps: Secret scan of code, logs and audits; the handover JS signer with mixed-case parameters vs Python.
  expected: 0 secrets. The two signers agree.
