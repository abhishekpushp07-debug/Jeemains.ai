# JEELIVE.AI app: the CEO data pipeline, app side (plan, 10 Dec 2026)

The app's server becomes a trusted source for the owner's CEO dashboard on two things: Rapid Fire numbers and the friend contacts students chose to share. Both follow the rulebook all three projects share (`jeelive.ceo.execution.v1`), so every game, player and contact is counted once.
The Android app is also checked against the website on AITS, regular mocks, sign-up and the Analysis PDF, so the website, the app and the dashboard always show the same facts.

## Who it's for
- **Owner / CEO:** reads the dashboard every morning and decides from it.
- **CEO dashboard team:** a separate project. Its server reads:
  - Rapid Fire and friend contacts from the app's server
  - everything academic from the website
- **Website team:** owns accounts, AITS, mocks, ranks and the Analysis PDF, and builds its own data provider.
- **Students:** nothing changes for them. They see the same AITS card, the same tests, the same Download button and the same "Dost dhundo".

## Core features and experience

### 1. Rapid Fire numbers that are right
**What is wrong today:**
- The current daily numbers are built from reward payments.
- All India Rapid pays every player of a day under one shared label, so many students' runs on one day collapse into "one game".
- Players are only counted per day, so a week's players cannot be found by adding days.

**What comes instead:** one read-only summary, built exactly in the shape the dashboard asked for:
- **Request:** `GET /api/ceo/v2/rapid-fire/summary?from=YYYY-MM-DD&to=YYYY-MM-DD`
  - The dates are IST, and both days are included.
  - It uses the same CEO bearer key as today.
  - Answers are never stored by browsers or caches.
- **Answer:**
  - `contract_version` = `jeelive.ceo.execution.v1`
  - `source` = `jlive_app`
  - `generated_at_utc`, `data_as_of_utc` and `coverage_start`
  - `evidence_state`: live, stale, partial or unavailable
  - `data`, which holds:
    - `from` and `to`
    - `unique_signed_in_players` and `completed_games`
    - `unique_guest_identities` (null when not known)
    - `by_day`: a list of rows with `date`, `players` and `games`
    - `by_mode`: `solo`, `duel` and `daily`
- **The three modes add up** to the total games:
  - `solo` covers online and offline sprints.
  - `duel` covers every match with two or more sides: friend duel, quick match, practice vs bot, cup and gang.
  - `daily` is All India Rapid.
- **Extra detail:** a finer split by mode, and guest identities per day, are added alongside. Nothing the dashboard asked for is renamed or left out.

**Counting rules (the shared rulebook):**
| Mode | Counts as one game | Counts as people |
|---|---|---|
| Solo sprint, offline sprint | Each finished sprint. An offline sprint counts once the server accepts it, and an upload repeated never counts twice | The student who played |
| Friend duel, quick match, practice vs bot, cup round, gang | Each finished match once, however many played and from whichever surface | Each real student in it; bots never |
| All India Rapid | One completed run per player, per exam, per day | The student who played |
| Guest games | The finished game counts | Never a person. Counted only as a "guest identity" |

