# Messages to pass on (10 Dec 2026)

## To the CEO dashboard team
```
From the JEELIVE app team:

1. Rapid Fire: building GET /api/ceo/v2/rapid-fire/summary exactly in your shape (same Bearer CEO_API_TOKEN, no-store,
   from/to IST dates both included). by_mode solo + duel + daily = completed_games (duel also holds practice-vs-bot, cup
   and gang; a finer split comes alongside). Forfeits count only when the server finished the game with a result.
   When live we send one sample response (no keys, no real phones) and coverage_start.
   The current /api/ceo/rapid/daily stays unchanged until you have compared the two.

2. Friend contacts: "Dost dhundo" contacts live on the APP server, not the website - that is why the website feed shows 0.
   Read them from the app server with the same Bearer:
   - GET /api/ceo/contacts (live now): totals, daily rows, the numbers most students have.
   - New, coming next: a paged list of every shared contact with phone (full), shared_at, shared_by (+ name),
     already_student, and name = the JEELIVE student's name only when already_student. The name a student saved in their
     phone is never sent: our published privacy policy promises the team sees numbers "without the names you saved".
   These are contacts students chose to share after a full explanation and their own yes; nothing is read quietly.

3. Sign-up channel: the app's server will label every sign-up / test start / submit it passes to the website as
   android, ios or web, so the website can record signup_channel "app". Older records stay unknown.

4. Morning tile (owner's answer): AITS takers today first; new students and tests given next to it.
```

## To the website team
```
From the JEELIVE app team:

The app's server will add a header to the sign-up, test start and submit calls it relays to you (already signed with
X-JL-Relay): X-JL-Surface: android | ios | web. Please store it as signup_channel "app" (and start/submit channel)
when it is present with a valid X-JL-Relay, and "unknown" otherwise. Rename the header if you prefer - tell us the name.
Nothing changes until you use it.
```

## Update for the CEO dashboard team (10 Dec 2026): live on preview, reaches production on the owner's next publish
```
From the JEELIVE app team:

All routes: app server, Authorization: Bearer <CEO_API_TOKEN> (server to server only), Cache-Control: no-store.
Envelope on the new routes: contract_version "jeelive.ceo.execution.v1", source "jlive_app", generated_at_utc,
data_as_of_utc, coverage_start, evidence_state (live | partial | unavailable), data.

1. GET /api/ceo/v2/rapid-fire/summary?from=YYYY-MM-DD&to=YYYY-MM-DD   (IST dates, both included, max 366 days)
   data: from, to, unique_signed_in_players, completed_games, unique_guest_identities,
         by_day [{date, players, games, guest_identities}], by_mode {solo, duel, daily},
         by_mode_detail {solo, offline, friend_duel, quick, practice_bot, cup, gang, daily} (extra, alongside)
   Counted from finished games (not rewards). solo + duel + daily = completed_games. Players are distinct across the
   whole range. Days before coverage_start and days after today (IST): null (never 0), evidence_state partial/unavailable.
   Dates must be exactly YYYY-MM-DD (anything else: 400).
   Preview coverage_start: 2026-10-26 (production: the oldest finished game it keeps; read it from the answer).
   Sample (preview, no keys, no phones): see samples/ceo_v2_rapid_fire_summary_preview.json
   GET /api/ceo/v2/rapid-fire/compare?from=&to=  -> per day old (/api/ceo/rapid/daily) vs new, with "why".
   Switch: server env CEO_RF_V2=off -> 503 {evidence_state: "unavailable", data: null}. No app build needed.
   Failures: 401 (no/wrong bearer), 400 (bad dates or > 366 days), 503 (switched off or the store unreadable).

2. GET /api/ceo/contacts/list?page=1&limit=100 (limit <= 500; include_test=1 keeps TEST students)
   data: total, page, pages, limit, items [{phone, shared_at, shared_by {uid, name}, already_student, name}]
   name = the JEELIVE student's name only when already_student; the name saved in a phone is never sent.
   Newest first. Students who stopped or deleted their account are not listed. coverage_start = IST day of the first
   "Dost dhundo" answer the server keeps (null if none yet; preview: 2026-12-08).
   Preview has no shared contacts yet (TEST runs only), so the sample is empty: samples/ceo_contacts_list_preview.json
   GET /api/ceo/contacts (totals, daily rows, top numbers) is unchanged.

3. Current routes (/api/ceo/rapid/daily, /api/ceo/rapid/guests, ...) stay exactly as they are until you have compared.
```

## Update for the website team (10 Dec 2026)
```
From the JEELIVE app team:

1. Live on our side: the app's server now sends X-JL-Surface: android | ios | web (with X-JL-Relay) on exactly three
   calls: POST auth/phone/signup, POST sets/{id}/start, POST attempts/{id}/submit. Please store signup_channel "app" when
   it is present with a valid X-JL-Relay. Nothing changes on your side until you use it.
2. Checked with a TEST account: the Analysis PDF of the same attempt is byte-identical from you and through the app
   (SHA-256 821806cc9fb3b4790618db48f54f5ec515fd7f6061729277f085bd16e32d7dd2, 83,022 bytes).
3. Please look at: GET /attempts/{id}/analysis/report.pdf answers "Cache-Control: public, max-age=60" for a student's own
   PDF. A shared cache (CDN) may keep it. We now send it to the app as "private", but please send "private" yourselves.
```
