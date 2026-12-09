# JLive Command feed: the website's side (contract `jeelive.ceo.execution.v1`)

Written 9 December 2026. The website is the trusted, owner-only, read-only source for the JLive Command dashboard.
Students see no change. Nothing here is live on jeelive.ai until the owner publishes (`deploy`), and never during a live AITS window.

Files in this pack:

- `CONTRACT.md`: every route, how it is protected, the meaning of every number, rank and version rules, the PDF check, rollout and rollback.
- `MESSAGE_FOR_DASHBOARD.md`: the reply to JLive Command's three asks (contacts, signup channel, the new routes).
- `MESSAGE_FOR_APP.md`: what the JeeLive app keeps doing so Android matches the website.
- `samples/samples.json`: one real answer per route and status, made in a throw-away test database (no real student, no real phone).
- `JLive_Command_Feed_Handoff.pdf`: all of the above in one file to forward.

## In one minute
- Same header as today's CEO API: `X-CEO-Key: <CEO_DASHBOARD_KEY>`, server to server only. The dashboard team asked to keep this key, so no second key was made.
- Base: `https://jeelive.ai/api/ceo/v1` (after publish). The old CEO routes (`/summary`, `/daily`, `/students`, ...) are unchanged.
- The owner can switch the new feed off at once in Super Admin › Dashboard access (the old CEO routes keep working). Every call is logged
  there (address, time, allowed or refused, status code), never a phone, a name, a search term or a PDF.
- Practice answers: `GET /api/ceo/v1/practice` works the shared examples through the website's own code. `all_match` must be `true`.

## Phase 1 status (website side)
| Piece | State |
|---|---|
| AITS days, day summary, full learner list, private search | Built, tested |
| One attempt in full (summary, chapters, review, analysis) | Built, tested |
| The student's exact Analysis PDF (state, prepare, content, sha-256) | Built, tested: dashboard bytes = student's bytes |
| Registrations (full phone, shared contacts, source, daily) | Built, tested |
| Finished papers (kinds, newest 1,000 to 10,000, frozen paging) | Built, tested |
| Signup / start / submit source (web, android, unknown) | Built, tested; recorded from the next publish |
| Super Admin › Dashboard access (switch, key state, access log) | Built |
| Practice answers + health | Built, tested |

Later (Phase 2): a joint PDF fingerprint check with the app, the dashboard's numbers checked against the website's pages, and a safe
correction flow for grades and ranks. Phase 3: instant updates, ready-made summaries for 1 lakh students, class comparisons, NeetLive.
