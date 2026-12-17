# Phase 105 · Wit Card as a second partner app on the feed v1 pipeline

Phase version: phase-105
Context: owner decision (14 Dec 2026). Wit Card is a second partner app. It pulls the same NEET data as Witcircle through the same feed v1 pipeline. It gets Rank / Dream / Mission / Rapid Fire directly from Witcircle's server; NeetLive's inbound relays stay Witcircle-only. Production is live at https://neetlive.ai, so this phase must not change anything today's production does while Wit Card is unset.
Builds on: Phase 83 (feed v1), Phase 99 E/F/H/J (sandbox, key rotation, rate limits, pings), `memory/neetlive/WITCIRCLE_FEED_V1.md`. Product definition: `../overview.md` › F-37b.

## Overall goal
One pipeline, two partner apps. Each app has:
- its own key and rotation key;
- its own Off-by-default owner switch, request log, rate limit, sandbox and health card.

Both apps read the same change ledger with their own cursors and see the same student pseudonym. Witcircle's behaviour, response bodies and owner card stay byte-identical.

## Functional requirements
- REQ-611 [always] The feed shall accept requests signed with the Wit Card key (`WITCARD_FEED_KEY`) or its rotation key (`WITCARD_FEED_KEY_NEXT`), using the same v1 signature, 5-minute window and one-use nonce as Witcircle.
- REQ-612 [state] While `WITCARD_FEED_KEY` is unset or the owner's Wit Card switch is Off (the default), the system shall refuse every Wit Card-signed request with today's 503 {off: true}.
- REQ-613 [always] The Witcircle switch and the Wit Card switch shall each gate only their own app's key.
- REQ-614 [unwanted] If one app's key signs a request while only the other app is On, then the system shall answer 503 {off: true}.
- REQ-615 [always] A Wit Card pull shall return the same v1 records, feed names, cursors and pseudonyms that a Witcircle pull returns for the same cursor.
- REQ-616 [always] A Wit Card student pseudonym shall equal the Witcircle pseudonym for the same student (one shared salt), and shall never be a phone, PIN, name or session.
- REQ-617 [always] Each feed log line, rate-limit counter, refusal counter and "last key used" record shall carry its app name, and the Witcircle owner card shall count only Witcircle traffic.
- REQ-618 [always] The rate limit shall apply per app per key, so one app's traffic never slows or blocks the other app.
- REQ-619 [state] While either app is On with a key set, the feed picture door (`/api/media/feed/v1/{name}`) shall serve pictures; while both are Off, it shall stay 503 as today.
- REQ-620 [event] When the owner opens Super Admin › Witcircle (or the existing partner card area), the system shall show a separate Wit Card card with its own switch, health (off / waiting for first pull / ok / check), lag, cursors, key fingerprints and a retire-key control, using the same Hinglish wording style as the Witcircle card.
- REQ-621 [event] When the owner retires a Wit Card key, the system shall stop accepting only that key.
- REQ-622 [unwanted] If the owner tries to retire the last accepted Wit Card key, then the system shall refuse, as Witcircle does.
- REQ-623 [event] When a request is signed with `WITCARD_SANDBOX_KEY` and marked `X-Feed-Sandbox: 1`, the system shall serve only the frozen TEST sandbox data set, never the database.
- REQ-624 [always] The inbound relays (Rank, Dream, Mission, Rapid Fire) and the pings shall remain Witcircle-only. Wit Card is pull-only in v1.
- REQ-625 [always] A Wit Card handover doc (`memory/neetlive/WITCARD_HANDOVER.md`) shall explain, in plain words with Python + JS examples, how to sign, pull, keep cursors, fetch pictures, use the sandbox and handle deletions. It shall also state that Rank / Dream / Mission / Rapid Fire come from Witcircle's server.
- REQ-626 [always] With every `WITCARD_*` variable unset, every Witcircle and student response shall be byte-identical to before this phase, and the Witcircle owner card shall be unchanged.
- REQ-627 [unwanted] If any `WITCARD_*` key equals a Witcircle key, then the system shall refuse to accept the Wit Card key and show "Wit Card ki key Witcircle se alag honi chahiye" on the Wit Card card.

## Quality requirements
```
Q-75 Tag: Regression.WitcircleUnchanged
     Scale: Witcircle feed / owner-card / relay response bodies changed with WITCARD_* unset
     Meter: before/after byte diff on a disposable DB + feed_iso83 / witcircle_iso99 suites
     Must: 0
     Plan: 0
Q-76 Tag: Security.CrossApp
     Scale: requests accepted with one app's key while only the other app is On, or with a retired / equal key
     Meter: new suite witcard_iso105 on a disposable DB
     Must: 0
     Plan: 0
Q-77 Tag: Correctness.SameData
     Scale: record differences between a Witcircle pull and a Wit Card pull at the same cursor (all feeds, incl. pseudonyms)
     Meter: witcard_iso105
     Must: 0
     Plan: 0
Q-78 Tag: Performance.Speed
     Scale: p50 change on feed index / feed page / student paths (A/B)
     Meter: ab93 paired runs
     Must: ≤ +5 %
     Plan: ≤ 0 %
Q-79 Tag: Privacy.NoPersonalData
     Scale: phone / PIN / name / session values in any Wit Card response or log line
     Meter: regex scan in witcard_iso105 + log scan
     Must: 0
     Plan: 0
```
