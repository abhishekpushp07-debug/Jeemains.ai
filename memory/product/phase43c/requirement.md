# Phase 43c: Speed gate + production data path

Version: phase-43c. Builds on [phase43b](../phase43b/requirement.md) and its [report](../phase43b/report.md).

## Goal
Make the college system ready for the live app before the 400-college batches start. (1) It is butter-smooth on a low-end Android profile. (2) Colleges reach production on Deploy, every time, safely and only once. (3) Test colleges can never reach students. (4) The batch workflow for Phases 44–59 is written down and costs almost nothing to run.

## CTO decisions (binding)
- **Fixtures are not deleted.** test-engineering, test-medical, test-max and test-v3 stay in the preview for tests. Instead they are **left out of the production bundle**, and production **refuses to serve** any test-marked college. This keeps the "never delete" rule.
- **Delivery = a checked content bundle.** An export writes every *published, non-test* college (current versions + version history pointer, sections, picture keys) to a versioned file set in the repo, e.g. `backend/data/colleges/release/`, with a manifest and sha256. On server start, an idempotent loader applies it: insert or upgrade by version, never delete, never downgrade, and skip if already applied. Pictures keep using object storage keys. The loader checks that every key exists, and reports any missing key instead of serving a broken photo.
- **Speed gate on the production web export with the shared harness**, plus a real-Android check by the owner after Deploy (human-required).
- **No analytics.** Server-side error logging only: no personal data, and rotated.
- **Liquid Glass (38a–c)** comes next and can overlap with the batches.

## Functional requirements
### Production data path
- REQ-1077 [always] The export command shall write every published, non-test college into the release bundle with a manifest of counts and sha256.
- REQ-1078 [unwanted] If a college is test-marked, then the export shall leave it out.
- REQ-1079 [event] When the server starts with a release bundle it has not applied, the system shall apply it once: it inserts new colleges and adds newer versions.
- REQ-1080 [unwanted] If the bundle was already applied, then the loader shall change nothing.
- REQ-1081 [unwanted] If the bundle holds an older version than the database, then the loader shall keep the database version.
- REQ-1082 [unwanted] If the bundle's sha256 does not match its manifest, then the loader shall apply nothing and log the reason.
- REQ-1083 [unwanted] If a picture key in the bundle is missing from object storage, then the loader shall report it, and the viewer shall show the honest photo fallback for that tab.
- REQ-1084 [unwanted] If a test-marked college is requested in production, then the server shall answer 404.
- REQ-1085 [always] The loader shall never delete a college, section, version or picture.
- REQ-1086 [always] A deploy dry-run shall load the bundle into an empty scratch database and report counts equal to the manifest.

### Speed gate (production web export, low-end Android profile: 4× CPU, Fast 3G, 360×740)
- REQ-1087 [always] The Colleges code shall be lazy-loaded, so the Home bundle size stays within 1 % of today's.
- REQ-1088 [always] Each college picture request shall ask for the variant matching the screen width (thumb / 720 / 1080), never a larger one.
- REQ-1089 [always] The viewer shall unmount sections far from the current one, so memory stays flat over 5 colleges in a row.

### Operations
- REQ-1090 [always] The server shall log college-route errors (route, status, error, time) to a rotated file without personal data.
- REQ-1091 [always] A pocket workflow doc (`colleges_program/batch_workflow.md`) shall say exactly how to run one 25-college batch: commands, numbers to read, the 5-random-college check, rollback and release export.

### No regressions
- REQ-1092 [always] Everything live in the preview shall keep working: the 5 pilots, the other 381 colleges, Home, Rapid Fire, Rank, Chapter Stories, Dream and Compare.

## Quality requirements
```
Q-426  Tag: Speed.Tap (breaks: "it's slow")
       Scale: ms from a tab tap to the next tab painted, p95
       Meter: shared tap-latency harness (p40-tap-latency) on the production export, low-end profile, 50 taps across IIT Bombay + AIIMS New Delhi
       Must: <= 100
       Plan: <= 60
Q-427  Tag: Speed.ColdOpen
       Scale: ms from tapping a college to its cover rendered
       Meter: production export, low-end profile, 3 runs each on the 5 pilots
       Must: <= 1200
       Plan: <= 800
Q-428  Tag: Speed.Smooth
       Scale: frames over 50 ms during a section swipe (cube turn) and during a fast Colleges-home scroll
       Meter: harness frame log, low-end profile
       Must: <= 2 per swipe, 0 per scroll at p95
       Plan: 0
Q-429  Tag: Device.Memory (breaks: "it broke on my device")
       Scale: JS heap growth after opening 5 colleges in a row and going back
       Meter: Chrome performance memory, production export, 3 runs
       Must: <= 15 MB
       Plan: <= 8 MB
Q-430  Tag: Speed.Bundle
       Scale: % change in the Home first-load JS size versus before 43c
       Meter: production export file sizes
       Must: <= 1
       Plan: 0
Q-431  Tag: Trust.NoTestData (breaks: trust)
       Scale: test-marked colleges in the release bundle or served by a production-mode server
       Meter: export manifest check + production-mode server probe
       Must: 0
       Plan: 0
Q-432  Tag: Data.Delivery (breaks: "it lost my stuff")
       Scale: colleges / sections / versions in a fresh database after the dry-run versus the manifest; changes on a second load
       Meter: deploy dry-run, loaded twice
       Must: equal counts, 0 changes on the second load
       Plan: same
Q-433  Tag: Device.RealAndroid
       Scale: owner says "smooth" on his own Android phone (open 2 pilot colleges, swipe all sections)
       Meter: human
       Must: yes
       Plan: yes
```