More rules:
- **Forfeits (owner's choice):** a game counts if the server finished it with a final result, even if someone left. These never count:
  - games nobody finished
  - lobbies
  - watched rounds
  - rewards on their own
- **People in a range:** the distinct signed-in accounts across the whole range, never a sum of days.
  - Android plus the browser arena is still one person.
  - A duel between the arena and the app is one game.
- **Left out of people:** practice bots, TEST accounts, staff and owner accounts.
- **Deleted accounts:** their past games stay counted, and they stay one anonymous person. No name or number is shown.
- **Days:** IST midnight to IST midnight.

**How much to trust each answer:**
- Days before the server kept finished-game records are outside `coverage_start` and show "unavailable", never 0.
- A source that cannot be read gives "partial" or "unavailable", never a silent 0.
- A saved copy that is a little old is labelled "stale".

**Safe roll-out:**
- The current Rapid Fire numbers stay exactly as they are, side by side, until the dashboard has checked the new ones.
- A day-by-day comparison report shows where old and new differ and why.
- The new summary can be switched off on the server without a new app build.
- Reading the numbers never slows a game.

### 2. Friend contacts for the dashboard
**Where the data is:**
- The contacts students share through "Dost dhundo" are kept on the **app's server**, not the website.
- That is why the website's own feed shows 0.
- The app's server already gives the dashboard their totals, daily rows and the numbers most students have (`GET /api/ceo/contacts`).

**New: the full list of shared contacts for the owner,** newest first, page by page, under the same bearer key. The fields use the names the dashboard asked for:
- `phone`: the shared number, in full
- `shared_at`
- `shared_by`: the student who shared it, by account id, plus that student's name
- `already_student`
- `name`: the JEELIVE student's name only when the number already belongs to a student. Otherwise it is empty. The name a student saved in their phone is never given out, as the published privacy policy promises.

**What is in the list:**
- Only contacts students chose to share, after the "Dost dhundo" explanation and their own yes.
- Nothing is read quietly or in the background.
- A student who taps "Contacts band karo", or deletes their account, drops out of the list at once.

### 3. AITS, regular mocks and the Analysis PDF agree with the website
- **Same records:** the app's AITS card is traced to the website's exact series, day, paper and attempt, through:
  - start
  - answer saving
  - submit
  - result
  - rank
  - PDF

  An attempt started on the website and finished in the app stays one attempt.
- **Same PDF:**
  - The app keeps downloading the website's own Analysis PDF for that attempt, byte for byte.
  - The proof is the same SHA-256 fingerprint from the website and from the app for the same TEST attempt.
  - The app never builds a PDF itself and never swaps in the Solutions PDF.
  - Any report details the website sends (report id, version, fingerprint) pass through untouched.
- **Never a second attempt:**
  - If a submit's answer is lost on the way back, the retry re-sends the same submission and gets the same receipt.
  - Drafts, offline copies and screen visits never become attempts or numbers.
  - This is checked as it works today and changed only if a real gap is found.
- **Same student messages:** a pending report, an expired link and an expired sign-in keep the existing student messages.

### 4. Sign-ups and "which surface" labels
- **Sign-up:** stays one account, made by the website.
- **Today's gap:** 148 of 176 sign-ups reach the dashboard as channel "other".
- **The fix on the app's side:**
  - The app's server adds a trusted surface label to every sign-up, test start and submit it passes to the website: `android`, `ios` or `web`.
  - The website can then store sign-up channel "app" for sign-ups made in the app.
  - Older records stay "unknown".
- **"First seen" count:** the app's own count also includes browser-arena students. It is therefore described to the dashboard as "first seen in app or arena", never as sign-ups or downloads. Sign-ups come from the website.
- **Nothing new is collected:** no new tracking and no new name field.

### 5. Handoff to the website and dashboard teams
**When each route is live,** the dashboard gets:
- one sample response with no keys and no real phones
- the coverage start date
- the exact route list
- failure examples
- the switch, and how to roll back

**The website gets** the surface-label proposal (a header name it may accept or rename).

**Shared test cases** all three projects must agree on:
- Two signed-in students play one cross-surface duel and one All India Rapid run each, and a guest plays one solo: 4 games, 2 players, 1 guest identity.
- Two All India Rapid finishers on one day: 2 games.
- A player seen again the next day counts once in the range.
- Website start → app resume → lost submit answer → retry: one student, one attempt, one receipt.
- The same Analysis PDF from the website, the app and the owner: one fingerprint.

**Security between the projects:**
- **Dashboard → app server:** the existing CEO bearer key, server to server only.
  - Never in the app, a browser or any handoff text.
  - The owner keeps it in the dashboard's secret store.
- **App server → website:** the existing relay key, unchanged.
- **Dashboard → website:** the website's own dashboard key (`X-CEO-Key`). The app is not involved.
- **Links:** names and numbers never appear in them.
- **Answers:** never stored by browsers or shared caches.

Ready-to-send messages for both teams are in `/app/plan/handoff_messages.md`.

## User flow
- **Owner:**
  - Opens the CEO dashboard and sees the morning tile.
  - Picks a date range and sees Rapid Fire players, games, guest identities, modes and daily rows, each with how fresh it is.
  - Opens Friend contacts and sees every shared number in full, who shared it, and whether it is already a student. They can export it on the dashboard.
  - Reads AITS, mocks and registrations from the website's side, and opens a student's exact Analysis PDF through the website.
- **Dashboard team:**
  - Reads the new routes with the bearer key.
  - Checks them against the current numbers using the comparison report.
  - Switches its new views on only after the shared test cases pass.
- **Website team:**
  - Builds its own provider.
  - Stores "app" as the sign-up channel for app sign-ups, using the surface label.
- **Student:** nothing changes.

## UI/UX feel
- No app screen changes in this work.
- The handoff texts are plain, exact and complete, so another team can build without guessing.
- On the dashboard, every number carries how fresh and complete it is. Missing is shown as missing, never as zero.

## Implementation phases
- **Phase 1 (now, the app's side, MVP):**
  1. The Rapid Fire summary in the dashboard's exact shape, with the counting rules, coverage, freshness, the switch and the comparison report.
  2. The Friend contacts list for the owner.
  3. The AITS, mocks and PDF agreement check on the preview with TEST accounts. Only real gaps are fixed.
  4. Surface labels on the sign-up, start and submit calls passed to the website.
  5. The handoff to both teams, with live samples and coverage dates.
  6. Then, as already agreed: the separate Stories tester and the final deep check.
- **Phase 2 (with the owner's build, the website and the dashboard):**
  - **Proof on a real signed Android build:**
    - an AITS run on a TEST account
    - the PDF fingerprint matching between the website, the app and the owner
    - screenshots and version numbers
  - **The shared test cases on staging across all three projects:**
    - The data providers go first, the dashboard's readers next, and the dashboard's switch last, after everything matches.
  - **The Phase 2 items already planned stay:**
    - the live browser-arena check
    - the native Contacts check
    - "Continue with JEELIVE.AI" after the website delivers W1–W6
- **Phase 3 (later):**
  - Give Contacts and stored student numbers their own secret lock. Today they share the CEO key, so that key cannot be changed until this is done. Afterwards the CEO key can be renewed or split into narrower keys.
  - Stored daily summaries rebuilt from finished games, if volumes grow.
  - Retire the current Rapid Fire daily numbers once the dashboard no longer reads them.
  - The existing backlog, unchanged.

## Assumptions (decisions taken without asking)
- **The interrupted full check:** it had passed every group it reached when the publish stopped it.
  - The Phase 1 work only adds read-only server answers and touches no screen, so it starts now.
  - The full check runs once at the end of Phase 1, and after any pocket that changes a screen.
  - Any failure still stops the work until its real cause is fixed.
- **The dashboard's request is the contract:** field names and shape exactly as the dashboard sent them. Extra detail is only added alongside.
- **Mode groups:** practice vs bot, cup and gang go under `duel`, so `solo + duel + daily` always equals the total games. The finer split shows each one separately.
- **Practice vs bot:** a finished game against a practice bot counts as a game, because a real student finished it. Bots are never people.
- **Guest identities:** one per guest browser or install. The same guest on two browsers is two identities.
- **Leaving out tests and staff:**
  - Only real website account ids count. TEST names and ids made by tests are left out, as today.
  - The app's server cannot tell staff by itself. It leaves out accounts the website marks as staff or owner, plus a server-side list of the owner's own accounts.
- **Range length:** up to one year per request. People are always distinct across the whole range.
- **History:** counts start at the oldest finished-game records the server still has. Earlier days are "unavailable".
- **Friend contacts:**
  - Full numbers and who shared them go to the owner only, through the dashboard's server.
  - The names students saved in their phones are never given out, because the published privacy policy promises the team sees the numbers "without the names you saved".
  - Export is the dashboard's feature, and stays behind the owner's password there.
- **"Dost dhundo" and Google Play:** it is not a quiet address-book pull. Students see a full explanation and tap yes before the phone's own permission, which is the approved, disclosed kind. The owner already accepted the store risk, and the feature can be switched off on either phone without a build.
- **Builds:**
  - Phase 1 needs only a server update, not a new app build.
  - The PDF proof on a real Android phone needs the owner's build (Phase 2).
- **PDF details:** if the website does not yet send a report id, version or fingerprint, the proof reports the fingerprint of the bytes received. No ids are invented.
- **Website and dashboard routes:** their own routes are theirs to confirm. Nothing is invented beyond the shared PDF and the dashboard's message.
- **Secrets:** never written into any handoff. The owner moves them between the projects' secret stores.
- **No new analytics kit:** no new mobile analytics kit and no new tracking in the app.
