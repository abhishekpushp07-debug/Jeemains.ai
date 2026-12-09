# Phase 9 · Crons and IndexNow (G1 part 5 of 6)

Phase version: phase-9
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 9; fixed A / Y / Z: `../plan/README.md`. Earlier phases delivered: cron secret rotated (Phase 1, B2); the platform cron host `2801d880-…preview.emergentagent.com` is this project's own (scheduled runs 200); IndexNow site is configuration, preview never sends, `*.emergent.host`-means-live rule removed (Phase 6); `CACHE_PREFIX=nl`, `STORAGE_ROOT=neetlive`, own bucket rule (Phase 8). JeeLive's IndexNow key file is still served from `frontend/public` by ruling, until this phase.

## Overall goal
NeetLive's two scheduled jobs (15-minute maintenance, hourly IndexNow) run only against NeetLive, only with NeetLive's secret, once at a time, fast to acknowledge, with their work in the background and visible to the owner. JeeLive's IndexNow key file is gone. NeetLive has its own IndexNow key, served at its own path. On the live site it will announce only NeetLive pages, and the preview never announces anything.

Decisions:
- The new IndexNow key: 32 hex characters from `secrets.token_hex(16)`. It's public by design, since IndexNow keys are served openly, so it may be written in configuration and in the key file. Store it as configuration `INDEXNOW_KEY`; the key file path follows the key. If the code currently hard-codes the key, move it to configuration (MACHINE).
- `/app/.emergent/crons.yml`: endpoints stay `{{BASE_URL}}/…`. Only the descriptions may change to say NeetLive. Never edit `/app/.emergent/cron/*` (platform-rendered).
- The storage health-check path still under a `jeelive/` folder inside NeetLive's own storage: rename it to `neetlive/` in this phase, as a pocket (MACHINE, configurable), because it's an address-like name, not a brand word.
- Small TEST objects left in preview storage (no store delete): leave them and record them. A store delete function is a separate decision for Phase 38 (Library / delete for good).

## Functional requirements
- REQ-102 [event] When the maintenance cron is called with the current secret, the system shall acknowledge within 1 s and do its work in the background.
- REQ-103 [unwanted] If a cron is called with no secret, a wrong secret or JeeLive's old secret, then the system shall answer 401 and do nothing.
- REQ-104 [state] While one maintenance run is in progress, a second call shall not start a second run (single-flight, recorded as skipped).
- REQ-105 [event] When maintenance runs, the system shall finish expired attempts and recover stuck PDF jobs (isolated tests with TEST data).
- REQ-106 [always] Maintenance shall never touch `tejas_isolated_*` databases or any database other than `DB_NAME`.
- REQ-107 [always] Cron logs and receipts shall never contain a secret value.
- REQ-108 [always] JeeLive's IndexNow key file shall no longer be served (404), and is kept under `docs/jeelive_archive/`.
- REQ-109 [always] NeetLive's own IndexNow key shall be served at its key path from configuration `INDEXNOW_KEY`.
- REQ-110 [state] While the site is a preview or the IndexNow site setting is empty, the IndexNow cron shall send nothing and log "skipped".
- REQ-111 [event] When IndexNow is allowed to send (live, site set), the system shall submit only URLs of its own host (isolated test with a fake IndexNow endpoint).
- REQ-112 [always] The Machine screen shall show the last run time and result of each cron, and a failed run shall show there.
- REQ-113 [always] The Final check cron step shall read the last run.
- REQ-114 [always] The storage health-check path shall be under `neetlive/`.

## Quality requirements
Q-7, Q-9, Q-11, Q-13, Q-17–Q-20, Q-23 apply unchanged.
```
Q-25 Tag: Speed.CronAck
     Scale: ms from cron request to 2xx acknowledgement
     Meter: 10 calls on the preview
     Must: 1000
     Plan: 200
```
```
Q-26 Tag: Safety.CronOnce
     Scale: concurrent maintenance runs started by 5 simultaneous calls
     Meter: isolated test, receipts count
     Must: 1
     Plan: 1
```
