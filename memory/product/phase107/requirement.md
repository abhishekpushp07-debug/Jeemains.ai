# Phase 107: L1 Launch safety net and shipping the built work

Version: phase-107 (26 Dec 2026). Plan: [launch_plan.md](../launch_plan.md) P107. Owner: "simply launch the app now … 2–3 din … you are my CTO, take all the decisions, do not stop."

## Goal
Make the launch safe and observable before anything else:
- a backup with a restore drill;
- a production parity picture;
- dev tools locked in production;
- the owner's real-phone speed readings readable in production;
- deep health, smoke scripts and the rollback runbook;
- a one-screen Deploy checklist for the owner.

## Facts (26 Dec)
- **Production** is https://rapid-rank.emergent.host. It was last deployed 23 Dec (morning) and has its own managed MongoDB. The portal there is JEE true / NEET false. It does **not** have Phases 102–106.
- **Preview** is https://jee-match-preview--6m5g9ita.preview.emergentagent.com and has Phases 102–106. Its start script is `expo start --no-dev --minify`.
- **Speed meter** (Phase 106): `src/perf/meter.ts`, `features/perf`, collection `perf_beacons` (30-day TTL). `GET /api/perf/v1/sessions` returns 404 in production by design. `/perf-lab` is dev-only.
- **No phone readings have arrived yet.** All 766 beacons come from the lab (X11 Linux).
- **Android:** package `com.witcards.app`. No `expo-updates`, so each change needs a new build.

## Functional requirements
- REQ-10701 [always] The system shall have a full backup of the preview database, proven by a restore into a scratch database with matching per-collection counts.
- REQ-10702 [always] The system shall have a preview-vs-production parity table (features, flags, env keys by name only, content release ids, portal) in phase107/parity.md.
- REQ-10703 [state] While running in production, the system shall return 404 (or redirect home) for every dev or lab route (`/perf-lab`, `/design-lab`, `/match-lab`, `/face-lab`, dev APIs).
- REQ-10704 [event] When the owner opens the owner speed page in production and enters the admin PIN or token, the system shall show recent speed sessions per device and surface (web/APK), with S1–S8 and the Speed Score.
- REQ-10705 [unwanted] If the owner speed read is called without a valid admin token, then the system shall return 404, and its responses shall never contain personal data.
- REQ-10706 [always] The system shall accept speed beacons from the production web origin and from the native app, with a rate limit per device.
- REQ-10707 [always] The system shall expose `GET /api/health/deep`, reporting the DB, object storage, content release id, portal flags, lanes-off state and version without secrets.
- REQ-10708 [always] The system shall provide two runnable smoke scripts against any base URL: API (health, catalog, rings, colleges, rank meta) and headless UI (Home, Formula, a Match round, Colleges, an RF round).
- REQ-10709 [always] The system shall have a rollback runbook (platform rollback + content release revert) and a one-screen owner Deploy checklist in plain Hinglish.
- REQ-10710 [always] The system shall send anonymous crash counts (screen, error name, no personal data) from the frontend error boundary with the speed beacon, and provide an admin-only backend error digest.
- REQ-10711 [always] The system shall leave the student-visible app, data, Match rules (goldens 86/86) and the Speed Score unchanged.

## Quality requirements
```
Q-10701  Tag: Safe.Restore
         Scale: collections whose restored count equals the source count
         Meter: restore drill script
         Must: 100 %
         Plan: 100 %
Q-10702  Tag: Safe.DevLocked
         Scale: dev/lab routes reachable in a production build
         Meter: production web export served locally + route crawl
         Must: 0
         Plan: 0
Q-10703  Tag: Privacy.Meter
         Scale: personal fields in beacon or owner-read payloads
         Meter: schema check + sample dump
         Must: 0
         Plan: 0
```
