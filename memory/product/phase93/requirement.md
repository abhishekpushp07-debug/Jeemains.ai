# Phase 93 · G11 II: paper delivery at scale (packs, pictures, start path)

Phase version: phase-93
Context: `/app/memory/neetlive/CAPACITY_10M.md` (ledger ADRs for pictures, pack, start); `../plan/G11_G12.md` › Phase 93 pockets. Phase 91 is closed (independent iteration_17, 10/10). Production static files are no-store (platform-pending). Real CDN, Redis and Mongo cluster accounts are Phase 96 (owner-pending), so this phase builds CDN-ready and cache-ready paths and proves them with stand-ins.

## Overall goal
Make starting a 180-question NEET paper cheap and steady at scale, with no change to what a student sees or to answer correctness:
1. **Immutable paper pack:**
   - one public-safe body per paper revision, holding allow-listed fields only (no keys or solutions before release)
   - served with ETag / 304 and keyed by revision
   - a per-process cache, a single-flight guard against a thundering herd, and warm-up before a live day opens
2. **Personal part of a start:** a tiny separate response (attempt id, window, saved answers).
3. **Pictures:**
   - content-hash, CDN-ready URLs with WebP where it's safe, via `MEDIA_CDN_URL` (unset means the API serves them, as today)
   - proven with a fake CDN host in tests
   - if the CDN is down, the API serves them
4. **Start path:** ≤ 2 DB reads per student start (measured), a public cache for live-window state, and a start rate limit per student.
5. **Failure fallbacks:** cache down → MongoDB.
6. **Unchanged behaviour:** the app (Witcircle) contract is unchanged, there is no personal data in any shared cache, and the before / after numbers are recorded with the ADR updated in `CAPACITY_10M.md`.

Standard rules (pocket by pocket; guards; routes ≥ 524 / 569; speed ≤ +5% on all paths except intended wins; TEST only; spend 0; JeeLive unchanged unless shared-safe and proven; no git reset / commit / deploy; preview compiling; yarn build green; tools use their own disposable DB only).

## Functional requirements
- REQ-483 [always] A paper's student-facing body shall be one immutable pack per revision, identical for every student of that paper.
- REQ-484 [unwanted] If a pack would contain an answer key, solution, correct flag or owner-only field before release, then the build shall fail its allow-list check.
- REQ-485 [event] When the owner changes a paper (question, picture, key or publish state), the system shall issue a new revision, and the old pack shall stop being served for new starts.
- REQ-486 [always] Pack and picture responses shall carry a strong ETag and answer 304 on a match.
- REQ-487 [always] The personal start response shall carry only the attempt id, window times and that student's saved answers / marks.
- REQ-488 [optional] Where `MEDIA_CDN_URL` is set, picture URLs shall point at that host by content hash; where it is unset, they shall point at the API as today.
- REQ-489 [unwanted] If the CDN host fails to serve a picture, then the player shall load it from the API without the student acting (interpreted).
- REQ-490 [unwanted] If many starts for one revision arrive while its pack is not cached, then the system shall build the pack only once (single-flight).
- REQ-491 [event] When a series day is about to open, the system shall warm that day's packs before the open time.
- REQ-492 [unwanted] If the shared cache is unavailable, then starts shall still succeed from MongoDB.
- REQ-493 [unwanted] If one student sends more than the allowed starts per minute, then the extra starts shall get 429 with calm copy, and other students shall be unaffected (interpreted limit: 10 per minute).
- REQ-494 [always] No shared or public cache entry shall contain personal data (asserted by scan).
- REQ-495 [always] The Witcircle feed and app-facing contracts shall stay byte-compatible.

## Quality requirements
```
Q-28 Tag: Performance.StartDB
     Scale: MongoDB reads per student start (warm pack)
     Meter: profiler on disposable DB, 200 starts
     Must: ≤ 2
     Plan: ≤ 2
Q-29 Tag: Performance.StartLatency
     Scale: p95 ms start (preflight + start + pack) under 1,000 starts in 50 s, 4 workers
     Meter: rush tool on disposable DB
     Must: ≤ before (CAPACITY_P55 / CAPACITY_10M baseline)
     Plan: −40%
Q-30 Tag: Performance.PackBytes
     Scale: bytes per start from origin with ETag revisit / warm cache
     Meter: rush tool
     Must: ≤ before
     Plan: −80% on revisit (304)
Q-31 Tag: Correctness.Exam
     Scale: differences in questions, options, pictures, saved answers, grading vs before
     Meter: full student journey + answer-save/submit suites + Phase 92 journey
     Must: 0
     Plan: 0
Q-32 Tag: Security.Exposure
     Scale: keys/solutions/personal data found in packs or shared caches
     Meter: scan every pack + cache entry
     Must: 0
     Plan: 0
```
