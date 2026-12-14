# Phase 103 (essentials) · Launch safety before the first deploy

Phase version: phase-103e
Context: owner decision (14 Dec 2026): "101 close + zaroori safety, phir deploy". This phase covers only the launch-critical pockets of `../plan/FINAL_12_PHASES.md` › Phase 103, plus the deploy readiness pockets of Phase 104 (B, C, D). Phase 102 (owner handbook + content checker) is deferred until after the deploy. The other Phase 103 pockets (G accessibility, H words, I brand, K error states, Q/R speed and weight finals, S full screen walk) are deferred too. Product definition: `../overview.md`.

## Overall goal
Make the app safe to deploy for the first time, without changing anything a student or the owner sees:
- no TEST data in production;
- no secret, PIN or phone number leaking;
- owner doors closed to students;
- a backup that restores identically;
- every switch at its decided default;
- the inherited failing suites resolved;
- deploy steps the owner can follow in plain Hinglish.

## Functional requirements
- REQ-590 [always] The inherited suites `test_iter105_live_series_isolated`, `test_iter135_hardening_isolated` and `exam_pack_check` shall each end either green or retired, with a written reason per failing test in DECISIONS.md.
- REQ-591 [unwanted] If a retired test guarded a JeeLive behaviour, then the system shall keep that behaviour proven by another named suite that stays green.
- REQ-592 [always] The security self-review shall cover owner doors, uploads, storage, the Witcircle feed and the inbound relays, with every finding fixed or recorded in SECURITY_REVIEW_P103.md.
- REQ-593 [unwanted] If a student session calls an owner-only route, then the system shall answer 403.
- REQ-594 [unwanted] If a request carries no session to an owner-only route, then the system shall answer 401.
- REQ-595 [always] A privacy note shall list each kind of personal data stored, the collection holding it, and how long it is kept.
- REQ-596 [event] When the backup drill runs, the system shall export a disposable TEST DB and restore it into a second disposable DB with identical document counts and content hashes.
- REQ-597 [unwanted] If the restore differs from the export, then the drill shall exit non-zero and name the differing collection.
- REQ-598 [always] Every owner switch shall be listed with its decided default and the place it lives, and each default shall be proven on the preview.
- REQ-599 [event] When the TEST cleanup command runs against a target DB, the system shall remove every TEST fixture (students, papers, attempts, results, series, guides) it created.
- REQ-600 [unwanted] If the cleanup command would remove a non-TEST document, then the system shall stop before writing and print the document ids.
- REQ-601 [always] A fresh production start shall create no TEST fixture (no seed script runs on boot).
- REQ-602 [always] The production config checklist shall name every required env variable (names only), storage root, CORS origins and domains.
- REQ-603 [always] The dependency audit shall list known-vulnerable packages with severity, and upgrade only those that are critical and proven behaviour-safe.
- REQ-604 [always] The log scan shall find 0 PINs, keys, signatures or full phone numbers in the backend and frontend logs after a full journey run.
- REQ-605 [always] The console-error sweep shall find 0 console errors on the main student screens (landing, sign-in, home, paper player, result, leaderboard, Student Choice) and the main owner screens (Super Admin home, live-day control room).
- REQ-606 [always] The deploy steps for the owner shall be written in plain Hinglish (save, deploy, the first read-only check), with no technical words left unexplained.
- REQ-607 [event] When the builder runs the deployment health check, the system shall report deploy-ready with 0 blocking items.
- REQ-608 [unwanted] If the deployment health check reports a blocking item, then the builder shall fix it in its own pocket, or record why it is owner-side.
- REQ-609 [event] When the disposable-DB cleanup command runs, the system shall drop every leftover `tejas_isolated_*` database (≈480 found by iteration_10) that no running suite holds.
- REQ-610 [unwanted] If a database name does not start with `tejas_isolated_`, then the cleanup command shall never drop it.

## Quality requirements
```
Q-68 Tag: Safety.TestDataInProd
     Scale: TEST fixtures created by a fresh production-mode start + documents left after cleanup on a seeded disposable DB
     Meter: script on 2 disposable DBs
     Must: 0
     Plan: 0
Q-69 Tag: Security.OwnerDoors
     Scale: owner-only routes answering anything other than 401/403 to a student or no session
     Meter: route scan over every /api/admin* and owner route
     Must: 0
     Plan: 0
Q-70 Tag: Security.LogLeak
     Scale: PIN / key / signature / full phone matches in logs after a full journey
     Meter: regex scan (p62 pin_scan + new patterns)
     Must: 0
     Plan: 0
Q-71 Tag: Reliability.Backup
     Scale: collections whose count or content hash differs after export → restore
     Meter: backup drill script, disposable DBs
     Must: 0
     Plan: 0
Q-72 Tag: Regression.Unchanged
     Scale: student / owner response bodies, scores, Hinglish words, testids changed
     Meter: journey P92 before/after + e1_tests + guards
     Must: 0
     Plan: 0
Q-73 Tag: Performance.Speed
     Scale: p50 change on health, catalogue, start, save, submit, result (A/B)
     Meter: ab93 paired runs
     Must: ≤ +5 %
     Plan: ≤ 0 %
Q-74 Tag: Usability.DeploySteps
     Scale: steps in the owner deploy guide a non-technical owner can't follow unaided
     Meter: human (owner reads it)
     Must: 0
     Plan: 0
```
