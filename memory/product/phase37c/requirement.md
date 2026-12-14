# Phase 37c — Proof & polish (guest-first)

Version: phase-37c. Parent plan: [phase36_37/requirement.md](../phase36_37/requirement.md). Builds on 37a (iteration_44) and 37b (iteration_45).

## Goal
Prove guest-first use end to end, including offline use and later sync. Close the two small moment gaps found in iteration_45. Confirm the app adds no tracking.

## Functional requirements
- REQ-898 [event] When a guest adds a 2nd college in Rank's College Compare tool, the system shall raise the same "Colleges Compare" value moment as the College page Compare. (interpreted)
- REQ-899 [event] When a guest stars their first chapter, the system shall raise the same "first favourite" value moment as the first Wit Card star. (interpreted)
- REQ-900 [state] While a guest is offline, the system shall let them play Rapid Fire solo, read Stories, read Wit Cards, mark favourites and use Rank tools that use on-device data. Each keeps its result on the device. (interpreted: features that need another player or server data show their existing offline message)
- REQ-901 [event] When the device comes back online, the system shall sync the guest's offline progress (sprint results/coins, seen, favourites, streaks, invite counters) to the guest's server record exactly once.
- REQ-902 [unwanted] If the same offline batch is sent twice, then the system shall not double coins, xp or streak counts.
- REQ-903 [always] The app shall make no network calls to analytics, ads or tracking hosts. It calls only its own backend, plus the object storage and font/CDN hosts it already uses.
- REQ-904 [always] `phase37c/report.md` shall hold a final "guest-first proof" table: every feature from REQ-862..870 → the test that proves a fresh guest can use it → pass/fail.

## Quality requirements
```
Q-374  Tag: Data.OfflineSync (breaks: lost progress)
       Scale: offline progress items lost or doubled after reconnect
       Meter: e2e with network off/on + backend replay test
       Must: 0
       Plan: 0
Q-375  Tag: Privacy.NoTracking (breaks: trust)
       Scale: requests to hosts outside the allow-list during a full guest session
       Meter: browser network log over the full JRN-495 run
       Must: 0
       Plan: 0
Q-376  Tag: Access.Proof
       Scale: features in REQ-862..870 without a passing guest test
       Meter: report table
       Must: 0
       Plan: 0
```
