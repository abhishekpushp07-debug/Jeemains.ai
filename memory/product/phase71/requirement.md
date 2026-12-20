# Phase 71: Speed, security and launch hygiene

Phase version: phase-71

## Goal
Before launch, make the whole app fast, safe and policy-complete without changing any feature. Phase 41 (F-35) already delivered part of this. Its gaps, plus the owner's standing list ("PIN limits, anti-cheat, guest abuse, Terms page, night reminder, remove /design-lab"), are this phase.

The builder first audits what Phase 41 and later phases already ship (/app/memory/product/phase41/*, code) and builds only the gaps. Context: `/app/memory/product/overview.md` (F-35).

## Functional requirements
- REQ-7101 [unwanted] If sign-in PIN attempts for one phone reach 5 failures in 15 minutes, then the system shall lock PIN sign-in for that phone for 15 minutes, doubling the lock on repeats up to 24 hours, and show the time left. Per-IP limits shall apply in addition.
- REQ-7102 [unwanted] If one IP or device creates more than 5 guest accounts in 24 hours, then the system shall reuse that device's existing guest instead of creating new ones, and rate-limit further guest creation.
- REQ-7103 [always] The system shall compute every score, streak, rank, battle result and leaderboard entry on the server from the answers it served. Client-sent scores are never trusted.
- REQ-7104 [unwanted] If an answer arrives faster than humanly possible (below the per-question minimum time), or answers arrive for questions not served in that session, then the system shall not count them, and shall flag the session for leaderboard exclusion.
- REQ-7105 [always] The system shall validate and size-limit every API input, and shall never return another user's private data.
- REQ-7106 [always] The system shall offer Terms of Use, Privacy Policy and Delete my account pages, reachable from Me and from the sign-in screen. Delete my account removes the user's personal data within the app, keeps anonymised aggregates, and confirms clearly. These pages are also reachable by public URL, as the Play Store requires.
- REQ-7107 [event] When a signed-in student turns on "Night revision reminder" in Me, the system shall schedule a local daily notification at their chosen time (default 9:30 pm, local), such as "10 Wit Cards before sleep?". Tapping it opens Wit Cards. Turning it off cancels it. No server push is needed.
- REQ-7108 [always] The system shall not ship internal pages such as /design-lab (and other dev-only test routes) in production builds. They stay reachable in the preview only behind a dev flag.
- REQ-7109 [always] The system shall serve hot API endpoints (home, chapter cards, Rapid Fire session, rank) with indexed queries and trimmed payloads, and shall cache static content responses with ETags.
- REQ-7110 [always] The system shall keep every existing behaviour, look (Phase 63 Liquid Glass; JEELIVE Rapid Fire/Rank) and testID unchanged.

## Quality requirements
```
Q-7101 Tag: Perf.API
       Scale: p95 latency of hot endpoints (home, chapter cards, RF session start, rank compute)
       Meter: 100 sequential calls each on the preview, cold cache excluded
       Must: 400 ms
       Plan: 200 ms
Q-7102 Tag: Perf.Web
       Scale: Lighthouse mobile performance score on the web preview Home
       Meter: Lighthouse, 3 runs, median
       Must: 70
       Plan: 85
Q-7103 Tag: Perf.Payload
       Scale: chapter-cards payload size for a 200-card chapter
       Meter: curl with gzip
       Must: 250 KB
       Plan: 150 KB
Q-7104 Tag: Sec.Abuse
       Scale: guest accounts creatable from one IP in 24 h; PIN guesses possible per phone per hour
       Meter: tester script
       Must: ≤5 guests; ≤20 guesses
       Plan: ≤5 guests; ≤10 guesses
Q-7105 Tag: Sec.Integrity
       Scale: forged score/answer submissions accepted
       Meter: tester sends forged scores, impossible-speed answers and unserved-question answers
       Must: 0
       Plan: 0
```
