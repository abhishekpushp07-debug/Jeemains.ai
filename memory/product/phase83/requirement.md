# Phase 83 · G9 I: the outbound supply pipeline (NeetLive → Witcircle)

Phase version: phase-83
Context: `../overview.md` › "Witcircle model" and its "Design rules for G9". Inputs: `/app/memory/neetlive/APP_CONTRACT_NOTES.md`, `APP_START.md`. FULL DEPTH (new work, data leaves NeetLive).

What earlier phases delivered: G1–G8 closed and independently tested (G8: iterations 10–12, last 8/8 + full e1 53/53). Every NEET content tool exists. All content on preview is TEST fixtures. Rank / Dream / Mission / Rapid Fire answer calm "off".

## Overall goal
Build NeetLive's whole side of the feed that lets Witcircle (the rebranded JeeLive app, one app for JEE + NEET) show all NEET content and tests, proven end to end against a stand-in Witcircle server in TEST. The real connection waits for Witcircle's address, the new shared key and their contract (Phase 86, parked).

1. **Inventory first.** List what the JeeLive app already consumes from JeeLive (app-facing endpoints, relays, `docs/APP_INTEGRATION.md`, `docs/app_reply_*`). The NEET feed copies those shapes wherever they exist, so Witcircle plugs NeetLive in as a second source. Write `memory/neetlive/WITCIRCLE_FEED_INVENTORY.md`.
2. **Feed v1 (one versioned contract, exam `neet-ug`)**, covering:
   - catalogue and sections
   - mocks, PYQ, chapter-wise and Student Choice building blocks
   - All India NEET series days and papers
   - Score 650, High Chance, Misfire and Matched (cards + tags)
   - question pictures
   - answer keys and solutions, plus key corrections
   - the result and analysis data, and the attempt data Rank needs
3. **Delta sync** by a cursor (revision / epoch), so a reader only fetches what changed.
4. **Pictures** go out through immutable, content-hash-named, cacheable URLs. This closes FIX_LIST G9-HC-PICS for the feed. Originals stay private.
5. **Security:** server-to-server only, signed with a NEW key `WITCIRCLE_FEED_KEY`. The owner enters it later in the secure secret screen. Never reuse a JeeLive key. Use a TEST key only inside tests and the stand-in.
6. **Stand-in Witcircle server** (TEST only). It pulls every feed from a clean start, then pulls again by cursor, and verifies everything.
7. **Docs:** a contract file `memory/neetlive/WITCIRCLE_FEED_V1.md`, plus `APP_CONTRACT_NOTES.md` updated.

Same rules as before:
- no git checkout / restore / stash / reset
- guards via `p62_guards.sh`
- routes ≥ 501 / 545, with none removed
- speed ≤ +5% on student paths
- Hinglish unchanged
- the preview compiles at every step
- TEST data only, spend 0
- JeeLive behaviour unchanged

## Functional requirements
- REQ-410 [always] The system shall serve one versioned feed contract `v1` scoped to exam `neet-ug`, documented in `WITCIRCLE_FEED_V1.md`.
- REQ-411 [always] The feed shall reuse the field names and shapes of the matching JeeLive app-facing contract wherever one exists (interpreted).
- REQ-412 [always] The feed shall cover every item listed in goal 2, each as a named feed.
- REQ-413 [state] While `WITCIRCLE_FEED_KEY` is not set, every feed door shall answer 503 `{off: true}` with no data.
- REQ-414 [state] While the owner's "Witcircle feed" switch is Off (the default), every feed door shall answer 503 `{off: true}` with no data (interpreted).
- REQ-415 [unwanted] If a request's signature is missing, wrong, older than 5 minutes or replayed, then the system shall answer 401 with no data (interpreted).
- REQ-416 [unwanted] If a student or owner browser session calls a feed door without a signature, then the system shall answer 401.
- REQ-417 [event] When a reader passes a cursor, the system shall return only the records changed after that cursor, plus a new cursor.
- REQ-418 [event] When a record is removed or hidden, the system shall emit a tombstone `{id, gone: true}` in the next delta.
- REQ-419 [always] Feed pictures shall be served at content-hash URLs with `Cache-Control: public, max-age=31536000, immutable`.
- REQ-420 [unwanted] If a picture's content changes, then the system shall give it a new hash URL; the old URL keeps serving the old bytes.
- REQ-421 [unwanted] If a paper's answer key or solutions are not yet released under its rules, then the feed shall omit the keys, the solutions and any `correct` flag.
- REQ-422 [event] When the owner corrects an answer key, the system shall emit the new key version and the regraded results in the next delta.
- REQ-423 [always] Attempt and result records shall identify a student only by a stable pseudonym (an HMAC of the user id), never a phone, PIN, name or session.
- REQ-424 [always] The feed shall carry only Live / released content; Draft, Library, TEST-only and owner-only material shall never appear (interpreted).
- REQ-425 [unwanted] If the feed is slow, failing or unreachable, then website student paths shall keep their normal speed and errors.
- REQ-426 [always] Every feed request shall be logged with its time, door, cursor, record count and outcome, without the key or any signature value.
- REQ-427 [event] When the stand-in Witcircle server runs a full pull and then a delta pull in TEST, the system shall finish with every check green and 0 data mismatches.
- REQ-428 [always] Super Admin shall show a "Witcircle feed" card with the switch (Off), whether the key is set ("Key: set / not set"), the last pull time and the error count; the key value is never shown.

## Quality requirements
```
Q-1  Tag: Security.Exposure
     Scale: feed responses containing an unreleased key/solution, phone, PIN, name or Draft content
     Meter: stand-in server scan + backend suite over every feed, 3 runs
     Must: 0
     Plan: 0
Q-2  Tag: Security.Auth
     Scale: unsigned / wrong-key / stale / replayed requests that return data
     Meter: backend suite, ≥ 20 forged requests per door
     Must: 0
     Plan: 0
Q-3  Tag: Data.Integrity
     Scale: mismatches between stand-in's rebuilt copy and NeetLive source after full + delta (incl. a key correction and a removal)
     Meter: stand-in compare, 3 runs
     Must: 0
     Plan: 0
Q-4  Tag: Performance.FeedPage
     Scale: p95 ms per delta page of 500 records on preview
     Meter: 50 sequential pulls
     Must: 800 ms
     Plan: 250 ms (estimate)
Q-5  Tag: Performance.StudentIsolation
     Scale: % change in student start/save p95 while the stand-in pulls continuously
     Meter: interleaved comparison, ≥ 200 samples each
     Must: ≤ +5%
     Plan: ≤ +2%
Q-6  Tag: Cache.Pictures
     Scale: % of feed picture URLs that are hash-named with immutable cache headers
     Meter: stand-in check of every picture URL
     Must: 100%
     Plan: 100%
Q-7  Tag: Cost.Spend
     Scale: USD spent on AI / paid calls during the phase
     Meter: spend counters + audit
     Must: 0
     Plan: 0
```
