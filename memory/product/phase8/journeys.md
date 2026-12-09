# Phase 8 journeys · Storage and cache separation

Cumulative with phases 1–7 (JRN-1..81 stay valid).

- id: JRN-82
  steps: Read STORAGE_MAP.md; compare with an rg of write calls (put/upload/save/open-for-write) in backend.
  expected: Every write path is listed and goes through the store module.

- id: JRN-83
  steps: As owner in Super Admin, upload a small TEST picture (Picture badlo on a TEST draft, or any owner upload door), then read it back.
  expected: Stored in NeetLive's own storage (badge "Storage: Emergent", path under NeetLive's root or project-isolated); read-back sha256 equals the upload's.

- id: JRN-84
  steps: Run the isolated start tests: SUPABASE_URL set without SUPABASE_BUCKET; bucket named jeelive-jeelive-ai.
  expected: Both refuse to start with one line naming the problem.

- id: JRN-85
  steps: List shared-cache keys after a walk (MongoDB fallback collection).
  expected: Every key starts with "nl"; the audit file lists each key family as public data only.

- id: JRN-86
  steps: Run the isolated Redis-timeout test.
  expected: Public reads still answer; p95 added time recorded (≤ 300 ms).

- id: JRN-87
  steps: Run the isolated two-databases-one-Redis test.
  expected: Neither reads the other's keys.

- id: JRN-88
  steps: Fetch a media link twice (second with If-None-Match) and with Accept: image/webp.
  expected: Own host; 200 then 304; WebP served where available.

- id: JRN-89
  steps: Run the isolated delete-for-good test on a never-Live TEST paper.
  expected: Only that paper's folder is removed; other files remain.

- id: JRN-90
  steps: Open the Final check storage step and the storage badge.
  expected: Both name NeetLive's own store.

- id: JRN-91
  steps: Walk owner + student screens with the network log; re-measure the speed baseline.
  expected: 0 JeeLive requests; speed within +5 %.
