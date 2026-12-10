# JEELIVE.AI app: the CEO data pipeline, app side (plan, 10 Dec 2026) — DONE (kept here when plan.md was reused)

The app's server becomes a trusted source for the owner's CEO dashboard on two things: Rapid Fire numbers and the friend contacts students chose to share. Both follow the rulebook all three projects share (`jeelive.ceo.execution.v1`), so every game, player and contact is counted once.
The Android app is also checked against the website on AITS, regular mocks, sign-up and the Analysis PDF, so the website, the app and the dashboard always show the same facts.

## Who it's for
- **Owner / CEO:** reads the dashboard every morning and decides from it.
- **CEO dashboard team:** a separate project. Its server reads Rapid Fire and friend contacts from the app's server, and everything academic from the website.
- **Website team:** owns accounts, AITS, mocks, ranks and the Analysis PDF, and builds its own data provider.
- **Students:** nothing changes for them.

## Core features and experience
### 1. Rapid Fire numbers that are right
- Today's daily numbers were built from reward payments (All India Rapid collapsed a day's runs into "one game"; players only per day).
- New: `GET /api/ceo/v2/rapid-fire/summary?from=YYYY-MM-DD&to=YYYY-MM-DD` (IST, both days included, CEO bearer key, never cached).
  - Answer: `contract_version` = `jeelive.ceo.execution.v1`, `source` = `jlive_app`, `generated_at_utc`, `data_as_of_utc`, `coverage_start`, `evidence_state` (live / stale / partial / unavailable), `data` {`from`, `to`, `unique_signed_in_players`, `completed_games`, `unique_guest_identities`, `by_day` [{`date`, `players`, `games`}], `by_mode` {`solo`, `duel`, `daily`}}.
  - `solo` = online and offline sprints; `duel` = friend duel, quick match, practice vs bot, cup, gang; `daily` = All India Rapid. They add up to the total.
- Counting rules: each finished game once; bots never people; guests are "guest identities", never people; forfeits with a final result count; unfinished games, lobbies, watched rounds and rewards alone never count; people distinct over the whole range; TEST, staff and owner accounts left out; deleted accounts stay one anonymous person; IST days.
- Trust: days before coverage or a source that cannot be read = unavailable/partial, never 0. Old numbers kept side by side, a comparison report, a server switch.

### 2. Friend contacts for the dashboard
- Kept on the app's server. Existing totals route `GET /api/ceo/contacts`.
- New: the full list of shared contacts, newest first, page by page (`phone`, `shared_at`, `shared_by`, `already_student`, `name` = the JEELIVE student's name only when the number is a student). The name saved in a phone is never given out. Stopped or deleted students drop out at once.

### 3. AITS, mocks and the Analysis PDF agree with the website
- Same records from start to PDF; the app downloads the website's own Analysis PDF byte for byte (same SHA-256); never a second attempt on a lost submit answer; same student messages.

### 4. Sign-ups and "which surface" labels
- The app's server adds a trusted surface label (`android`, `ios`, `web`) to sign-up, test start and submit passed to the website. Nothing new collected.

### 5. Handoff
- Samples, coverage dates, routes, failures, switch and rollback for the dashboard; surface-label proposal for the website; shared test cases; keys only server to server. Messages in `/app/plan/handoff_messages.md`.

## Implementation phases
- Phase 1 (done 10 Dec 2026): summary + contacts list + PDF/agreement check + surface labels + handoff, then the Stories tester and the final deep check.
- Phase 2: real signed Android proof; shared test cases on staging; live arena check; native Contacts check; "Continue with JEELIVE.AI" after W1–W6.
- Phase 3: Contacts' own secret lock, stored daily summaries if volumes grow, retire the old Rapid Fire numbers, the existing backlog.
