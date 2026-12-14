# Phase 99 · Witcircle connection readiness

Phase version: phase-99
Context: `../plan/FINAL_12_PHASES.md` › Phase 99 (pockets A–Y). Phase 83 built feed v1 (14 feeds, HMAC `WITCIRCLE_FEED_KEY`, cursor delta, tombstones, hash pictures; stand-in 42/42). Phase 84 built the inbound Rank / Dream / Mission / Rapid Fire relays (31/31) and `WITCIRCLE_HANDOVER.md`. Phases 93–98 added the split pack, batch save, the grading sweeper, the live board, auth hardening and live day. The Witcircle app (rebranded JeeLive app) can also read NeetLive through the same student doors the JeeLive app uses today. Real connection inputs (address, key, contract) are owner / Witcircle-pending.

## Overall goal
Make NeetLive fully ready for Witcircle's connection day, so that day is "paste the key, press On":
- **App-door parity table:** every JeeLive app door is checked on NeetLive for NEET (4 subjects, 720, A–D), including the opt-in Phase 93–95 headers documented for Witcircle.
- **Feed v1 freeze:** version, change rules and deprecation rules.
- **TEST-only sandbox:** a sandbox feed key and data set the Witcircle team can try safely.
- **Key rotation:** two keys are accepted during a switch-over.
- **Feed at 10M results:** cursor stability, rate limits and back-pressure for the puller, measured bytes per day.
- **Optional "changed" pings:** built Off by default.
- **CDN hash pictures** in the feed.
- **Inbound relay:** tolerant of contract changes, plus a load run of 1,000 rank calls / min through the breaker.
- **Owner card:** feed health, puller lag, last cursor.
- **Deleted students:** a tombstone for their pseudonym.
- **Proofs:** a privacy re-scan; a stand-in proof of full + delta + rotation + deletion; off states re-proven on preview; JeeLive app doors unchanged.
- **Docs:** a connect-day checklist and handover pack v2 (sandbox steps, rotation steps, Python + JS examples).

The real-connect pocket stays parked.

Standard rules (FINAL_12_PHASES.md header).

## Functional requirements
- REQ-562 [always] A parity table shall list every JeeLive app door with its NeetLive status for NEET (works / differs-with-reason).
- REQ-563 [always] Feed v1 shall be frozen with written change and deprecation rules; additive fields only within v1.
- REQ-564 [state] While a sandbox key is presented, the feed shall serve only the TEST sandbox data set and never real content.
- REQ-565 [event] When the owner adds a second feed key, the system shall accept both until the owner retires the old one; the old one shall then get 401.
- REQ-566 [always] Feed cursors shall stay stable across pages and restarts (no skipped or repeated records) at 10M result rows.
- REQ-567 [unwanted] If the puller exceeds the feed rate limit, then the feed shall answer 429 with Retry-After and no data loss on resume.
- REQ-568 [state] While "changed pings" is Off (the default), no outbound ping shall be sent.
- REQ-569 [always] Feed picture URLs shall use content-hash URLs, on the CDN host when `MEDIA_CDN_URL` is set.
- REQ-570 [unwanted] If an inbound reply has unknown fields or misses optional fields, then the relay shall ignore or default them calmly; a missing required field shall give the calm "try again".
- REQ-571 [event] When a student is deleted, the next feed delta shall carry a tombstone for their pseudonym and no further records for it.
- REQ-572 [always] The owner Witcircle card shall show feed health, puller lag and the last cursor, and never a key value.
- REQ-573 [always] With no key / switch Off on preview, every feed and relay door shall stay off (unchanged).
- REQ-574 [always] JeeLive's own app doors shall be unchanged on JeeLive.
- REQ-575 [always] `WITCIRCLE_HANDOVER.md` v2 and `WITCIRCLE_CONNECT_DAY.md` shall exist in plain words, with Python and JS signing examples.

## Quality requirements
```
Q-55 Tag: Integrity.Feed
     Scale: mismatches stand-in copy vs source after full + delta + rotation + deletion at 100k results rows
     Meter: stand-in compare
     Must: 0
     Plan: 0
Q-56 Tag: Performance.FeedVolume
     Scale: measured bytes/day of results + rank feeds per 1,000 students, extrapolated to 10M (labelled)
     Meter: disposable DB
     Must: recorded
     Plan: recorded
Q-57 Tag: Security.Exposure
     Scale: personal data in any feed / relay request or response
     Meter: privacy scan
     Must: 0
     Plan: 0
Q-58 Tag: Reliability.Relay
     Scale: sign-outs or 5xx during 1,000 rank calls/min with stand-in faults
     Meter: load + fault run
     Must: 0
     Plan: 0
```
