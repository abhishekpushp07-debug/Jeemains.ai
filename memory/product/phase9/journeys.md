# Phase 9 journeys · Crons and IndexNow

Cumulative with phases 1–8 (JRN-1..91 stay valid).

- id: JRN-92
  steps: Call the maintenance cron 10 times with the current secret, timing each.
  expected: Each 2xx within 1000 ms; receipts show the work ran or was skipped as single-flight.

- id: JRN-93
  steps: Call both crons with no secret, a made-up secret, and JeeLive's old secret (from /root/p2/old_secrets, inside a test script that prints only the status).
  expected: 401 each; no receipt of work.

- id: JRN-94
  steps: Run the isolated test firing 5 maintenance calls at once.
  expected: Exactly 1 run started; the others recorded as skipped.

- id: JRN-95
  steps: Run the isolated maintenance tests with a TEST expired attempt and a TEST stuck PDF job.
  expected: The attempt is finished, the job recovered; no other database touched.

- id: JRN-96
  steps: Request JeeLive's old IndexNow key path, then NeetLive's new key path.
  expected: Old → 404 (file under docs/jeelive_archive/); new → 200 with the key text.

- id: JRN-97
  steps: Trigger the IndexNow cron on the preview.
  expected: Nothing sent; log says skipped.

- id: JRN-98
  steps: Run the isolated test with IndexNow allowed and a fake endpoint.
  expected: Only own-host URLs submitted, with the NeetLive key.

- id: JRN-99
  steps: Open Super Admin's Machine screen and Final check cron step.
  expected: Last run time and result of each cron shown; a forced failed run (isolated) shows as failed.

- id: JRN-100
  steps: Grep cron logs and receipts for the secret values (script prints only a count).
  expected: 0.

- id: JRN-101
  steps: Read the storage health record path; re-measure speed; walk with the network log.
  expected: Path under neetlive/; speed within +5 %; 0 JeeLive requests.
