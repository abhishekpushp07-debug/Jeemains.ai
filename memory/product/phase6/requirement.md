# Phase 6 · Addresses in code (G1 part 2 of 6)

Phase version: phase-6
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 6; fixed A / Y / Z: `../plan/README.md`. Phase 5 delivered: `CONFIG_MAP.md` (53 names, 0 JeeLive defaults), new preview JWT / staff login, fail-closed start for required names, app server / Rapid Fire / share fallbacks fixed (MACHINE: server.py, app_connect.py, rapid_fire_link.py, missionApi.js). Orchestrator count at the start of Phase 6: **43 files** under backend/tejas, backend/server.py, frontend/src, frontend/public still contain jeelive.ai / jeelive-mobile.emergent.host / tribeapp.pro / jeelive-jeelive-ai.

## Overall goal
Every JeeLive host written directly in code, public files or data is resolved. It is moved to configuration (own value, or empty = off), replaced by this site's own address derived from `FRONTEND_URL`, or proven harmless (comment, test fixture string, documentation) and listed with its reason. Words students read (brand name, JEE) are **not** this phase: brand in G2, words in G3 (Phase 31). This phase is about **addresses**, meaning hosts that a browser or the server could contact, or that a student could be sent to.

Decisions:
- Hosts in student-visible links (share, canonical, og:url, sitemap, robots) → this site's own host from `FRONTEND_URL` (preview now; the owner's domain at launch, pending).
- `frontend/public/index.html`: canonical / og:url / og:image / twitter tags → own host. The Google Search Console verification tag of JeeLive → removed (recorded LOCAL; NeetLive's comes from the owner, pending). Title, description and icons are left for Phase 11 (brand).
- `frontend/public/downloads/` JeeLive app packets → moved to `docs/jeelive_archive/downloads/` (not served); any page linking them hides the link while empty.
- JeeLive IndexNow key file in `frontend/public` → Phase 9 (leave it, note it).
- Collector (tribeapp.pro, jl_track.py and any frontend loader) → configuration `JLIVE_COLLECTOR_URL` (+ existing key), empty = no events, no script.
- `backend/tools/*` live scripts (load_live.py and similar that talk to JeeLive production) → a guard at the top that refuses to run unless the target host is NeetLive's own (MACHINE).
- Tests that pin JeeLive hosts as the expected value → expect the configured own host (test-only changes).
- Strings in tests used as hostile inputs (e.g. `jeelive.ai.evil.com`) are harmless: listed, kept.

## Functional requirements
- REQ-69 [always] `/app/memory/neetlive/HOST_LEDGER.csv` shall list every occurrence (file:line) of a JeeLive host in backend/, frontend/src, frontend/public, scripts/ and tests/, with class (live code / public file / data / comment / test fixture / docs) and resolution (config / own host / removed / moved / harmless + reason).
- REQ-70 [always] At phase end no live code, public file or served data shall contain a JeeLive host (only rows classed harmless remain, each with a reason).
- REQ-71 [event] When a student-visible link (share, canonical, og:url, sitemap, robots) is built, the system shall use this site's own host from configuration.
- REQ-72 [state] While `JLIVE_COLLECTOR_URL` or its key is empty, the system shall send no event and load no collector script.
- REQ-73 [always] JeeLive app packets shall not be served from the site (`/downloads/...` → 404), and their files shall be kept under `docs/jeelive_archive/`.
- REQ-74 [unwanted] If a `backend/tools` live script is started against a host that is not this site's own, then it shall refuse to run with one line.
- REQ-75 [always] The built frontend bundle (`yarn build` output) shall contain no JeeLive host (script check).
- REQ-76 [always] An outbound-request recorder in an isolated test shall see no JeeLive host across a full student journey and the owner's Super Admin home.
- REQ-77 [always] Every code change shall be MACHINE (configurable, portable) unless it is a NeetLive-only value (LOCAL), and shall be listed in CHANGELOG with its test.
- REQ-78 [always] Layouts, `data-testid`s, the owner's Hinglish labels and student-visible words shall be unchanged in this phase (word changes belong to G2 / G3).

## Quality requirements
Q-7, Q-9, Q-11, Q-13, Q-17, Q-18, Q-19 apply unchanged.
```
Q-20 Tag: Safety.NoJeeLiveHosts
     Scale: JeeLive host occurrences in live code, public files and served data
     Meter: rg ledger + built-bundle scan + network walk
     Must: 0
     Plan: 0
```
